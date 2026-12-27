import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// Synthetic F-PAIR, REC-07 busy branch only. No Notes database or Shortcut is involved.
@MainActor
final class AppleNotesBusyCancellationTests: XCTestCase {
    private enum GateError: Error { case timedOut }

    @MainActor
    private final class Recorder {
        var events: [NotesSyncProgress] = []
    }

    // Read the on-disk ledger directly while the engine owns the lock.
    private struct Ledger: Decodable {
        struct Claim: Decodable {
            let batchID: String
            let leaseEpoch: Int
            let items: [NotesSyncManifestItem]
            let selection: [NotesSyncSelectedEntry]
            let contentHash: String
        }

        struct Commit: Decodable {
            let contentHash: String
            let envelope: NotesSyncBatchEnvelope
        }

        let sessionID: String
        let leaseEpoch: Int
        let status: SyncPhase
        let cancelRequested: Bool?
        let manifest: [NotesSyncManifestItem]
        let committed: Set<String>
        let claim: Claim?
        let receipts: [String: Commit]
    }

    private func files(in root: URL) throws -> [URL: Data] {
        let enumerator = try XCTUnwrap(FileManager.default.enumerator(
            at: root, includingPropertiesForKeys: [.isRegularFileKey]))
        var result: [URL: Data] = [:]
        for case let url as URL in enumerator {
            if try url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true {
                result[url] = try Data(contentsOf: url)
            }
        }
        return result
    }

    func testCancelIsBusyDuringPairCommitAndPreservesWriterUntilAck() async throws {
        let fm = FileManager.default
        let namespace = "REC07-" + UUID().uuidString
        let root = fm.temporaryDirectory.appendingPathComponent(namespace)
        let destination = root.appendingPathComponent("Notes", isDirectory: true)
        let stateRoot = root.appendingPathComponent("State", isDirectory: true)
        let defaults = try XCTUnwrap(UserDefaults(suiteName: namespace))
        defer { defaults.removePersistentDomain(forName: namespace); try? fm.removeItem(at: root) }
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let recorder = Recorder()
        service.progressHandler = { recorder.events.append($0) }

        // Native IDs are sorted by hash. These fixed, distinct IDs reserve A first.
        let a = NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T07:00:00Z")
        let b = NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T07:01:00Z")
        let bodies = [namespace + ":PAIR-A:v1", namespace + ":PAIR-B:v1"]
        let payload = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "checkpointJSON": "",
            "manifestJSON": String(decoding: try JSONEncoder().encode([a, b]), as: UTF8.self)
        ])
        let response = try await service.prepareBatchSync(payload: String(decoding: payload, as: UTF8.self))
        let bridge = JSONDecoder()
        bridge.dateDecodingStrategy = .iso8601
        let prepared = try bridge.decode(NotesSyncBatchEnvelope.self, from: Data(response.utf8))
        XCTAssertEqual(prepared.selectedIndices, [1])
        let batchID = try XCTUnwrap(prepared.batchID)
        let selection = try XCTUnwrap(prepared.selectedEntries.first)
        XCTAssertEqual(recorder.events.map(\.status), [.exporting])

        let folder = stateRoot.appendingPathComponent(service.destinationIdentifier, isDirectory: true)
        let session = folder.appendingPathComponent("session-v2.json")
        let state = folder.appendingPathComponent("state.json")
        let entered = expectation(description: "Writer reached the synchronous Markdown normalizer")
        entered.assertForOverFulfill = true
        let release = DispatchSemaphore(value: 0)
        let writer = NotesSyncEngine(destination: destination, stateFolder: folder) { text, title, targets in
            entered.fulfill()
            guard release.wait(timeout: .now() + 30) == .success else { throw GateError.timedOut }
            return AppleNotesImport.convert(text, title: title) { address in
                guard let target = targets[address.removingPercentEncoding ?? address] else { return nil }
                return .asset(target.path, isPicture: target.isPicture)
            }
        }
        let items = try await writer.claimedItems(for: prepared)
        XCTAssertEqual(items, [a])
        let export = AppleNotesSyncEngine.ExportFile(name: selection.exportBasename + ".md",
            data: Data((a.title + "\n\n" + bodies[0]).utf8))
        let notes = try AppleNotesSyncEngine.batchNotes(prepared, items: items, files: [export])
        async let commit = writer.commitBatch(prepared, notes: notes)
        let claim: Ledger.Claim
        do {
            defer { release.signal() }
            await fulfillment(of: [entered], timeout: 10)
            let sessionBytes = try Data(contentsOf: session)
            let stateBytes = try Data(contentsOf: state)
            let targetBytes = try files(in: destination)
            XCTAssertTrue(targetBytes.isEmpty)
            let active = try JSONDecoder().decode(Ledger.self, from: sessionBytes)
            XCTAssertEqual(active.status, .committing)
            XCTAssertEqual(active.sessionID, prepared.sessionID)
            XCTAssertEqual(active.leaseEpoch, prepared.leaseEpoch)
            XCTAssertNotEqual(active.cancelRequested, true)
            XCTAssertTrue(active.committed.isEmpty && active.receipts.isEmpty)
            claim = try XCTUnwrap(active.claim)
            XCTAssertEqual(claim.batchID, batchID)
            XCTAssertEqual(claim.leaseEpoch, prepared.leaseEpoch)
            XCTAssertEqual(claim.selection, prepared.selectedEntries)
            XCTAssertEqual(claim.items, [a])
            XCTAssertFalse(claim.contentHash.isEmpty)

            do {
                _ = try await service.requestBatchCancellation(sessionID: prepared.sessionID,
                    leaseEpoch: prepared.leaseEpoch)
                XCTFail("Cancellation succeeded while the writer held the commit lock")
            } catch NotesSyncEngine.Failure.busy {
                // Only contention on the real commit lock is expected here.
            }
            XCTAssertEqual(try Data(contentsOf: session), sessionBytes)
            XCTAssertEqual(try Data(contentsOf: state), stateBytes)
            XCTAssertEqual(try files(in: destination), targetBytes)
            XCTAssertEqual(service.batchProgress?.batchID, batchID)
            XCTAssertEqual(service.batchProgress?.status, .exporting)
            XCTAssertNotEqual(service.batchProgress?.cancelRequested, true)
            XCTAssertEqual(recorder.events.map(\.status), [.exporting])
        }

        let ack = try await commit
        XCTAssertEqual(ack.status, .waitingNext)
        XCTAssertEqual(ack.sessionID, prepared.sessionID)
        XCTAssertEqual(ack.leaseEpoch, prepared.leaseEpoch)
        XCTAssertEqual(ack.batchID, batchID)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.checkpoint.receiptID, batchID)
        XCTAssertEqual(ack.receipt?.runID, batchID)
        XCTAssertEqual(ack.receipt?.created, 1)
        let saved = try JSONDecoder().decode(Ledger.self, from: Data(contentsOf: session))
        XCTAssertNil(saved.claim)
        XCTAssertEqual(saved.status, .waitingNext)
        XCTAssertNotEqual(saved.cancelRequested, true)
        XCTAssertEqual(saved.manifest, [a, b])
        XCTAssertEqual(saved.committed, [a.identity])
        XCTAssertEqual(saved.receipts.count, 1)
        let receipt = try XCTUnwrap(saved.receipts[batchID])
        XCTAssertEqual(receipt.contentHash, claim.contentHash)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        XCTAssertEqual(try encoder.encode(receipt.envelope), try encoder.encode(ack))

        let refreshed = try await service.refreshBatchProgress()
        XCTAssertEqual(refreshed?.status, .waitingNext)
        XCTAssertEqual(refreshed?.committedCount, 1)
        XCTAssertEqual(refreshed?.totalCount, 2)
        XCTAssertEqual(recorder.events.map(\.status), [.exporting, .waitingNext])
        XCTAssertTrue(recorder.events.allSatisfy { $0.cancelRequested != true })
        let imported = try JSONDecoder().decode(NotesSyncEngine.State.self, from: Data(contentsOf: state))
        XCTAssertEqual(Set(imported.entries.keys), [a.identity])
        let targets = try files(in: destination)
        XCTAssertEqual(targets.count, 1)
        let body = String(decoding: try XCTUnwrap(targets.values.first), as: UTF8.self)
        XCTAssertTrue(body.contains(bodies[0]))
        XCTAssertFalse(body.contains(bodies[1]))
    }
}
