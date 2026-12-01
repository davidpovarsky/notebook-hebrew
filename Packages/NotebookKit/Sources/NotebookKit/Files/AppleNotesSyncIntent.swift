import AppIntents
import Foundation
import NotesSyncKit

public enum AppleNotesSyncAction: String, AppEnum {
    case importFiles, importFolder, importManifest, pendingChanges, acknowledgeChanges
    case prepareSync, commitSync, continueSync, checkpointSync, syncStatus, pauseSync, resumeSync, heartbeatSync
    public static let typeDisplayRepresentation: TypeDisplayRepresentation = "Notes Sync Action"
    public static let caseDisplayRepresentations: [Self: DisplayRepresentation] = [
        .importFiles: "Import exported notes",
        .importFolder: "Import configured folder",
        .importManifest: "Import completed manifest",
        .pendingChanges: "Get changes for Apple Notes",
        .acknowledgeChanges: "Confirm completed changes",
        .prepareSync: "Prepare next note batch",
        .commitSync: "Save note batch",
        .continueSync: "Continue after saved checkpoint",
        .checkpointSync: "Read saved note sync checkpoint",
        .syncStatus: "Get note sync progress",
        .pauseSync: "Pause note sync",
        .resumeSync: "Resume note sync",
        .heartbeatSync: "Update note sync progress"
    ]
}

/// The sync service bridge stays in NotebookKit; the discoverable intent lives in the application target.
public enum AppleNotesSyncBridge {
    private static func exported(_ files: [IntentFile]?) throws -> [AppleNotesSyncEngine.ExportFile] {
        guard let files, files.count <= 10_000 else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass the exported Markdown files to this action."))
        }
        var result: [AppleNotesSyncEngine.ExportFile] = []
        var total = 0
        for file in files {
            let data = file.data
            total += data.count
            guard total <= 128 * 1024 * 1024 else { throw NotesSyncBatchError.invalidBatch }
            result.append(.init(name: file.filename, data: data))
        }
        return result
    }

    @MainActor
    public static func perform(action: AppleNotesSyncAction, files: [IntentFile]?, payload: String?) async throws -> String {
        let service = AppleNotesSyncService.shared
        let value: String
        switch action {
        case .importFiles:
            value = try await service.synchronize(AppleNotesSyncEngine.snapshot(files: exported(files)))
        case .importFolder:
            try await service.synchronizeExports()
            value = service.status
        case .importManifest:
            guard let payload, let data = payload.data(using: .utf8), data.count <= 128 * 1024 * 1024 else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass a completed JSON manifest to this action."))
            }
            value = try await service.synchronize(JSONDecoder().decode(AppleNotesSyncEngine.Snapshot.self, from: data))
        case .pendingChanges:
            let changes = service.syncDirection == "importOnly" ? [] : try await service.claimPending()
            let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
            let envelope = changes.map { change in
                ["id": change.id, "kind": change.kind.rawValue, "sourceNoteID": change.sourceNoteID ?? "",
                 "title": change.title, "markdown": change.markdown, "marker": change.marker]
            }
            value = String(decoding: try encoder.encode(envelope), as: UTF8.self)
        case .acknowledgeChanges:
            guard let payload, let data = payload.data(using: .utf8), data.count <= 64 * 1024 else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass a JSON array of completed change IDs."))
            }
            let ids = try JSONDecoder().decode([String].self, from: data)
            guard ids.count <= 100 else { throw NotesSyncBatchError.invalidBatch }
            try await service.acknowledge(ids)
            value = "{\"acknowledged\":\(ids.count)}"
        case .prepareSync:
            guard let payload else { throw NotesSyncBatchError.invalidManifest }
            value = try await service.prepareBatchSync(payload: payload)
        case .commitSync:
            guard let payload else { throw NotesSyncBatchError.invalidBatch }
            value = try await service.commitBatchSync(payload: payload, files: exported(files))
        case .continueSync:
            guard let payload else { throw NotesSyncBatchError.invalidCheckpoint }
            value = try await service.continueBatchSync(payload: payload)
        case .checkpointSync:
            value = try await service.batchCheckpointJSON()
        case .syncStatus:
            value = try await service.batchStatusJSON()
        case .pauseSync:
            try await service.pauseBatchSync()
            value = try await service.batchStatusJSON()
        case .resumeSync:
            guard let payload else { throw NotesSyncBatchError.unknownSession }
            value = try await service.resumeBatchSyncJSON(payload: payload)
        case .heartbeatSync:
            guard let payload else { throw NotesSyncBatchError.invalidBatch }
            value = try await service.heartbeatBatchSync(payload: payload)
        }
        return value
    }
}
