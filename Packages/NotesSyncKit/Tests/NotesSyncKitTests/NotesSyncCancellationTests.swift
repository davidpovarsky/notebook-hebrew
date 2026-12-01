import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncCancellationTests: XCTestCase {
    private func fixture(normalizer: @escaping NotesSyncContentNormalizer = { text, _, _ in text }) throws -> (URL, URL, NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-cancel-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (destination, state, NotesSyncEngine(destination: destination, stateFolder: state, normalizer: normalizer))
    }

    private func manifest(_ count: Int) -> [NotesSyncManifestItem] {
        (0..<count).map { .init(sourceID: "cancel-\($0)", title: "Note \($0)", folder: "QA",
                               createdAt: "2026-12-01T06:00:00Z") }
    }

    private func notes(_ engine: NotesSyncEngine, _ prepared: NotesSyncBatchEnvelope) async throws -> [NotesSyncEngine.Note] {
        try await engine.claimedItems(for: prepared).map {
            .init(id: $0.identity, title: $0.title, folder: $0.folder,
                  markdown: "Synthetic " + $0.title, legacyCreatedAt: $0.createdAt)
        }
    }

    private func bytes<T: Encodable>(_ value: T) throws -> Data {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(value)
    }

    private func expect(_ expected: NotesSyncBatchError, _ operation: () async throws -> Void) async throws {
        do { try await operation(); XCTFail("Expected \(expected)") }
        catch let error as NotesSyncBatchError { XCTAssertEqual(error, expected) }
    }

    private func contents(_ directory: URL) throws -> [String: Data] {
        guard let files = FileManager.default.enumerator(at: directory, includingPropertiesForKeys: [.isRegularFileKey]) else {
            throw CocoaError(.fileReadUnknown)
        }
        var result: [String: Data] = [:]
        for case let file as URL in files {
            guard try file.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true else { continue }
            result[String(file.path.dropFirst(directory.path.count + 1))] = try Data(contentsOf: file)
        }
        return result
    }

    func testBetweenBatchCancellationPreservesSavedDataReceiptsAndUncertainOutbox() async throws {
        let (destination, state, engine) = try fixture()
        let inventory = manifest(2)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory), batchSize: 1)
        let content = try await notes(engine, prepared)
        let ack = try await engine.commitBatch(prepared, notes: content)
        let outgoingID = UUID().uuidString
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Uncertain", markdown: "Retain me", requestID: outgoingID)
        _ = try await engine.claimPendingChanges()
        let savedFiles = try contents(destination)
        let stateURL = state.appendingPathComponent("state.json")
        let savedState = try Data(contentsOf: stateURL)
        let cancelled = try await engine.requestCancellation(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        XCTAssertEqual(cancelled.status, .cancelled)
        XCTAssertEqual(cancelled.leaseEpoch, ack.leaseEpoch + 1)
        XCTAssertEqual(cancelled.committedCount, 1)
        XCTAssertNil(cancelled.batchID); XCTAssertFalse(cancelled.canResume)
        let sessionBytes = try Data(contentsOf: state.appendingPathComponent("session-v2.json"))
        let saved = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: sessionBytes)
        XCTAssertEqual(saved.manifest.map(\.identity), inventory.sorted { $0.identity < $1.identity }.map(\.identity))
        let savedReceipt = try XCTUnwrap(saved.receipts[try XCTUnwrap(prepared.batchID)])
        XCTAssertEqual(try bytes(savedReceipt.envelope), try bytes(ack))
        let wait = try await engine.prepareBatch(.init(manifest: inventory, checkpoint: ack.checkpoint))
        XCTAssertEqual(wait.nextAction, "wait"); XCTAssertTrue(wait.selectedEntries.isEmpty)
        let paused = try await engine.pauseBatch()
        XCTAssertEqual(paused?.status, .cancelled, "Legacy pause must not enable ordinary resume")
        try await expect(.blocked) { _ = try await engine.resumeBatch(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch) }
        try await expect(.blocked) {
            _ = try await engine.recoverInterruptedBatch(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch,
                                                       confirmedPreviousRunEnded: true)
        }
        let duplicate = try await engine.requestCancellation(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch)
        XCTAssertEqual(duplicate.leaseEpoch, cancelled.leaseEpoch)
        let pending = try await engine.pendingChanges()
        let reclaimed = try await engine.claimPendingChanges(now: Date().addingTimeInterval(86_400))
        XCTAssertEqual(pending.map(\.id), [outgoingID]); XCTAssertTrue(reclaimed.isEmpty)
        XCTAssertEqual(try Data(contentsOf: state.appendingPathComponent("session-v2.json")), sessionBytes)
        XCTAssertEqual(try Data(contentsOf: stateURL), savedState)
        XCTAssertEqual(try contents(destination), savedFiles)
    }

    func testPendingCancellationFinishesClaimOnceAndReplaysTheExactCancellationAck() async throws {
        let (_, state, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(2)), batchSize: 1)
        let content = try await notes(engine, prepared)
        _ = try await engine.pauseBatch()
        let pending = try await engine.requestCancellation(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(pending.cancelRequested, true)
        XCTAssertEqual(pending.batchID, prepared.batchID); XCTAssertEqual(pending.leaseEpoch, prepared.leaseEpoch)
        XCTAssertFalse(pending.canResume)
        _ = try await engine.pauseBatch()
        let ledger = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self,
            from: Data(contentsOf: state.appendingPathComponent("session-v2.json")))
        XCTAssertFalse(ledger.pauseRequested); XCTAssertNotNil(ledger.claim)
        let ack = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(ack.status, .cancelled); XCTAssertEqual(ack.nextAction, "wait")
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.leaseEpoch, prepared.leaseEpoch, "Changing the ACK epoch would break exact lost-ACK replay")
        let saved = try Data(contentsOf: state.appendingPathComponent("session-v2.json"))
        let replay = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(try bytes(replay), try bytes(ack))
        XCTAssertEqual(try Data(contentsOf: state.appendingPathComponent("session-v2.json")), saved)
        let continuation = try await engine.authorizeContinuation(ack)
        XCTAssertEqual(continuation.status, .cancelled); XCTAssertFalse(continuation.canResume)
    }

    func testFailedStaleCancellationNeedsConfirmedRetirementAndFencesTheLateWriter() async throws {
        final class FailSecond: @unchecked Sendable {
            private let lock = NSLock()
            private var calls = 0
            func fail() -> Bool { lock.lock(); defer { lock.unlock() }; calls += 1; return calls == 2 }
        }
        let fault = FailSecond()
        let (destination, state, engine) = try fixture { text, _, _ in
            if fault.fail() { throw CocoaError(.fileWriteUnknown) }
            return text
        }
        let start = Date(timeIntervalSince1970: 1_000)
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(3)), now: start)
        let content = try await notes(engine, prepared)
        _ = try await engine.requestCancellation(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch, now: start)
        do { _ = try await engine.commitBatch(prepared, notes: content, now: start); XCTFail("Expected partial write failure") }
        catch is CocoaError {}
        let failed = try await engine.batchProgress(now: start)
        XCTAssertEqual(failed?.status, .retryableFailure); XCTAssertEqual(failed?.cancelRequested, true)
        let stale = try await engine.batchProgress(now: start.addingTimeInterval(1_000))
        XCTAssertEqual(stale?.status, .stale); XCTAssertEqual(stale?.batchID, prepared.batchID)
        XCTAssertFalse(stale?.canResume ?? true)
        let savedFiles = try contents(destination)
        XCTAssertEqual(savedFiles.keys.filter { $0.hasSuffix(".md") }.count, 1)
        let savedState = try Data(contentsOf: state.appendingPathComponent("state.json"))
        let sessionBytes = try Data(contentsOf: state.appendingPathComponent("session-v2.json"))
        try await expect(.confirmationRequired) {
            _ = try await engine.confirmCancellationAfterRunEnded(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch,
                                                                 confirmedPreviousRunEnded: false)
        }
        try await expect(.blocked) {
            _ = try await engine.recoverInterruptedBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch,
                                                       confirmedPreviousRunEnded: true)
        }
        XCTAssertEqual(try Data(contentsOf: state.appendingPathComponent("session-v2.json")), sessionBytes)
        let cancelled = try await engine.confirmCancellationAfterRunEnded(sessionID: prepared.sessionID,
            leaseEpoch: prepared.leaseEpoch, confirmedPreviousRunEnded: true)
        XCTAssertEqual(cancelled.status, .cancelled); XCTAssertNil(cancelled.batchID)
        XCTAssertEqual(cancelled.leaseEpoch, prepared.leaseEpoch + 1); XCTAssertEqual(cancelled.committedCount, 0)
        try await expect(.staleLease) { _ = try await engine.commitBatch(prepared, notes: content) }
        XCTAssertEqual(try Data(contentsOf: state.appendingPathComponent("state.json")), savedState)
        XCTAssertEqual(try contents(destination), savedFiles)
    }

    func testOnlyExplicitCurrentFenceRestartResumesUnfinishedIdentities() async throws {
        let (_, _, engine) = try fixture()
        let inventory = manifest(2)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory), batchSize: 1)
        let content = try await notes(engine, prepared)
        let ack = try await engine.commitBatch(prepared, notes: content)
        let cancelled = try await engine.requestCancellation(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        try await expect(.restartConfirmationRequired) {
            _ = try await engine.restartCancelledBatch(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch, confirmedRestart: false)
        }
        try await expect(.staleLease) {
            _ = try await engine.restartCancelledBatch(sessionID: cancelled.sessionID, leaseEpoch: ack.leaseEpoch, confirmedRestart: true)
        }
        try await expect(.unknownSession) {
            _ = try await engine.restartCancelledBatch(sessionID: UUID().uuidString, leaseEpoch: cancelled.leaseEpoch, confirmedRestart: true)
        }
        let restarted = try await engine.restartCancelledBatch(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch, confirmedRestart: true)
        XCTAssertEqual(restarted.sessionID, ack.sessionID); XCTAssertEqual(restarted.committedCount, 1)
        XCTAssertEqual(restarted.status, .waitingNext); XCTAssertEqual(restarted.leaseEpoch, cancelled.leaseEpoch + 1)
        try await expect(.staleLease) {
            _ = try await engine.restartCancelledBatch(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch, confirmedRestart: true)
        }
        let oldTrigger = NotesSyncTrigger(purpose: "resume", sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch, requestID: UUID().uuidString)
        try await expect(.staleLease) { _ = try await engine.prepareBatch(.init(manifest: inventory, trigger: oldTrigger)) }
        let next = try await engine.prepareBatch(.init(manifest: inventory))
        let remaining = try await notes(engine, next)
        XCTAssertEqual(remaining.count, 1); XCTAssertNotEqual(remaining.first?.id, content.first?.id)
        let finished = try await engine.commitBatch(next, notes: remaining)
        let noOp = try await engine.requestCancellation(sessionID: finished.sessionID, leaseEpoch: finished.leaseEpoch)
        XCTAssertEqual(noOp.status, .completed); XCTAssertEqual(noOp.leaseEpoch, finished.leaseEpoch)

        // The final in-flight batch can finish after cancellation was requested.
        // Explicit restart then recognizes that there are no unfinished identities.
        let (_, _, completeEngine) = try fixture()
        let final = try await completeEngine.prepareBatch(.init(manifest: manifest(1)))
        let finalContent = try await notes(completeEngine, final)
        _ = try await completeEngine.requestCancellation(sessionID: final.sessionID, leaseEpoch: final.leaseEpoch)
        let finalAck = try await completeEngine.commitBatch(final, notes: finalContent)
        XCTAssertEqual(finalAck.status, .cancelled)
        let completed = try await completeEngine.restartCancelledBatch(sessionID: final.sessionID, leaseEpoch: final.leaseEpoch, confirmedRestart: true)
        XCTAssertEqual(completed.status, .completed); XCTAssertEqual(completed.committedCount, 1)
    }

    func testLegacySchemaTwoLedgerAndReceiptWithoutCancellationFieldStillDecodeAndReplay() async throws {
        let (destination, state, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(2)), batchSize: 1)
        let content = try await notes(engine, prepared)
        let ack = try await engine.commitBatch(prepared, notes: content)
        let url = state.appendingPathComponent("session-v2.json")
        func oldShape(_ value: Any) -> Any {
            if let object = value as? [String: Any] {
                return object.filter { $0.key != "cancelRequested" }.mapValues(oldShape)
            }
            if let array = value as? [Any] { return array.map(oldShape) }
            return value
        }
        let object = try JSONSerialization.jsonObject(with: Data(contentsOf: url))
        let legacyBytes = try JSONSerialization.data(withJSONObject: oldShape(object), options: [.sortedKeys])
        try legacyBytes.write(to: url, options: .atomic)
        let ledger = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: legacyBytes)
        XCTAssertEqual(ledger.schemaVersion, 2); XCTAssertNil(ledger.cancelRequested)
        let receipt = try XCTUnwrap(ledger.receipts[try XCTUnwrap(prepared.batchID)])
        XCTAssertNil(receipt.envelope.progress.cancelRequested)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state, normalizer: { text, _, _ in text })
        let current = try await reopened.batchProgress()
        XCTAssertEqual(current?.status, .waitingNext); XCTAssertNil(current?.cancelRequested)
        let replay = try await reopened.commitBatch(prepared, notes: content)
        XCTAssertEqual(try bytes(replay), try bytes(ack))
        XCTAssertEqual(try Data(contentsOf: url), legacyBytes)
    }
}
