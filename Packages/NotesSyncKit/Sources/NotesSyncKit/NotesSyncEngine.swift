import Foundation
import CryptoKit
import Darwin

/// The local half of the Notes bridge. It never opens Apple's database and never deletes a source note.
/// A completed snapshot is applied incrementally, with a journal before each file write.
public actor NotesSyncEngine {
    public struct Asset: Codable, Sendable {
        public var path: String
        public var data: Data
        public init(path: String, data: Data) { self.path = path; self.data = data }
    }

    public struct Note: Codable, Sendable {
        public var id: String
        public var title: String
        public var folder: String
        public var markdown: String
        public var assets: [Asset]
        public var legacyCreatedAt: String?
        public init(id: String, title: String, folder: String = "", markdown: String, assets: [Asset] = [], legacyCreatedAt: String? = nil) {
            self.id = id; self.title = title; self.folder = folder; self.markdown = markdown; self.assets = assets
            self.legacyCreatedAt = legacyCreatedAt
        }
    }

    public struct Snapshot: Codable, Sendable {
        public var version = 1
        public var runID: String
        public var sourceID: String
        public var complete: Bool
        public var completeInventory: Bool
        public var notes: [Note]
        public init(runID: String = UUID().uuidString, sourceID: String = "apple-notes-shortcuts",
             complete: Bool = true, completeInventory: Bool = false, notes: [Note]) {
            self.runID = runID; self.sourceID = sourceID; self.complete = complete
            self.completeInventory = completeInventory; self.notes = notes
        }
    }

    public struct Receipt: Codable, Sendable {
        public var runID: String
        public var created = 0
        public var updated = 0
        public var renamed = 0
        public var unchanged = 0
        public var conflicts = 0
        public var missingLocally = 0
        public var missingFromSource = 0
        public var replayed = false
        public var completedAt = Date()
    }

    public struct ExportFile: Sendable {
        public var name: String; public var data: Data
        public init(name: String, data: Data) { self.name = name; self.data = data }
    }

    public struct Outbound: Codable, Identifiable, Sendable {
        public enum Kind: String, Codable, Sendable { case create, append }
        public var id: String
        public var kind: Kind
        public var sourceNoteID: String?
        public var title: String
        public var markdown: String
        /// The receiving shortcut must find this marker before a retry, and acknowledge only after success.
        public var marker: String { "[notebook-sync:" + id + "]" }
    }

    public struct OutboundClaim: Equatable, Sendable {
        fileprivate let generation: UUID?
        fileprivate let operationIDs: [String]
    }

    public struct Entry: Codable, Sendable {
        public var path: String
        public var importedHash: String
        public var remoteHash: String
        public var sourceTitle: String
        public var sourceFolder: String
        public var conflicts: [String] = []
        public var legacyCreatedAt: String?
    }

    public struct State: Codable {
        public var version = 1
        public var sourceID: String?
        // Only present in an interrupted v2 checkpoint. A completed state remains v1.
        fileprivate var entryJournalID: UUID?
        public var entries: [String: Entry] = [:]
        public var completedRuns: [String: String] = [:]
        public var completedReceipts: [String: Receipt]?
        public var outbox: [Outbound] = []
        public var acknowledged: [String] = []
        public var outboxLeaseIDs: [String]?
        fileprivate var outboxClaimGeneration: UUID?
        fileprivate var outboundClaim: OutboundClaim? {
            guard let ids = outboxLeaseIDs, !ids.isEmpty else { return nil }
            return OutboundClaim(generation: outboxClaimGeneration, operationIDs: ids)
        }
        // A pending ID is undoable only when this ledger can prove it has never been claimed.
        // Older ledgers omit this field, so their existing requests stay pending.
        fileprivate var unclaimedOutboxIDs: [String]?
        fileprivate var withdrawnOutboxIDs: [String]?
        public var ambiguousCreationDates: [String]?
    }

    private struct Journal: Codable {
        var id: String
        var entry: Entry
        var data: Data
        var expectedHash: String?
        var previousPath: String?
        var previousHash: String?
        var stateEntry: Entry?
    }

    public enum Failure: Error, LocalizedError {
        case incomplete, invalid(String), busy, changed, missingSetup
        public var errorDescription: String? {
            switch self {
            case .incomplete: return NotesSyncText.text("The export did not finish. No changes were applied.")
            case .invalid(let reason): return reason
            case .busy: return NotesSyncText.text("A sync is already running. Try again shortly.")
            case .changed: return NotesSyncText.text("A note changed while it was being saved. Its contents were preserved.")
            case .missingSetup: return NotesSyncText.text("Choose an import destination in Apple Notes Sync settings first.")
            }
        }
    }

    public let destination: URL
    public let stateFolder: URL
    private let fm = FileManager.default
    private let normalizer: NotesSyncContentNormalizer

    public init(destination: URL, stateFolder: URL, normalizer: @escaping NotesSyncContentNormalizer) {
        self.normalizer = normalizer
        self.destination = destination.resolvingSymlinksInPath().standardizedFileURL
        self.stateFolder = stateFolder.standardizedFileURL
    }

    public static func hash(_ data: Data) -> String {
        let digits = Array("0123456789abcdef".utf8)
        var result: [UInt8] = []; result.reserveCapacity(64)
        for byte in SHA256.hash(data: data) {
            result.append(digits[Int(byte >> 4)]); result.append(digits[Int(byte & 15)])
        }
        return String(decoding: result, as: UTF8.self)
    }

    public static func safeComponent(_ text: String) -> String {
        let invalid = CharacterSet(charactersIn: "/:\\\u{0}").union(.controlCharacters)
        let value = text.components(separatedBy: invalid).joined(separator: "_")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        let visible = value.trimmingCharacters(in: CharacterSet(charactersIn: "."))
        // A displayed character can contain many combining marks. Bound the
        // decomposed UTF-16 size while retaining whole original characters and
        // space for the existing conflict, identity and extension suffixes.
        var result = ""
        var codeUnits = 0
        for character in visible {
            let length = String(character).decomposedStringWithCanonicalMapping.utf16.count
            guard codeUnits + length <= 100 else { break }
            result.append(character)
            codeUnits += length
        }
        return result.isEmpty ? "Untitled" : result
    }

    /// Only state associated with this selected destination is serialized. flock also covers another intent process;
    /// the OS releases the lock on termination, so an interrupted run never leaves a stale lock.
    func locked<T>(_ body: () throws -> T) throws -> T {
        try fm.createDirectory(at: stateFolder, withIntermediateDirectories: true)
        let lock = stateFolder.appendingPathComponent("sync.lock")
        let fd = Darwin.open(lock.path, O_CREAT | O_RDWR, S_IRUSR | S_IWUSR)
        guard fd >= 0 else { throw CocoaError(.fileWriteNoPermission) }
        defer { Darwin.close(fd) }
        guard flock(fd, LOCK_EX | LOCK_NB) == 0 else { throw Failure.busy }
        defer { flock(fd, LOCK_UN) }
        return try body()
    }

    var stateURL: URL { stateFolder.appendingPathComponent("state.json") }
    private var journalURL: URL { stateFolder.appendingPathComponent("pending.json") }

    // Under the destination flock, this sidecar describes the already published entries in
    // one window. pending.json still protects the single file write that may be in flight.
    private struct EntryJournal: Codable {
        var id = UUID()
        var entries: [String: Entry] = [:]
    }
    private static let entryWindowSize = 100
    private var entryJournalURL: URL { stateFolder.appendingPathComponent("entry-window.json") }

    private func load() throws -> State {
        guard let data = try NotesSyncDurableFile.readCheckpoint(at: stateURL) else {
            guard !fm.fileExists(atPath: journalURL.path) else { throw NotesSyncBatchError.invalidCheckpoint }
            // A session receipt also proves that older installations wrote state before markers existed.
            _ = try loadSession()
            return State()
        }
        var state = try JSONDecoder().decode(State.self, from: data)
        // Legacy claims may lack a generation. A generation without its operations is a lost fence.
        let pending = Set(state.outbox.map(\.id))
        let leased = state.outboxLeaseIDs ?? []
        guard state.outboxClaimGeneration == nil || !leased.isEmpty,
              Set(leased).isDisjoint(with: state.unclaimedOutboxIDs ?? []),
              Set(leased).isSubset(of: pending), pending.count == state.outbox.count,
              pending.isDisjoint(with: state.acknowledged), pending.isDisjoint(with: state.withdrawnOutboxIDs ?? []) else {
            throw NotesSyncBatchError.invalidCheckpoint
        }
        if state.version == 1 && state.entryJournalID == nil { return state }
        guard state.version == 2, let id = state.entryJournalID else {
            throw Failure.invalid(NotesSyncText.text("The sync data was created by a newer version."))
        }
        let window = try JSONDecoder().decode(EntryJournal.self, from: Data(contentsOf: entryJournalURL))
        guard window.id == id, window.entries.count <= Self.entryWindowSize else {
            throw Failure.invalid(NotesSyncText.text("The sync entry journal does not match its checkpoint."))
        }
        state.entries.merge(window.entries) { _, published in published }
        state.version = 1
        state.entryJournalID = nil
        try finishWindow(state)
        return state
    }

    private func beginWindow(_ state: State) throws -> EntryJournal {
        let window = EntryJournal()
        try NotesSyncDurableFile.write(JSONEncoder().encode(window), to: entryJournalURL)
        // Publish the binding before any note mutation. Earlier clients reject this transient
        // version instead of editing a stale v1 snapshot after an interrupted window.
        var checkpoint = state
        checkpoint.version = 2
        checkpoint.entryJournalID = window.id
        try store(checkpoint)
        return window
    }

    private func finishWindow(_ state: State) throws {
        // A crash after the atomic v1 checkpoint leaves an unreferenced sidecar. A future
        // window replaces it only after the previous snapshot has become authoritative.
        try store(state)
        try fm.removeItem(at: entryJournalURL)
    }

    private func publish(_ entry: Entry, id: String, state: inout State, window: inout EntryJournal?) throws {
        state.entries[id] = entry
        if window != nil {
            window?.entries[id] = entry
            try NotesSyncDurableFile.write(JSONEncoder().encode(window), to: entryJournalURL)
        } else {
            try store(state)
        }
    }

    private func store(_ state: State) throws {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        try NotesSyncDurableFile.writeCheckpoint(encoder.encode(state), to: stateURL)
    }

    private func url(_ relative: String) throws -> URL {
        let parts = relative.split(separator: "/", omittingEmptySubsequences: false)
        guard !relative.isEmpty, !relative.hasPrefix("/"),
              parts.allSatisfy({ !$0.isEmpty && $0 != "." && $0 != ".." && !$0.contains("\u{0}") }) else {
            throw Failure.invalid(NotesSyncText.text("The export contains an unsafe file path."))
        }
        // resolvingSymlinksInPath can leave intermediate links unresolved when the final file
        // does not exist yet. Reject every existing child symlink before accepting a new path.
        var component = destination
        for part in parts {
            component.appendPathComponent(String(part))
            if let type = (try? fm.attributesOfItem(atPath: component.path)[.type]) as? FileAttributeType,
               type == .typeSymbolicLink {
                throw Failure.invalid(NotesSyncText.text("The export contains an unsafe file path."))
            }
        }
        let root = destination.resolvingSymlinksInPath().standardizedFileURL
        let result = destination.appendingPathComponent(relative).standardizedFileURL
        let resolved = result.resolvingSymlinksInPath().standardizedFileURL
        guard resolved.path.hasPrefix(root.path + "/") else {
            throw Failure.invalid(NotesSyncText.text("The export contains an unsafe file path."))
        }
        return result
    }

    private func confined(_ file: URL) throws {
        if let type = (try? fm.attributesOfItem(atPath: destination.path)[.type]) as? FileAttributeType,
           type == .typeSymbolicLink {
            throw Failure.invalid(NotesSyncText.text("The export contains an unsafe file path."))
        }
        let canonical = file.deletingLastPathComponent().resolvingSymlinksInPath().standardizedFileURL
            .appendingPathComponent(file.lastPathComponent)
        let root = destination.pathComponents
        let parts = canonical.pathComponents
        guard parts.count > root.count, Array(parts.prefix(root.count)) == root else {
            throw Failure.invalid(NotesSyncText.text("The export contains an unsafe file path."))
        }
        _ = try url(parts.dropFirst(root.count).joined(separator: "/"))
    }

    private func uncoordinatedHash(_ file: URL) throws -> String? {
        guard fm.fileExists(atPath: file.path) else { return nil }
        return Self.hash(try Data(contentsOf: file))
    }

    private func fileHash(_ file: URL) throws -> String? {
        guard fm.fileExists(atPath: file.path) else { return nil }
        var error: NSError?
        var result: Result<String?, Error>?
        NSFileCoordinator().coordinate(readingItemAt: file, options: .withoutChanges, error: &error) { coordinated in
            result = Result {
                try confined(coordinated)
                return try uncoordinatedHash(coordinated)
            }
        }
        if let error { throw error }
        guard let result else { throw Failure.changed }
        return try result.get()
    }

    private func keepHistory(_ data: Data) throws {
        guard !data.isEmpty else { return }
        let history = stateFolder.appendingPathComponent("History", isDirectory: true)
        try fm.createDirectory(at: history, withIntermediateDirectories: true)
        let backup = history.appendingPathComponent(Self.hash(data) + ".md")
        if !fm.fileExists(atPath: backup.path) { try data.write(to: backup, options: .atomic) }
    }

    private func write(_ data: Data, to file: URL, expected: String?) throws {
        try confined(file)
        try fm.createDirectory(at: file.deletingLastPathComponent(), withIntermediateDirectories: true)
        // Check again after directory creation: an existing child must not be a symbolic link out of the library.
        let relative = String(file.path.dropFirst(destination.path.count + 1))
        _ = try url(relative)
        var coordination: NSError?
        var outcome: Result<Void, Error>?
        NSFileCoordinator().coordinate(writingItemAt: file, options: [], error: &coordination) { coordinated in
            outcome = Result {
                _ = try url(relative)
                try confined(coordinated)
                guard try uncoordinatedHash(coordinated) == expected else { throw Failure.changed }
                if let previous = try? Data(contentsOf: coordinated), !previous.isEmpty {
                    try keepHistory(previous)
                }
                try NotesSyncDurableFile.write(data, to: coordinated)
            }
        }
        if let coordination { throw coordination }
        guard let outcome else { throw Failure.changed }
        try outcome.get()
    }

    private func recover(_ state: inout State) throws {
        var window: EntryJournal?
        try recover(&state, window: &window)
    }

    private func recover(_ state: inout State, window: inout EntryJournal?) throws {
        guard fm.fileExists(atPath: journalURL.path) else { return }
        var journal = try JSONDecoder().decode(Journal.self, from: Data(contentsOf: journalURL))
        let incoming = Self.hash(journal.data)
        guard incoming == journal.entry.importedHash else { throw NotesSyncBatchError.invalidCheckpoint }
        var target = try url(journal.entry.path)
        if try fileHash(target) != incoming {
            do { try write(journal.data, to: target, expected: journal.expectedHash) }
            catch Failure.changed {
                // A writer may have edited the file after the journal was saved (including while the app
                // was terminated). Keep that edit and move this journal to a deterministic conflict copy.
                let desired = String(journal.entry.path.dropLast(3)) + " (Apple Notes \(incoming.prefix(8))).md"
                let alternate = try availableMatching(desired, id: journal.id + incoming, hash: incoming)
                if var kept = state.entries[journal.id] {
                    kept.remoteHash = journal.entry.remoteHash
                    if !kept.conflicts.contains(journal.entry.remoteHash) { kept.conflicts.append(journal.entry.remoteHash) }
                    journal.stateEntry = kept
                }
                journal.entry.path = alternate
                journal.expectedHash = nil
                journal.previousPath = nil
                journal.previousHash = nil
                try NotesSyncDurableFile.write(JSONEncoder().encode(journal), to: journalURL)
                target = try url(alternate)
                if try fileHash(target) != incoming { try write(journal.data, to: target, expected: nil) }
            }
        }
        // A source rename may retire an old imported file only while its contents remain the last imported version.
        if let previous = journal.previousPath, previous != journal.entry.path {
            let old = try url(previous)
            var error: NSError?
            var failure: Error?
            NSFileCoordinator().coordinate(writingItemAt: old, options: .forDeleting, error: &error) { coordinated in
                do {
                    _ = try url(previous)
                    try confined(coordinated)
                    if let current = try uncoordinatedHash(coordinated), current == journal.previousHash {
                        try keepHistory(Data(contentsOf: coordinated))
                        try fm.removeItem(at: coordinated)
                    }
                } catch { failure = error }
            }
            if let error { throw error }
            if let failure { throw failure }
        }
        try publish(journal.stateEntry ?? journal.entry, id: journal.id, state: &state, window: &window)
        try fm.removeItem(at: journalURL)
    }

    private func commit(id: String, entry: Entry, data: Data, expected: String?,
                        previousPath: String? = nil, previousHash: String? = nil,
                        stateEntry: Entry? = nil, state: inout State, window: inout EntryJournal?) throws {
        let journal = Journal(id: id, entry: entry, data: data, expectedHash: expected,
                              previousPath: previousPath, previousHash: previousHash, stateEntry: stateEntry)
        try NotesSyncDurableFile.write(JSONEncoder().encode(journal), to: journalURL)
        try recover(&state, window: &window)
    }

    private func path(for note: Note, suffix: String = "") -> String {
        let folder = note.folder.split(separator: "/").map { Self.safeComponent(String($0)) }.joined(separator: "/")
        return (folder.isEmpty ? "" : folder + "/") + Self.safeComponent(note.title) + suffix + ".md"
    }

    private func available(_ desired: String, id: String, excluding old: String? = nil) throws -> String {
        if desired == old { return desired }
        if !fm.fileExists(atPath: try url(desired).path) { return desired }
        let extless = String(desired.dropLast(3))
        let suffix = String(Self.hash(Data(id.utf8)).prefix(8))
        var number = 1
        while true {
            let candidate = extless + " (" + suffix + (number == 1 ? "" : "-\(number)") + ").md"
            if candidate == old { return candidate }
            if !fm.fileExists(atPath: try url(candidate).path) { return candidate }
            number += 1
        }
    }

    /// A retry can reuse a completed conflict write even if termination happened before its checkpoint.
    private func availableMatching(_ desired: String, id: String, hash: String) throws -> String {
        if try fileHash(url(desired)) == hash { return desired }
        let extless = String(desired.dropLast(3))
        let suffix = String(Self.hash(Data(id.utf8)).prefix(8))
        var candidate = desired
        var number = 1
        while fm.fileExists(atPath: try url(candidate).path) {
            candidate = extless + " (" + suffix + (number == 1 ? "" : "-\(number)") + ").md"
            if try fileHash(url(candidate)) == hash { return candidate }
            number += 1
        }
        return candidate
    }

    private func normalized(_ note: Note, folder: String) throws -> String {
        var targets: [String: NotesSyncAssetReference] = [:]
        var total = 0
        for asset in note.assets {
            total += asset.data.count
            guard total <= 64 * 1024 * 1024, !asset.path.hasPrefix("/"),
                  !asset.path.split(separator: "/").contains("..") else {
                throw Failure.invalid(NotesSyncText.text("An attachment is too large or has an unsafe path."))
            }
            let original = URL(fileURLWithPath: asset.path)
            let base = String(Self.safeComponent(original.deletingPathExtension().lastPathComponent).prefix(80))
            let ext = String(Self.safeComponent(original.pathExtension).prefix(12))
            let name = Self.hash(asset.data).prefix(16) + "-" + base + (original.pathExtension.isEmpty ? "" : "." + ext)
            let relative = ".assets/apple-notes/" + name
            let file = try url((folder.isEmpty ? "" : folder + "/") + relative)
            if !fm.fileExists(atPath: file.path) { try write(asset.data, to: file, expected: nil) }
            else if try fileHash(file) != Self.hash(asset.data) { throw Failure.changed }
            let encoded = relative.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? relative
            let isPicture = ["png", "jpg", "jpeg", "gif", "heic", "webp", "tiff", "svg"].contains(file.pathExtension.lowercased())
            targets[asset.path] = NotesSyncAssetReference(path: encoded, isPicture: isPicture)
        }
        return try normalizer(note.markdown, note.title, targets)
    }

    // Validate the whole snapshot before publishing any file or checkpoint.
    // Repeated references may share identical bytes; conflicting bytes must not
    // silently replace one another in the normalizer's path-to-asset map.
    private static func hasConsistentAssetPaths(_ assets: [Asset]) -> Bool {
        var contentsByPath: [String: Data] = [:]
        for asset in assets {
            if let previous = contentsByPath[asset.path] {
                guard previous == asset.data else { return false }
            } else {
                contentsByPath[asset.path] = asset.data
            }
        }
        return true
    }

    public func apply(_ snapshot: Snapshot) throws -> Receipt {
        try locked { try applyUnlocked(snapshot) }
    }

    func applyUnlocked(_ snapshot: Snapshot) throws -> Receipt {
        guard snapshot.complete else { throw Failure.incomplete }
        guard snapshot.version == 1, !snapshot.runID.isEmpty, !snapshot.sourceID.isEmpty,
              snapshot.notes.count <= 25_000, Set(snapshot.notes.map(\.id)).count == snapshot.notes.count,
              snapshot.notes.allSatisfy({ !$0.id.isEmpty && $0.markdown.utf8.count <= 8 * 1024 * 1024 }),
              snapshot.notes.reduce(0, { $0 + $1.markdown.utf8.count + $1.assets.reduce(0, { $0 + $1.data.count }) }) <= 128 * 1024 * 1024,
              snapshot.notes.allSatisfy({ Self.hasConsistentAssetPaths($0.assets) }) else {
            throw Failure.invalid(NotesSyncText.text("The export manifest is invalid or contains duplicate identities."))
        }
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        let snapshotHash = Self.hash(try encoder.encode(snapshot))
            try fm.createDirectory(at: destination, withIntermediateDirectories: true)
            var state = try load()
            guard state.sourceID == nil || state.sourceID == snapshot.sourceID else {
                throw Failure.invalid(NotesSyncText.text("This destination is linked to a different Notes source."))
            }
            try recover(&state)
            var receipt = Receipt(runID: snapshot.runID)
            if let previous = state.completedRuns[snapshot.runID] {
                guard previous == snapshotHash else { throw Failure.invalid(NotesSyncText.text("A completed export ID was reused with different contents.")) }
                if var stored = state.completedReceipts?[snapshot.runID] { stored.replayed = true; return stored }
                receipt.replayed = true; receipt.unchanged = snapshot.notes.count
                return receipt
            }
            state.sourceID = snapshot.sourceID
            // Creation dates are not database IDs. Remember ambiguity across *all* batches, even when
            // a later export contains only one of the colliding notes. Never re-enable append implicitly.
            var identitiesByDate: [String: Set<String>] = [:]
            for (id, entry) in state.entries {
                if let created = entry.legacyCreatedAt ?? (id.hasPrefix("created:") ? Self.canonicalCreationDate(String(id.dropFirst("created:".count))) : nil) {
                    identitiesByDate[created, default: []].insert(id)
                }
            }
            for note in snapshot.notes {
                if let created = note.legacyCreatedAt {
                    identitiesByDate[created, default: []].insert(note.id)
                }
            }
            state.ambiguousCreationDates = Array(Set(state.ambiguousCreationDates ?? [])
                .union(identitiesByDate.filter { $0.value.count > 1 }.keys))
            // Bind the source and ambiguity metadata before publishing any file. A one-note
            // import retains its existing v1 write path. Larger snapshots compact every 100 notes.
            var window: EntryJournal?
            if snapshot.notes.count > 1 { window = try beginWindow(state) }
            else { try store(state) }
            for (index, note) in snapshot.notes.enumerated() {
                if index > 0 && index.isMultiple(of: Self.entryWindowSize) {
                    try finishWindow(state)
                    window = try beginWindow(state)
                }
                try Task.checkCancellation()
                let old = state.entries[note.id]
                let folder = note.folder.split(separator: "/").map { Self.safeComponent(String($0)) }.joined(separator: "/")
                let text = try normalized(note, folder: folder)
                let data = Data(text.utf8), incomingHash = Self.hash(data)
                let remoteHash = Self.hash(try encoder.encode(note))
                if let old {
                    let existing = try fileHash(url(old.path))
                    guard let existing else { receipt.missingLocally += 1; continue }
                    if old.remoteHash == remoteHash { receipt.unchanged += 1; continue }
                    if existing != old.importedHash && existing != incomingHash {
                        // Keep the local edit and one deterministic incoming version. Replaying the same revision
                        // never makes a second conflict copy and never updates the baseline to the local edit.
                        var kept = old
                        if !old.conflicts.contains(remoteHash) {
                            let desired = path(for: note, suffix: " (Apple Notes \(incomingHash.prefix(8)))")
                            let conflict = try availableMatching(desired, id: note.id + remoteHash, hash: incomingHash)
                            kept.conflicts.append(remoteHash)
                            kept.remoteHash = remoteHash
                            let incoming = Entry(path: conflict, importedHash: incomingHash, remoteHash: remoteHash,
                                                 sourceTitle: note.title, sourceFolder: note.folder, legacyCreatedAt: note.legacyCreatedAt)
                            try commit(id: note.id, entry: incoming, data: data, expected: nil,
                                       stateEntry: kept, state: &state, window: &window)
                            receipt.conflicts += 1
                        } else {
                            receipt.unchanged += 1
                            kept.remoteHash = remoteHash
                            try publish(kept, id: note.id, state: &state, window: &window)
                        }
                        continue
                    }
                    let desired = path(for: note)
                    // Preserve a user rename when the source name and folder have not changed.
                    let moved = old.sourceTitle != note.title || old.sourceFolder != note.folder
                    let target = moved ? try available(desired, id: note.id, excluding: old.path) : old.path
                    let entry = Entry(path: target, importedHash: incomingHash, remoteHash: remoteHash,
                                      sourceTitle: note.title, sourceFolder: note.folder, legacyCreatedAt: note.legacyCreatedAt)
                    try commit(id: note.id, entry: entry, data: data, expected: target == old.path ? existing : nil,
                               previousPath: target != old.path ? old.path : nil, previousHash: old.importedHash, state: &state, window: &window)
                    if target != old.path { receipt.renamed += 1 }
                    if existing != incomingHash { receipt.updated += 1 }
                    else if target == old.path { receipt.unchanged += 1 }
                } else {
                    let target = try available(path(for: note), id: note.id)
                    let entry = Entry(path: target, importedHash: incomingHash, remoteHash: remoteHash,
                                      sourceTitle: note.title, sourceFolder: note.folder, legacyCreatedAt: note.legacyCreatedAt)
                    try commit(id: note.id, entry: entry, data: data, expected: nil, state: &state, window: &window)
                    receipt.created += 1
                }
            }
            // Absence is reported, never interpreted as permission to erase local work.
            if snapshot.completeInventory {
                let ids = Set(snapshot.notes.map(\.id))
                receipt.missingFromSource = state.entries.keys.filter { !ids.contains($0) }.count
            }
            state.completedRuns[snapshot.runID] = snapshotHash
            if state.completedReceipts == nil { state.completedReceipts = [:] }
            state.completedReceipts?[snapshot.runID] = receipt
            if state.completedRuns.count > 200 {
                state.completedRuns = [snapshot.runID: snapshotHash]
                state.completedReceipts = [snapshot.runID: receipt]
            }
            if window != nil { try finishWindow(state) }
            else { try store(state) }
            return receipt
    }

    public static func canonicalCreationDate(_ text: String) -> String? {
        NotesSyncTimestamp.canonical(text)
    }

    /// Legacy exports have no immutable Apple database ID. Their identity includes the full creation timestamp
    /// AND the original folder/title. A legacy source rename creates a new retained copy; it never retires another
    /// note on the strength of a timestamp. Explicit stable-ID manifests can still use the rename path.
    public func enqueue(kind: Outbound.Kind, sourceNoteID: String?, title: String, markdown: String, requestID: String) throws -> Outbound {
        guard UUID(uuidString: requestID) != nil, !markdown.isEmpty, markdown.utf8.count <= 8 * 1024 * 1024,
              kind != .append || (sourceNoteID ?? "").hasPrefix("created:") else {
            throw Failure.invalid(NotesSyncText.text("Choose a note and enter text to send."))
        }
        return try locked {
            var state = try load(); try recover(&state)
            if kind == .append {
                let created = String((sourceNoteID ?? "").dropFirst("created:".count))
                guard !(state.ambiguousCreationDates ?? []).contains(created),
                      state.entries.values.filter({ $0.legacyCreatedAt == created }).count == 1 else {
                    throw Failure.invalid(NotesSyncText.text("This source identity is ambiguous. Create a copy instead."))
                }
            }
            if let existing = state.outbox.first(where: { $0.id == requestID }) {
                let sameSourceID: Bool
                switch (existing.sourceNoteID, sourceNoteID) {
                case (nil, nil): sameSourceID = true
                case let (existing?, incoming?): sameSourceID = existing.utf8.elementsEqual(incoming.utf8)
                default: sameSourceID = false
                }
                // A retry must preserve bytes, including canonically equivalent Unicode.
                guard existing.kind == kind, sameSourceID,
                      existing.title.utf8.elementsEqual(title.utf8),
                      existing.markdown.utf8.elementsEqual(markdown.utf8) else {
                    throw Failure.invalid(NotesSyncText.text("A queued change ID was reused with different contents."))
                }
                return existing
            }
            guard !state.acknowledged.contains(requestID) else {
                throw Failure.invalid(NotesSyncText.text("This change has already been acknowledged."))
            }
            guard state.withdrawnOutboxIDs?.contains(requestID) != true else {
                throw Failure.invalid(NotesSyncText.text("This queued change was already undone."))
            }
            let change = Outbound(id: requestID, kind: kind, sourceNoteID: sourceNoteID, title: title, markdown: markdown)
            state.outbox.append(change)
            state.unclaimedOutboxIDs = (state.unclaimedOutboxIDs ?? []) + [requestID]
            try store(state)
            return change
        }
    }

    public func sourceID(for localURL: URL) throws -> String? {
        try locked {
            let state = try load()
            guard let match = try state.entries.first(where: { try url($0.value.path).resolvingSymlinksInPath().standardizedFileURL == localURL.resolvingSymlinksInPath().standardizedFileURL }) else { return nil }
            if let created = match.value.legacyCreatedAt,
               !(state.ambiguousCreationDates ?? []).contains(created),
               state.entries.values.filter({ $0.legacyCreatedAt == created }).count == 1 {
                return "created:" + created
            }
            // "created:" was used by a prerelease timestamp-only mapping. Never expose it as appendable.
            return match.key.hasPrefix("created:") ? "legacy:" + match.key : match.key
        }
    }

    public func pendingChanges() throws -> [Outbound] { try locked { try load().outbox } }

    public func pendingChangeSnapshot() throws -> (changes: [Outbound], undoableIDs: Set<String>, claim: OutboundClaim?) {
        try locked {
            let state = try load()
            let claimed = Set(state.outboxLeaseIDs ?? [])
            return (state.outbox, Set(state.unclaimedOutboxIDs ?? []).subtracting(claimed), state.outboundClaim)
        }
    }

    /// Undo only work that the app has never handed to Shortcuts. The same lock protects both claim and undo.
    public func withdrawPendingChange(_ id: String) throws {
        try locked {
            var state = try load()
            if state.withdrawnOutboxIDs?.contains(id) == true { return }
            guard let index = state.outbox.firstIndex(where: { $0.id == id }),
                  state.unclaimedOutboxIDs?.contains(id) == true,
                  state.outboxLeaseIDs?.contains(id) != true else {
                throw Failure.invalid(NotesSyncText.text("Only changes that have not been sent to Shortcuts can be undone."))
            }
            state.outbox.remove(at: index)
            state.unclaimedOutboxIDs?.removeAll { $0 == id }
            state.withdrawnOutboxIDs = (state.withdrawnOutboxIDs ?? []) + [id]
            try store(state)
        }
    }

    /// A claimed batch has no timeout: a paused Shortcuts permission dialog can outlive any lease.
    /// The owner can explicitly recover an interrupted run only after confirming that it has ended.
    public func claimPendingChanges(now _: Date = Date()) throws -> [Outbound] {
        try locked {
            var state = try load()
            guard (state.outboxLeaseIDs ?? []).isEmpty else { return [] }
            let pending = Array(state.outbox.filter { operation in
                guard operation.kind == .append else { return true }
                let created = String((operation.sourceNoteID ?? "").dropFirst("created:".count))
                return !(state.ambiguousCreationDates ?? []).contains(created)
                    && state.entries.values.filter({ $0.legacyCreatedAt == created }).count == 1
            }.prefix(100))
            guard !pending.isEmpty else { return [] }
            let ids = pending.map(\.id)
            state.outboxLeaseIDs = ids
            state.outboxClaimGeneration = UUID()
            let claimed = Set(ids)
            state.unclaimedOutboxIDs?.removeAll { claimed.contains($0) }
            try store(state)
            return pending
        }
    }

    public func resumeInterruptedSend(expectedClaim: OutboundClaim? = nil) throws {
        try locked {
            var state = try load()
            if let expectedClaim, state.outboundClaim != expectedClaim {
                throw Failure.invalid(NotesSyncText.text("The outgoing send changed. Review the queue and try again."))
            }
            guard let claim = state.outboundClaim else { return }
            let claimed = Set(claim.operationIDs)
            state.unclaimedOutboxIDs?.removeAll { claimed.contains($0) }
            state.outboxLeaseIDs = nil
            state.outboxClaimGeneration = nil
            try store(state)
        }
    }

    public func acknowledge(_ ids: [String]) throws {
        try locked {
            var state = try load()
            let known = Set(state.outboxLeaseIDs ?? []).union(state.acknowledged)
            guard Set(ids).isSubset(of: known) else { throw Failure.invalid(NotesSyncText.text("The acknowledgement names an unknown change.")) }
            let confirmed = Set(ids).subtracting(state.acknowledged)
            guard !confirmed.isEmpty else { return }
            state.outbox.removeAll { confirmed.contains($0.id) }
            state.unclaimedOutboxIDs?.removeAll { confirmed.contains($0) }
            state.acknowledged = Array(Set(state.acknowledged).union(confirmed))
            state.outboxLeaseIDs = state.outboxLeaseIDs?.filter { !confirmed.contains($0) }
            if state.outboxLeaseIDs?.isEmpty == true { state.outboxClaimGeneration = nil }
            try store(state)
        }
    }
}

private enum NotesSyncText { static func text(_ key: String) -> String { key } }
