import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncAssetIdentityTests: XCTestCase {
    private func fixture() throws -> (destination: URL, state: URL, engine: NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory
            .appendingPathComponent("notes-asset-identity-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        let state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        let engine = NotesSyncEngine(destination: destination, stateFolder: state,
            normalizer: { text, _, targets in targets["attachment.bin"]?.path ?? text })
        return (destination, state, engine)
    }

    private func note(_ id: String, folder: String = "", contents: [Data]) -> NotesSyncEngine.Note {
        .init(id: id, title: id, folder: folder, markdown: "attachment.bin",
              assets: contents.map { .init(path: "attachment.bin", data: $0) })
    }

    private func assertImportedAsset(
        _ bytes: Data, noteID: String, destination: URL, state: URL
    ) throws {
        let ledger = try JSONDecoder().decode(NotesSyncEngine.State.self,
            from: Data(contentsOf: state.appendingPathComponent("state.json")))
        let entry = try XCTUnwrap(ledger.entries[noteID])
        let document = destination.appendingPathComponent(entry.path)
        let reference = try String(contentsOf: document, encoding: .utf8)
        let asset = document.deletingLastPathComponent().appendingPathComponent(reference)
        XCTAssertEqual(try Data(contentsOf: asset), bytes)
    }

    func testConflictingAttachmentPathIsRejectedBeforeDurableAcknowledgement() async throws {
        let (destination, state, engine) = try fixture()
        let conflicting = note("Conflicting", contents: [Data("first".utf8), Data("second".utf8)])

        do {
            _ = try await engine.apply(.init(notes: [conflicting]))
            XCTFail("An ambiguous attachment path was acknowledged")
        } catch NotesSyncEngine.Failure.invalid(_) {}

        XCTAssertFalse(FileManager.default.fileExists(atPath: state.appendingPathComponent("state.json").path))
        XCTAssertTrue(try FileManager.default.contentsOfDirectory(atPath: destination.path).isEmpty)
    }

    func testLaterConflictingAttachmentDoesNotPartiallyWriteTheSnapshot() async throws {
        let (destination, state, engine) = try fixture()
        let valid = note("First", contents: [Data("retained first".utf8)])
        let conflicting = note("Second", contents: [Data("one".utf8), Data("two".utf8)])

        do {
            _ = try await engine.apply(.init(notes: [valid, conflicting]))
            XCTFail("A later ambiguous attachment was acknowledged")
        } catch NotesSyncEngine.Failure.invalid(_) {}

        XCTAssertFalse(FileManager.default.fileExists(atPath: state.appendingPathComponent("state.json").path))
        XCTAssertTrue(try FileManager.default.contentsOfDirectory(atPath: destination.path).isEmpty)
    }

    func testRepeatedIdenticalAttachmentRetainsItsBytesAndLink() async throws {
        let (destination, state, engine) = try fixture()
        let bytes = Data("same original bytes".utf8)
        let receipt = try await engine.apply(.init(notes: [
            note("Repeated", contents: [bytes, bytes])
        ]))

        XCTAssertEqual(receipt.created, 1)
        try assertImportedAsset(bytes, noteID: "Repeated", destination: destination, state: state)
        let resources = destination.appendingPathComponent(".assets/apple-notes")
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: resources.path).count, 1)
    }

    func testMatchingAttachmentNamesInDifferentNotesStayIndependent() async throws {
        let (destination, state, engine) = try fixture()
        let first = Data("first note bytes".utf8), second = Data("second note bytes".utf8)
        let receipt = try await engine.apply(.init(notes: [
            note("First", folder: "A", contents: [first]),
            note("Second", folder: "B", contents: [second])
        ]))

        XCTAssertEqual(receipt.created, 2)
        try assertImportedAsset(first, noteID: "First", destination: destination, state: state)
        try assertImportedAsset(second, noteID: "Second", destination: destination, state: state)
    }
}
