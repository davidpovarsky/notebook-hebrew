#if DEBUG && os(iOS)
import ActivityKit
import Foundation
import NotebookCapture

/// Synthetic, explicitly opted-in UI fixtures exercise the real service and durable ledger.
/// No personal Notes data or production-only state injection is used.
@MainActor
enum DebugNotesSyncFixture {
    /// Reads the actual OS activity and content. No synthesized activity state or timestamp is introduced.
    static func activityStatus() throws -> String {
        guard UserDefaults.standard.bool(forKey: "NotebookSyncQAFixture") else {
            throw CocoaError(.fileReadNoPermission)
        }
        let formatter = ISO8601DateFormatter()
        let activities: [[String: Any]] = Activity<NotesSyncActivityAttributes>.activities.map { activity in
            let content = activity.content
            let state = content.state
            return ["id": activity.id, "sessionID": activity.attributes.sessionID,
                    "activityState": String(describing: activity.activityState),
                    "phase": state.phase, "committedCount": state.committedCount,
                    "totalCount": state.totalCount as Any? ?? NSNull(), "batchNumber": state.batchNumber,
                    "leaseEpoch": state.leaseEpoch, "canResume": state.canResume,
                    "canPause": state.canPause, "canCancel": state.canCancel,
                    "pauseRequested": state.pauseRequested as Any? ?? NSNull(),
                    "cancelRequested": state.cancelRequested as Any? ?? NSNull(),
                    "updatedAt": formatter.string(from: state.updatedAt),
                    "staleDate": content.staleDate.map { formatter.string(from: $0) } as Any? ?? NSNull()]
        }
        let presentation = NotesSyncPresentation.shared
        let result: [String: Any] = ["observedAt": formatter.string(from: Date()),
            "activitiesEnabledBySystem": ActivityAuthorizationInfo().areActivitiesEnabled,
            "activitiesEnabledInApp": presentation.liveActivityEnabled,
            "infoPlistSupport": Bundle.main.object(forInfoDictionaryKey: "NSSupportsLiveActivities") as? Bool ?? false,
            "publisherErrorCode": presentation.activityErrorCode as Any? ?? NSNull(),
            "publisherMessage": presentation.activityMessage as Any? ?? NSNull(),
            "activityCount": activities.count, "activities": activities]
        return String(decoding: try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys]), as: UTF8.self)
    }

    static func make(_ requestedPhase: String) async throws -> String {
        guard UserDefaults.standard.bool(forKey: "NotebookSyncQAFixture") else {
            throw CocoaError(.fileReadNoPermission)
        }
        let service = AppleNotesSyncService.shared
        if service.destinationName.hasPrefix("Notebook Sync QA"),
           let old = try? await service.refreshBatchProgress() {
            _ = try? await service.recoverInterruptedBatch(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch,
                                                          confirmedPreviousRunEnded: true)
        }
        let destination = FileManager.default.temporaryDirectory
            .appendingPathComponent("Notebook Sync QA " + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        try service.chooseDestination(destination)
        service.batchSize = 100
        let total = requestedPhase == "completed" ? 1 : 201
        let formatter = ISO8601DateFormatter()
        let manifest = (0..<total).map { index -> [String: String] in
            ["sourceID": "notebook-native-qa-\(index)",
             "title": "Synthetic QA \(index)", "folder": "Synthetic Notes",
             "createdAt": formatter.string(from: Date(timeIntervalSince1970: 1_700_000_000 + Double(index))),
             "modifiedAt": "2026-11-29T00:00:00Z"]
        }
        var request: [String: Any] = ["schemaVersion": 2, "manifest": manifest]
        func json(_ object: Any) throws -> String {
            String(decoding: try JSONSerialization.data(withJSONObject: object, options: [.sortedKeys]), as: UTF8.self)
        }
        let prepared = try await service.prepareBatchSync(payload: json(request))
        let envelope = try JSONSerialization.jsonObject(with: Data(prepared.utf8)) as! [String: Any]
        let selected = envelope["selectedEntries"] as! [[String: Any]]
        let files = selected.map { entry -> AppleNotesSyncEngine.ExportFile in
            let basename = entry["exportBasename"] as! String
            return .init(name: basename + ".md", data: Data("# Synthetic fixture\n\nNo personal note content.\n".utf8))
        }
        let acknowledged = try await service.commitBatchSync(payload: prepared, files: files)
        if requestedPhase == "paused" {
            try await service.pauseBatchSync()
        } else if requestedPhase == "running" {
            let receipt = try JSONSerialization.jsonObject(with: Data(acknowledged.utf8)) as! [String: Any]
            request["checkpoint"] = receipt["checkpoint"]
            _ = try await service.prepareBatchSync(payload: json(request))
        }
        return try await service.batchStatusJSON()
    }
}
#endif
