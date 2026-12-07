import Foundation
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
}
