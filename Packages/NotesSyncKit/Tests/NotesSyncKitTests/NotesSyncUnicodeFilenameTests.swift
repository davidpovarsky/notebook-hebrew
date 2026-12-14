import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncUnicodeFilenameTests: XCTestCase {
    private let markedCharacter = "ש\u{05b0}\u{05bc}\u{05c1}"

    private func fixture(
        normalizer: @escaping NotesSyncContentNormalizer = { text, _, _ in text }
    ) throws -> (destination: URL, state: URL, engine: NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory
            .appendingPathComponent("notes-unicode-filenames-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (destination, state, NotesSyncEngine(destination: destination, stateFolder: state,
                                                   normalizer: normalizer))
    }

    private func ledger(_ state: URL) throws -> NotesSyncEngine.State {
        try JSONDecoder().decode(NotesSyncEngine.State.self,
            from: Data(contentsOf: state.appendingPathComponent("state.json")))
    }

    func testLongCombiningTitlesKeepDistinctFilesAndReplayExactReceipts() async throws {
        let (destination, state, engine) = try fixture()
        let title = String(repeating: markedCharacter, count: 70)
        XCTAssertEqual(title.count, 70)
        let notes = [
            NotesSyncEngine.Note(id: "first", title: title, markdown: "first original body"),
            NotesSyncEngine.Note(id: "second", title: title, markdown: "second original body")
        ]
        let snapshot = NotesSyncEngine.Snapshot(notes: notes)
        let first = try await engine.apply(snapshot)
        XCTAssertEqual(first.created, 2)
        let stored = try ledger(state)
        let paths = try notes.map { note -> String in
            let entry = try XCTUnwrap(stored.entries[note.id])
            XCTAssertEqual(Data(entry.sourceTitle.utf8), Data(title.utf8))
            let document = destination.appendingPathComponent(entry.path)
            XCTAssertEqual(try Data(contentsOf: document), Data(note.markdown.utf8))
            let basename = document.deletingPathExtension().lastPathComponent
            let retainedTitle = String(basename.prefix { $0 != " " })
            XCTAssertTrue(title.hasPrefix(retainedTitle), "a displayed character must stay whole")
            return entry.path
        }
        XCTAssertEqual(Set(paths).count, 2)
        let replay = try await engine.apply(snapshot)
        XCTAssertTrue(replay.replayed)
        XCTAssertEqual(replay.completedAt, first.completedAt)
        XCTAssertEqual(try ledger(state).entries.count, 2)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.path).count, 2)
    }

    func testLongCombiningFolderKeepsOriginalMetadataAndBody() async throws {
        let (destination, state, engine) = try fixture()
        let folder = String(repeating: markedCharacter, count: 70) + "/Child"
        let body = Data("שְׁמִירַת תוכן מקורי".utf8)
        let receipt = try await engine.apply(.init(notes: [
            .init(id: "folder-note", title: "Title", folder: folder,
                  markdown: String(decoding: body, as: UTF8.self))
        ]))
        XCTAssertEqual(receipt.created, 1)
        let entry = try XCTUnwrap(ledger(state).entries["folder-note"])
        XCTAssertEqual(Data(entry.sourceFolder.utf8), Data(folder.utf8))
        XCTAssertEqual(try Data(contentsOf: destination.appendingPathComponent(entry.path)), body)
        let component = String(try XCTUnwrap(entry.path.split(separator: "/").first))
        XCTAssertTrue(folder.hasPrefix(component))
    }

    func testLongCombiningAttachmentKeepsLinkedOriginalBytesAndExtension() async throws {
        let (destination, state, engine) = try fixture { text, _, targets in
            targets.values.first?.path ?? text
        }
        let sourcePath = String(repeating: markedCharacter, count: 70) + ".pdf"
        let original = Data([0x25, 0x50, 0x44, 0x46, 0, 0xff, 0x0a])
        let receipt = try await engine.apply(.init(notes: [
            .init(id: "asset-note", title: "Asset", markdown: sourcePath,
                  assets: [.init(path: sourcePath, data: original)])
        ]))
        XCTAssertEqual(receipt.created, 1)
        let entry = try XCTUnwrap(ledger(state).entries["asset-note"])
        let document = destination.appendingPathComponent(entry.path)
        let reference = try String(contentsOf: document, encoding: .utf8)
        let asset = try XCTUnwrap(URL(string: reference, relativeTo: document.deletingLastPathComponent()))
        XCTAssertTrue(asset.isFileURL)
        XCTAssertEqual(asset.pathExtension, "pdf")
        XCTAssertEqual(try Data(contentsOf: asset), original)
    }

    func testOversizedSingleDisplayedCharacterStillImportsWithoutLosingSourceTitle() async throws {
        let (destination, state, engine) = try fixture()
        let title = "ש" + String(repeating: "\u{05b0}", count: 300)
        XCTAssertEqual(title.count, 1)
        let receipt = try await engine.apply(.init(notes: [
            .init(id: "single-cluster", title: title, markdown: "retained")
        ]))
        XCTAssertEqual(receipt.created, 1)
        let entry = try XCTUnwrap(ledger(state).entries["single-cluster"])
        XCTAssertEqual(Data(entry.sourceTitle.utf8), Data(title.utf8))
        XCTAssertFalse(entry.path.isEmpty)
        XCTAssertEqual(try Data(contentsOf: destination.appendingPathComponent(entry.path)), Data("retained".utf8))
    }

    func testOrdinaryHundredCharacterNamesKeepTheirExistingPaths() async throws {
        let (destination, state, engine) = try fixture()
        let titles = [String(repeating: "A", count: 100), String(repeating: "ש", count: 100)]
        let notes = titles.enumerated().map { index, title in
            NotesSyncEngine.Note(id: "ordinary-\(index)", title: title, markdown: "body-\(index)")
        }
        let receipt = try await engine.apply(.init(notes: notes))
        XCTAssertEqual(receipt.created, 2)
        let stored = try ledger(state)
        for note in notes {
            let entry = try XCTUnwrap(stored.entries[note.id])
            XCTAssertEqual(entry.path, note.title + ".md")
            XCTAssertEqual(try Data(contentsOf: destination.appendingPathComponent(entry.path)), Data(note.markdown.utf8))
        }
    }
}
