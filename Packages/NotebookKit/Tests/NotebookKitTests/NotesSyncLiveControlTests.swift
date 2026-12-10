import Foundation
import NotebookCapture
import NotesSyncKit
import XCTest
@testable import NotebookKit

@MainActor
final class NotesSyncLiveControlTests: XCTestCase {
    func testFencedHostPausePublishesPendingPauseThenActualCommittedCount() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-live-controls-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-live-controls-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        service.batchSize = 1
        let manifest = [
            NotesSyncManifestItem(sourceID: "live-first", title: "First", createdAt: "2026-12-10T10:01:00Z"),
            NotesSyncManifestItem(sourceID: "live-second", title: "Second", createdAt: "2026-12-10T10:02:00Z")
        ]
        let input = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self),
            "checkpointJSON": ""
        ])
        let preparedJSON = try await service.prepareBatchSync(payload: String(decoding: input, as: UTF8.self))
        let decoder = JSONDecoder(); decoder.dateDecodingStrategy = .iso8601
        let prepared = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(preparedJSON.utf8))
        do {
            _ = try await service.pauseBatchSync(sessionID: UUID().uuidString, leaseEpoch: prepared.leaseEpoch)
            XCTFail("A foreign Live Activity paused this host")
        } catch NotesSyncBatchError.unknownSession {}
        let requested = try await service.pauseBatchSync(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        XCTAssertEqual(requested.pauseRequested, true)
        XCTAssertEqual(service.batchProgress?.pauseRequested, true)
        XCTAssertEqual(requested.committedCount, 0)
        XCTAssertEqual(requested.batchID, prepared.batchID)

        let selected = try XCTUnwrap(prepared.selectedEntries.first)
        let file = AppleNotesSyncEngine.ExportFile(name: selected.exportBasename + ".md",
            data: Data((manifest[selected.index - 1].title + "\n\nSynthetic body").utf8))
        let ackJSON = try await service.commitBatchSync(payload: preparedJSON, files: [file])
        let ack = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(ackJSON.utf8))
        XCTAssertEqual(ack.status, .paused)
        XCTAssertEqual(service.batchProgress?.committedCount, 1)
        XCTAssertTrue(service.batchProgress?.canResume == true)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
    }

    func testLiveControlStateUsesRealPhaseAndPublishesPauseImmediately() throws {
        let now = Date(timeIntervalSince1970: 1_000)
        var state = NotesSyncViewState(sessionID: UUID().uuidString, batchID: UUID().uuidString,
            leaseEpoch: 3, phase: "exporting", committedCount: 100, totalCount: 201, batchNumber: 2,
            updatedAt: now, canResume: false, errorCode: nil)
        XCTAssertTrue(state.canPause); XCTAssertTrue(state.canCancel)
        let previous = state
        state.pauseRequested = true
        XCTAssertFalse(state.canPause); XCTAssertTrue(state.canCancel)
        XCTAssertEqual(state.committedCount, 100)
        XCTAssertTrue(state.shouldPublishActivity(comparedTo: previous, lastPublishedAt: now, now: now))
        state.phase = "paused"; state.canResume = true
        XCTAssertFalse(state.canPause); XCTAssertTrue(state.canCancel)
        state.cancelRequested = true
        XCTAssertFalse(state.canPause); XCTAssertFalse(state.canCancel)
        state.cancelRequested = nil; state.pauseRequested = nil
        for phase in ["idle", "completed", "cancelled", "unknown"] {
            state.phase = phase
            XCTAssertFalse(state.canPause, phase); XCTAssertFalse(state.canCancel, phase)
        }
        let data = try JSONEncoder().encode(previous)
        let legacy = try JSONDecoder().decode(NotesSyncViewState.self, from: data)
        XCTAssertNil(legacy.pauseRequested)
        XCTAssertEqual(legacy.committedCount, 100)
        XCTAssertTrue(legacy.canPause)
    }

    #if os(iOS)
    @MainActor private final class IntentRecorder {
        var received: [(String, Int)] = []
    }

    func testLivePauseIntentForwardsExactFenceAndPropagatesFailure() async throws {
        let old = PauseNotesSyncIntent.pause
        defer { PauseNotesSyncIntent.pause = old }
        PauseNotesSyncIntent.pause = nil
        do {
            _ = try await PauseNotesSyncIntent(sessionID: "old-session", leaseEpoch: 4).perform()
            XCTFail("A missing app handler must not report success")
        } catch NotesSyncResumeError.openNotebook {}
        let recorder = IntentRecorder()
        PauseNotesSyncIntent.pause = { id, epoch in
            recorder.received.append((id, epoch))
            throw NotesSyncBatchError.staleLease
        }
        do {
            _ = try await PauseNotesSyncIntent(sessionID: "exact-session", leaseEpoch: 7).perform()
            XCTFail("A rejected fence must not report success")
        } catch NotesSyncBatchError.staleLease {}
        XCTAssertEqual(recorder.received.count, 1)
        XCTAssertEqual(recorder.received.first?.0, "exact-session"); XCTAssertEqual(recorder.received.first?.1, 7)
    }

    func testLiveCancelIntentOnlyForwardsRequestWithExactFence() async throws {
        let old = CancelNotesSyncIntent.cancel
        defer { CancelNotesSyncIntent.cancel = old }
        let recorder = IntentRecorder()
        CancelNotesSyncIntent.cancel = { id, epoch in recorder.received.append((id, epoch)) }
        _ = try await CancelNotesSyncIntent(sessionID: "exact-session", leaseEpoch: 9).perform()
        XCTAssertEqual(recorder.received.count, 1)
        XCTAssertEqual(recorder.received.first?.0, "exact-session"); XCTAssertEqual(recorder.received.first?.1, 9)
        CancelNotesSyncIntent.cancel = nil
        do {
            _ = try await CancelNotesSyncIntent(sessionID: "exact-session", leaseEpoch: 9).perform()
            XCTFail("A missing app handler must not report success")
        } catch NotesSyncResumeError.openNotebook {}
    }
    #endif
}
