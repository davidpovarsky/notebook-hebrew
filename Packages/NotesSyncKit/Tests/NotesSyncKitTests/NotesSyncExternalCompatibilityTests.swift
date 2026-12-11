import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncExternalCompatibilityTests: XCTestCase {
    /// A receipt fixture only; it does not implement or qualify a production native authority.
    private actor Destination: NotesSyncExternalDestination {
        nonisolated let binding = NotesSyncExternalBinding(
            providerID: "compatibility-fixture", accountID: "account", workspaceID: "workspace",
            spaceID: "space", sourceNamespace: "apple-library")
        nonisolated let capabilities = NotesSyncExternalCapabilities(
            atomicSourceBinding: true, durableIdempotentRecovery: true, compareAndSwap: true,
            preservesOpaqueContent: true, maximumAcknowledgement: .verifiedReadback,
            maximumAssetBytes: 4 * 1024 * 1024, maximumBatchBytes: 128 * 1024 * 1024)
        nonisolated let sessionGeneration = "fixture-generation"
        private var commits = 0
        private var recoveries = 0
        private var receipts: [String: NotesSyncExternalReceipt] = [:]

        func validateSession() async throws {}
        func commit(_ mutation: NotesSyncExternalMutation) async throws -> NotesSyncExternalReceipt {
            commits += 1
            let operation = mutation.operation
            if let saved = receipts[operation.operationID] {
                guard saved.payloadHash == (try operation.payloadHash) else {
                    throw NotesSyncBatchError.changedReplay
                }
                return saved
            }
            let receipt = NotesSyncExternalReceipt(
                operationID: operation.operationID, payloadHash: try operation.payloadHash,
                binding: operation.binding, acknowledgement: .verifiedReadback,
                documents: operation.items.map { item in
                    .init(sourceID: item.sourceID, sourceHash: item.sourceHash,
                          reference: .init(documentID: "document-" + item.sourceID,
                                           nativeObjectID: "native-" + item.sourceID,
                                           revision: "revision-1", projectionID: "projection-" + item.sourceID),
                          outcome: .created)
                })
            receipts[operation.operationID] = receipt
            return receipt
        }
        func recover(_ operation: NotesSyncExternalOperation) async throws -> NotesSyncExternalRecovery {
            recoveries += 1
            guard let saved = receipts[operation.operationID] else { return .notCommitted }
            guard saved.payloadHash == (try operation.payloadHash) else {
                throw NotesSyncBatchError.changedReplay
            }
            return .committed(saved)
        }
        func counts() -> (commits: Int, recoveries: Int) { (commits, recoveries) }
    }

    private func fixture() throws -> (URL, NotesSyncEngine, Destination) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-external-compatibility-" + UUID().uuidString)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        let destination = Destination()
        return (root, try NotesSyncEngine(externalDestination: destination.binding, stateFolder: root), destination)
    }

    private func bytes<T: Encodable>(_ value: T) throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(value)
    }

    func testExternalCaptureFormatSurvivesColdACKReplayAndRejectsTampering() async throws {
        let formats: [String?] = [nil, "webarchive-v1"]
        for format in formats {
            let (root, engine, destination) = try fixture()
            let item = NotesSyncManifestItem(sourceID: "מקור/e\u{301}/opaque", title: "הערה",
                folder: "תורה", createdAt: "2026-12-01T06:00:00Z")
            let prepared = try await engine.prepareBatch(.init(manifest: [item], captureFormat: format))
            XCTAssertEqual(prepared.captureFormat, format)
            let notes = try await engine.claimedItems(for: prepared).map {
                NotesSyncEngine.Note(id: $0.identity, title: $0.title, folder: $0.folder,
                    markdown: "# שָׁלוֹם\nOriginal rich capture", assets: [], legacyCreatedAt: $0.createdAt)
            }
            let ledgerURL = root.appendingPathComponent("session-v2.json")
            let pending = try Data(contentsOf: ledgerURL)
            var changed = prepared
            changed.captureFormat = format == nil ? "webarchive-v1" : nil
            do {
                _ = try await engine.commitExternalBatch(changed, notes: notes, using: destination)
                XCTFail("A changed capture format reached a fresh external write")
            } catch NotesSyncBatchError.invalidBatch {}
            XCTAssertEqual(try Data(contentsOf: ledgerURL), pending)
            let before = await destination.counts()
            XCTAssertEqual(before.commits, 0)

            let ack = try await engine.commitExternalBatch(prepared, notes: notes, using: destination)
            XCTAssertEqual(ack.captureFormat, format)
            XCTAssertEqual(ack.checkpoint.cursor, 1)
            let durable = try Data(contentsOf: ledgerURL)
            let reopened = try NotesSyncEngine(externalDestination: destination.binding, stateFolder: root)
            let replay = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination)
            let recovered = try await reopened.recoverExternalBatch(prepared, using: destination)
            XCTAssertEqual(try bytes(replay), try bytes(ack))
            XCTAssertEqual(try bytes(recovered), try bytes(ack))

            do {
                _ = try await reopened.commitExternalBatch(changed, notes: notes, using: destination)
                XCTFail("A changed capture format received the durable external ACK")
            } catch NotesSyncBatchError.changedReplay {}
            do {
                _ = try await reopened.recoverExternalBatch(changed, using: destination)
                XCTFail("Read-only recovery accepted a changed capture format")
            } catch NotesSyncBatchError.changedReplay {}
            XCTAssertEqual(try Data(contentsOf: ledgerURL), durable)
            let after = await destination.counts()
            XCTAssertEqual(after.commits, 1)
            XCTAssertEqual(after.recoveries, 0, "The durable ACK was replayed locally without native I/O")
        }
    }

    func testExternalStateRetainsCurrentOutboxUndoAndClaimGenerationGuards() async throws {
        let (root, engine, destination) = try fixture()
        let undone = UUID().uuidString
        let retained = UUID().uuidString
        for id in [undone, retained] {
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "QA", markdown: "Body", requestID: id)
        }
        try await engine.withdrawPendingChange(undone)
        let reopened = try NotesSyncEngine(externalDestination: destination.binding, stateFolder: root)
        do {
            _ = try await reopened.enqueue(kind: .create, sourceNoteID: nil, title: "QA", markdown: "Body", requestID: undone)
            XCTFail("An external state folder lost its withdrawal tombstone")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        let first = try await reopened.claimPendingChanges()
        XCTAssertEqual(first.map(\.id), [retained])
        let snapshot = try await reopened.pendingChangeSnapshot()
        let oldClaim = try XCTUnwrap(snapshot.claim)
        XCTAssertTrue(snapshot.undoableIDs.isEmpty)
        try await reopened.resumeInterruptedSend(expectedClaim: oldClaim)
        let second = try await reopened.claimPendingChanges()
        XCTAssertEqual(second.map(\.marker), first.map(\.marker))
        let stateURL = root.appendingPathComponent("state.json")
        let state = try Data(contentsOf: stateURL)
        do {
            try await reopened.resumeInterruptedSend(expectedClaim: oldClaim)
            XCTFail("A stale external confirmation retired a newer claim")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        do {
            try await reopened.withdrawPendingChange(retained)
            XCTFail("A dispatched external operation became undoable")
        } catch NotesSyncEngine.Failure.invalid(_) {}
        XCTAssertEqual(try Data(contentsOf: stateURL), state)
        let final = try await reopened.pendingChangeSnapshot()
        XCTAssertNotNil(final.claim)
        XCTAssertEqual(final.changes.map(\.id), [retained])
        XCTAssertTrue(final.undoableIDs.isEmpty)
    }
}
