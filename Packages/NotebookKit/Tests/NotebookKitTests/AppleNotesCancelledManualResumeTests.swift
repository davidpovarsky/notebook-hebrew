#if os(macOS)
import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// REC-06, macOS Settings' manual route. No UI, Shortcut or external Notes store.
@MainActor
final class AppleNotesCancelledManualResumeTests: XCTestCase {
    private struct Ledger: Decodable {
        struct Commit: Decodable { let envelope: NotesSyncBatchEnvelope }
        struct Claim: Decodable { let batchID: String }
        let sessionID, manifestRevision: String
        let manifest: [NotesSyncManifestItem]
        let leaseEpoch: Int
        let status: SyncPhase
        let claim: Claim?
        let cancelRequested: Bool?
        let committed: [String]
        let deferred: [String: String]
        let receipts: [String: Commit]
        let lastReceiptID: String?
    }

    // OutboundClaim hides the generation. Require a concrete UUID on disk as well as claim equality.
    private struct Fence: Decodable { let outboxClaimGeneration: UUID }

    func testOrdinaryResumeWithCurrentCancelledLeaseIsBlocked() async throws {
        let fm = FileManager.default
        let namespace = "REC06-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: namespace))
        let root = fm.temporaryDirectory.appendingPathComponent(namespace, isDirectory: true)
        try fm.createDirectory(at: root, withIntermediateDirectories: false)
        defer {
            defaults.removePersistentDomain(forName: namespace)
            try? fm.removeItem(at: root)
        }
        let notes = root.appendingPathComponent("Notes", isDirectory: true)
        let stateRoot = root.appendingPathComponent("State", isDirectory: true)
        try fm.createDirectory(at: notes, withIntermediateDirectories: false)
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot, managedRoot: notes,
                                            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(notes)
        service.batchSize = 1
        XCTAssertTrue(service.isSyncEnabled)
        XCTAssertEqual(service.syncDirection, "both")
        let destination = service.destinationIdentifier
        let folder = stateRoot.appendingPathComponent(destination)
        let sessionFile = folder.appendingPathComponent("session-v2.json")
        let stateFile = folder.appendingPathComponent("state.json")

        let a = NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T07:00:00Z")
        let b = NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T07:01:00Z")
        func body(_ item: NotesSyncManifestItem, _ index: Int) -> String {
            """
            \(item.title)

            Token: \(namespace):\(item.title):v1
            עברית: בדיקת סנכרון \(index).
            English: Notebook sync fixture \(index).
            Mixed: סעיף \(index) / item \(index); 12:34.
            - item A
            - פריט ב
            https://example.invalid/\(namespace)/\(index)
            """
        }
        let sources = [body(a, 1), body(b, 2)]
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        let bridgeDecoder = JSONDecoder()
        bridgeDecoder.dateDecodingStrategy = .iso8601
        let request = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "manifestJSON": String(decoding: try encoder.encode([a, b]), as: UTF8.self),
            "checkpointJSON": ""
        ])
        let wire = try await service.prepareBatchSync(payload: String(decoding: request, as: UTF8.self))
        let prepared = try bridgeDecoder.decode(NotesSyncBatchEnvelope.self, from: Data(wire.utf8))
        XCTAssertEqual(prepared.nextAction, "export")
        XCTAssertEqual(prepared.checkpoint.cursor, 0)
        guard prepared.selectedIndices == [1], prepared.selectedEntries.map(\.index) == [1],
              let first = prepared.selectedEntries.first else { return XCTFail("Expected only PAIR-A") }
        let file = AppleNotesSyncEngine.ExportFile(name: first.exportBasename + ".md",
                                                   data: Data(sources[first.index - 1].utf8))
        let response = try await service.commitBatchSync(payload: wire, files: [file])
        let ack = try bridgeDecoder.decode(NotesSyncBatchEnvelope.self, from: Data(response.utf8))
        let receiptID = try XCTUnwrap(ack.batchID)
        XCTAssertEqual(ack.sessionID, prepared.sessionID)
        XCTAssertEqual(receiptID, prepared.batchID)
        XCTAssertEqual(ack.receipt?.runID, receiptID)
        XCTAssertEqual(ack.receipt?.created, 1)
        XCTAssertEqual(ack.checkpoint.receiptID, receiptID)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.status, .waitingNext)
        XCTAssertTrue(ack.progress.canResume)

        let operationID = UUID().uuidString
        try await service.enqueue(kind: .create, id: nil, title: "REC06", markdown: namespace, requestID: operationID)
        let claimed = try await service.claimPending()
        XCTAssertEqual(claimed.map(\.id), [operationID])
        let operation = try XCTUnwrap(claimed.first)
        XCTAssertEqual(operation.kind, .create)
        XCTAssertEqual(operation.title, "REC06")
        XCTAssertEqual(operation.markdown, namespace)
        XCTAssertNil(operation.sourceNoteID)
        XCTAssertEqual(operation.marker, "[notebook-sync:" + operationID + "]")
        let before = try await service.pendingChangeSnapshot()
        let claim = try XCTUnwrap(before.claim)
        let revision = service.outboxRevision
        let state = try Data(contentsOf: stateFile)
        let generation = try JSONDecoder().decode(Fence.self, from: state).outboxClaimGeneration
        let stored = try JSONDecoder().decode(NotesSyncEngine.State.self, from: state)
        XCTAssertEqual(stored.outboxLeaseIDs, [operationID])
        XCTAssertEqual(try encoder.encode(stored.outbox), try encoder.encode(claimed))
        XCTAssertTrue(stored.acknowledged.isEmpty)
        XCTAssertEqual(Array(stored.entries.keys), [a.identity])
        let expectedA = AppleNotesImport.convert(sources[0], title: a.title) { _ in nil }
        XCTAssertTrue(expectedA.contains(namespace + ":PAIR-A:v1"))
        XCTAssertFalse(expectedA.contains(namespace + ":PAIR-B:v1"))
        func inventory() throws -> [String: Data] {
            var files = [String: Data]()
            for path in try fm.subpathsOfDirectory(atPath: notes.path) {
                let url = notes.appendingPathComponent(path)
                let info = try url.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey])
                guard info.isSymbolicLink != true else { throw CocoaError(.fileReadUnknown) }
                if info.isRegularFile == true { files[path] = try Data(contentsOf: url) }
            }
            return files
        }
        let files = try inventory()
        XCTAssertEqual(Array(files.values), [Data(expectedA.utf8)])

        func verifyPreservation() async throws {
            let pending = try await service.pendingChangeSnapshot()
            XCTAssertEqual(pending.claim, claim)
            XCTAssertTrue(pending.undoableIDs.isEmpty)
            XCTAssertEqual(try encoder.encode(pending.changes), try encoder.encode(claimed))
            XCTAssertEqual(service.outboxRevision, revision)
            XCTAssertEqual(service.destinationIdentifier, destination)
            let current = try Data(contentsOf: stateFile)
            XCTAssertEqual(current, state)
            XCTAssertEqual(try JSONDecoder().decode(Fence.self, from: current).outboxClaimGeneration, generation)
            XCTAssertEqual(try inventory(), files)
        }

        try await verifyPreservation()
        let cancelled = try await service.requestBatchCancellation(sessionID: ack.sessionID, leaseEpoch: ack.leaseEpoch)
        XCTAssertEqual(cancelled.sessionID, ack.sessionID)
        XCTAssertEqual(cancelled.leaseEpoch, ack.leaseEpoch + 1)
        XCTAssertEqual(cancelled.status, .cancelled)
        XCTAssertNil(cancelled.batchID)
        XCTAssertFalse(cancelled.canResume)
        XCTAssertNotEqual(cancelled.cancelRequested, true)
        XCTAssertEqual(cancelled.committedCount, 1)
        XCTAssertEqual(cancelled.totalCount, 2)
        var expected = ack.checkpoint
        expected.leaseEpoch += 1
        let checkpoint = try await service.batchCheckpointJSON()
        XCTAssertEqual(checkpoint, try expected.canonicalJSON())
        let snapshot = try Data(contentsOf: sessionFile)
        let ledger = try JSONDecoder().decode(Ledger.self, from: snapshot)
        XCTAssertEqual(ledger.sessionID, cancelled.sessionID)
        XCTAssertEqual(ledger.leaseEpoch, cancelled.leaseEpoch)
        XCTAssertEqual(ledger.status, .cancelled)
        XCTAssertNil(ledger.claim)
        XCTAssertNotEqual(ledger.cancelRequested, true)
        XCTAssertEqual(ledger.manifestRevision, ack.manifestRevision)
        XCTAssertEqual(ledger.manifest, [a, b])
        XCTAssertEqual(ledger.committed, [a.identity])
        XCTAssertTrue(ledger.deferred.isEmpty)
        XCTAssertEqual(ledger.lastReceiptID, receiptID)
        XCTAssertEqual(Array(ledger.receipts.keys), [receiptID])
        let receipt = try XCTUnwrap(ledger.receipts[receiptID])
        let bridgeEncoder = JSONEncoder()
        bridgeEncoder.outputFormatting = [.sortedKeys]
        bridgeEncoder.dateEncodingStrategy = .iso8601
        XCTAssertEqual(try bridgeEncoder.encode(receipt.envelope), Data(response.utf8))
        try await verifyPreservation()
        let presentation = try encoder.encode(cancelled)
        XCTAssertEqual(try encoder.encode(XCTUnwrap(service.batchProgress)), presentation)

        // Observe only this action. A stale lease would fail earlier with .staleLease.
        service.progressHandler = { _ in XCTFail("Blocked Resume published progress") }
        service.continuationHandler = { _ in XCTFail("Blocked Resume scheduled continuation") }
        do {
            _ = try await service.manualResumeURL(sessionID: cancelled.sessionID, leaseEpoch: cancelled.leaseEpoch)
            XCTFail("Cancelled session produced a Shortcut URL")
        } catch NotesSyncBatchError.blocked {
            // The current lease reached the cancellation guard.
        }
        XCTAssertEqual(try encoder.encode(XCTUnwrap(service.batchProgress)), presentation)
        XCTAssertEqual(try Data(contentsOf: sessionFile), snapshot)
        let after = try await service.batchCheckpointJSON()
        XCTAssertEqual(after, checkpoint)
        try await verifyPreservation()
    }
}
#endif
