import AppIntents
import Foundation

public enum AppleNotesSyncAction: String, AppEnum {
    case importFiles, importFolder, importManifest, pendingChanges, acknowledgeChanges
    public static let typeDisplayRepresentation: TypeDisplayRepresentation = "Notes Sync Action"
    public static let caseDisplayRepresentations: [Self: DisplayRepresentation] = [
        .importFiles: "Import exported notes",
        .importFolder: "Import configured folder",
        .importManifest: "Import completed manifest",
        .pendingChanges: "Get changes for Apple Notes",
        .acknowledgeChanges: "Confirm completed changes"
    ]
}

/// The sync service bridge stays in NotebookKit; the discoverable intent lives in the application target.
public enum AppleNotesSyncBridge {
    @MainActor
    public static func perform(action: AppleNotesSyncAction, files: [IntentFile]?, payload: String?) async throws -> String {
        let service = AppleNotesSyncService.shared
        let value: String
        switch action {
        case .importFiles:
            guard let files else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass the exported Markdown files to this action.")) }
            let incoming = files.map { AppleNotesSyncEngine.ExportFile(name: $0.filename, data: $0.data) }
            value = try await service.synchronize(AppleNotesSyncEngine.snapshot(files: incoming))
        case .importFolder:
            try await service.synchronizeExports()
            value = service.status
        case .importManifest:
            guard let payload, let data = payload.data(using: .utf8), data.count <= 128 * 1024 * 1024 else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass a completed JSON manifest to this action."))
            }
            value = try await service.synchronize(JSONDecoder().decode(AppleNotesSyncEngine.Snapshot.self, from: data))
        case .pendingChanges:
            let changes = try await service.claimPending()
            let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
            // Explicit marker field, for retries after Notes saved a change but the shortcut did not acknowledge it.
            let envelope = changes.map { change in
                ["id": change.id, "kind": change.kind.rawValue, "sourceNoteID": change.sourceNoteID ?? "",
                 "title": change.title, "markdown": change.markdown, "marker": change.marker]
            }
            value = String(decoding: try encoder.encode(envelope), as: UTF8.self)
        case .acknowledgeChanges:
            guard let payload, let data = payload.data(using: .utf8) else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Pass a JSON array of completed change IDs."))
            }
            let ids = try JSONDecoder().decode([String].self, from: data)
            try await service.acknowledge(ids)
            value = "{\"acknowledged\":\(ids.count)}"
        }
        return value
    }
}
