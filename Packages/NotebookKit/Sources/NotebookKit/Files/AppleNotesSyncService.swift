import Foundation
import Observation
import SwiftUI
import UniformTypeIdentifiers
import NotesSyncKit

enum ANSyncText {
    static func text(_ key: String) -> String {
        String(localized: String.LocalizationValue(key), bundle: .module)
    }
}

/// Bookmarks and checkpoints belong to the app. An operation captures its connection before any await,
/// so changing settings can never bind one destination's files to another destination's checkpoint.
@MainActor
@Observable
public final class AppleNotesSyncService {
    public static let shared = AppleNotesSyncService()
    private static let key = "AppleNotesSync.configuration.v1"

    private struct Configuration: Codable {
        var identifier = UUID().uuidString
        var destinationBookmark: Data?
        var managedDestinationName: String?
        var enabled: Bool?
        var sourceBookmark: Data?
        var destinationName = ""
        var sourceName = ""
        var automatically = false
        var lastSync: Date?
        var destinationIdentifiers: [String: String]?
    }

    private struct Access {
        var url: URL
        var started: Bool
        func stop() { if started { url.stopAccessingSecurityScopedResource() } }
    }

    private struct Connection {
        var access: Access
        var engine: AppleNotesSyncEngine
        var identifier: String
    }

    private var configuration: Configuration
    @ObservationIgnored private let defaults: UserDefaults
    @ObservationIgnored private let stateRoot: URL?
    @ObservationIgnored private let managedRoot: URL
    @ObservationIgnored private let invalidConfiguration: Bool
    @ObservationIgnored private let creationOptions: URL.BookmarkCreationOptions
    @ObservationIgnored private let resolutionOptions: URL.BookmarkResolutionOptions
    @ObservationIgnored private let readMarkdown: @Sendable (URL) throws -> String
    @ObservationIgnored private let readExport: @Sendable (URL) throws -> AppleNotesSyncEngine.Snapshot
    public private(set) var isRunning = false
    public private(set) var status = ""
    public private(set) var lastError: String?
    private var lastAttempt = Date.distantPast
    public private(set) var batchProgress: NotesSyncProgress?
    private(set) var outboxRevision = 0
    @ObservationIgnored public var progressHandler: (@MainActor @Sendable (NotesSyncProgress) async -> Void)?
    @ObservationIgnored public var continuationHandler: (@MainActor @Sendable (NotesSyncProgress) async throws -> Void)?
    public var batchSize = 100 {
        didSet {
            // @Observable turns this into an accessor: assigning even the same value reenters didSet.
            let normalized = min(100, max(1, batchSize))
            if batchSize != normalized {
                batchSize = normalized
                return
            }
            defaults.set(batchSize, forKey: "AppleNotesSync.batchSize.v2")
        }
    }
    public var syncDirection = "both" {
        didSet {
            if !["both", "importOnly"].contains(syncDirection) {
                syncDirection = "both"
                return
            }
            defaults.set(syncDirection, forKey: "AppleNotesSync.direction.v2")
        }
    }

    init(defaults: UserDefaults = .standard, stateRoot: URL? = nil, managedRoot: URL? = nil,
         bookmarkCreationOptions: URL.BookmarkCreationOptions? = nil, bookmarkResolutionOptions: URL.BookmarkResolutionOptions? = nil,
         readMarkdown: @escaping @Sendable (URL) throws -> String = { try String(contentsOf: $0, encoding: .utf8) },
         readExport: @escaping @Sendable (URL) throws -> AppleNotesSyncEngine.Snapshot = { try AppleNotesSyncExports.read($0) }) {
        self.defaults = defaults
        self.stateRoot = stateRoot
        #if os(macOS)
        // Match the app-owned storage convention on Mac; keep documents separate from the sync ledger.
        let support = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        let defaultManagedRoot = support.appendingPathComponent(Bundle.main.bundleIdentifier ?? "Notebook", isDirectory: true)
            .appendingPathComponent("Imported Notes", isDirectory: true)
        #else
        let defaultManagedRoot = Workspace.onDeviceFolder
        #endif
        self.managedRoot = managedRoot ?? defaultManagedRoot
        self.creationOptions = bookmarkCreationOptions ?? Self.createOptions
        self.resolutionOptions = bookmarkResolutionOptions ?? Self.resolveOptions
        self.readMarkdown = readMarkdown
        self.readExport = readExport
        batchSize = min(100, max(1, defaults.object(forKey: "AppleNotesSync.batchSize.v2") as? Int ?? 100))
        syncDirection = defaults.string(forKey: "AppleNotesSync.direction.v2") == "importOnly" ? "importOnly" : "both"
        let stored = defaults.data(forKey: Self.key)
        let decoded = stored.flatMap { try? JSONDecoder().decode(Configuration.self, from: $0) }
        self.invalidConfiguration = defaults.object(forKey: Self.key) != nil && decoded == nil
        configuration = decoded ?? Configuration()
    }

    public var destinationIdentifier: String { configuration.identifier }
    public var destinationName: String { configuration.destinationName }
    public var sourceName: String { configuration.sourceName }
    public var hasDestination: Bool { configuration.destinationBookmark != nil || configuration.managedDestinationName != nil }
    public var isSyncEnabled: Bool { configuration.enabled ?? hasDestination }
    public var hasSource: Bool { configuration.sourceBookmark != nil }
    public var lastSync: Date? { configuration.lastSync }
    public var automatically: Bool {
        get { configuration.automatically }
        set { configuration.automatically = newValue; save() }
    }

    private func save() {
        guard !invalidConfiguration else { return }
        if let data = try? JSONEncoder().encode(configuration) { defaults.set(data, forKey: Self.key) }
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

    private static func destinationKey(_ url: URL) -> String {
        let canonical = url.resolvingSymlinksInPath().standardizedFileURL
        let caseSensitive = (try? canonical.resourceValues(forKeys: [.volumeSupportsCaseSensitiveNamesKey]))?.volumeSupportsCaseSensitiveNames ?? true
        return caseSensitive ? canonical.path : canonical.path.folding(options: .caseInsensitive, locale: nil)
    }

    private static func separate(_ source: URL, _ destination: URL) throws {
        let a = (destinationKey(source) as NSString).pathComponents
        let b = (destinationKey(destination) as NSString).pathComponents
        guard !a.starts(with: b), !b.starts(with: a) else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose separate export and destination folders."))
        }
    }

    /// An existing selection (including its journal identity) is never replaced automatically.
    /// New setups reserve a fresh app-owned folder, without adopting an unrelated existing folder.
    @discardableResult
    func ensureDestination() throws -> URL {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        if hasDestination {
            let access = try destinationAccess(configuration)
            defer { access.stop() }
            return access.url
        }
        let fm = FileManager.default
        try fm.createDirectory(at: managedRoot, withIntermediateDirectories: true)
        for index in 1...1000 {
            let name = index == 1 ? "Apple Notes" : "Apple Notes (\(index))"
            let url = managedRoot.appendingPathComponent(name, isDirectory: true)
            if fm.fileExists(atPath: url.path) { continue }
            if let source = configuration.sourceBookmark {
                let (access, _) = try resolve(source)
                defer { access.stop() }
                try Self.separate(access.url, url)
            }
            do {
                try fm.createDirectory(at: url, withIntermediateDirectories: false)
            } catch let error as CocoaError where error.code == .fileWriteFileExists {
                continue
            }
            configuration.managedDestinationName = name
            configuration.destinationName = name
            configuration.enabled = true
            var known = configuration.destinationIdentifiers ?? [:]
            known[Self.destinationKey(url)] = configuration.identifier
            configuration.destinationIdentifiers = known
            save()
            return url
        }
        throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Could not create the Apple Notes folder."))
    }

    /// Disabling is a preference, not cancellation or deletion. Do not retire a live lease or
    /// an uncertain outgoing write; the existing recovery controls must settle it first.
    public func setSyncEnabled(_ enabled: Bool) async throws {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        if enabled {
            _ = try ensureDestination()
            configuration.enabled = true
            save()
        } else {
            if hasDestination {
                try beginSync()
                defer { isRunning = false }
                let captured = try connection(configuration)
                defer { captured.access.stop() }
                if let progress = try await captured.engine.batchProgress(),
                   ![SyncPhase.idle, .completed, .cancelled].contains(progress.status) {
                    throw AppleNotesSyncEngine.Failure.busy
                }
                let outgoing = try await captured.engine.pendingChangeSnapshot()
                guard outgoing.claim == nil else { throw AppleNotesSyncEngine.Failure.busy }
            }
            configuration.enabled = false
            save()
        }
    }

    private func ensureDestinationForStart() throws {
        guard configuration.enabled != false else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Enable Apple Notes sync first."))
        }
        _ = try ensureDestination()
    }

    /// Keep the existing destination and make it available to the workspace reader.
    @discardableResult
    func showDestination(in workspace: Workspace) -> URL? {
        guard hasDestination, let access = try? destinationAccess(configuration) else { return nil }
        defer { access.stop() }
        let bookmark = configuration.managedDestinationName == nil ? configuration.destinationBookmark : nil
        if bookmark != nil { LocationStore.startAccessing(access.url) }
        workspace.start()
        if workspace.location(containing: access.url) == nil {
            workspace.addLocation(access.url, bookmark: bookmark)
        }
        return access.url
    }

    public func chooseDestination(_ url: URL) throws {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        guard (try url.resourceValues(forKeys: [.isDirectoryKey])).isDirectory == true else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose a folder for imported notes."))
        }
        if let source = configuration.sourceBookmark, let resolved = try? resolve(source) {
            defer { resolved.0.stop() }
            try Self.separate(resolved.0.url, url)
        }
        let bookmark = try url.bookmarkData(options: creationOptions, includingResourceValuesForKeys: nil, relativeTo: nil)
        var known = configuration.destinationIdentifiers ?? [:]
        if let old = try? destinationAccess(configuration) {
            known[Self.destinationKey(old.url)] = configuration.identifier
            old.stop()
        }
        let key = Self.destinationKey(url)
        let identifier = known[key] ?? UUID().uuidString
        known[key] = identifier
        if configuration.identifier != identifier { batchProgress = nil }
        configuration.identifier = identifier
        configuration.destinationIdentifiers = known
        configuration.destinationBookmark = bookmark
        configuration.managedDestinationName = nil
        configuration.enabled = true
        configuration.destinationName = url.lastPathComponent
        save()
    }

    public func chooseSource(_ url: URL) throws {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        guard (try url.resourceValues(forKeys: [.isDirectoryKey])).isDirectory == true else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose the folder containing the Notes export."))
        }
        if let destination = try? destinationAccess(configuration) {
            defer { destination.stop() }
            try Self.separate(url, destination.url)
        }
        configuration.sourceBookmark = try url.bookmarkData(options: creationOptions, includingResourceValuesForKeys: nil, relativeTo: nil)
        configuration.sourceName = url.lastPathComponent
        save()
    }

    private func resolve(_ bookmark: Data) throws -> (Access, Data?) {
        var stale = false
        let url = try URL(resolvingBookmarkData: bookmark, options: resolutionOptions, bookmarkDataIsStale: &stale)
        let access = Access(url: url, started: url.startAccessingSecurityScopedResource())
        do {
            let renewed = stale ? try url.bookmarkData(options: creationOptions, includingResourceValuesForKeys: nil, relativeTo: nil) : nil
            return (access, renewed)
        } catch { access.stop(); throw error }
    }

    private func destinationAccess(_ captured: Configuration) throws -> Access {
        if let name = captured.managedDestinationName {
            guard !name.isEmpty, name != ".", name != "..", !name.contains("/"), !name.contains("\\") else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The Apple Notes folder is unavailable."))
            }
            let url = managedRoot.appendingPathComponent(name, isDirectory: true)
            let resolved = url.resolvingSymlinksInPath().standardizedFileURL
            let expected = managedRoot.resolvingSymlinksInPath().standardizedFileURL.appendingPathComponent(name, isDirectory: true)
            guard resolved.path == expected.path,
                  (try? url.resourceValues(forKeys: [.isDirectoryKey, .isSymbolicLinkKey]))?.isDirectory == true,
                  (try? url.resourceValues(forKeys: [.isSymbolicLinkKey]))?.isSymbolicLink != true else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The Apple Notes folder is unavailable."))
            }
            return Access(url: url, started: false)
        }
        guard let bookmark = captured.destinationBookmark else { throw AppleNotesSyncEngine.Failure.missingSetup }
        let (access, fresh) = try resolve(bookmark)
        guard (try? access.url.resourceValues(forKeys: [.isDirectoryKey]))?.isDirectory == true else {
            access.stop()
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The Apple Notes folder is unavailable."))
        }
        if let fresh, configuration.identifier == captured.identifier,
           configuration.destinationBookmark == captured.destinationBookmark {
            configuration.destinationBookmark = fresh; save()
        }
        return access
    }

    private func connection(_ captured: Configuration) throws -> Connection {
        let access = try destinationAccess(captured)
        do {
            let root: URL
            if let stateRoot { root = stateRoot }
            else {
                root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
                    .appendingPathComponent("AppleNotesSync", isDirectory: true)
            }
            return Connection(access: access, engine: AppleNotesSyncEngine(destination: access.url,
                stateFolder: root.appendingPathComponent(captured.identifier, isDirectory: true)), identifier: captured.identifier)
        } catch { access.stop(); throw error }
    }

    private func beginSync() throws {
        guard !isRunning else { throw AppleNotesSyncEngine.Failure.busy }
        isRunning = true
        lastError = nil
    }

    private func apply(_ snapshot: AppleNotesSyncEngine.Snapshot, to captured: Connection) async throws -> String {
        await NoteDocument.save(atOrInside: captured.access.url)
        let receipt = try await captured.engine.apply(snapshot)
        if configuration.identifier == captured.identifier {
            configuration.lastSync = Date(); save()
            status = summary(receipt)
        }
        NotificationCenter.default.post(name: .appleNotesSyncDidChange, object: nil)
        let encoder = JSONEncoder(); encoder.dateEncodingStrategy = .iso8601
        return String(decoding: try encoder.encode(receipt), as: UTF8.self)
    }

    func synchronize(_ snapshot: AppleNotesSyncEngine.Snapshot) async throws -> String {
        try ensureDestinationForStart()
        try beginSync()
        defer { isRunning = false }
        let captured = configuration
        do {
            let destination = try connection(captured); defer { destination.access.stop() }
            return try await apply(snapshot, to: destination)
        } catch { lastError = error.localizedDescription; throw error }
    }

    public func synchronizeExports() async throws {
        guard hasSource else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose an export folder, or run the Notes shortcut.")) }
        try ensureDestinationForStart()
        try beginSync() // Includes staging, not just the final file writes.
        defer { isRunning = false }
        let captured = configuration
        do {
            guard let bookmark = captured.sourceBookmark else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose an export folder, or run the Notes shortcut."))
            }
            let (source, fresh) = try resolve(bookmark); defer { source.stop() }
            if let fresh, configuration.sourceBookmark == captured.sourceBookmark {
                configuration.sourceBookmark = fresh; save()
            }
            let destination = try connection(captured); defer { destination.access.stop() }
            try Self.separate(source.url, destination.access.url)
            let sourceURL = source.url, reader = readExport
            let snapshot = try await Task.detached(priority: .utility) { try reader(sourceURL) }.value
            _ = try await apply(snapshot, to: destination)
        } catch { lastError = error.localizedDescription; throw error }
    }

    public func synchronizeOnActivation() async {
        guard isSyncEnabled, automatically, hasSource, !isRunning, Date().timeIntervalSince(lastAttempt) >= 20 else { return }
        lastAttempt = Date()
        do { try await synchronizeExports() }
        catch { lastError = error.localizedDescription }
    }

    func pending() async throws -> [AppleNotesSyncEngine.Outbound] {
        let captured = try connection(configuration); defer { captured.access.stop() }
        return try await captured.engine.pendingChanges()
    }

    func pendingChangeSnapshot() async throws -> (changes: [AppleNotesSyncEngine.Outbound], undoableIDs: Set<String>, claim: NotesSyncEngine.OutboundClaim?) {
        let captured = try connection(configuration); defer { captured.access.stop() }
        return try await captured.engine.pendingChangeSnapshot()
    }

    func withdrawPendingChange(_ id: String, destination: String) async throws {
        guard destination == configuration.identifier else { throw NotesSyncBatchError.unknownSession }
        let captured = try connection(configuration); defer { captured.access.stop() }
        try await captured.engine.withdrawPendingChange(id)
        if configuration.identifier == captured.identifier { outboxRevision &+= 1 }
    }

    func claimPending() async throws -> [AppleNotesSyncEngine.Outbound] {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard hasDestination, isSyncEnabled, syncDirection == "both" else { return [] }
        try beginSync(); defer { isRunning = false }
        let captured = try connection(configuration); defer { captured.access.stop() }
        let changes = try await captured.engine.claimPendingChanges()
        if !changes.isEmpty, configuration.identifier == captured.identifier { outboxRevision &+= 1 }
        return changes
    }

    func resumeInterruptedSend(destination: String, claim: NotesSyncEngine.OutboundClaim) async throws {
        guard destination == configuration.identifier else { throw NotesSyncBatchError.unknownSession }
        let captured = try connection(configuration); defer { captured.access.stop() }
        try await captured.engine.resumeInterruptedSend(expectedClaim: claim)
        if configuration.identifier == captured.identifier { outboxRevision &+= 1 }
    }

    func acknowledge(_ ids: [String]) async throws {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        if !hasDestination && ids.isEmpty { return }
        let captured = try connection(configuration); defer { captured.access.stop() }
        try await captured.engine.acknowledge(ids)
        if !ids.isEmpty, configuration.identifier == captured.identifier { outboxRevision &+= 1 }
    }

    func enqueue(kind: AppleNotesSyncEngine.Outbound.Kind, id: String?, title: String, markdown: String, requestID: String) async throws {
        let captured = try connection(configuration); defer { captured.access.stop() }
        _ = try await captured.engine.enqueue(kind: kind, sourceNoteID: id, title: title, markdown: markdown, requestID: requestID)
    }

    /// Capture the destination before saving/reading the selected document. The settings picker cannot
    /// switch it during staging, and a later workspace selection cannot change the submitted title.
    func enqueueCopy(of localURL: URL, title: String, requestID: String) async throws {
        guard isSyncEnabled, syncDirection == "both" else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Enable Apple Notes sync first.")) }
        try beginSync(); defer { isRunning = false }
        do {
            let captured = try connection(configuration); defer { captured.access.stop() }
            await NoteDocument.save(atOrInside: localURL)
            let reader = readMarkdown
            let markdown = try await Task.detached(priority: .userInitiated) { try reader(localURL) }.value
            _ = try await captured.engine.enqueue(kind: .create, sourceNoteID: nil, title: title,
                                                  markdown: markdown, requestID: requestID)
            outboxRevision &+= 1
        } catch { lastError = error.localizedDescription; throw error }
    }

    /// The displayed source ID is only a UI hint. Resolve the clicked document again using the same
    /// captured destination that receives the outbox entry, never a stale selection from the view.
    func enqueueAppend(to localURL: URL, title: String, markdown: String, requestID: String) async throws {
        guard isSyncEnabled, syncDirection == "both" else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Enable Apple Notes sync first.")) }
        try beginSync(); defer { isRunning = false }
        do {
            let captured = try connection(configuration); defer { captured.access.stop() }
            guard let source = try await captured.engine.sourceID(for: localURL), source.hasPrefix("created:") else {
                throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose a note and enter text to send."))
            }
            _ = try await captured.engine.enqueue(kind: .append, sourceNoteID: source, title: title,
                                                  markdown: markdown, requestID: requestID)
            outboxRevision &+= 1
        } catch { lastError = error.localizedDescription; throw error }
    }

    func sourceID(for localURL: URL) async throws -> String? {
        let captured = try connection(configuration); defer { captured.access.stop() }
        return try await captured.engine.sourceID(for: localURL)
    }


    private static func decodeBridge<T: Decodable>(_ type: T.Type, payload: String, limit: Int) throws -> T {
        guard payload.utf8.count <= limit else { throw NotesSyncBatchError.invalidManifest }
        let decoder = JSONDecoder(); decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(type, from: Data(payload.utf8))
    }

    private static func encodeBridge<T: Encodable>(_ value: T) throws -> String {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]; encoder.dateEncodingStrategy = .iso8601
        return String(decoding: try encoder.encode(value), as: UTF8.self)
    }

    private func publish(_ progress: NotesSyncProgress?, connection: Connection) async {
        guard configuration.identifier == connection.identifier else { return }
        batchProgress = progress
        if let progress { await progressHandler?(progress) }
    }

    public func refreshBatchProgress() async throws -> NotesSyncProgress? {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard hasDestination else { batchProgress = nil; return nil }
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.batchProgress()
        await publish(progress, connection: captured)
        return progress
    }

    public func pauseBatchSync() async throws {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.pauseBatch()
        await publish(progress, connection: captured)
    }

    /// Session-bound controls never apply to a replacement destination or a newer lease.
    public func pauseBatchSync(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.pauseBatch(sessionID: sessionID, leaseEpoch: leaseEpoch)
        await publish(progress, connection: captured)
        return progress
    }

    public func resumeBatchSync(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.resumeBatch(sessionID: sessionID, leaseEpoch: leaseEpoch)
        await publish(progress, connection: captured)
        return progress
    }

    /// A user-initiated resume can run without the notification dispatcher. Bind
    /// the shortcut input to the newly fenced session so an older request cannot take the batch.
    func manualResumeURL(sessionID: String, leaseEpoch: Int) async throws -> URL {
        let destination = destinationIdentifier
        guard isSyncEnabled, leaseEpoch < Int.max else { throw NotesSyncBatchError.unknownSession }
        let progress = try await resumeBatchSync(sessionID: sessionID, leaseEpoch: leaseEpoch)
        guard destinationIdentifier == destination, progress.canResume else { throw NotesSyncBatchError.unknownSession }
        let trigger = NotesSyncTrigger(purpose: "resume", sessionID: progress.sessionID,
                                       leaseEpoch: progress.leaseEpoch, requestID: UUID().uuidString)
        var url = URLComponents()
        url.scheme = "shortcuts"
        url.host = "run-shortcut"
        url.queryItems = [
            URLQueryItem(name: "name", value: "Notebook Notes Sync"),
            URLQueryItem(name: "input", value: "text"),
            URLQueryItem(name: "text", value: try Self.encodeBridge(trigger))
        ]
        guard let shortcutURL = url.url else { throw NotesSyncBatchError.invalidManifest }
        return shortcutURL
    }

    public func recoverInterruptedBatch(sessionID: String, leaseEpoch: Int, confirmedPreviousRunEnded: Bool) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.recoverInterruptedBatch(sessionID: sessionID, leaseEpoch: leaseEpoch,
                                                                        confirmedPreviousRunEnded: confirmedPreviousRunEnded)
        await publish(progress, connection: captured)
        return progress
    }

    public func requestBatchCancellation(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.requestCancellation(sessionID: sessionID, leaseEpoch: leaseEpoch)
        await publish(progress, connection: captured)
        return progress
    }

    public func confirmBatchCancellation(sessionID: String, leaseEpoch: Int,
                                          confirmedPreviousRunEnded: Bool) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.confirmCancellationAfterRunEnded(sessionID: sessionID, leaseEpoch: leaseEpoch,
                                                                                 confirmedPreviousRunEnded: confirmedPreviousRunEnded)
        await publish(progress, connection: captured)
        return progress
    }

    // App UI only: ordinary Shortcut resume/recovery payloads do not select this operation.
    public func restartCancelledBatch(sessionID: String, leaseEpoch: Int, confirmedRestart: Bool) async throws -> NotesSyncProgress {
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.restartCancelledBatch(sessionID: sessionID, leaseEpoch: leaseEpoch,
                                                                       confirmedRestart: confirmedRestart)
        await publish(progress, connection: captured)
        return progress
    }

    func prepareBatchSync(payload: String) async throws -> String {
        let request = try Self.decodeBridge(NotesSyncPrepareRequest.self, payload: payload, limit: 12 * 1024 * 1024)
        try ensureDestinationForStart()
        if let start = request.start {
            guard start.destinationID == destinationIdentifier, start.isValid(now: Date()) else {
                throw NotesSyncBatchError.unknownSession
            }
        }
        try beginSync(); defer { isRunning = false }
        let captured = try connection(configuration); defer { captured.access.stop() }
        do {
            let result: NotesSyncBatchEnvelope
            do {
                result = try await captured.engine.prepareBatch(request, batchSize: batchSize)
            } catch NotesSyncBatchError.staleLease {
                // The transport can arrive after an explicit resume or another
                // successful reservation. Do not refresh its lease or retry its
                // write. The existing shortcut already stops on nextAction=wait.
                guard let trigger = request.trigger,
                      let obsolete = try await captured.engine.obsoleteTriggerWait(trigger) else {
                    throw NotesSyncBatchError.staleLease
                }
                await publish(obsolete.progress, connection: captured)
                return try Self.encodeBridge(obsolete)
            }
            await publish(result.progress, connection: captured)
            return try Self.encodeBridge(result)
        } catch { lastError = ANSyncText.text(error.localizedDescription); throw error }
    }

    func commitBatchSync(payload: String, files: [AppleNotesSyncEngine.ExportFile]) async throws -> String {
        try beginSync(); defer { isRunning = false }
        let prepared = try Self.decodeBridge(NotesSyncBatchEnvelope.self, payload: payload, limit: 512 * 1024)
        let captured = try connection(configuration); defer { captured.access.stop() }
        do {
            await NoteDocument.save(atOrInside: captured.access.url)
            // A replay may carry an old waitingNext ACK after cancellation or an explicit restart.
            // Publish a saving stage only for the still-current claim, never from that historical ACK.
            if var current = try await captured.engine.batchProgress() {
                if current.batchID != nil, current.batchID == prepared.batchID,
                   current.sessionID == prepared.sessionID, current.leaseEpoch == prepared.leaseEpoch {
                    current.status = .committing; current.canResume = false; current.updatedAt = Date()
                }
                await publish(current, connection: captured)
            }
            let result = try await captured.engine.commitBatch(prepared, files: files)
            if configuration.identifier == captured.identifier {
                configuration.lastSync = Date(); save()
                if let receipt = result.receipt { status = summary(receipt) }
            }
            NotificationCenter.default.post(name: .appleNotesSyncDidChange, object: nil)
            // The return value remains the exact immutable ACK; presentation follows today's ledger.
            await publish(try await captured.engine.batchProgress(), connection: captured)
            return try Self.encodeBridge(result)
        } catch {
            let message = ANSyncText.text(error.localizedDescription)
            lastError = message
            await publish(try? await captured.engine.batchProgress(), connection: captured)
            // The SDK keeps typed failures; both app status and Shortcuts show
            // the existing Notebook catalog's translation at this boundary.
            if error is NotesSyncWebArchive.Failure { throw AppleNotesSyncEngine.Failure.invalid(message) }
            throw error
        }
    }

    func continueBatchSync(payload: String) async throws -> String {
        let acknowledged = try Self.decodeBridge(NotesSyncBatchEnvelope.self, payload: payload, limit: 512 * 1024)
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.authorizeContinuation(acknowledged)
        await publish(progress, connection: captured)
        // The SDK rereads its durable session and verifies the exact ACK before continuation.
        // A temporary Shortcuts file is never the checkpoint authority. No trigger in commit/refresh.
        if progress.status == .waitingNext { try await continuationHandler?(progress) }
        return try Self.encodeBridge(progress)
    }

    func heartbeatBatchSync(payload: String) async throws -> String {
        let prepared = try Self.decodeBridge(NotesSyncBatchEnvelope.self, payload: payload, limit: 512 * 1024)
        let captured = try connection(configuration); defer { captured.access.stop() }
        let progress = try await captured.engine.heartbeatBatch(prepared)
        await publish(progress, connection: captured)
        return try Self.encodeBridge(progress)
    }

    /// Metadata-only read from the same durable SDK session that produced the ACK.
    /// Absence is empty only when this destination has no session; corruption is an error.
    /// Shortcuts export files are staging and may be retired by the system.
    func batchCheckpointJSON() async throws -> String {
        guard !invalidConfiguration else { throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("The saved sync configuration could not be read.")) }
        guard hasDestination else { return "" }
        let captured = try connection(configuration); defer { captured.access.stop() }
        guard let checkpoint = try await captured.engine.currentCheckpoint() else { return "" }
        return try checkpoint.canonicalJSON()
    }

    func batchStatusJSON() async throws -> String {
        let progress = try await refreshBatchProgress()
        return try Self.encodeBridge(progress)
    }

    func resumeBatchSyncJSON(payload: String) async throws -> String {
        struct Control: Decodable { var sessionID: String; var leaseEpoch: Int; var confirmedPreviousRunEnded: Bool? }
        let control = try Self.decodeBridge(Control.self, payload: payload, limit: 64 * 1024)
        let progress: NotesSyncProgress
        if control.confirmedPreviousRunEnded == true {
            progress = try await recoverInterruptedBatch(sessionID: control.sessionID, leaseEpoch: control.leaseEpoch,
                                                        confirmedPreviousRunEnded: true)
        } else { progress = try await resumeBatchSync(sessionID: control.sessionID, leaseEpoch: control.leaseEpoch) }
        return try Self.encodeBridge(progress)
    }

    private func summary(_ receipt: AppleNotesSyncEngine.Receipt) -> String {
        let counts = [
            (ANSyncText.text("New"), receipt.created), (ANSyncText.text("Updated"), receipt.updated),
            (ANSyncText.text("Renamed"), receipt.renamed), (ANSyncText.text("Unchanged"), receipt.unchanged),
            (ANSyncText.text("Conflicts kept"), receipt.conflicts), (ANSyncText.text("Missing locally"), receipt.missingLocally),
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
            .task {
                AppleNotesSyncService.shared.showDestination(in: workspace)
                await AppleNotesSyncService.shared.synchronizeOnActivation()
            }
            .onChange(of: scenePhase) { _, phase in
                if phase == .active {
                    workspace.saveAll()
                    AppleNotesSyncService.shared.showDestination(in: workspace)
                    workspace.refresh(thoroughly: true)
                    Task { await AppleNotesSyncService.shared.synchronizeOnActivation() }
                }
            }
            .onReceive(NotificationCenter.default.publisher(for: .appleNotesSyncDidChange)) { _ in
                AppleNotesSyncService.shared.showDestination(in: workspace)
                workspace.refresh(thoroughly: true)
            }
    }
}
