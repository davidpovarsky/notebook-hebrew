import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncRestartRecoveryTests: XCTestCase {
    private func fixture() throws -> (destination: URL, reopen: () -> NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (destination, {
            NotesSyncEngine(destination: destination, stateFolder: root.appendingPathComponent("State"),
                            normalizer: { text, _, targets in targets["item.bin"]?.path ?? text })
        })
    }

    func testRestartBetweenFileCommitAndBatchAckRetainsOneLinkedAsset() async throws {
        let (destination, reopen) = try fixture()
        let manifest = [NotesSyncManifestItem(title: "Restart", folder: "QA",
            createdAt: "2026-11-29T12:00:00Z", modifiedAt: "2026-11-29T13:00:00Z")]
        let engine = reopen()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest))
        let items = try await engine.claimedItems(for: prepared)
        let item = try XCTUnwrap(items.first)
        let bytes = Data([0, 255, 1, 128])
        let note = NotesSyncEngine.Note(id: item.identity, title: item.title, folder: item.folder,
            markdown: "item.bin", assets: [.init(path: "item.bin", data: bytes)],
            legacyCreatedAt: item.createdAt)
        let batchID = try XCTUnwrap(prepared.batchID)
        _ = try await engine.apply(.init(runID: batchID, completeInventory: false, notes: [note]))

        let before = try await reopen().batchProgress()
        XCTAssertEqual(before?.committedCount, 0)
        let ack = try await reopen().commitBatch(prepared, notes: [note])
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.receipt?.replayed, true)
        var changed = note
        changed.assets = [.init(path: "item.bin", data: Data([0, 255, 1, 129]))]
        do {
            _ = try await reopen().commitBatch(prepared, notes: [changed])
            XCTFail("Different attachment bytes accepted under the same receipt")
        } catch NotesSyncBatchError.changedReplay {}
        let replay = try await reopen().commitBatch(prepared, notes: [note])
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        XCTAssertEqual(try encoder.encode(replay), try encoder.encode(ack))
        XCTAssertEqual(replay.checkpoint, ack.checkpoint)
        XCTAssertEqual(replay.receipt?.completedAt, ack.receipt?.completedAt)
        let after = try await reopen().batchProgress()
        XCTAssertEqual(after?.committedCount, 1)

        let files = try FileManager.default.subpathsOfDirectory(atPath: destination.path)
            .map { destination.appendingPathComponent($0) }
            .filter { (try? $0.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile) == true }
        let documents = files.filter { $0.pathExtension == "md" }
        XCTAssertEqual(documents.count, 1)
        let document = try XCTUnwrap(documents.first)
        let reference = try String(contentsOf: document, encoding: .utf8)
        let linked = document.deletingLastPathComponent().appendingPathComponent(reference)
        XCTAssertEqual(try Data(contentsOf: linked), bytes)
        XCTAssertEqual(try files.filter { try Data(contentsOf: $0) == bytes }.count, 1)
    }

    func testRestartAfterPartialOutboundAckKeepsUncertainOperationFenced() async throws {
        let (_, reopen) = try fixture()
        let engine = reopen()
        for title in ["First", "Second"] {
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: title,
                                         markdown: title, requestID: UUID().uuidString)
        }
        let claimed = try await engine.claimPendingChanges()
        XCTAssertEqual(claimed.count, 2)
        let first = try XCTUnwrap(claimed.first)
        let last = try XCTUnwrap(claimed.last)
        try await engine.acknowledge([first.id])
        let blocked = try await reopen().claimPendingChanges(now: .distantFuture)
        XCTAssertTrue(blocked.isEmpty)
        let snapshot = try await reopen().pendingChangeSnapshot()
        XCTAssertEqual(snapshot.changes.map(\.id), [last.id])
        XCTAssertTrue(snapshot.undoableIDs.isEmpty)
        let oldClaim = try XCTUnwrap(snapshot.claim)
        try await reopen().resumeInterruptedSend(expectedClaim: oldClaim)
        let recovered = try await reopen().claimPendingChanges()
        XCTAssertEqual(recovered.map(\.marker), [last.marker])
        do {
            try await reopen().resumeInterruptedSend(expectedClaim: oldClaim)
            XCTFail("Stale recovery released the replacement claim")
        } catch NotesSyncEngine.Failure.invalid {}
        let stillBlocked = try await reopen().claimPendingChanges()
        XCTAssertTrue(stillBlocked.isEmpty)
        try await reopen().acknowledge([last.id])
        try await reopen().acknowledge([first.id, last.id])
        let final = try await reopen().pendingChangeSnapshot()
        XCTAssertTrue(final.changes.isEmpty)
        XCTAssertNil(final.claim)
    }
}
