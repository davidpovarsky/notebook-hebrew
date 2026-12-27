import XCTest
import Foundation
@testable import NotesSyncKit

final class NotesSyncBatchTests: XCTestCase {
    private func fixture(normalizer: @escaping NotesSyncContentNormalizer = { text, _, _ in text }) throws -> (URL, URL, NotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-sdk-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (destination, state, NotesSyncEngine(destination: destination, stateFolder: state, normalizer: normalizer))
    }

    private func manifest(_ count: Int) -> [NotesSyncManifestItem] {
        (0..<count).map { NotesSyncManifestItem(title: "Note \($0)", folder: "QA", createdAt: "2026-11-29T12:00:00.\(String(format: "%06d", $0))Z", modifiedAt: "2026-11-29T13:00:00Z") }
    }

    private func notes(_ engine: NotesSyncEngine, _ prepared: NotesSyncBatchEnvelope) async throws -> [NotesSyncEngine.Note] {
        try await engine.claimedItems(for: prepared).map {
            NotesSyncEngine.Note(id: $0.identity, title: $0.title, folder: $0.folder, markdown: "QA: " + $0.title, legacyCreatedAt: $0.createdAt)
        }
    }

    func testLeaseCannotAcknowledgeAnExplicitlyUnclaimedChange() async throws {
        let (_, state, engine) = try fixture()
        let sent = UUID().uuidString, queued = UUID().uuidString
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "A", markdown: "A", requestID: sent)
        _ = try await engine.claimPendingChanges()
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "B", markdown: "B", requestID: queued)
        let url = state.appendingPathComponent("state.json")
        var saved = try JSONDecoder().decode(NotesSyncEngine.State.self, from: Data(contentsOf: url))
        saved.outboxLeaseIDs = [queued]
        let damaged = try JSONEncoder().encode(saved)
        try damaged.write(to: url)
        do { try await engine.acknowledge([queued]); XCTFail("Dropped an unsent change") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertEqual(try Data(contentsOf: url), damaged)
    }

    func testDamagedSessionCannotReplaceAnActiveClaimOrSkipPendingNotes() async throws {
        let (_, state, engine) = try fixture()
        let request = NotesSyncPrepareRequest(manifest: manifest(2))
        let batch = try await engine.prepareBatch(request, batchSize: 1)
        let url = state.appendingPathComponent("session-v2.json")
        let original = try Data(contentsOf: url)
        var broken = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: original)
        broken.claim = nil
        for phase in [SyncPhase.exporting, .committing, .completed] {
            broken.status = phase
            let damaged = try JSONEncoder().encode(broken)
            try damaged.write(to: url)
            do { _ = try await engine.prepareBatch(request); XCTFail("Accepted inconsistent phase \(phase)") }
            catch NotesSyncBatchError.invalidCheckpoint {}
            XCTAssertEqual(try Data(contentsOf: url), damaged)
        }
        try original.write(to: url)
        let waiting = try await engine.prepareBatch(request)
        XCTAssertEqual(waiting.nextAction, "wait")
        XCTAssertEqual(waiting.batchID, batch.batchID)
    }

    func testLegacySessionReceiptsPreventResetWhenStateIsMissing() async throws {
        let (destination, state, engine) = try fixture()
        let request = NotesSyncPrepareRequest(manifest: manifest(1))
        let batch = try await engine.prepareBatch(request)
        let content = try await notes(engine, batch)
        _ = try await engine.commitBatch(batch, notes: content)
        let url = state.appendingPathComponent("state.json")
        let saved = try Data(contentsOf: url)
        // Before initialization markers, the session receipt itself proved state had been written.
        try FileManager.default.removeItem(at: url.appendingPathExtension("initialized"))
        try FileManager.default.removeItem(at: url)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        do { _ = try await reopened.prepareBatch(request); XCTFail("Reported a lost checkpoint as complete") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        do { _ = try await reopened.apply(.init(notes: content)); XCTFail("Imported the note twice") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertFalse(FileManager.default.fileExists(atPath: url.path))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 1)
        try saved.write(to: url)
        let finished = try await reopened.prepareBatch(request)
        XCTAssertEqual(finished.nextAction, "finish")
    }

    func testUnclaimedAcknowledgementCannotDropQueuedChanges() async throws {
        let (_, state, engine) = try fixture()
        let first = UUID().uuidString, later = UUID().uuidString
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "First", markdown: "A", requestID: first)
        _ = try await engine.claimPendingChanges()
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Later", markdown: "B", requestID: later)
        let url = state.appendingPathComponent("state.json")
        let before = try Data(contentsOf: url)
        do { try await engine.acknowledge([first, later]); XCTFail("Accepted an unsent operation") }
        catch NotesSyncEngine.Failure.invalid {}
        XCTAssertEqual(try Data(contentsOf: url), before)
        try await engine.acknowledge([first])
        try await engine.acknowledge([first])
        do { try await engine.acknowledge([later]); XCTFail("Accepted an ACK without a claim") }
        catch NotesSyncEngine.Failure.invalid {}
        let remaining = try await engine.claimPendingChanges()
        XCTAssertEqual(remaining.map(\.id), [later])
    }

    func testDamagedLeaseCannotReleaseUncertainAppend() async throws {
        let (destination, state, engine) = try fixture()
        let created = "2026-11-29T12:00:00Z"
        _ = try await engine.apply(.init(notes: [.init(id: "n", title: "N", markdown: "A", legacyCreatedAt: created)]))
        let id = UUID().uuidString
        _ = try await engine.enqueue(kind: .append, sourceNoteID: "created:" + created, title: "N", markdown: "B", requestID: id)
        let claimed = try await engine.claimPendingChanges()
        XCTAssertEqual(claimed.map(\.id), [id])
        let url = state.appendingPathComponent("state.json")
        var saved = try XCTUnwrap(JSONSerialization.jsonObject(with: Data(contentsOf: url)) as? [String: Any])
        saved.removeValue(forKey: "outboxLeaseIDs")
        let damaged = try JSONSerialization.data(withJSONObject: saved)
        try damaged.write(to: url)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        do { _ = try await reopened.claimPendingChanges(); XCTFail("Released an unresolved send") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertEqual(try Data(contentsOf: url), damaged)

        // Older claims had IDs but no generation. They still block another writer.
        saved["outboxLeaseIDs"] = [id]
        saved.removeValue(forKey: "outboxClaimGeneration")
        try JSONSerialization.data(withJSONObject: saved).write(to: url)
        let blocked = try await reopened.claimPendingChanges()
        XCTAssertTrue(blocked.isEmpty)
        try await reopened.acknowledge([id])
    }

    func testDamagedPendingBytesCannotOverwritePublishedNote() async throws {
        let (destination, state, engine) = try fixture()
        let note = NotesSyncEngine.Note(id: "n", title: "Original", markdown: "Saved")
        _ = try await engine.apply(.init(notes: [note]))
        let url = state.appendingPathComponent("state.json")
        let before = try Data(contentsOf: url)
        let saved = try JSONDecoder().decode(NotesSyncEngine.State.self, from: before)
        var entry = try XCTUnwrap(saved.entries[note.id])
        let previous = entry.importedHash
        entry.importedHash = NotesSyncEngine.hash(Data("Next".utf8))
        let pending: [String: Any] = ["id": note.id, "expectedHash": previous,
            "entry": try JSONSerialization.jsonObject(with: JSONEncoder().encode(entry)),
            "data": Data("Lost".utf8).base64EncodedString()]
        let journal = state.appendingPathComponent("pending.json")
        let damaged = try JSONSerialization.data(withJSONObject: pending)
        try damaged.write(to: journal)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        do { _ = try await reopened.apply(.init(notes: [])); XCTFail("Published corrupt bytes") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertEqual(try Data(contentsOf: destination.appendingPathComponent(entry.path)), Data("Saved".utf8))
        XCTAssertEqual(try Data(contentsOf: url), before)
        XCTAssertEqual(try Data(contentsOf: journal), damaged)
    }

    func testMissingInitializedStateOrSessionCannotStartOver() async throws {
        let (destination, state, engine) = try fixture()
        let request = NotesSyncPrepareRequest(manifest: manifest(1))
        let batch = try await engine.prepareBatch(request)
        let content = try await notes(engine, batch)
        let id = UUID().uuidString
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Send", markdown: "A", requestID: id)
        _ = try await engine.claimPendingChanges()
        _ = try await engine.apply(.init(runID: try XCTUnwrap(batch.batchID), notes: content))
        let stateURL = state.appendingPathComponent("state.json")
        let sessionURL = state.appendingPathComponent("session-v2.json")
        let saved = try Data(contentsOf: stateURL), session = try Data(contentsOf: sessionURL)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        try FileManager.default.removeItem(at: stateURL)
        do { _ = try await reopened.pendingChangeSnapshot(); XCTFail("Reported an empty queue") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        do { _ = try await reopened.commitBatch(batch, notes: content); XCTFail("Duplicated an import") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertFalse(FileManager.default.fileExists(atPath: stateURL.path))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 1)
        try saved.write(to: stateURL)
        try FileManager.default.removeItem(at: sessionURL)
        do { _ = try await reopened.prepareBatch(request); XCTFail("Replaced a live claim") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        XCTAssertFalse(FileManager.default.fileExists(atPath: sessionURL.path))
        try session.write(to: sessionURL)
        let replay = try await reopened.commitBatch(batch, notes: content)
        XCTAssertEqual(replay.receipt?.replayed, true)
        let queue = try await reopened.pendingChangeSnapshot()
        XCTAssertEqual(queue.changes.map(\.id), [id])
        XCTAssertNotNil(queue.claim)
    }

    func testCommittedIdentitiesMustMatchDurableReceipts() async throws {
        let (destination, state, engine) = try fixture()
        let items = manifest(2)
        let prepared = try await engine.prepareBatch(.init(manifest: items), batchSize: 1)
        let content = try await notes(engine, prepared)
        let ack = try await engine.commitBatch(prepared, notes: content)
        let url = state.appendingPathComponent("session-v2.json")
        let valid = try Data(contentsOf: url)
        let ledger = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: valid)
        var missing = ledger, extra = ledger, swapped = ledger
        missing.receipts.removeAll()
        extra.committed = Set(items.map(\.identity))
        swapped.committed = extra.committed.subtracting(ledger.committed)
        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        for broken in [missing, extra, swapped] {
            let bytes = try JSONEncoder().encode(broken)
            try bytes.write(to: url)
            do { _ = try await reopened.prepareBatch(.init(manifest: items)); XCTFail("Trusted unverified cursor") }
            catch NotesSyncBatchError.invalidCheckpoint {}
            XCTAssertEqual(try Data(contentsOf: url), bytes)
        }
        try valid.write(to: url)
        let recovered = try await reopened.currentCheckpoint()
        XCTAssertEqual(recovered, ack.checkpoint)
    }

    func testAllBatchBoundariesAndReorderedInventory() async throws {
        for count in [0, 1, 99, 100, 101, 200, 201] {
            let (_, _, engine) = try fixture()
            let items = manifest(count)
            var checkpoint: NotesSyncCheckpoint?
            var committed = 0
            var rounds = 0
            while true {
                let order = rounds % 2 == 0 ? items : Array(items.reversed())
                let batch = try await engine.prepareBatch(.init(manifest: order, checkpoint: checkpoint))
                XCTAssertLessThanOrEqual(batch.selectedEntries.count, 100)
                if batch.nextAction == "finish" { XCTAssertEqual(committed, count); break }
                XCTAssertEqual(batch.nextAction, "export")
                for selected in batch.selectedEntries {
                    XCTAssertEqual(selected.exportBasename, "nsync-" + NotesSyncEngine.hash(Data(order[selected.index - 1].identity.utf8)))
                }
                let content = try await notes(engine, batch)
                let acknowledged = try await engine.commitBatch(batch, notes: content)
                committed += content.count; rounds += 1
                XCTAssertEqual(acknowledged.checkpoint.cursor, committed)
                checkpoint = acknowledged.checkpoint
            }
            XCTAssertEqual(rounds, (count + 99) / 100)
        }
    }

    func testLostAckReplayReturnsSameReceiptAndRejectsDifferentContent() async throws {
        let (_, _, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(2)))
        let content = try await notes(engine, prepared)
        let original = try await engine.commitBatch(prepared, notes: content)
        let replay = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(original.checkpoint, replay.checkpoint)
        XCTAssertEqual(original.receipt?.completedAt, replay.receipt?.completedAt)
        XCTAssertEqual(original.receipt?.created, replay.receipt?.created)
        var changed = content; changed[0].markdown += "changed"
        do { _ = try await engine.commitBatch(prepared, notes: changed); XCTFail("Changed replay accepted") }
        catch NotesSyncBatchError.changedReplay {}
    }

    func testFilesCommittedBeforeSessionAckRecoverExactly() async throws {
        let (destination, _, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(2)))
        let content = try await notes(engine, prepared)
        _ = try await engine.apply(.init(runID: prepared.batchID!, completeInventory: false, notes: content))
        let result = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(result.checkpoint.cursor, 2)
        XCTAssertTrue(result.receipt?.replayed == true)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 2)
    }

    func testInterruptedPartialBatchKeepsFilesAndResumesSameClaim() async throws {
        final class Switch: @unchecked Sendable {
            let lock = NSLock(); var fail = true
            func shouldFail() -> Bool { lock.lock(); defer { lock.unlock() }; return fail }
            func reset() { lock.lock(); fail = false; lock.unlock() }
        }
        let flag = Switch()
        let (destination, _, engine) = try fixture { text, title, _ in
            if flag.shouldFail() && title == "Note 1" { throw CocoaError(.fileWriteUnknown) }
            return text
        }
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(3)))
        let content = try await notes(engine, prepared)
        do { _ = try await engine.commitBatch(prepared, notes: content); XCTFail("Expected interruption") } catch {}
        let failed = try await engine.batchProgress()
        XCTAssertEqual(failed?.committedCount, 0)
        XCTAssertEqual(failed?.status, .retryableFailure)
        flag.reset()
        let result = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(result.checkpoint.cursor, 3)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 3)
    }

    func testConcurrentPrepareCannotIssueSecondWriteLease() async throws {
        let (_, state, first) = try fixture()
        let second = NotesSyncEngine(destination: await first.destination, stateFolder: state, normalizer: { text, _, _ in text })
        let initial = try await first.prepareBatch(.init(manifest: manifest(101)))
        let overlapping = try await second.prepareBatch(.init(manifest: manifest(101)))
        XCTAssertEqual(initial.selectedEntries.count, 100)
        XCTAssertTrue(overlapping.selectedEntries.isEmpty)
        XCTAssertEqual(overlapping.nextAction, "wait")
    }

    func testStaleDoesNotReleaseClaimAndConfirmedRecoveryFencesOldWriter() async throws {
        let (_, _, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(1)), now: Date(timeIntervalSince1970: 1000))
        let content = try await notes(engine, prepared)
        let stale = try await engine.batchProgress(now: Date(timeIntervalSince1970: 2000))
        XCTAssertEqual(stale?.status, .stale); XCTAssertFalse(stale?.canResume ?? true)
        do { _ = try await engine.resumeBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch); XCTFail("Cleared active claim") }
        catch NotesSyncEngine.Failure.busy {}
        do { _ = try await engine.recoverInterruptedBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch, confirmedPreviousRunEnded: false); XCTFail("No confirmation") }
        catch NotesSyncBatchError.confirmationRequired {}
        let recovered = try await engine.recoverInterruptedBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch, confirmedPreviousRunEnded: true)
        XCTAssertGreaterThan(recovered.leaseEpoch, prepared.leaseEpoch)
        do { _ = try await engine.commitBatch(prepared, notes: content); XCTFail("Late writer accepted") }
        catch NotesSyncBatchError.staleLease {}
    }

    func testPauseFinishesReservedBatchThenResumeFencesDuplicateTap() async throws {
        let (_, _, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(101)))
        _ = try await engine.pauseBatch()
        let content = try await notes(engine, prepared)
        let result = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(result.status, .paused)
        let resumed = try await engine.resumeBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(resumed.status, .waitingNext)
        do { _ = try await engine.resumeBatch(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch); XCTFail("Repeated tap accepted") }
        catch NotesSyncBatchError.staleLease {}
    }

    func testMissingAndCorruptCheckpointNeverResetLedger() async throws {
        let (_, state, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(1)))
        let content = try await notes(engine, prepared)
        let committed = try await engine.commitBatch(prepared, notes: content)
        let recovered = try await engine.prepareBatch(.init(manifest: manifest(1)))
        XCTAssertEqual(recovered.checkpoint, committed.checkpoint)
        var invalid = committed.checkpoint; invalid.cursor = 500
        do { _ = try await engine.prepareBatch(.init(manifest: manifest(1), checkpoint: invalid)); XCTFail("Future checkpoint accepted") }
        catch NotesSyncBatchError.invalidCheckpoint {}
        try Data("corrupt".utf8).write(to: state.appendingPathComponent("session-v2.json"))
        do { _ = try await engine.prepareBatch(.init(manifest: manifest(1))); XCTFail("Corrupt ledger reset") }
        catch NotesSyncBatchError.invalidCheckpoint {}
    }

    func testDuplicateMetadataRejectedAndSameTimestampDifferentTitleSafe() async throws {
        let (_, _, engine) = try fixture()
        let item = manifest(1)[0]
        do { _ = try await engine.prepareBatch(.init(manifest: [item, item])); XCTFail("Ambiguous metadata accepted") }
        catch NotesSyncBatchError.ambiguousIdentity {}
        var different = item; different.title = "Other"
        let prepared = try await engine.prepareBatch(.init(manifest: [item, different]))
        XCTAssertEqual(prepared.selectedEntries.count, 2)
        XCTAssertNotEqual(prepared.selectedEntries[0].exportBasename, prepared.selectedEntries[1].exportBasename)
    }

    func testSourceChangeDefersWithoutCountingAsCommitted() async throws {
        let (_, _, engine) = try fixture()
        let original = manifest(101)
        let prepared = try await engine.prepareBatch(.init(manifest: original))
        let selected = try await engine.claimedItems(for: prepared)
        let content = try await notes(engine, prepared)
        let committed = try await engine.commitBatch(prepared, notes: content)
        let remainingID = original.first { candidate in !selected.contains(where: { $0.identity == candidate.identity }) }!.identity
        var changed = original
        changed[changed.firstIndex { $0.identity == remainingID }!].modifiedAt = "2026-11-29T15:00:00Z"
        let next = try await engine.prepareBatch(.init(manifest: changed, checkpoint: committed.checkpoint))
        XCTAssertEqual(next.status, .blocked)
        XCTAssertEqual(next.progress.committedCount, 100)
        XCTAssertEqual(next.progress.deferredCount, 1)
        XCTAssertTrue(next.selectedEntries.isEmpty)
        let delta = try await engine.prepareBatch(.init(manifest: changed, checkpoint: next.checkpoint))
        XCTAssertNotEqual(delta.sessionID, next.sessionID)
        XCTAssertEqual(delta.nextAction, "export")
    }

    func testTenThousandMetadataInventorySelectionRemainsBounded() async throws {
        let (_, _, engine) = try fixture()
        let inventory = manifest(10_000)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory))
        XCTAssertEqual(prepared.progress.totalCount, 10_000)
        XCTAssertEqual(prepared.selectedEntries.count, 100)
        XCTAssertEqual(prepared.progress.committedCount, 0)
    }

    func testEstimatedAttachmentBudgetReducesBatchBeforeConversion() async throws {
        let (_, _, engine) = try fixture()
        let inventory = manifest(100).map { original in var item = original; item.estimatedBytes = 10 * 1024 * 1024; return item }
        let prepared = try await engine.prepareBatch(.init(manifest: inventory))
        XCTAssertEqual(prepared.selectedEntries.count, 3)
    }

    func testTriggerValidationAndContinuationOnlyAfterCurrentReceipt() async throws {
        let (_, _, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: manifest(101)))
        do { _ = try await engine.authorizeContinuation(prepared); XCTFail("Uncommitted continuation") } catch {}
        let content = try await notes(engine, prepared)
        let committed = try await engine.commitBatch(prepared, notes: content)
        let progress = try await engine.authorizeContinuation(committed)
        XCTAssertEqual(progress.status, .waitingNext)
        let trigger = NotesSyncTrigger(purpose: "nextBatch", sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch, requestID: UUID().uuidString)
        let next = try await engine.prepareBatch(.init(manifest: manifest(101), checkpoint: committed.checkpoint, trigger: trigger))
        XCTAssertEqual(next.selectedEntries.count, 1)
        do { _ = try await engine.prepareBatch(.init(manifest: manifest(101), trigger: trigger)); XCTFail("Old trigger accepted") }
        catch NotesSyncBatchError.staleLease {}
        do { _ = try await engine.authorizeContinuation(committed); XCTFail("Late continuation accepted") }
        catch NotesSyncBatchError.staleLease {}
    }

    func testObsoleteNotificationWaitPreservesLedgerAndFreshContinuation() async throws {
        let (destination, state, engine) = try fixture()
        let inventory = manifest(3)
        let first = try await engine.prepareBatch(.init(manifest: inventory), batchSize: 1)
        let firstNotes = try await notes(engine, first)
        let ack = try await engine.commitBatch(first, notes: firstNotes)
        let old = NotesSyncTrigger(purpose: "nextBatch", sessionID: ack.sessionID,
            leaseEpoch: ack.leaseEpoch, requestID: UUID().uuidString)
        let resumed = try await engine.resumeBatch(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        let ledgerURL = state.appendingPathComponent("session-v2.json")
        let before = try Data(contentsOf: ledgerURL)
        do {
            _ = try await engine.prepareBatch(.init(manifest: inventory, trigger: old))
            XCTFail("Strict prepare accepted an obsolete trigger")
        } catch NotesSyncBatchError.staleLease {}
        let ignored = try await engine.obsoleteTriggerWait(old)
        XCTAssertEqual(ignored?.nextAction, "wait")
        XCTAssertTrue(ignored?.selectedEntries.isEmpty == true)
        XCTAssertNil(ignored?.receipt)
        XCTAssertEqual(ignored?.checkpoint.cursor, 1)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), before)
        let fresh = NotesSyncTrigger(purpose: "resume", sessionID: resumed.sessionID,
            leaseEpoch: resumed.leaseEpoch, requestID: UUID().uuidString)
        let second = try await engine.prepareBatch(.init(manifest: inventory, trigger: fresh), batchSize: 1)
        let claimedBytes = try Data(contentsOf: ledgerURL)
        let overlap = try await engine.obsoleteTriggerWait(old)
        XCTAssertEqual(overlap?.nextAction, "wait")
        XCTAssertTrue(overlap?.selectedEntries.isEmpty == true)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), claimedBytes)
        let future = NotesSyncTrigger(purpose: "resume", sessionID: resumed.sessionID,
            leaseEpoch: second.leaseEpoch + 1, requestID: UUID().uuidString)
        let futureResult = try await engine.obsoleteTriggerWait(future)
        XCTAssertNil(futureResult)
        let foreign = NotesSyncTrigger(purpose: "resume", sessionID: UUID().uuidString,
            leaseEpoch: 0, requestID: UUID().uuidString)
        let foreignResult = try await engine.obsoleteTriggerWait(foreign)
        XCTAssertNil(foreignResult)
        var invalid = old; invalid.requestID = "invalid"
        let invalidResult = try await engine.obsoleteTriggerWait(invalid)
        XCTAssertNil(invalidResult)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), claimedBytes)
        let secondNotes = try await notes(engine, second)
        let secondAck = try await engine.commitBatch(second, notes: secondNotes)
        let thirdTrigger = NotesSyncTrigger(purpose: "nextBatch", sessionID: secondAck.sessionID,
            leaseEpoch: secondAck.leaseEpoch, requestID: UUID().uuidString)
        let third = try await engine.prepareBatch(.init(manifest: inventory, trigger: thirdTrigger), batchSize: 1)
        let thirdNotes = try await notes(engine, third)
        let done = try await engine.commitBatch(third, notes: thirdNotes)
        XCTAssertEqual(done.status, .completed)
        XCTAssertEqual(done.checkpoint.cursor, 3)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 3)
    }

    func testCheckpointInputAcceptsObjectAndStringRejectsGarbage() throws {
        let checkpoint = NotesSyncCheckpoint(sessionID: UUID().uuidString, manifestRevision: "abc", cursor: 0, leaseEpoch: 0)
        let canonical = try checkpoint.canonicalJSON()
        let object = "{\"schemaVersion\":2,\"manifest\":[],\"checkpoint\":" + canonical + ",\"trigger\":{}}"
        let string = String(decoding: try JSONSerialization.data(withJSONObject: ["schemaVersion": 2, "manifest": [], "checkpoint": canonical]), as: UTF8.self)
        XCTAssertEqual(try JSONDecoder().decode(NotesSyncPrepareRequest.self, from: Data(object.utf8)).checkpoint, checkpoint)
        XCTAssertEqual(try JSONDecoder().decode(NotesSyncPrepareRequest.self, from: Data(string.utf8)).checkpoint, checkpoint)
        XCTAssertThrowsError(try JSONDecoder().decode(NotesSyncPrepareRequest.self, from: Data("{\"schemaVersion\":2,\"manifest\":[],\"checkpoint\":\"bad\"}".utf8)))
    }

    func testOutboxRetryRequiresExactUTF8AndPreservesOriginalQueue() async throws {
        let (_, stateFolder, engine) = try fixture()
        let requestID = UUID().uuidString
        let title = "Caf\u{00E9}"
        let markdown = "Body: caf\u{00E9}"
        let sourceID = "opaque:caf\u{00E9}"
        let decomposedTitle = "Cafe\u{0301}"
        let decomposedMarkdown = "Body: cafe\u{0301}"
        let decomposedSourceID = "opaque:cafe\u{0301}"
        XCTAssertEqual(title, decomposedTitle)
        XCTAssertEqual(markdown, decomposedMarkdown)
        XCTAssertEqual(sourceID, decomposedSourceID)
        XCTAssertNotEqual(Data(title.utf8), Data(decomposedTitle.utf8))
        XCTAssertNotEqual(Data(markdown.utf8), Data(decomposedMarkdown.utf8))
        XCTAssertNotEqual(Data(sourceID.utf8), Data(decomposedSourceID.utf8))

        let original = try await engine.enqueue(kind: .create, sourceNoteID: sourceID,
                                                title: title, markdown: markdown, requestID: requestID)
        let stateURL = stateFolder.appendingPathComponent("state.json")
        let originalQueueBytes = try Data(contentsOf: stateURL)
        let replay = try await engine.enqueue(kind: .create, sourceNoteID: sourceID,
                                              title: title, markdown: markdown, requestID: requestID)
        XCTAssertEqual(replay.id, original.id)
        XCTAssertEqual(Data(replay.title.utf8), Data(title.utf8))
        XCTAssertEqual(Data(replay.markdown.utf8), Data(markdown.utf8))
        XCTAssertEqual(Data(try XCTUnwrap(replay.sourceNoteID).utf8), Data(sourceID.utf8))
        XCTAssertEqual(try Data(contentsOf: stateURL), originalQueueBytes)

        let changed: [(label: String, title: String, markdown: String, sourceID: String?)] = [
            ("title", decomposedTitle, markdown, sourceID),
            ("body", title, decomposedMarkdown, sourceID),
            ("source identity", title, markdown, decomposedSourceID),
            ("missing source identity", title, markdown, nil)
        ]
        for change in changed {
            do {
                _ = try await engine.enqueue(kind: .create, sourceNoteID: change.sourceID,
                                             title: change.title, markdown: change.markdown, requestID: requestID)
                XCTFail("Reused operation accepted changed \(change.label) bytes")
            } catch NotesSyncEngine.Failure.invalid(_) {
                // A different request cannot take over the original operation ID.
            }
            XCTAssertEqual(try Data(contentsOf: stateURL), originalQueueBytes, change.label)
        }
        let pending = try await engine.pendingChanges()
        XCTAssertEqual(pending.count, 1)
        let retained = try XCTUnwrap(pending.first)
        XCTAssertEqual(retained.id, original.id)
        XCTAssertEqual(Data(retained.title.utf8), Data(title.utf8))
        XCTAssertEqual(Data(retained.markdown.utf8), Data(markdown.utf8))
        XCTAssertEqual(Data(try XCTUnwrap(retained.sourceNoteID).utf8), Data(sourceID.utf8))
    }

    func testUndoUnclaimedOutboundPersistsAndRejectsReplay() async throws {
        let (destination, state, engine) = try fixture()
        let undoneID = UUID().uuidString
        let retainedID = UUID().uuidString
        for id in [undoneID, retainedID] {
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "QA", markdown: "Body", requestID: id)
        }
        let before = try await engine.pendingChangeSnapshot()
        XCTAssertEqual(before.undoableIDs, [undoneID, retainedID])
        try await engine.withdrawPendingChange(undoneID)

        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        try await reopened.withdrawPendingChange(undoneID)
        do {
            _ = try await reopened.enqueue(kind: .create, sourceNoteID: nil, title: "QA", markdown: "Body", requestID: undoneID)
            XCTFail("Recreated a withdrawn operation")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        let claimed = try await reopened.claimPendingChanges()
        XCTAssertEqual(claimed.map(\.id), [retainedID])
    }

    func testUndoPreservesClaimedRecoveredAndLegacyOutbound() async throws {
        let (destination, state, engine) = try fixture()
        let legacyID = UUID().uuidString
        let claimedID = UUID().uuidString
        let safeID = UUID().uuidString
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Old", markdown: "Body", requestID: legacyID)
        let stateURL = state.appendingPathComponent("state.json")
        var legacyState = try XCTUnwrap(JSONSerialization.jsonObject(with: Data(contentsOf: stateURL)) as? [String: Any])
        legacyState.removeValue(forKey: "unclaimedOutboxIDs")
        try JSONSerialization.data(withJSONObject: legacyState).write(to: stateURL)

        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Claimed", markdown: "Body", requestID: claimedID)
        let claimed = try await engine.claimPendingChanges()
        XCTAssertEqual(claimed.map(\.id), [legacyID, claimedID])
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Pending", markdown: "Body", requestID: safeID)
        let before = try await engine.pendingChangeSnapshot()
        let previousClaim = try XCTUnwrap(before.claim)
        XCTAssertEqual(before.undoableIDs, [safeID])
        do {
            try await engine.withdrawPendingChange(claimedID)
            XCTFail("Removed a claimed operation")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        try await engine.resumeInterruptedSend(expectedClaim: previousClaim)

        let reopened = NotesSyncEngine(destination: destination, stateFolder: state) { text, _, _ in text }
        let recovered = try await reopened.pendingChangeSnapshot()
        XCTAssertNil(recovered.claim)
        XCTAssertEqual(recovered.undoableIDs, [safeID])
        for id in [legacyID, claimedID] {
            do {
                try await reopened.withdrawPendingChange(id)
                XCTFail("Removed an operation with an uncertain Notes result")
            } catch NotesSyncEngine.Failure.invalid(_) {}
        }
        try await reopened.withdrawPendingChange(safeID)
        let retry = try await reopened.claimPendingChanges()
        XCTAssertEqual(retry.map(\.marker), claimed.map(\.marker))
        do {
            try await reopened.resumeInterruptedSend(expectedClaim: previousClaim)
            XCTFail("A stale confirmation released a new lease for the same operations")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        let current = try await reopened.pendingChangeSnapshot()
        XCTAssertNotNil(current.claim)
    }

    func testOutboxIsCappedAndClaimDoesNotExpireWithPartialAck() async throws {
        let (_, _, engine) = try fixture()
        for index in 0..<101 {
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Note \(index)", markdown: "Body", requestID: UUID().uuidString)
        }
        let first = try await engine.claimPendingChanges()
        XCTAssertEqual(first.count, 100)
        try await engine.acknowledge([first[0].id])
        let overlap = try await engine.claimPendingChanges(now: Date().addingTimeInterval(86_400))
        XCTAssertTrue(overlap.isEmpty)
        try await engine.acknowledge(Array(first.dropFirst()).map(\.id))
        let second = try await engine.claimPendingChanges()
        XCTAssertEqual(second.count, 1)
        try await engine.acknowledge([second[0].id])
        try await engine.acknowledge([second[0].id])
        let final = try await engine.pendingChanges()
        XCTAssertTrue(final.isEmpty)
    }

    func testThousandNotesAreCommittedAcrossTenDurableBatches() async throws {
        let (destination, _, engine) = try fixture()
        let inventory = manifest(1_000)
        var checkpoint: NotesSyncCheckpoint?
        var rounds = 0
        while true {
            let prepared = try await engine.prepareBatch(.init(manifest: inventory, checkpoint: checkpoint))
            if prepared.nextAction == "finish" { break }
            let content = try await notes(engine, prepared)
            let result = try await engine.commitBatch(prepared, notes: content)
            checkpoint = result.checkpoint
            rounds += 1
        }
        XCTAssertEqual(checkpoint?.cursor, 1_000)
        XCTAssertEqual(rounds, 10)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: destination.appendingPathComponent("QA").path).count, 1_000)
    }

    func testJSONStringTransportKeepsEscapingInSwiftAndRejectsMalformedCheckpoint() throws {
        let manifestData = try JSONEncoder().encode(manifest(1))
        let body: [String: Any] = ["schemaVersion": 2, "manifestJSON": String(decoding: manifestData, as: UTF8.self), "checkpointJSON": "", "triggerJSON": ""]
        let request = try JSONDecoder().decode(NotesSyncPrepareRequest.self, from: JSONSerialization.data(withJSONObject: body))
        XCTAssertEqual(request.manifest.count, 1); XCTAssertNil(request.checkpoint); XCTAssertNil(request.trigger)
        var invalid = body; invalid["checkpointJSON"] = "{bad"
        XCTAssertThrowsError(try JSONDecoder().decode(NotesSyncPrepareRequest.self, from: JSONSerialization.data(withJSONObject: invalid)))
    }

    func testTimestampAndHashCompatibilityPreservesAllFractionalDigits() {
        XCTAssertEqual(NotesSyncEngine.hash(Data("abc".utf8)), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        XCTAssertEqual(NotesSyncEngine.canonicalCreationDate("2026-11-29T12:00:00.123456789000+02:00"), "2026-11-29T10:00:00.123456789Z")
        XCTAssertEqual(NotesSyncEngine.canonicalCreationDate("2026-11-29T12:00:00.000Z"), "2026-11-29T12:00:00Z")
        XCTAssertNil(NotesSyncEngine.canonicalCreationDate("bad"))
        XCTAssertNil(NotesSyncEngine.canonicalCreationDate(String(repeating: "9", count: 100_000)))
    }
}
