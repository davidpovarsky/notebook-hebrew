import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// REC-07, synthetic F-PAIR. Cancel an active export before the SDK takes its commit lock.
@MainActor
final class AppleNotesPendingCancellationTests: XCTestCase {
    private struct Ledger: Decodable {
        struct Claim: Decodable, Equatable {
            let batchID: String
            let leaseEpoch: Int
            let items: [NotesSyncManifestItem]
            let selection: [NotesSyncSelectedEntry]
            let createdAt: Date
            let contentHash: String?
        }

        struct Commit: Decodable {
            let envelope: NotesSyncBatchEnvelope
        }

        let sessionID: String
        let leaseEpoch: Int
        let status: SyncPhase
        let cancelRequested: Bool?
        let claim: Claim?
        let committed: Set<String>
        let receipts: [String: Commit]
        let lastReceiptID: String?
    }

    @MainActor
    private final class Recorder {
        var requested = false
        var events: [NotesSyncProgress] = []
        var continuations = 0
    }

    private static func files(in destination: URL) throws -> [URL: Data] {
        let entries = try XCTUnwrap(FileManager.default.enumerator(
            at: destination, includingPropertiesForKeys: [.isRegularFileKey]))
        var files: [URL: Data] = [:]
        for case let url as URL in entries {
            if try url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true {
                files[url] = try Data(contentsOf: url)
            }
        }
        return files
    }

    // The bridge serializes dates at ISO-8601 precision, the ledger retains subsecond values.
    private static func bridgeBytes(_ envelope: NotesSyncBatchEnvelope) throws -> Data {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(envelope)
    }

    func testActivePairCancelFinishesSecondClaimAndFencesFirstAck() async throws {
        let fm = FileManager.default
        let suite = "REC07-pending-" + UUID().uuidString
        let root = fm.temporaryDirectory.appendingPathComponent(suite)
        let destination = root.appendingPathComponent("Notes", isDirectory: true)
        let stateRoot = root.appendingPathComponent("State", isDirectory: true)
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let folder = stateRoot.appendingPathComponent(service.destinationIdentifier, isDirectory: true)
        let session = folder.appendingPathComponent("session-v2.json")
        let state = folder.appendingPathComponent("state.json")
        let a = NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T07:00:00Z")
        let b = NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T07:01:00Z")
        let bodyA = suite + ":PAIR-A:v1"
        let bodyB = suite + ":PAIR-B:v1"
        let manifest = String(decoding: try JSONEncoder().encode([a, b]), as: UTF8.self)
        func prepare(_ checkpoint: String) async throws -> String {
            let data = try JSONSerialization.data(withJSONObject: [
                "schemaVersion": 2, "manifestJSON": manifest, "checkpointJSON": checkpoint
            ])
            return try await service.prepareBatchSync(payload: String(decoding: data, as: UTF8.self))
        }
        func decode(_ json: String) throws -> NotesSyncBatchEnvelope {
            let decoder = JSONDecoder()
            decoder.dateDecodingStrategy = .iso8601
            return try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(json.utf8))
        }
        func export(_ envelope: NotesSyncBatchEnvelope, title: String, body: String) throws -> AppleNotesSyncEngine.ExportFile {
            let selected = try XCTUnwrap(envelope.selectedEntries.first)
            return .init(name: selected.exportBasename + ".md", data: Data((title + "\n\n" + body).utf8))
        }

        let firstJSON = try await prepare("")
        let first = try decode(firstJSON)
        XCTAssertEqual(first.selectedIndices, [1])
        let idA = try XCTUnwrap(first.batchID)
        let ackAJSON = try await service.commitBatchSync(payload: firstJSON,
            files: [try export(first, title: a.title, body: bodyA)])
        let ackA = try decode(ackAJSON)
        XCTAssertEqual(ackA.status, .waitingNext)
        XCTAssertEqual(ackA.checkpoint.cursor, 1)
        XCTAssertEqual(ackA.checkpoint.receiptID, idA)
        XCTAssertEqual(ackA.receipt?.runID, idA)
        let filesA = try Self.files(in: destination)
        XCTAssertEqual(filesA.count, 1)
        let textA = String(decoding: try XCTUnwrap(filesA.values.first), as: UTF8.self)
        XCTAssertTrue(textA.contains(bodyA))
        XCTAssertFalse(textA.contains(bodyB))

        let secondJSON = try await prepare(ackA.checkpoint.canonicalJSON())
        let second = try decode(secondJSON)
        let idB = try XCTUnwrap(second.batchID)
        XCTAssertNotEqual(idA, idB)
        XCTAssertEqual(second.sessionID, ackA.sessionID)
        XCTAssertGreaterThan(second.leaseEpoch, ackA.leaseEpoch)
        XCTAssertEqual(second.selectedIndices, [2])
        XCTAssertEqual(second.checkpoint.cursor, 1)
        XCTAssertEqual(second.checkpoint.receiptID, idA)
        let reserved = try JSONDecoder().decode(Ledger.self, from: Data(contentsOf: session))
        let claim = try XCTUnwrap(reserved.claim)
        XCTAssertEqual(claim.batchID, idB)
        XCTAssertEqual(claim.leaseEpoch, second.leaseEpoch)
        XCTAssertEqual(claim.items, [b])
        XCTAssertEqual(claim.selection, second.selectedEntries)
        XCTAssertNotEqual(reserved.cancelRequested, true)
        let stateA = try Data(contentsOf: state)

        let recorder = Recorder()
        service.continuationHandler = { _ in recorder.continuations += 1 }
        service.progressHandler = { [weak service] event in
            recorder.events.append(event)
            guard event.status == .committing, event.batchID == idB, !recorder.requested else { return }
            // Cancellation publishes its own progress synchronously within this awaited callback.
            recorder.requested = true
            do {
                let service = try XCTUnwrap(service)
                let pending = try await service.requestBatchCancellation(sessionID: second.sessionID,
                    leaseEpoch: second.leaseEpoch)
                XCTAssertEqual(pending.cancelRequested, true)
                XCTAssertEqual(pending.batchID, idB)
                XCTAssertEqual(pending.leaseEpoch, second.leaseEpoch)
                XCTAssertEqual(pending.committedCount, 1)
                XCTAssertFalse(pending.canResume)
                let checkpoint = try await service.batchCheckpointJSON()
                XCTAssertEqual(checkpoint, try second.checkpoint.canonicalJSON())
                let saved = try JSONDecoder().decode(Ledger.self, from: Data(contentsOf: session))
                XCTAssertEqual(saved.sessionID, second.sessionID)
                XCTAssertEqual(saved.leaseEpoch, second.leaseEpoch)
                XCTAssertEqual(saved.status, .exporting)
                XCTAssertEqual(saved.claim, claim)
                XCTAssertEqual(saved.cancelRequested, true)
                XCTAssertEqual(saved.committed, [a.identity])
                XCTAssertEqual(saved.lastReceiptID, idA)
                XCTAssertEqual(saved.receipts.count, 1)
                XCTAssertEqual(try Self.bridgeBytes(XCTUnwrap(saved.receipts[idA]).envelope), Data(ackAJSON.utf8))
                XCTAssertEqual(try Data(contentsOf: state), stateA)
                XCTAssertEqual(try Self.files(in: destination), filesA)
            } catch {
                XCTFail("Active-claim cancellation or pending readback failed: \(error)")
            }
        }
        defer { service.progressHandler = nil; service.continuationHandler = nil }
        let ackBJSON = try await service.commitBatchSync(payload: secondJSON,
            files: [try export(second, title: b.title, body: bodyB)])
        let ackB = try decode(ackBJSON)
        XCTAssertTrue(recorder.requested)
        XCTAssertEqual(recorder.events.map(\.status), [.committing, .exporting, .cancelled])
        XCTAssertEqual(recorder.events.filter { $0.cancelRequested == true }.count, 1)
        XCTAssertTrue(recorder.events.allSatisfy { !$0.canResume })
        XCTAssertEqual(ackB.sessionID, second.sessionID)
        XCTAssertEqual(ackB.leaseEpoch, second.leaseEpoch)
        XCTAssertEqual(ackB.batchID, idB)
        XCTAssertFalse(ackB.progress.canResume)
        XCTAssertEqual(ackB.status, .cancelled)
        XCTAssertEqual(ackB.nextAction, "wait")
        XCTAssertEqual(ackB.checkpoint.cursor, 2)
        XCTAssertEqual(ackB.checkpoint.receiptID, idB)
        XCTAssertEqual(ackB.receipt?.runID, idB)
        XCTAssertEqual(ackB.receipt?.created, 1)
        let terminal = try Data(contentsOf: session)
        let saved = try JSONDecoder().decode(Ledger.self, from: terminal)
        XCTAssertNil(saved.claim)
        XCTAssertNotEqual(saved.cancelRequested, true)
        XCTAssertEqual(saved.status, .cancelled)
        XCTAssertEqual(saved.sessionID, second.sessionID)
        XCTAssertEqual(saved.leaseEpoch, second.leaseEpoch)
        XCTAssertEqual(saved.committed, [a.identity, b.identity])
        XCTAssertEqual(saved.lastReceiptID, idB)
        XCTAssertEqual(saved.receipts.count, 2)
        XCTAssertEqual(try Self.bridgeBytes(XCTUnwrap(saved.receipts[idA]).envelope), Data(ackAJSON.utf8))
        XCTAssertEqual(try Self.bridgeBytes(XCTUnwrap(saved.receipts[idB]).envelope), Data(ackBJSON.utf8))
        let stateAB = try Data(contentsOf: state)
        let imported = try JSONDecoder().decode(NotesSyncEngine.State.self, from: stateAB)
        XCTAssertEqual(Set(imported.entries.keys), [a.identity, b.identity])
        let filesAB = try Self.files(in: destination)
        XCTAssertEqual(filesAB.count, 2)
        for (url, data) in filesA { XCTAssertEqual(filesAB[url], data) }
        let added = try XCTUnwrap(filesAB.first { filesA[$0.key] == nil })
        let textB = String(decoding: added.value, as: UTF8.self)
        XCTAssertTrue(textB.contains(bodyB))
        XCTAssertFalse(textB.contains(bodyA))

        do {
            _ = try await service.continueBatchSync(payload: ackAJSON)
            XCTFail("The first ACK must not restart the cancelled session")
        } catch NotesSyncBatchError.staleLease {}
        XCTAssertEqual(recorder.continuations, 0)
        XCTAssertEqual(recorder.events.count, 3)
        XCTAssertEqual(service.batchProgress?.status, .cancelled)
        XCTAssertEqual(service.batchProgress?.canResume, false)
        XCTAssertEqual(service.batchProgress?.committedCount, 2)
        let checkpoint = try await service.batchCheckpointJSON()
        XCTAssertEqual(checkpoint, try ackB.checkpoint.canonicalJSON())
        XCTAssertEqual(try Data(contentsOf: session), terminal)
        XCTAssertEqual(try Data(contentsOf: state), stateAB)
        XCTAssertEqual(try Self.files(in: destination), filesAB)
    }
}
