#if ITORAH_BOARD && os(macOS)
import AppKit
import PaperKit
import XCTest
import iTorahBoardApple
import iTorahBoardKit
@testable import NotebookKit

/// Boards in notes: the files they are kept in, two devices changing one, and putting one in and opening it.
@MainActor
final class BoardFileTests: XCTestCase {
    private var folder: URL!

    override func setUp() async throws {
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-board-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
    }

    override func tearDown() async throws {
        try? FileManager.default.removeItem(at: folder)
    }

    private var picture: URL { folder.appendingPathComponent("Plan.png") }

    private func box(_ id: String, x: Double = 0.1, kind: String = "rectangle", text: String? = nil) -> BoardElement {
        BoardElement(id: id, kind: kind, x: x, y: 0.1, width: 0.2, height: 0.2, properties: text.map { ["text": .string($0)] } ?? [:])
    }

    private func board(_ elements: [BoardElement], of archive: BoardArchive) -> BoardDocument {
        var board = archive.board
        board.elements = elements
        return board
    }

    // MARK: - Files

    func testANewBoardIsAnEmptyFileAndAWhitePicture() throws {
        try BoardStore.create(picture)
        XCTAssertTrue(BoardFile.isBoard(picture))
        XCTAssertTrue(FileManager.default.fileExists(atPath: folder.appendingPathComponent("Plan.board").path))
        XCTAssertEqual(ImageStore.shared.size(of: picture), BoardStore.size)
        XCTAssertTrue(try BoardStore.read(picture).board.elements.isEmpty)
        XCTAssertFalse(BoardFile.isBoard(folder.appendingPathComponent("Other.png")))
    }

    func testABoardStillInTheCloudIsABoard() throws {
        try Data().write(to: folder.appendingPathComponent(".Plan.board.icloud"))
        XCTAssertTrue(BoardFile.isBoard(picture))
    }

    func testAFileOfANewerVersionIsNotTouched() throws {
        try BoardStore.create(picture)
        var newer = BoardArchive.empty()
        newer.format = 2
        let data = try newer.encoded()
        let file = BoardFile.url(for: picture)
        try data.write(to: file)
        XCTAssertThrowsError(try BoardStore.read(picture))
        XCTAssertThrowsError(try BoardStore.write(newer.board, assets: [:], merge: BoardMerge(last: newer.board), to: picture))
        XCTAssertEqual(try Data(contentsOf: file), data)
    }

    func testOnlyPicturesOnTheBoardAreKept() throws {
        try BoardStore.create(picture)
        let opened = try BoardStore.read(picture)
        let used = String(repeating: "a", count: 64), unused = String(repeating: "b", count: 64)
        var image = box("image", kind: "image")
        image.properties["assetHash"] = .string(used)
        let written = try BoardStore.write(board([image], of: opened), assets: [used: Data([1]), unused: Data([2])], merge: BoardMerge(last: opened.board), to: picture)
        XCTAssertEqual(written.archive.assets, [used: Data([1])])
        XCTAssertEqual(try BoardStore.read(picture), written.archive)
    }

    // MARK: - Two devices

    func testChangesToDifferentThingsComeTogether() throws {
        try BoardStore.create(picture)
        let empty = try BoardStore.read(picture)
        var here = BoardMerge(last: empty.board), there = BoardMerge(last: empty.board)
        here = try BoardStore.write(board([box("mine")], of: empty), assets: [:], merge: here, to: picture).merge
        there = try BoardStore.write(board([box("theirs")], of: empty), assets: [:], merge: there, to: picture).merge
        XCTAssertEqual(try BoardStore.read(picture).board.elements.map(\.id), ["mine", "theirs"])

        // Deleting mine leaves theirs, and saving theirs again doesn't bring mine back.
        _ = try BoardStore.write(board([], of: empty), assets: [:], merge: here, to: picture)
        _ = try BoardStore.write(board([box("theirs", x: 0.5)], of: empty), assets: [:], merge: there, to: picture)
        XCTAssertEqual(try BoardStore.read(picture).board.elements, [box("theirs", x: 0.5)])
    }

    func testTheSameThingChangedTwiceIsKeptTwice() throws {
        let last = BoardArchive.empty().board
        var start = last
        start.elements = [box("a", text: "Start")]
        var merge = BoardMerge(last: start)
        var mine = start, theirs = start
        mine.elements = [box("a", text: "Mine")]
        theirs.elements = [box("a", text: "Theirs")]
        var result = try merge.merge(mine, into: theirs)
        XCTAssertEqual(result.elements.compactMap { $0.properties["text"] }, [.string("Theirs"), .string("Mine")])

        // It stays one copy however often it is changed again, and goes when it is deleted here.
        mine.elements = [box("a", text: "Mine again")]
        result = try merge.merge(mine, into: result)
        XCTAssertEqual(result.elements.compactMap { $0.properties["text"] }, [.string("Theirs"), .string("Mine again")])
        mine.elements = []
        result = try merge.merge(mine, into: result)
        XCTAssertEqual(result.elements.compactMap { $0.properties["text"] }, [.string("Theirs")])
    }

    func testAChangeWinsOverDeleting() throws {
        var start = BoardArchive.empty().board
        start.elements = [box("a"), box("b")]
        var merge = BoardMerge(last: start)
        var mine = start, theirs = start
        mine.elements = [box("a", x: 0.4)]
        theirs.elements = [box("b", x: 0.6)]
        XCTAssertEqual(try merge.merge(mine, into: theirs).elements, [box("b", x: 0.6), box("a", x: 0.4)])
    }

    /// A text box is a rectangle until something is written in it, with a save in between.
    func testAnElementMayBecomeAnotherKind() throws {
        var start = BoardArchive.empty().board
        start.elements = [box("a")]
        var merge = BoardMerge(last: start)
        var mine = start
        mine.elements = [box("a", kind: "text", text: "Hello")]
        XCTAssertEqual(try merge.merge(mine, into: start).elements, mine.elements)
    }

    func testManyChangesAtOnce() throws {
        let start = BoardArchive.empty().board
        var merge = BoardMerge(last: start)
        var mine = start
        mine.elements = (0..<3000).map { box("\($0)") }
        XCTAssertEqual(try merge.merge(mine, into: start).elements.count, 3000)
    }

    // MARK: - Drawing on one

    func testWhatIsDrawnIsSavedAndShownInThePicture() async throws {
        try BoardStore.create(picture)
        let editing = BoardEditing(picture: picture)
        await editing.open()
        let session = try XCTUnwrap(editing.session)
        var markup = session.markup
        markup.subelements.append(ShapeMarkup(shape: .rectangle, frame: CGRect(x: 400, y: 200, width: 400, height: 200), rotation: 0,
                                              fillColor: CGColor(red: 1, green: 0, blue: 0, alpha: 1), strokeColor: nil, lineWidth: 1))
        session.update(markup)
        XCTAssertTrue(editing.needsSaving)
        let isSaved = await editing.save()
        XCTAssertTrue(isSaved, editing.saveFailure ?? "")
        XCTAssertFalse(editing.needsSaving)
        XCTAssertFalse(editing.isEmpty)

        let element = try XCTUnwrap(try BoardStore.read(picture).board.elements.first)
        XCTAssertEqual(element.kind, "rectangle")
        XCTAssertEqual(element.x, 0.25, accuracy: 0.001)

        let bitmap = try XCTUnwrap(NSBitmapImageRep(data: Data(contentsOf: picture)))
        XCTAssertEqual(bitmap.pixelsWide, 1600)
        XCTAssertEqual(bitmap.pixelsHigh, 1000)
        let inside = try XCTUnwrap(bitmap.colorAt(x: 600, y: 300)?.usingColorSpace(.sRGB))
        XCTAssertGreaterThan(inside.redComponent, 0.8)
        XCTAssertLessThan(inside.greenComponent, 0.3, "the box is where it was drawn, the right way up")
        let below = try XCTUnwrap(bitmap.colorAt(x: 600, y: 700)?.usingColorSpace(.sRGB))
        XCTAssertGreaterThan(below.greenComponent, 0.95)

        // Opened again, it is still there to work on.
        let again = BoardEditing(picture: picture)
        await again.open()
        XCTAssertEqual(again.session?.markup.subelements.count, 1)
        XCTAssertEqual(again.session?.readOnlyIDs, [])
    }

    // MARK: - In a note

    func testABoardGoesIntoTheNoteAndOpens() async throws {
        let h = EditorHarness("# Trip\nFirst\nSecond\n")
        h.showsBoards = true
        h.caret(9)
        h.editor.insertBoard()
        let board = try XCTUnwrap(NotebookBoards.shared.board)
        XCTAssertTrue(BoardFile.isBoard(board.picture))
        XCTAssertEqual(h.text.components(separatedBy: "\n")[2].hasPrefix("![Board](.assets/"), true, h.text)

        // Left empty, it goes again with its files, and the note is as it was.
        NotebookBoards.shared.close()
        XCTAssertNil(NotebookBoards.shared.board)
        XCTAssertEqual(h.text, "# Trip\nFirst\nSecond\n")
        XCTAssertFalse(FileManager.default.fileExists(atPath: board.picture.path))
        XCTAssertFalse(BoardFile.isBoard(board.picture))
    }

    func testAPictureOpensAsABoardOnlyWhereThereIsOne() throws {
        let h = EditorHarness("![](.assets/torii.png)\n")
        let torii = h.folder.appendingPathComponent(".assets/torii.png")
        h.showsBoards = true
        h.editor.openPicture(torii)
        XCTAssertNil(NotebookBoards.shared.board)
        XCTAssertEqual(h.quickLooked, [torii])

        try BoardArchive.empty().encoded().write(to: BoardFile.url(for: torii))
        h.editor.openPicture(torii)
        XCTAssertEqual(NotebookBoards.shared.board?.picture, torii)
        NotebookBoards.shared.close()

        // A note's own window has no boards: the picture shows in Quick Look.
        h.showsBoards = false
        h.editor.openPicture(torii)
        XCTAssertNil(NotebookBoards.shared.board)
        XCTAssertEqual(h.quickLooked, [torii, torii])
    }

    func testABoardGoesWhereItsPictureGoes() throws {
        let from = folder.appendingPathComponent("From", isDirectory: true), to = folder.appendingPathComponent("To", isDirectory: true)
        for place in [from, to] { try FileManager.default.createDirectory(at: place.appendingPathComponent(".assets"), withIntermediateDirectories: true) }
        try BoardStore.create(from.appendingPathComponent(".assets/Plan.png"))
        // Only a board of the name is there: the name is taken all the same.
        try Data("other".utf8).write(to: to.appendingPathComponent(".assets/Plan.board"))
        XCTAssertEqual(FileOperations.uniqueAssetURL(named: "Plan.png", in: to.appendingPathComponent(".assets")).lastPathComponent, "Plan 2.png")
        try FileManager.default.removeItem(at: to.appendingPathComponent(".assets/Plan.board"))

        let note = to.appendingPathComponent("Note.md")
        try Data("![Board](.assets/Plan.png)\n".utf8).write(to: note)
        XCTAssertEqual(FileOperations.copyAssets(of: note, from: from).names, ["Plan.png"])
        XCTAssertTrue(BoardFile.isBoard(to.appendingPathComponent(".assets/Plan.png")))

        FileOperations.cleanUpAssets(in: to, candidates: ["Plan.png"])
        XCTAssertTrue(BoardFile.isBoard(to.appendingPathComponent(".assets/Plan.png")), "still in the note")
        FileOperations.cleanUpAssets(in: from, candidates: ["Plan.png"])
        XCTAssertFalse(BoardFile.isBoard(from.appendingPathComponent(".assets/Plan.png")))
    }
}
#endif
