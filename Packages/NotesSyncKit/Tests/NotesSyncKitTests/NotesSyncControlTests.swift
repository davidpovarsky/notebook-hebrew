import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncControlTests: XCTestCase {
    private func fixture() throws -> (URL, NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-controls-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (state, NotesSyncEngine(destination: destination, stateFolder: state, normalizer: { text, _, _ in text }))
    }

    private var manifest: [NotesSyncManifestItem] {
        (0..<2).map { NotesSyncManifestItem(sourceID: "control-\($0)", title: "Control \($0)",
            createdAt: "2026-12-10T10:00:0\($0)Z") }
    }

    private func content(_ engine: NotesSyncEngine, _ batch: NotesSyncBatchEnvelope) async throws -> [NotesSyncEngine.Note] {
        try await engine.claimedItems(for: batch).map {
            .init(id: $0.identity, title: $0.title, markdown: "Retained synthetic content", legacyCreatedAt: $0.createdAt)
        }
    }

    func testFencedPauseRejectsOtherSessionAndOlderLeaseWithoutChangingLedger() async throws {
        let (state, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 1)
        let notes = try await content(engine, prepared)
        let ack = try await engine.commitBatch(prepared, notes: notes)
        let resumed = try await engine.resumeBatch(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        let ledgerURL = state.appendingPathComponent("session-v2.json")
        let unchanged = try Data(contentsOf: ledgerURL)

        do {
            _ = try await engine.pauseBatch(sessionID: UUID().uuidString, leaseEpoch: resumed.leaseEpoch)
            XCTFail("A foreign activity paused the current session")
        } catch NotesSyncBatchError.unknownSession {}
        XCTAssertEqual(try Data(contentsOf: ledgerURL), unchanged)

        do {
            _ = try await engine.pauseBatch(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
            XCTFail("An old activity paused a newer lease")
        } catch NotesSyncBatchError.staleLease {}
        XCTAssertEqual(try Data(contentsOf: ledgerURL), unchanged)

        let paused = try await engine.pauseBatch(sessionID: resumed.sessionID, leaseEpoch: resumed.leaseEpoch)
        XCTAssertEqual(paused.status, .paused)
        XCTAssertEqual(paused.committedCount, 1)
        XCTAssertEqual(paused.leaseEpoch, resumed.leaseEpoch)
    }

    func testFencedPauseRetainsActiveClaimAndWaitsForDurableAck() async throws {
        let (_, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 1)
        let notes = try await content(engine, prepared)
        let requested = try await engine.pauseBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(requested.pauseRequested, true)
        XCTAssertEqual(requested.batchID, prepared.batchID)
        XCTAssertEqual(requested.committedCount, 0)
        XCTAssertFalse(requested.canResume)
        let duplicate = try await engine.pauseBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(duplicate.batchID, prepared.batchID)
        let overlapping = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 1)
        XCTAssertEqual(overlapping.nextAction, "wait")
        XCTAssertTrue(overlapping.selectedEntries.isEmpty)

        let ack = try await engine.commitBatch(prepared, notes: notes)
        XCTAssertEqual(ack.status, .paused)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.progress.committedCount, 1)
        XCTAssertTrue(ack.progress.canResume)
        let resumed = try await engine.resumeBatch(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        XCTAssertNil(resumed.pauseRequested)
        XCTAssertEqual(resumed.committedCount, 1)
        let second = try await engine.prepareBatch(.init(manifest: manifest, checkpoint: ack.checkpoint), batchSize: 1)
        XCTAssertEqual(second.selectedEntries.count, 1)
        XCTAssertNotEqual(second.selectedEntries.first?.exportBasename, prepared.selectedEntries.first?.exportBasename)
    }

    func testFencedPauseDoesNotUndoCancellationAndOldProgressStillDecodes() async throws {
        let (state, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 1)
        let cancelled = try await engine.requestCancellation(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(cancelled.cancelRequested, true)
        let ledgerURL = state.appendingPathComponent("session-v2.json")
        let retained = try Data(contentsOf: ledgerURL)
        let paused = try await engine.pauseBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(paused.cancelRequested, true)
        XCTAssertNil(paused.pauseRequested)
        XCTAssertEqual(paused.batchID, prepared.batchID)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), retained)

        var legacy = try XCTUnwrap(JSONSerialization.jsonObject(with: JSONEncoder().encode(paused)) as? [String: Any])
        legacy.removeValue(forKey: "pauseRequested")
        let decoded = try JSONDecoder().decode(NotesSyncProgress.self, from: JSONSerialization.data(withJSONObject: legacy))
        XCTAssertNil(decoded.pauseRequested)
        XCTAssertEqual(decoded.cancelRequested, true)
        XCTAssertEqual(decoded.committedCount, 0)
    }
}
