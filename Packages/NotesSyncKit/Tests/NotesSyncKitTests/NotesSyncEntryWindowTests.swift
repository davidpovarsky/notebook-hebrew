import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncEntryWindowTests: XCTestCase {
    private enum Stop: Error { case interrupted }

    private func fixture() throws -> (URL, URL) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        addTeardownBlock { try FileManager.default.removeItem(at: root) }
        return (root.appendingPathComponent("Notes"), root.appendingPathComponent("State"))
    }

    private func engine(_ notes: URL, _ state: URL, stopAt: String? = nil) -> NotesSyncEngine {
        NotesSyncEngine(destination: notes, stateFolder: state) { text, title, _ in
            if title == stopAt { throw Stop.interrupted }
            return text
        }
    }

    private func snapshot(_ count: Int) -> NotesSyncEngine.Snapshot {
        .init(runID: "window", notes: (0..<count).map {
            .init(id: "id-\($0)", title: "Note \($0)", markdown: "Body \($0)")
        })
    }

    func testInterruptedSecondWindowRestoresEntriesBeforeOutboxWriteAndReplay() async throws {
        let (notes, state) = try fixture()
        let input = snapshot(104)
        let interrupted = engine(notes, state, stopAt: "Note 103")
        let request = UUID().uuidString
        _ = try await interrupted.enqueue(kind: .create, sourceNoteID: nil, title: "Queued", markdown: "Unsent", requestID: request)
        do { _ = try await interrupted.apply(input); XCTFail("Expected interruption") }
        catch Stop.interrupted {}
        let checkpoint = state.appendingPathComponent("state.json")
        let readState = { try JSONDecoder().decode(NotesSyncEngine.State.self, from: Data(contentsOf: checkpoint)) }
        XCTAssertEqual(try readState().version, 2)
        XCTAssertEqual(try readState().entries.count, 100)

        // The user edits a durably published file while the engine is down. Recovery must
        // restore its metadata without rewriting it or treating its path as a new collision.
        let first = notes.appendingPathComponent("Note 101.md")
        try Data("Local edit".utf8).write(to: first)
        let restarted = engine(notes, state)
        let claims = try await restarted.claimPendingChanges()
        XCTAssertEqual(claims.map(\.id), [request])
        XCTAssertEqual(try readState().version, 1)
        XCTAssertEqual(try readState().entries.count, 103)
        let recovered = try await restarted.apply(input)
        XCTAssertEqual(recovered.created, 1)
        XCTAssertEqual(recovered.unchanged, 103)
        XCTAssertEqual(try Data(contentsOf: first), Data("Local edit".utf8))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: notes.path).count, 104)
        let terminal = try Data(contentsOf: checkpoint)
        let replay = try await restarted.apply(input)
        XCTAssertEqual(replay.completedAt, recovered.completedAt)
        XCTAssertTrue(replay.replayed)
        XCTAssertEqual(try Data(contentsOf: checkpoint), terminal)
        XCTAssertFalse(FileManager.default.fileExists(atPath: state.appendingPathComponent("entry-window.json").path))
    }

    func testMissingOrMismatchedWindowRejectsReadAndRetainsCheckpoint() async throws {
        let (notes, state) = try fixture()
        let interrupted = engine(notes, state, stopAt: "Note 1")
        do { _ = try await interrupted.apply(snapshot(2)); XCTFail("Expected interruption") }
        catch Stop.interrupted {}
        let window = state.appendingPathComponent("entry-window.json")
        let checkpoint = state.appendingPathComponent("state.json")
        let original = try Data(contentsOf: checkpoint)
        let valid = try Data(contentsOf: window)
        try FileManager.default.removeItem(at: window)
        let restarted = engine(notes, state)
        do { _ = try await restarted.pendingChanges(); XCTFail("Missing window was accepted") }
        catch let error as CocoaError { XCTAssertEqual(error.code, .fileReadNoSuchFile) }
        var mismatched = try XCTUnwrap(JSONSerialization.jsonObject(with: valid) as? [String: Any])
        mismatched["id"] = UUID().uuidString
        try JSONSerialization.data(withJSONObject: mismatched).write(to: window)
        do { _ = try await restarted.pendingChanges(); XCTFail("Unrelated window was accepted") }
        catch NotesSyncEngine.Failure.invalid {}
        XCTAssertEqual(try Data(contentsOf: checkpoint), original)
        try valid.write(to: window, options: .atomic)
        let completed = try await restarted.apply(snapshot(2))
        XCTAssertEqual(completed.created, 1)
        XCTAssertEqual(completed.unchanged, 1)
    }

    func testPendingFileJournalRecoversAgainstPublishedWindowAndPreservesLocalEdit() async throws {
        let (notes, state) = try fixture()
        let interrupted = engine(notes, state, stopAt: "Note 1")
        do { _ = try await interrupted.apply(snapshot(2)); XCTFail("Expected interruption") }
        catch Stop.interrupted {}
        let file = notes.appendingPathComponent("Note 0.md")
        let local = Data("Edited while suspended".utf8)
        let remote = Data("New remote version".utf8)
        try local.write(to: file)
        let incoming = NotesSyncEngine.hash(remote)
        let entry = NotesSyncEngine.Entry(path: "Note 0.md", importedHash: incoming, remoteHash: "new-remote",
                                          sourceTitle: "Note 0", sourceFolder: "")
        let pending: [String: Any] = ["id": "id-0", "entry": try JSONSerialization.jsonObject(with: JSONEncoder().encode(entry)),
                                      "data": remote.base64EncodedString(), "expectedHash": NotesSyncEngine.hash(Data("Body 0".utf8))]
        try JSONSerialization.data(withJSONObject: pending).write(to: state.appendingPathComponent("pending.json"))
        let restarted = engine(notes, state)
        _ = try await restarted.apply(.init(runID: "recover", notes: []))
        let saved = try JSONDecoder().decode(NotesSyncEngine.State.self, from: Data(contentsOf: state.appendingPathComponent("state.json")))
        let kept = try XCTUnwrap(saved.entries["id-0"])
        XCTAssertEqual(kept.path, "Note 0.md")
        XCTAssertEqual(kept.importedHash, NotesSyncEngine.hash(Data("Body 0".utf8)))
        XCTAssertEqual(kept.conflicts, ["new-remote"])
        XCTAssertEqual(try Data(contentsOf: file), local)
        XCTAssertEqual(try Data(contentsOf: notes.appendingPathComponent("Note 0 (Apple Notes \(incoming.prefix(8))).md")), remote)
        XCTAssertFalse(FileManager.default.fileExists(atPath: state.appendingPathComponent("pending.json").path))
    }
}
