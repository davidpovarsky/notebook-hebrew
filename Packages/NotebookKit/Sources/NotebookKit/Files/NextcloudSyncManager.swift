import Foundation
import Observation
import Security

/// Connection secrets stay on this device, outside defaults, manifests and the synchronized folder.
enum NextcloudPasswordStore {
    private static let service = (Bundle.main.bundleIdentifier ?? "Notebook") + ".nextcloud"

    static func password(for id: UUID) throws -> String {
        var query = base(id)
        query[kSecReturnData as String] = true
        query[kSecMatchLimit as String] = kSecMatchLimitOne
        var result: CFTypeRef?
        let status = SecItemCopyMatching(query as CFDictionary, &result)
        guard status == errSecSuccess, let data = result as? Data, let password = String(data: data, encoding: .utf8) else {
            throw NextcloudError.missingPassword
        }
        return password
    }

    static func save(_ password: String, for id: UUID) throws {
        let query = base(id)
        let attributes: [String: Any] = [kSecValueData as String: Data(password.utf8),
                                       kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly]
        let updated = SecItemUpdate(query as CFDictionary, attributes as CFDictionary)
        if updated == errSecItemNotFound {
            guard SecItemAdd(query.merging(attributes, uniquingKeysWith: { _, new in new }) as CFDictionary, nil) == errSecSuccess else { throw NextcloudError.missingPassword }
        } else if updated != errSecSuccess { throw NextcloudError.missingPassword }
    }

    static func remove(_ id: UUID) { SecItemDelete(base(id) as CFDictionary) }

    private static func base(_ id: UUID) -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service, kSecAttrAccount as String: id.uuidString]
    }
}

@MainActor @Observable
final class NextcloudSyncManager {
    static let shared = NextcloudSyncManager()
    private(set) var connection: NextcloudConnection?
    private(set) var isRunning = false
    private(set) var lastSync: Date?
    private(set) var summary = ""
    private(set) var error: String?
    private(set) var conflicts: [NextcloudConflict] = []
    @ObservationIgnored private let engine = NextcloudSyncEngine()
    @ObservationIgnored private var lastAttempt: Date?
    @ObservationIgnored private let defaults: UserDefaults
    private static let settingsKey = "nextcloudConnection.v1"

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        if let data = defaults.data(forKey: Self.settingsKey) { connection = try? JSONDecoder().decode(NextcloudConnection.self, from: data) }
        if let connection { conflicts = ((try? NextcloudSyncEngine.load(Self.stateURL(connection)))?.files.values.compactMap(\.conflict) ?? []).sorted { $0.path < $1.path } }
    }

    static func localFolder(_ connection: NextcloudConnection) -> URL {
        let label = (try? WebDAVPath.components(connection.folder))?.last
        return FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("Nextcloud", isDirectory: true)
            .appendingPathComponent(connection.id.uuidString, isDirectory: true)
            .appendingPathComponent(label ?? "Nextcloud", isDirectory: true)
    }

    private static func stateURL(_ connection: NextcloudConnection) -> URL {
        FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("Notebook/NextcloudSync", isDirectory: true)
            .appendingPathComponent(connection.id.uuidString + ".json")
    }

    func password(typed: String, server: String, account: String) throws -> String {
        if !typed.isEmpty { return typed }
        guard let connection, connection.server == server, connection.account == account else { throw NextcloudError.missingPassword }
        return try NextcloudPasswordStore.password(for: connection.id)
    }

    func connect(server: String, account: String, folder: String, password: String, workspace: Workspace) async throws {
        guard !isRunning else { throw NextcloudError.busy }
        isRunning = true
        defer { isRunning = false }
        var next = NextcloudConnection(server: server.trimmingCharacters(in: .whitespacesAndNewlines),
                                       account: account.trimmingCharacters(in: .whitespacesAndNewlines), folder: folder)
        next.folder = try WebDAVPath.components(folder).joined(separator: "/")
        if let current = connection, current.server == next.server, current.account == next.account, current.folder == next.folder { next = current }
        let client = try WebDAVClient(connection: next, password: password)
        _ = try await client.list("")
        let local = Self.localFolder(next)
        try FileManager.default.createDirectory(at: local, withIntermediateDirectories: true)
        try NextcloudPasswordStore.save(password, for: next.id)
        let old = connection
        defaults.set(try JSONEncoder().encode(next), forKey: Self.settingsKey)
        connection = next
        if let old, old.id != next.id { NextcloudPasswordStore.remove(old.id) }
        conflicts = ((try? NextcloudSyncEngine.load(Self.stateURL(next)))?.files.values.compactMap(\.conflict) ?? []).sorted { $0.path < $1.path }
        if old?.id != next.id { lastSync = nil; lastAttempt = nil }
        error = nil
        summary = String(localized: "Connected. Synchronize to bring this folder into Notebook.", bundle: .module)
        if workspace.location(containing: local) == nil { workspace.addLocation(local) }
    }

    func setSyncOnOpen(_ enabled: Bool) {
        guard var connection else { return }
        connection.syncOnOpen = enabled
        self.connection = connection
        if let data = try? JSONEncoder().encode(connection) { defaults.set(data, forKey: Self.settingsKey) }
    }

    func disconnect() {
        guard !isRunning, let connection else { return }
        NextcloudPasswordStore.remove(connection.id)
        defaults.removeObject(forKey: Self.settingsKey)
        self.connection = nil
        conflicts = []
        error = nil
        lastAttempt = nil
        summary = String(localized: "Disconnected. Downloaded files remain on this device.", bundle: .module)
    }

    func synchronize(workspace: Workspace, automatic: Bool = false) async {
        guard let connection, !isRunning else { return }
        if automatic {
            guard connection.syncOnOpen, lastAttempt.map({ Date().timeIntervalSince($0) >= 60 }) ?? true else { return }
        }
        isRunning = true
        lastAttempt = .now
        error = nil
        defer {
            isRunning = false
            if let saved = try? NextcloudSyncEngine.load(Self.stateURL(connection)) {
                conflicts = saved.files.values.compactMap(\.conflict).sorted { $0.path < $1.path }
            }
            // Interrupted runs may already have imported files and checkpointed conflicts.
            workspace.refresh(thoroughly: true)
        }
        do {
            let client = try WebDAVClient(connection: connection, password: NextcloudPasswordStore.password(for: connection.id))
            let folder = Self.localFolder(connection)
            await NoteDocument.save(atOrInside: folder)
            if workspace.location(containing: folder) == nil { workspace.addLocation(folder) }
            let result = try await engine.synchronize(remote: client, localRoot: folder, stateURL: Self.stateURL(connection))
            conflicts = result.conflicts
            lastSync = .now
            summary = String(localized: "Downloaded: \(result.downloaded). Uploaded: \(result.uploaded). Unchanged: \(result.unchanged).", bundle: .module)
            if result.missing > 0 { summary += " " + String(localized: "\(result.missing) items are missing on one side. No files were deleted or recreated.", bundle: .module) }
        } catch is CancellationError {
            summary = String(localized: "Synchronization paused. Completed files are saved; try again to continue.", bundle: .module)
        } catch { self.error = error.localizedDescription }
    }

    func resolve(_ conflict: NextcloudConflict, keeping resolution: NextcloudSyncEngine.Resolution, workspace: Workspace) async {
        guard let connection, !isRunning else { return }
        isRunning = true
        error = nil
        defer { isRunning = false; workspace.refresh(thoroughly: true) }
        do {
            let client = try WebDAVClient(connection: connection, password: NextcloudPasswordStore.password(for: connection.id))
            let folder = Self.localFolder(connection)
            await NoteDocument.save(atOrInside: folder)
            try await engine.resolve(conflict, keeping: resolution, remote: client, localRoot: folder, stateURL: Self.stateURL(connection))
            conflicts.removeAll { $0.id == conflict.id }
            summary = String(localized: "Conflict resolved. Recovery copies remain beside the note.", bundle: .module)
        } catch { self.error = error.localizedDescription }
    }
}
