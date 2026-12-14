import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncSourceIdentityTests: XCTestCase {
    private func fixture() throws -> (destination: URL, state: URL, engine: NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory
            .appendingPathComponent("notes-source-identity-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        let state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (destination, state, NotesSyncEngine(destination: destination, stateFolder: state,
                                                   normalizer: { text, _, _ in text }))
    }

    private func snapshot(_ source: String, run: String, body: String) -> NotesSyncEngine.Snapshot {
        .init(runID: run, sourceID: source, notes: [
            .init(id: "stable-note", title: "Original", markdown: body)
        ])
    }

    private func readState(_ state: URL) throws -> NotesSyncEngine.State {
        try JSONDecoder().decode(NotesSyncEngine.State.self,
            from: Data(contentsOf: state.appendingPathComponent("state.json")))
    }

    private func assertRejectedSource(
        original: String, incoming: String, restart: Bool
    ) async throws {
        let (destination, state, first) = try fixture()
        let originalSnapshot = snapshot(original, run: "first", body: "original retained bytes")
        let receipt = try await first.apply(originalSnapshot)
        XCTAssertEqual(receipt.created, 1)
        let checkpoint = state.appendingPathComponent("state.json")
        let before = try Data(contentsOf: checkpoint)
        let originalEntry = try XCTUnwrap(readState(state).entries["stable-note"])
        let file = destination.appendingPathComponent(originalEntry.path)
        let bodyBefore = try Data(contentsOf: file)
        let engine = restart
            ? NotesSyncEngine(destination: destination, stateFolder: state, normalizer: { text, _, _ in text })
            : first
        do {
            _ = try await engine.apply(snapshot(incoming, run: "other-source", body: "different source bytes"))
            XCTFail("A distinct source identity was durably acknowledged")
        } catch NotesSyncEngine.Failure.invalid(_) {}

        XCTAssertEqual(try Data(contentsOf: checkpoint), before)
        XCTAssertEqual(try Data(contentsOf: file), bodyBefore)
        let retained = try readState(state)
        XCTAssertEqual(Data(try XCTUnwrap(retained.sourceID).utf8), Data(original.utf8))
        XCTAssertNil(retained.completedRuns["other-source"])
        XCTAssertNil(retained.completedReceipts?["other-source"])
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.path), [originalEntry.path])

        let replay = try await engine.apply(originalSnapshot)
        XCTAssertTrue(replay.replayed)
        XCTAssertEqual(replay.completedAt, receipt.completedAt)
        XCTAssertEqual(try Data(contentsOf: checkpoint), before)
    }

    func testCanonicallyEquivalentSourceBytesCannotUpdateAnotherSource() async throws {
        let original = "notes-caf\u{00e9}", incoming = "notes-cafe\u{0301}"
        XCTAssertEqual(original, incoming)
        XCTAssertNotEqual(Data(original.utf8), Data(incoming.utf8))
        try await assertRejectedSource(original: original, incoming: incoming, restart: false)
    }

    func testReopenedLedgerKeepsItsExactOriginalSourceBinding() async throws {
        let original = "notes-cafe\u{0301}", incoming = "notes-caf\u{00e9}"
        XCTAssertEqual(original, incoming)
        XCTAssertNotEqual(Data(original.utf8), Data(incoming.utf8))
        try await assertRejectedSource(original: original, incoming: incoming, restart: true)
    }

    func testByteIdenticalSourceCanUpdateAndReplayItsDurableReceipt() async throws {
        let (destination, state, engine) = try fixture()
        let source = "notes-cafe\u{0301}"
        let first = try await engine.apply(snapshot(source, run: "first", body: "original bytes"))
        XCTAssertEqual(first.created, 1)
        let changed = snapshot(source, run: "updated", body: "updated original bytes")
        let updated = try await engine.apply(changed)
        XCTAssertEqual(updated.updated, 1)
        let entry = try XCTUnwrap(readState(state).entries["stable-note"])
        XCTAssertEqual(try Data(contentsOf: destination.appendingPathComponent(entry.path)),
                       Data("updated original bytes".utf8))
        XCTAssertEqual(Data(try XCTUnwrap(readState(state).sourceID).utf8), Data(source.utf8))
        let checkpoint = state.appendingPathComponent("state.json")
        let durable = try Data(contentsOf: checkpoint)
        let replay = try await engine.apply(changed)
        XCTAssertTrue(replay.replayed)
        XCTAssertEqual(replay.completedAt, updated.completedAt)
        XCTAssertEqual(replay.updated, updated.updated)
        XCTAssertEqual(try Data(contentsOf: checkpoint), durable)
    }

    func testUnrelatedSourceRemainsRejectedWithoutChangingTheLedger() async throws {
        try await assertRejectedSource(original: "source-A", incoming: "source-B", restart: true)
    }
}
