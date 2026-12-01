import Foundation
import NotebookCapture
import NotesSyncKit
import XCTest
@testable import NotebookKit

@MainActor
final class AppleNotesSyncCancellationTests: XCTestCase {
    private final class Recorder {
        var progress: [NotesSyncProgress] = []
    }

    private func decode<T: Decodable>(_ value: String, as type: T.Type) throws -> T {
        let decoder = JSONDecoder(); decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(type, from: Data(value.utf8))
    }

    func testReplayedAckKeepsItsBytesWhilePresentationUsesCurrentCancelledOrRestartedLedger() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-cancel-host-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), stateRoot = root.appendingPathComponent("State")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-cancel-host-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot,
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let manifest = [
            NotesSyncManifestItem(sourceID: "cancel-first", title: "First", createdAt: "2026-12-01T07:00:00Z"),
            NotesSyncManifestItem(sourceID: "cancel-second", title: "Second", createdAt: "2026-12-01T07:01:00Z")
        ]
        let payload = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self),
            "checkpointJSON": ""
        ], options: [.sortedKeys])
        let preparedJSON = try await service.prepareBatchSync(payload: String(decoding: payload, as: UTF8.self))
        let prepared = try decode(preparedJSON, as: NotesSyncBatchEnvelope.self)
        let selected = try XCTUnwrap(prepared.selectedEntries.first)
        let files = [AppleNotesSyncEngine.ExportFile(name: selected.exportBasename + ".md",
            data: Data((manifest[selected.index - 1].title + "\n\nSynthetic retained body").utf8))]
        let originalJSON = try await service.commitBatchSync(payload: preparedJSON, files: files)
        let original = try decode(originalJSON, as: NotesSyncBatchEnvelope.self)
        XCTAssertEqual(original.status, .waitingNext)
        let outgoingID = UUID().uuidString
        try await service.enqueue(kind: .create, id: nil, title: "Uncertain send", markdown: "Retain this text", requestID: outgoingID)
        let claimed = try await service.claimPending()
        XCTAssertEqual(claimed.map(\.id), [outgoingID])
        let enumerator = try XCTUnwrap(fm.enumerator(at: stateRoot, includingPropertiesForKeys: [.isRegularFileKey]))
        let stateFiles = enumerator.compactMap { $0 as? URL }.filter { $0.lastPathComponent == "state.json" }
        XCTAssertEqual(stateFiles.count, 1)
        let stateFile = try XCTUnwrap(stateFiles.first)
        let stateBefore = try Data(contentsOf: stateFile)

        let cancelled = try await service.requestBatchCancellation(sessionID: original.sessionID, leaseEpoch: original.leaseEpoch)
        let recorder = Recorder()
        service.progressHandler = { recorder.progress.append($0) }
        let cancelledReplay = try await service.commitBatchSync(payload: preparedJSON, files: files)
        XCTAssertEqual(cancelledReplay, originalJSON, "The stored ACK must remain immutable")
        XCTAssertFalse(recorder.progress.isEmpty)
        XCTAssertTrue(recorder.progress.allSatisfy { $0.status == .cancelled && $0.leaseEpoch == cancelled.leaseEpoch && !$0.canResume })
        XCTAssertEqual(service.batchProgress?.status, .cancelled)

        let restarted = try await service.restartCancelledBatch(sessionID: cancelled.sessionID,
            leaseEpoch: cancelled.leaseEpoch, confirmedRestart: true)
        recorder.progress.removeAll()
        let restartedReplay = try await service.commitBatchSync(payload: preparedJSON, files: files)
        XCTAssertEqual(restartedReplay, originalJSON)
        XCTAssertFalse(recorder.progress.isEmpty)
        XCTAssertTrue(recorder.progress.allSatisfy {
            $0.status == .waitingNext && $0.leaseEpoch == restarted.leaseEpoch && $0.committedCount == 1 && $0.canResume
        })
        do {
            _ = try await service.continueBatchSync(payload: originalJSON)
            XCTFail("The old ACK must not authorize another run after restart")
        } catch NotesSyncBatchError.staleLease {}
        let pending = try await service.pending()
        let reclaimed = try await service.claimPending()
        XCTAssertEqual(pending.map(\.id), [outgoingID]); XCTAssertTrue(reclaimed.isEmpty)
        XCTAssertEqual(try Data(contentsOf: stateFile), stateBefore, "Cancellation and ACK replay cannot release an uncertain outgoing claim")

        // Installed ActivityKit content predating the optional flag must still decode.
        let view = NotesSyncViewState(sessionID: restarted.sessionID, batchID: nil, leaseEpoch: restarted.leaseEpoch,
            phase: restarted.status.rawValue, committedCount: restarted.committedCount, totalCount: restarted.totalCount,
            batchNumber: restarted.batchNumber, updatedAt: restarted.updatedAt, canResume: true, errorCode: nil,
            cancelRequested: false)
        var legacy = try XCTUnwrap(JSONSerialization.jsonObject(with: JSONEncoder().encode(view)) as? [String: Any])
        legacy.removeValue(forKey: "cancelRequested")
        let decoded = try JSONDecoder().decode(NotesSyncViewState.self, from: JSONSerialization.data(withJSONObject: legacy))
        XCTAssertNil(decoded.cancelRequested); XCTAssertTrue(decoded.canResume)
        var waiting = decoded; waiting.cancelRequested = true; waiting.canResume = false
        XCTAssertTrue(waiting.isWriting)
        XCTAssertTrue(waiting.shouldPublishActivity(comparedTo: decoded, lastPublishedAt: restarted.updatedAt,
                                                    now: restarted.updatedAt.addingTimeInterval(1)))
    }
}
