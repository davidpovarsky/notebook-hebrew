#if ITORAH_BOARD
import CoreGraphics
import Foundation
import iTorahBoardKit

/// What a `.board` file holds: the board in the shared boards' own format, untouched, with the pictures on it. So a
/// board can later go to the account the other apps share, under the id it has here.
struct BoardArchive: Codable, Equatable {
    /// The version of the file, for a later Notebook that writes it differently.
    static let currentFormat = 1

    var format = BoardArchive.currentFormat
    var board: BoardDocument
    /// The pictures on the board, by their SHA-256.
    var assets: [String: Data] = [:]

    /// Boards in a note's folder belong to no account yet.
    static func empty(id: UUID = UUID()) -> BoardArchive {
        BoardArchive(board: BoardDocument(id: id.uuidString.lowercased(), accountID: "local", workspaceID: "notebook", ownerID: "local"))
    }

    static func decode(_ data: Data) throws -> BoardArchive {
        struct Format: Decodable { var format: Int }
        guard try JSONDecoder().decode(Format.self, from: data).format == currentFormat else { throw BoardFailure.unsupported }
        let archive = try JSONDecoder().decode(BoardArchive.self, from: data)
        try archive.board.validate()
        return archive
    }

    func encoded() throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(self)
    }
}

/// Puts what was changed on a board here together with what changed in its file meanwhile, on another device or in
/// another window. Nothing is lost: something changed in both places is there twice, one a little beside the other.
struct BoardMerge {
    /// The board as this editor last wrote or read it.
    var last: BoardDocument
    /// Elements that were changed in both places, by their id here: the id this editor's one has in the file.
    var copies: [String: String] = [:]

    /// `theirs`, the board in the file now, with the changes made here since the last time. `self` then counts `mine`
    /// as written.
    mutating func merge(_ mine: BoardDocument, into theirs: BoardDocument) throws -> BoardDocument {
        guard theirs.id == mine.id else { throw BoardFailure.conflict }
        let before = Dictionary(uniqueKeysWithValues: last.elements.map { ($0.id, $0) })
        let there = Dictionary(uniqueKeysWithValues: theirs.elements.map { ($0.id, $0) })
        let here = Set(mine.elements.map(\.id))
        var copies = copies
        var changed: [BoardElement] = []
        var removed: [String] = []
        for element in mine.elements where before[element.id] != element {
            let current = there[element.id]
            if let copy = copies[element.id] {
                changed.append(Self.copy(element, id: copy))
            } else if current == nil || current == before[element.id] {
                // Deleted there and changed here: the change wins, as it would be lost otherwise.
                changed.append(element)
            } else if current != element {
                let copy = UUID().uuidString.lowercased()
                copies[element.id] = copy
                changed.append(Self.copy(element, id: copy))
            }
        }
        for element in last.elements where !here.contains(element.id) {
            if let copy = copies.removeValue(forKey: element.id) {
                if there[copy] != nil { removed.append(copy) }
            } else if there[element.id] == element {
                removed.append(element.id)
            }
        }
        // Put in place rather than through a `BoardOperation`: those are for the shared account, and don't take an element
        // whose kind changed, as a box does once it is written in and becomes text.
        var result = theirs
        let gone = Set(removed)
        result.elements.removeAll { gone.contains($0.id) }
        var positions = Dictionary(uniqueKeysWithValues: result.elements.enumerated().map { ($1.id, $0) })
        for element in changed {
            if let position = positions[element.id] {
                result.elements[position] = element
            } else {
                positions[element.id] = result.elements.count
                result.elements.append(element)
            }
        }
        if result.elements != theirs.elements { result.revision += 1 }
        try result.validate()
        self.copies = copies
        last = mine
        return result
    }

    /// Without the native payload, which holds PaperKit's id of the element: a board can't have the same one twice.
    private static func copy(_ element: BoardElement, id: String) -> BoardElement {
        var copy = element
        copy.id = id
        copy.extensions["apple"] = nil
        copy.x += 0.01
        copy.y += 0.01
        return copy
    }
}

/// Reads and writes boards next to their pictures, in step with iCloud and other apps. Not on the main thread.
enum BoardStore {
    /// The board's page in points, as large as it shows in a note at most; its picture has two pixels for each.
    static let size = CGSize(width: 800, height: 500)

    /// Writes an empty board and its white picture, both before the note points at them.
    static func create(_ picture: URL) throws {
        guard let page = DrawingFile(size: size).pictureData() else { throw BoardFailure.malformed }
        let data = try BoardArchive.empty().encoded()
        try coordinate(writing: BoardFile.url(for: picture)) { try data.write(to: $0, options: .atomic) }
        try coordinate(writing: picture) { try page.write(to: $0, options: .atomic) }
    }

    static func read(_ picture: URL) throws -> BoardArchive {
        var failure: NSError?
        var result: Result<BoardArchive, Error>?
        NSFileCoordinator().coordinate(readingItemAt: BoardFile.url(for: picture), options: [], error: &failure) { url in
            result = Result { try BoardArchive.decode(Data(contentsOf: url)) }
        }
        if let failure { throw failure }
        guard let result else { throw CocoaError(.fileReadUnknown) }
        return try result.get()
    }

    /// Writes the board with what is in its file now, and gives back what the file then holds. `assets` are all the
    /// pictures this editor knows: one deleted from the board and brought back with Undo is still among them.
    static func write(_ mine: BoardDocument, assets: [String: Data], merge: BoardMerge, to picture: URL) throws -> (archive: BoardArchive, merge: BoardMerge) {
        var merge = merge
        var written: BoardArchive?
        try coordinate(writing: BoardFile.url(for: picture)) { url in
            // A file deleted meanwhile is made again; one that can't be read is left alone.
            let there = FileManager.default.fileExists(atPath: url.path) ? try BoardArchive.decode(Data(contentsOf: url)) : nil
            var archive = there ?? BoardArchive(board: merge.last)
            archive.board = try merge.merge(mine, into: archive.board)
            let known = archive.assets.merging(assets) { current, _ in current }
            let used = Set(archive.board.elements.compactMap { element -> String? in
                guard case .string(let hash)? = element.properties["assetHash"] else { return nil }
                return hash
            })
            archive.assets = known.filter { used.contains($0.key) }
            if archive != there { try archive.encoded().write(to: url, options: .atomic) }
            written = archive
        }
        guard let written else { throw CocoaError(.fileWriteUnknown) }
        return (written, merge)
    }

    static func write(_ page: Data, to picture: URL) throws {
        try coordinate(writing: picture) { try page.write(to: $0, options: .atomic) }
    }

    private static func coordinate(writing url: URL, _ body: (URL) throws -> Void) throws {
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        var failure: NSError?
        var result: Result<Void, Error>?
        NSFileCoordinator().coordinate(writingItemAt: url, options: [], error: &failure) { url in result = Result { try body(url) } }
        if let failure { throw failure }
        guard let result else { throw CocoaError(.fileWriteUnknown) }
        try result.get()
    }
}
#endif
