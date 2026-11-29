import Foundation
import Observation
import SwiftUI
import UniformTypeIdentifiers

enum ANSyncText {
    static func text(_ key: String) -> String {
        String(localized: String.LocalizationValue(key), bundle: .module)
    }
}

/// Configuration belongs to the app, not the user's Markdown library. Each selected destination has its own
/// checkpoint and journal in Application Support; external folders are reopened only through saved bookmarks.
@MainActor
@Observable
public final class AppleNotesSyncService {
    public static let shared = AppleNotesSyncService()
    private static let key = "AppleNotesSync.configuration.v1"

    private struct Configuration: Codable {
        var identifier = UUID().uuidString
        var destinationBookmark: Data?
        var sourceBookmark: Data?
        var destinationName = ""
        var sourceName = ""
        var automatically = false
        var lastSync: Date?
    }

    private var configuration: Configuration
    public private(set) var isRunning = false
    public private(set) var status = ""
    public private(set) var lastError: String?
    private var lastAttempt = Date.distantPast

    private init() {
        configuration = UserDefaults.standard.data(forKey: Self.key)
            .flatMap { try? JSONDecoder().decode(Configuration.self, from: $0) } ?? Configuration()
    }

    public var destinationName: String { configuration.destinationName }
    public var sourceName: String { configuration.sourceName }
    public var hasDestination: Bool { configuration.destinationBookmark != nil }
    public var hasSource: Bool { configuration.sourceBookmark != nil }
    public var lastSync: Date? { configuration.lastSync }
    public var automatically: Bool {
        get { configuration.automatically }
        set { configuration.automatically = newValue; save() }
    }

    private func save() {
        if let data = try? JSONEncoder().encode(configuration) { UserDefaults.standard.set(data, forKey: Self.key) }
    }

    private static var createOptions: URL.BookmarkCreationOptions {
        #if os(macOS)
        [.withSecurityScope]
        #else
        []
        #endif
    }

    private static var resolveOptions: URL.BookmarkResolutionOptions {
        #if os(macOS)
        [.withSecurityScope]
        #else
        []
        #endif
    }

    public func chooseDestination(_ url: URL) throws {
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        guard (try url.resourceValues(forKeys: [.isDirectoryKey])).isDirectory == true else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose a folder for imported notes."))
        }
        let bookmark = try url.bookmarkData(options: Self.createOptions, includingResourceValuesForKeys: nil, relativeTo: nil)
        // Re-selecting the same folder to renew access must not throw away its existing mappings.
        let old = try? resolveDestination()
        if old?.url.standardizedFileURL != url.standardizedFileURL { configuration.identifier = UUID().uuidString }
        old?.stop()
        configuration.destinationBookmark = bookmark
        configuration.destinationName = url.lastPathComponent
        save()
    }

    public func chooseSource(_ url: URL) throws {
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        guard (try url.resourceValues(forKeys: [.isDirectoryKey])).isDirectory == true else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose the folder containing the Notes export."))
        }
        configuration.sourceBookmark = try url.bookmarkData(options: Self.createOptions, includingResourceValuesForKeys: nil, relativeTo: nil)
        configuration.sourceName = url.lastPathComponent
        save()
    }

    private struct Access {
        var url: URL
        var started: Bool
        func stop() { if started { url.stopAccessingSecurityScopedResource() } }
    }

    private func resolve(_ bookmark: Data) throws -> (Access, Data?) {
        var stale = false
        let url = try URL(resolvingBookmarkData: bookmark, options: Self.resolveOptions, bookmarkDataIsStale: &stale)
        let access = Access(url: url, started: url.startAccessingSecurityScopedResource())
        do {
            let renewed = stale ? try url.bookmarkData(options: Self.createOptions, includingResourceValuesForKeys: nil, relativeTo: nil) : nil
            return (access, renewed)
        } catch { access.stop(); throw error }
    }

    private func resolveDestination() throws -> Access {
        guard let bookmark = configuration.destinationBookmark else { throw AppleNotesSyncEngine.Failure.missingSetup }
        let (access, fresh) = try resolve(bookmark)
        if let fresh { configuration.destinationBookmark = fresh; save() }
        return access
    }

    private func engine(for url: URL) throws -> AppleNotesSyncEngine {
        let support = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
        return AppleNotesSyncEngine(destination: url, stateFolder: support
            .appendingPathComponent("AppleNotesSync", isDirectory: true).appendingPathComponent(configuration.identifier, isDirectory: true))
    }

    func synchronize(_ snapshot: AppleNotesSyncEngine.Snapshot) async throws -> String {
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        isRunning = true; lastError = nil
        defer { isRunning = false }
        do {
            let access = try resolveDestination(); defer { access.stop() }
            await NoteDocument.save(atOrInside: access.url)
            let receipt = try await engine(for: access.url).apply(snapshot)
            configuration.lastSync = Date(); save()
            status = summary(receipt)
            NotificationCenter.default.post(name: .appleNotesSyncDidChange, object: nil)
            let encoder = JSONEncoder(); encoder.dateEncodingStrategy = .iso8601
            return String(decoding: try encoder.encode(receipt), as: UTF8.self)
        } catch { lastError = error.localizedDescription; throw error }
    }

    public func synchronizeExports() async throws {
        guard let bookmark = configuration.sourceBookmark else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose an export folder, or run the Notes shortcut."))
        }
        let (source, fresh) = try resolve(bookmark); defer { source.stop() }
        if let fresh { configuration.sourceBookmark = fresh; save() }
        let destination = try resolveDestination(); defer { destination.stop() }
        let sourcePath = source.url.resolvingSymlinksInPath().path
        let destinationPath = destination.url.resolvingSymlinksInPath().path
        guard sourcePath != destinationPath, !destinationPath.hasPrefix(sourcePath + "/"),
              !sourcePath.hasPrefix(destinationPath + "/") else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose separate export and destination folders."))
        }
        let sourceURL = source.url
        let snapshot = try await Task.detached(priority: .utility) {
            try AppleNotesSyncExports.read(sourceURL)
        }.value
        _ = try await synchronize(snapshot)
    }

    public func synchronizeOnActivation() async {
        guard automatically, hasSource, !isRunning, Date().timeIntervalSince(lastAttempt) >= 20 else { return }
        lastAttempt = Date()
        do { try await synchronizeExports() }
        catch { lastError = error.localizedDescription }
    }

    func pending() async throws -> [AppleNotesSyncEngine.Outbound] {
        let access = try resolveDestination(); defer { access.stop() }
        return try await engine(for: access.url).pendingChanges()
    }

    func claimPending() async throws -> [AppleNotesSyncEngine.Outbound] {
        let access = try resolveDestination(); defer { access.stop() }
        return try await engine(for: access.url).claimPendingChanges()
    }

    func acknowledge(_ ids: [String]) async throws {
        let access = try resolveDestination(); defer { access.stop() }
        try await engine(for: access.url).acknowledge(ids)
    }

    func enqueue(kind: AppleNotesSyncEngine.Outbound.Kind, id: String?, title: String, markdown: String, requestID: String) async throws {
        let access = try resolveDestination(); defer { access.stop() }
        _ = try await engine(for: access.url).enqueue(kind: kind, sourceNoteID: id, title: title, markdown: markdown, requestID: requestID)
    }

    func sourceID(for localURL: URL) async throws -> String? {
        let access = try resolveDestination(); defer { access.stop() }
        return try await engine(for: access.url).sourceID(for: localURL)
    }

    private func summary(_ receipt: AppleNotesSyncEngine.Receipt) -> String {
        let counts = [
            (ANSyncText.text("New"), receipt.created),
            (ANSyncText.text("Updated"), receipt.updated),
            (ANSyncText.text("Renamed"), receipt.renamed),
            (ANSyncText.text("Unchanged"), receipt.unchanged),
            (ANSyncText.text("Conflicts kept"), receipt.conflicts),
            (ANSyncText.text("Missing locally"), receipt.missingLocally),
            (ANSyncText.text("Missing from export"), receipt.missingFromSource)
        ]
        return counts.filter { $0.1 > 0 }.map { "\($0.0): \($0.1)" }.joined(separator: " · ")
    }
}

extension Notification.Name {
    static let appleNotesSyncDidChange = Notification.Name("NotebookAppleNotesSyncDidChange")
}

/// The existing importer owns rich Markdown conversion, attachments and internal links. The sync layer adds
/// identity/checkpoints after normalizing an export in a temporary staging folder, never by writing into the source.
enum AppleNotesSyncExports {
    private static func fingerprint(_ folder: URL) throws -> [String: String] {
        guard let enumerator = FileManager.default.enumerator(at: folder, includingPropertiesForKeys: [.isRegularFileKey, .isSymbolicLinkKey, .fileSizeKey, .contentModificationDateKey], options: []) else {
            throw CocoaError(.fileReadUnknown)
        }
        var result: [String: String] = [:]
        var size = 0
        for case let file as URL in enumerator {
            let values = try file.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey, .fileSizeKey, .contentModificationDateKey])
            if values.isSymbolicLink == true { enumerator.skipDescendants(); continue }
            if values.isRegularFile == true {
                size += values.fileSize ?? 0
                guard size <= 128 * 1024 * 1024, result.count < 50_000 else {
                    throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The export is too large. Export one Notes folder at a time."))
                }
                result[file.path] = "\(values.fileSize ?? 0):\(values.contentModificationDate?.timeIntervalSince1970 ?? 0)"
            }
        }
        return result
    }

    static func read(_ source: URL) throws -> AppleNotesSyncEngine.Snapshot {
        let before = try fingerprint(source)
        let staging = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-notes-sync-" + UUID().uuidString)
        try FileManager.default.createDirectory(at: staging, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: staging) }
        let imported = AppleNotesImport.run([source], into: staging)
        guard imported.problems.isEmpty else {
            throw AppleNotesSyncEngine.Failure.invalid(imported.problems.prefix(6).joined(separator: "\n"))
        }
        guard try fingerprint(source) == before else { throw AppleNotesSyncEngine.Failure.incomplete }
        guard let enumerator = FileManager.default.enumerator(at: staging, includingPropertiesForKeys: [.isRegularFileKey], options: []) else {
            throw CocoaError(.fileReadUnknown)
        }
        let root = staging.resolvingSymlinksInPath().standardizedFileURL
        let rootComponents = root.pathComponents
        var files: [AppleNotesSyncEngine.ExportFile] = []
        for case let file as URL in enumerator {
            if (try file.resourceValues(forKeys: [.isRegularFileKey])).isRegularFile == true {
                let canonical = file.resolvingSymlinksInPath().standardizedFileURL
                let components = canonical.pathComponents
                guard components.count > rootComponents.count,
                      Array(components.prefix(rootComponents.count)) == rootComponents else {
                    throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
                }
                let relative = components.dropFirst(rootComponents.count).joined(separator: "/")
                files.append(.init(name: relative, data: try Data(contentsOf: canonical)))
            }
        }
        var snapshot = try AppleNotesSyncEngine.snapshot(files: files)
        // A legacy folder may still contain files from an earlier export. It cannot authoritatively report deletions.
        snapshot.completeInventory = false
        return snapshot
    }
}

public struct AppleNotesSyncLifecycle: ViewModifier {
    let workspace: Workspace
    @Environment(\.scenePhase) private var scenePhase
    public init(workspace: Workspace) { self.workspace = workspace }

    public func body(content: Content) -> some View {
        content
            .task { await AppleNotesSyncService.shared.synchronizeOnActivation() }
            .onChange(of: scenePhase) { _, phase in
                if phase == .active {
                    workspace.saveAll()
                    Task { await AppleNotesSyncService.shared.synchronizeOnActivation() }
                }
            }
            .onReceive(NotificationCenter.default.publisher(for: .appleNotesSyncDidChange)) { _ in workspace.refresh(thoroughly: true) }
    }
}
