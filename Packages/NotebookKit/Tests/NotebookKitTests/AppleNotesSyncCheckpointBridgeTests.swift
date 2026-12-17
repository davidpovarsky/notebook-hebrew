import Foundation
import Darwin
import NotesSyncKit
import XCTest
@testable import NotebookKit

@MainActor
final class AppleNotesSyncCheckpointBridgeTests: XCTestCase {
    private func decode<T: Decodable>(_ value: String, as type: T.Type) throws -> T {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(type, from: Data(value.utf8))
    }

    private func preparePayload(_ manifest: [NotesSyncManifestItem], checkpoint: String = "") throws -> String {
        let manifestJSON = String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self)
        let data = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "manifestJSON": manifestJSON, "checkpointJSON": checkpoint
        ], options: [.sortedKeys])
        return String(decoding: data, as: UTF8.self)
    }

    private func sessionFile(in stateRoot: URL) throws -> URL {
        let enumerator = try XCTUnwrap(FileManager.default.enumerator(
            at: stateRoot, includingPropertiesForKeys: [.isRegularFileKey]))
        let matches = enumerator.compactMap { $0 as? URL }.filter { $0.lastPathComponent == "session-v2.json" }
        XCTAssertEqual(matches.count, 1)
        return try XCTUnwrap(matches.first)
    }

    func testDurableCheckpointReopensWithoutExternalShortcutFileAndDoesNotConsumeOutbox() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-sdk-checkpoint-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), stateRoot = root.appendingPathComponent("State")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-sdk-checkpoint-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let initiallyEmpty = try await service.batchCheckpointJSON()
        XCTAssertEqual(initiallyEmpty, "")
        let manifest = [
            NotesSyncManifestItem(sourceID: "first", title: "First", createdAt: "2026-12-01T04:00:00Z"),
            NotesSyncManifestItem(sourceID: "second", title: "Second", createdAt: "2026-12-01T04:01:00Z")
        ]
        let preparedJSON = try await service.prepareBatchSync(payload: preparePayload(manifest))
        let prepared = try decode(preparedJSON, as: NotesSyncBatchEnvelope.self)
        let selected = try XCTUnwrap(prepared.selectedEntries.first)
        let reservedJSON = try await service.batchCheckpointJSON()
        let reserved = try decode(reservedJSON, as: NotesSyncCheckpoint.self)
        XCTAssertEqual(reserved.cursor, 0, "Reservation must not be reported as committed content")
        XCTAssertNil(reserved.receiptID)
        let note = manifest[selected.index - 1]
        let body = note.title + "\n\nSynthetic durable body"
        let committedJSON = try await service.commitBatchSync(payload: preparedJSON, files: [
            .init(name: selected.exportBasename + ".md", data: Data(body.utf8))
        ])
        let committed = try decode(committedJSON, as: NotesSyncBatchEnvelope.self)
        XCTAssertEqual(committed.checkpoint.cursor, 1)
        XCTAssertNotNil(committed.checkpoint.receiptID)
        XCTAssertEqual(committed.status, .waitingNext)

        let reopened = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        let readbackJSON = try await reopened.batchCheckpointJSON()
        XCTAssertEqual(try decode(readbackJSON, as: NotesSyncCheckpoint.self), committed.checkpoint)
        XCTAssertFalse(readbackJSON.contains("Synthetic durable body"))
        XCTAssertFalse(fm.fileExists(atPath: root.appendingPathComponent("checkpoint.json").path))
        let durableURL = try sessionFile(in: stateRoot)
        let sessionBytes = try Data(contentsOf: durableURL)
        let continuedJSON = try await reopened.continueBatchSync(payload: committedJSON)
        let continued = try decode(continuedJSON, as: NotesSyncProgress.self)
        XCTAssertEqual(continued.committedCount, 1)
        XCTAssertEqual(continued.sessionID, committed.sessionID)
        let replay = try await reopened.prepareBatchSync(
            payload: preparePayload(manifest, checkpoint: readbackJSON))
        let next = try decode(replay, as: NotesSyncBatchEnvelope.self)
        XCTAssertEqual(next.selectedEntries.count, 1)
        XCTAssertEqual(next.checkpoint.cursor, 1)
        XCTAssertNotEqual(next.selectedEntries.first?.index, selected.index)

        let copy = root.appendingPathComponent("Local.md")
        try "Unsent local copy".write(to: copy, atomically: true, encoding: .utf8)
        let requestID = UUID().uuidString
        try await reopened.enqueueCopy(of: copy, title: "Local", requestID: requestID)
        let before = try await reopened.pending()
        _ = try await reopened.batchCheckpointJSON()
        let after = try await reopened.pending()
        XCTAssertEqual(before.map(\.id), [requestID])
        XCTAssertEqual(after.map(\.id), before.map(\.id), "Checkpoint reads must not ACK outgoing changes")
        let nextSessionBytes = try Data(contentsOf: durableURL)
        _ = try await reopened.batchCheckpointJSON()
        XCTAssertEqual(try Data(contentsOf: durableURL), nextSessionBytes, "Reading must not rewrite the session")
        XCTAssertNotEqual(sessionBytes, nextSessionBytes, "Only the explicit next prepare reserves a new batch")
    }

    func testOldNotificationStopsWithoutChangingLedgerThenCurrentResumeCommits() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-stale-bridge-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-stale-bridge-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: state,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let manifest = [
            NotesSyncManifestItem(sourceID: "old", title: "First", createdAt: "2026-12-01T04:00:00Z"),
            NotesSyncManifestItem(sourceID: "new", title: "Second", createdAt: "2026-12-01T04:01:00Z")
        ]
        let firstJSON = try await service.prepareBatchSync(payload: preparePayload(manifest))
        let first = try decode(firstJSON, as: NotesSyncBatchEnvelope.self)
        let selected = try XCTUnwrap(first.selectedEntries.first)
        let firstACK = try await service.commitBatchSync(payload: firstJSON, files: [
            .init(name: selected.exportBasename + ".md", data: Data("Synthetic body".utf8))
        ])
        let ack = try decode(firstACK, as: NotesSyncBatchEnvelope.self)
        let old = NotesSyncTrigger(purpose: "nextBatch", sessionID: ack.sessionID,
            leaseEpoch: ack.leaseEpoch, requestID: UUID().uuidString)
        let resumed = try await service.resumeBatchSync(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        let checkpoint = try await service.batchCheckpointJSON()
        func request(_ trigger: NotesSyncTrigger) throws -> String {
            let data = try JSONSerialization.data(withJSONObject: [
                "schemaVersion": 2,
                "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self),
                "checkpointJSON": checkpoint,
                "triggerJSON": String(decoding: try JSONEncoder().encode(trigger), as: UTF8.self)
            ], options: [.sortedKeys])
            return String(decoding: data, as: UTF8.self)
        }
        let ledgerURL = try sessionFile(in: state)
        let before = try Data(contentsOf: ledgerURL)
        let noOpJSON = try await service.prepareBatchSync(payload: request(old))
        let noOp = try decode(noOpJSON, as: NotesSyncBatchEnvelope.self)
        XCTAssertEqual(noOp.nextAction, "wait")
        XCTAssertTrue(noOp.selectedEntries.isEmpty)
        XCTAssertNil(noOp.receipt)
        XCTAssertEqual(noOp.checkpoint.cursor, 1)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), before)
        let fresh = NotesSyncTrigger(purpose: "resume", sessionID: resumed.sessionID,
            leaseEpoch: resumed.leaseEpoch, requestID: UUID().uuidString)
        let nextJSON = try await service.prepareBatchSync(payload: request(fresh))
        let next = try decode(nextJSON, as: NotesSyncBatchEnvelope.self)
        let other = try XCTUnwrap(next.selectedEntries.first)
        XCTAssertNotEqual(other.index, selected.index)
        let doneJSON = try await service.commitBatchSync(payload: nextJSON, files: [
            .init(name: other.exportBasename + ".md", data: Data("Second synthetic body".utf8))
        ])
        let done = try decode(doneJSON, as: NotesSyncBatchEnvelope.self)
        XCTAssertEqual(done.status, .completed)
        XCTAssertEqual(done.checkpoint.cursor, 2)
    }

    func testDestinationScopedReadRejectsCorruptLedgerWithoutResettingIt() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-sdk-checkpoint-scope-" + UUID().uuidString)
        let a = root.appendingPathComponent("A"), b = root.appendingPathComponent("B")
        let stateRoot = root.appendingPathComponent("State")
        for url in [a, b] { try fm.createDirectory(at: url, withIntermediateDirectories: true) }
        let suite = "notes-sdk-checkpoint-scope-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(a)
        let manifest = [NotesSyncManifestItem(sourceID: "scoped", title: "Scoped",
                                             createdAt: "2026-12-01T04:00:00Z")]
        _ = try await service.prepareBatchSync(payload: preparePayload(manifest))
        let original = try await service.batchCheckpointJSON()
        XCTAssertFalse(original.isEmpty)
        try service.chooseDestination(b)
        let other = try await service.batchCheckpointJSON()
        XCTAssertEqual(other, "", "Another destination must not inherit the old checkpoint")
        try service.chooseDestination(a)
        let returned = try await service.batchCheckpointJSON()
        XCTAssertEqual(returned, original)
        let session = try sessionFile(in: stateRoot)
        let corrupt = Data("{invalid-checkpoint".utf8)
        try corrupt.write(to: session, options: .atomic)
        do {
            _ = try await service.batchCheckpointJSON()
            XCTFail("Corrupt ledger must fail explicitly instead of returning an empty checkpoint")
        } catch let error as NotesSyncBatchError {
            XCTAssertEqual(error, .invalidCheckpoint)
        }
        XCTAssertEqual(try Data(contentsOf: session), corrupt)
    }
    func testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry() async throws {
        try await withCompletedIncomingAndClaimedOutbox { service, stateFolder, destination, operationID in
            let progress = try await service.refreshBatchProgress()
            XCTAssertEqual(progress?.status, .completed)
            let protectedURLs = [stateFolder.appendingPathComponent("state.json"),
                                 stateFolder.appendingPathComponent("session-v2.json"),
                                 destination.appendingPathComponent("Incoming.md")]
            let before = try protectedURLs.map { try Data(contentsOf: $0) }
            var viewState = AppleNotesSyncOutboxPresentation()
            let fd = Darwin.open(stateFolder.appendingPathComponent("sync.lock").path, O_RDWR)
            XCTAssertGreaterThanOrEqual(fd, 0)
            guard fd >= 0 else { throw CocoaError(.fileReadNoPermission) }
            defer { flock(fd, LOCK_UN); Darwin.close(fd) }

            let first = viewState.begin(destination: service.destinationIdentifier, revision: service.outboxRevision)
            XCTAssertEqual(flock(fd, LOCK_EX | LOCK_NB), 0)
            do {
                _ = try await service.pendingChangeSnapshot()
                XCTFail("The held state lock must make the initial snapshot fail")
            } catch AppleNotesSyncEngine.Failure.busy {
                viewState.fail(first)
            }
            XCTAssertFalse(viewState.isKnown, "A failed read cannot establish that no claim exists")
            XCTAssertTrue(viewState.refreshFailed, "The view must offer a read-only retry")
            XCTAssertNil(viewState.snapshot)
            XCTAssertEqual(flock(fd, LOCK_UN), 0)

            let retry = viewState.begin(destination: service.destinationIdentifier, revision: service.outboxRevision)
            let actual = try await service.pendingChangeSnapshot()
            viewState.receive(actual, for: retry)
            let capturedClaim = try XCTUnwrap(viewState.snapshot?.claim)
            XCTAssertTrue(viewState.isKnown)
            XCTAssertFalse(viewState.refreshFailed)
            XCTAssertEqual(viewState.snapshot?.changes.map(\.id), [operationID])
            XCTAssertTrue(try XCTUnwrap(viewState.snapshot).undoableIDs.isEmpty)

            let refresh = viewState.begin(destination: service.destinationIdentifier, revision: service.outboxRevision)
            XCTAssertEqual(flock(fd, LOCK_EX | LOCK_NB), 0)
            do {
                _ = try await service.pendingChangeSnapshot()
                XCTFail("A second busy read must not erase the captured claim")
            } catch AppleNotesSyncEngine.Failure.busy {
                viewState.fail(refresh)
            }
            XCTAssertFalse(viewState.isKnown, "State-changing controls stay disabled until a fresh read")
            XCTAssertTrue(viewState.refreshFailed)
            XCTAssertEqual(viewState.snapshot?.claim, capturedClaim, "Recovery stays visible for the same destination")
            XCTAssertEqual(viewState.snapshot?.changes.map(\.id), [operationID])
            XCTAssertEqual(flock(fd, LOCK_UN), 0)

            let retried = viewState.begin(destination: service.destinationIdentifier, revision: service.outboxRevision)
            viewState.receive(try await service.pendingChangeSnapshot(), for: retried)
            XCTAssertTrue(viewState.isKnown)
            XCTAssertEqual(viewState.snapshot?.claim, capturedClaim)
            XCTAssertEqual(try protectedURLs.map { try Data(contentsOf: $0) }, before,
                           "Refresh and retry must not release, ACK, requeue, or rewrite either ledger or note")
        }
    }

    func testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions() async throws {
        try await withCompletedIncomingAndClaimedOutbox { service, _, _, _ in
            let actual = try await service.pendingChangeSnapshot()
            XCTAssertNotNil(actual.claim)
            let empty: AppleNotesSyncOutboxPresentation.Snapshot = ([], [], nil)
            let destination = service.destinationIdentifier
            var viewState = AppleNotesSyncOutboxPresentation()

            let oldRevision = viewState.begin(destination: destination, revision: 1)
            let currentRevision = viewState.begin(destination: destination, revision: 2)
            viewState.receive(actual, for: currentRevision)
            viewState.receive(empty, for: oldRevision)
            viewState.fail(oldRevision)
            XCTAssertTrue(viewState.isKnown)
            XCTAssertEqual(viewState.snapshot?.claim, actual.claim)

            let overlapOld = viewState.begin(destination: destination, revision: 2)
            let overlapNew = viewState.begin(destination: destination, revision: 2)
            viewState.receive(empty, for: overlapOld)
            viewState.fail(overlapOld)
            viewState.cancel(overlapOld)
            XCTAssertTrue(viewState.isRefreshing, "An older request with identical selection must not finish the newer read")
            XCTAssertFalse(viewState.isKnown)
            XCTAssertEqual(viewState.snapshot?.claim, actual.claim)
            viewState.receive(actual, for: overlapNew)
            XCTAssertTrue(viewState.isKnown)
            XCTAssertEqual(viewState.snapshot?.claim, actual.claim)

            let cancelled = viewState.begin(destination: destination, revision: 2)
            viewState.cancel(cancelled)
            viewState.receive(empty, for: cancelled)
            XCTAssertFalse(viewState.isKnown)
            XCTAssertEqual(viewState.snapshot?.claim, actual.claim, "Cancellation also preserves the last captured claim")

            let retry = viewState.begin(destination: destination, revision: 2)
            viewState.receive(actual, for: retry)
            let oldDestination = viewState.begin(destination: destination, revision: 3)
            let otherDestination = UUID().uuidString
            let currentDestination = viewState.begin(destination: otherDestination, revision: 0)
            XCTAssertNil(viewState.snapshot, "Never display one destination's claim for another destination")
            viewState.receive(actual, for: oldDestination)
            viewState.fail(oldDestination)
            XCTAssertFalse(viewState.isKnown)
            XCTAssertTrue(viewState.isRefreshing)
            viewState.receive(empty, for: currentDestination)
            XCTAssertTrue(viewState.isKnown, "Only the current successful read may establish no claim")
            XCTAssertNil(viewState.snapshot?.claim)
            XCTAssertEqual(viewState.destination, otherDestination)
        }
    }

    private func withCompletedIncomingAndClaimedOutbox(
        _ body: @MainActor (AppleNotesSyncService, URL, URL, String) async throws -> Void
    ) async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-outbox-presentation-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), stateRoot = root.appendingPathComponent("State")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-outbox-presentation-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        service.syncDirection = "both"
        let manifest = [NotesSyncManifestItem(sourceID: "incoming", title: "Incoming", createdAt: "2026-12-01T04:00:00Z")]
        let preparedJSON = try await service.prepareBatchSync(payload: preparePayload(manifest))
        let prepared = try decode(preparedJSON, as: NotesSyncBatchEnvelope.self)
        let selected = try XCTUnwrap(prepared.selectedEntries.first)
        let committedJSON = try await service.commitBatchSync(payload: preparedJSON, files: [
            .init(name: selected.exportBasename + ".md", data: Data("Preserved incoming body".utf8))
        ])
        XCTAssertEqual(try decode(committedJSON, as: NotesSyncBatchEnvelope.self).status, .completed)
        let operationID = UUID().uuidString
        try await service.enqueue(kind: .create, id: nil, title: "Pending", markdown: "Unsent body", requestID: operationID)
        let claimed = try await service.claimPending()
        XCTAssertEqual(claimed.map(\.id), [operationID])
        try await body(service, stateRoot.appendingPathComponent(service.destinationIdentifier), destination, operationID)
    }

}
