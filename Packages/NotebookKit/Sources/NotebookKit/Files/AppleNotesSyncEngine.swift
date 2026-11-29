import Foundation
import CryptoKit
import Darwin

/// The local half of the Notes bridge. It never opens Apple's database and never deletes a source note.
/// A completed snapshot is applied incrementally, with a journal before each file write.
actor AppleNotesSyncEngine {
    struct Asset: Codable, Sendable {
        var path: String
        var data: Data
    }

    struct Note: Codable, Sendable {
        var id: String
        var title: String
        var folder: String
        var markdown: String
        var assets: [Asset]
        var legacyCreatedAt: String?
        init(id: String, title: String, folder: String = "", markdown: String, assets: [Asset] = [], legacyCreatedAt: String? = nil) {
            self.id = id; self.title = title; self.folder = folder; self.markdown = markdown; self.assets = assets
            self.legacyCreatedAt = legacyCreatedAt
        }
    }

    struct Snapshot: Codable, Sendable {
        var version = 1
        var runID: String
        var sourceID: String
        var complete: Bool
        var completeInventory: Bool
        var notes: [Note]
        init(runID: String = UUID().uuidString, sourceID: String = "apple-notes-shortcuts",
             complete: Bool = true, completeInventory: Bool = false, notes: [Note]) {
            self.runID = runID; self.sourceID = sourceID; self.complete = complete
            self.completeInventory = completeInventory; self.notes = notes
        }
    }

    struct Receipt: Codable, Sendable {
        var runID: String
        var created = 0
        var updated = 0
        var renamed = 0
        var unchanged = 0
        var conflicts = 0
        var missingLocally = 0
        var missingFromSource = 0
        var replayed = false
        var completedAt = Date()
    }

    struct ExportFile: Sendable { var name: String; var data: Data }

    struct Outbound: Codable, Identifiable, Sendable {
        enum Kind: String, Codable, Sendable { case create, append }
        var id: String
        var kind: Kind
        var sourceNoteID: String?
        var title: String
        var markdown: String
        /// The receiving shortcut must find this marker before a retry, and acknowledge only after success.
        var marker: String { "[notebook-sync:" + id + "]" }
    }

    struct Entry: Codable, Sendable {
        var path: String
        var importedHash: String
        var remoteHash: String
        var sourceTitle: String
        var sourceFolder: String
        var conflicts: [String] = []
        var legacyCreatedAt: String?
    }

    struct State: Codable {
        var version = 1
        var sourceID: String?
        var entries: [String: Entry] = [:]
        var completedRuns: [String: String] = [:]
        var outbox: [Outbound] = []
        var acknowledged: [String] = []
        var outboxLeaseIDs: [String]?
        var ambiguousCreationDates: [String]?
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

    enum Failure: Error, LocalizedError {
        case incomplete, invalid(String), busy, changed, missingSetup
        var errorDescription: String? {
            switch self {
            case .incomplete: return ANSyncText.text("The export did not finish. No changes were applied.")
            case .invalid(let reason): return reason
            case .busy: return ANSyncText.text("A sync is already running. Try again shortly.")
            case .changed: return ANSyncText.text("A note changed while it was being saved. Its contents were preserved.")
            case .missingSetup: return ANSyncText.text("Choose an import destination in Apple Notes Sync settings first.")
            }
        }
    }

    let destination: URL
    let stateFolder: URL
    private let fm = FileManager.default

    init(destination: URL, stateFolder: URL) {
        self.destination = destination.resolvingSymlinksInPath().standardizedFileURL
        self.stateFolder = stateFolder.standardizedFileURL
    }

    static func hash(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    static func safeComponent(_ text: String) -> String {
        let invalid = CharacterSet(charactersIn: "/:\\\u{0}").union(.controlCharacters)
        let value = text.components(separatedBy: invalid).joined(separator: "_")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        let visible = value.trimmingCharacters(in: CharacterSet(charactersIn: "."))
        return String((visible.isEmpty ? "Untitled" : visible).prefix(100))
    }

    /// Only state associated with this selected destination is serialized. flock also covers another intent process;
    /// the OS releases the lock on termination, so an interrupted run never leaves a stale lock.
    private func locked<T>(_ body: () throws -> T) throws -> T {
        try fm.createDirectory(at: stateFolder, withIntermediateDirectories: true)
        let lock = stateFolder.appendingPathComponent("sync.lock")
        let fd = Darwin.open(lock.path, O_CREAT | O_RDWR, S_IRUSR | S_IWUSR)
        guard fd >= 0 else { throw CocoaError(.fileWriteNoPermission) }
        defer { Darwin.close(fd) }
        guard flock(fd, LOCK_EX | LOCK_NB) == 0 else { throw Failure.busy }
        defer { flock(fd, LOCK_UN) }
        return try body()
    }

    private var stateURL: URL { stateFolder.appendingPathComponent("state.json") }
    private var journalURL: URL { stateFolder.appendingPathComponent("pending.json") }

    private func load() throws -> State {
        guard fm.fileExists(atPath: stateURL.path) else { return State() }
        let state = try JSONDecoder().decode(State.self, from: Data(contentsOf: stateURL))
        guard state.version == 1 else { throw Failure.invalid(ANSyncText.text("The sync data was created by a newer version.")) }
        return state
    }

    private func store(_ state: State) throws {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        try encoder.encode(state).write(to: stateURL, options: .atomic)
    }

    private func url(_ relative: String) throws -> URL {
        let parts = relative.split(separator: "/", omittingEmptySubsequences: false)
        guard !relative.isEmpty, !relative.hasPrefix("/"),
              parts.allSatisfy({ !$0.isEmpty && $0 != "." && $0 != ".." && !$0.contains("\u{0}") }) else {
            throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
        }
        // resolvingSymlinksInPath can leave intermediate links unresolved when the final file
        // does not exist yet. Reject every existing child symlink before accepting a new path.
        var component = destination
        for part in parts {
            component.appendPathComponent(String(part))
            if let type = (try? fm.attributesOfItem(atPath: component.path)[.type]) as? FileAttributeType,
               type == .typeSymbolicLink {
                throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
            }
        }
        let root = destination.resolvingSymlinksInPath().standardizedFileURL
        let result = destination.appendingPathComponent(relative).standardizedFileURL
        let resolved = result.resolvingSymlinksInPath().standardizedFileURL
        guard resolved.path.hasPrefix(root.path + "/") else {
            throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
        }
        return result
    }

    private func confined(_ file: URL) throws {
        if let type = (try? fm.attributesOfItem(atPath: destination.path)[.type]) as? FileAttributeType,
           type == .typeSymbolicLink {
            throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
        }
        let canonical = file.deletingLastPathComponent().resolvingSymlinksInPath().standardizedFileURL
            .appendingPathComponent(file.lastPathComponent)
        let root = destination.pathComponents
        let parts = canonical.pathComponents
        guard parts.count > root.count, Array(parts.prefix(root.count)) == root else {
            throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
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
                try data.write(to: coordinated, options: .atomic)
            }
        }
        if let coordination { throw coordination }
        guard let outcome else { throw Failure.changed }
        try outcome.get()
    }

    private func recover(_ state: inout State) throws {
        guard fm.fileExists(atPath: journalURL.path) else { return }
        var journal = try JSONDecoder().decode(Journal.self, from: Data(contentsOf: journalURL))
        let incoming = Self.hash(journal.data)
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
                try JSONEncoder().encode(journal).write(to: journalURL, options: .atomic)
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
        state.entries[journal.id] = journal.stateEntry ?? journal.entry
        try store(state)
        try fm.removeItem(at: journalURL)
    }

    private func commit(id: String, entry: Entry, data: Data, expected: String?,
                        previousPath: String? = nil, previousHash: String? = nil,
                        stateEntry: Entry? = nil, state: inout State) throws {
        let journal = Journal(id: id, entry: entry, data: data, expectedHash: expected,
                              previousPath: previousPath, previousHash: previousHash, stateEntry: stateEntry)
        try JSONEncoder().encode(journal).write(to: journalURL, options: .atomic)
        try recover(&state)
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
        var targets: [String: AppleNotesImport.Target] = [:]
        var total = 0
        for asset in note.assets {
            total += asset.data.count
            guard total <= 64 * 1024 * 1024, !asset.path.hasPrefix("/"),
                  !asset.path.split(separator: "/").contains("..") else {
                throw Failure.invalid(ANSyncText.text("An attachment is too large or has an unsafe path."))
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
            targets[asset.path] = .asset(encoded, isPicture: isPicture)
        }
        return AppleNotesImport.convert(note.markdown, title: note.title) { address in
            targets[address.removingPercentEncoding ?? address]
        }
    }

    func apply(_ snapshot: Snapshot) throws -> Receipt {
        guard snapshot.complete else { throw Failure.incomplete }
        guard snapshot.version == 1, !snapshot.runID.isEmpty, !snapshot.sourceID.isEmpty,
              snapshot.notes.count <= 25_000, Set(snapshot.notes.map(\.id)).count == snapshot.notes.count,
              snapshot.notes.allSatisfy({ !$0.id.isEmpty && $0.markdown.utf8.count <= 8 * 1024 * 1024 }),
              snapshot.notes.reduce(0, { $0 + $1.markdown.utf8.count + $1.assets.reduce(0, { $0 + $1.data.count }) }) <= 128 * 1024 * 1024 else {
            throw Failure.invalid(ANSyncText.text("The export manifest is invalid or contains duplicate identities."))
        }
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        let snapshotHash = Self.hash(try encoder.encode(snapshot))
        return try locked {
            try fm.createDirectory(at: destination, withIntermediateDirectories: true)
            var state = try load()
            guard state.sourceID == nil || state.sourceID == snapshot.sourceID else {
                throw Failure.invalid(ANSyncText.text("This destination is linked to a different Notes source."))
            }
            try recover(&state)
            var receipt = Receipt(runID: snapshot.runID)
            if let previous = state.completedRuns[snapshot.runID] {
                guard previous == snapshotHash else { throw Failure.invalid(ANSyncText.text("A completed export ID was reused with different contents.")) }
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
            try store(state) // Bind the source before any journal can survive an interrupted first run.
            for note in snapshot.notes {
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
                                       stateEntry: kept, state: &state)
                            receipt.conflicts += 1
                        } else { receipt.unchanged += 1 }
                        kept.remoteHash = remoteHash
                        state.entries[note.id] = kept
                        try store(state)
                        continue
                    }
                    let desired = path(for: note)
                    // Preserve a user rename when the source name and folder have not changed.
                    let moved = old.sourceTitle != note.title || old.sourceFolder != note.folder
                    let target = moved ? try available(desired, id: note.id, excluding: old.path) : old.path
                    let entry = Entry(path: target, importedHash: incomingHash, remoteHash: remoteHash,
                                      sourceTitle: note.title, sourceFolder: note.folder, legacyCreatedAt: note.legacyCreatedAt)
                    try commit(id: note.id, entry: entry, data: data, expected: target == old.path ? existing : nil,
                               previousPath: target != old.path ? old.path : nil, previousHash: old.importedHash, state: &state)
                    if target != old.path { receipt.renamed += 1 }
                    if existing != incomingHash { receipt.updated += 1 }
                    else if target == old.path { receipt.unchanged += 1 }
                } else {
                    let target = try available(path(for: note), id: note.id)
                    let entry = Entry(path: target, importedHash: incomingHash, remoteHash: remoteHash,
                                      sourceTitle: note.title, sourceFolder: note.folder, legacyCreatedAt: note.legacyCreatedAt)
                    try commit(id: note.id, entry: entry, data: data, expected: nil, state: &state)
                    receipt.created += 1
                }
            }
            // Absence is reported, never interpreted as permission to erase local work.
            if snapshot.completeInventory {
                let ids = Set(snapshot.notes.map(\.id))
                receipt.missingFromSource = state.entries.keys.filter { !ids.contains($0) }.count
            }
            state.completedRuns[snapshot.runID] = snapshotHash
            if state.completedRuns.count > 200 { state.completedRuns = [snapshot.runID: snapshotHash] }
            try store(state)
            return receipt
        }
    }

    static func canonicalCreationDate(_ text: String) -> String? {
        // Preserve every fractional digit; ISO8601DateFormatter otherwise rounds some inputs to milliseconds.
        let pattern = #"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})$"#
        guard let regex = try? NSRegularExpression(pattern: pattern),
              let match = regex.firstMatch(in: text, range: NSRange(text.startIndex..., in: text)) else { return nil }
        let value = text as NSString
        let parser = ISO8601DateFormatter()
        parser.formatOptions = [.withInternetDateTime]
        guard let date = parser.date(from: value.substring(with: match.range(at: 1)) + value.substring(with: match.range(at: 3))) else { return nil }
        parser.timeZone = TimeZone(secondsFromGMT: 0)
        let seconds = parser.string(from: date)
        var fraction = match.range(at: 2).location == NSNotFound ? "" : value.substring(with: match.range(at: 2))
        while fraction.hasSuffix("0") { fraction.removeLast() }
        return fraction.isEmpty ? seconds : String(seconds.dropLast()) + "." + fraction + "Z"
    }

    /// Legacy exports have no immutable Apple database ID. Their identity includes the full creation timestamp
    /// AND the original folder/title. A legacy source rename creates a new retained copy; it never retires another
    /// note on the strength of a timestamp. Explicit stable-ID manifests can still use the rename path.
    static func snapshot(files: [ExportFile]) throws -> Snapshot {
        guard files.reduce(0, { $0 + $1.data.count }) <= 128 * 1024 * 1024,
              Set(files.map(\.name)).count == files.count else {
            throw Failure.invalid(ANSyncText.text("The export is too large or contains duplicate file names."))
        }
        for file in files {
            guard !file.name.hasPrefix("/"), !file.name.contains("\u{0}"),
                  !file.name.split(separator: "/").contains("..") else {
                throw Failure.invalid(ANSyncText.text("The export contains an unsafe file path."))
            }
        }
        let markdown = files.filter { ["md", "markdown"].contains(URL(fileURLWithPath: $0.name).pathExtension.lowercased()) }
        let markdownNames = Set(markdown.map { ($0.name as NSString).deletingPathExtension })
        let assets = files.filter { file in
            let ext = URL(fileURLWithPath: file.name).pathExtension.lowercased()
            if ["md", "markdown"].contains(ext) { return false }
            // The supplied shortcut emits a duplicate HTML representation of each note. A separate
            // HTML attachment is still user content and must come along like any other attachment.
            return !["html", "htm"].contains(ext) || !markdownNames.contains((file.name as NSString).deletingPathExtension)
        }
        let assetMap = Dictionary(uniqueKeysWithValues: assets.map { ($0.name, $0) })
        var usedInExport = Set<String>()
        var notes = try markdown.map { file -> Note in
            guard let text = String(data: file.data, encoding: .utf8) else {
                throw Failure.invalid(ANSyncText.text("A Markdown file is not valid UTF-8."))
            }
            let path = (file.name as NSString).deletingPathExtension
            let basename = (path as NSString).lastPathComponent
            let parts = basename.components(separatedBy: "^")
            let title = parts.count >= 3 ? parts.dropFirst(2).joined(separator: "^") : basename
            let folder = parts.count >= 3 ? parts[1] : (path as NSString).deletingLastPathComponent
            let created = parts.count >= 3 ? canonicalCreationDate(parts[0]) : nil
            let id = created.map { "legacy:" + Self.hash(Data(($0 + "\u{0}" + folder + "\u{0}" + title).utf8)) } ?? "file:" + file.name
            let prefix = parts.count >= 3 ? parts.joined(separator: "^") + "^" : nil
            var attached: [Asset] = []
            var used = Set<String>()
            func attachment(_ asset: ExportFile) -> String {
                used.insert(asset.name)
                usedInExport.insert(asset.name)
                let alias = "sync-asset/" + Self.hash(Data(asset.name.utf8)).prefix(12) + "-" + Self.safeComponent((asset.name as NSString).lastPathComponent)
                if !attached.contains(where: { $0.path == alias }) { attached.append(Asset(path: alias, data: asset.data)) }
                return alias
            }
            // Reuse the importer's parser so code spans and escaped/encoded destinations keep the same rules.
            var body = AppleNotesImport.convert(text, title: title) { address in
                let decoded = address.removingPercentEncoding ?? address
                guard !decoded.hasPrefix("/"), !decoded.lowercased().hasPrefix("file:") else { return nil }
                let root = URL(fileURLWithPath: "/notes-export")
                let relative = root.appendingPathComponent((file.name as NSString).deletingLastPathComponent)
                    .appendingPathComponent(decoded).standardizedFileURL
                guard relative.path.hasPrefix(root.path + "/") else { return nil }
                let key = String(relative.path.dropFirst(root.path.count + 1))
                var asset = assetMap[key]
                if asset == nil, let prefix {
                    asset = assetMap[prefix + (decoded as NSString).lastPathComponent]
                }
                guard let asset else { return nil }
                let alias = attachment(asset)
                return .asset(alias, isPicture: AppleNotesImport.isPicture(asset.name))
            }
            // The supplied export shortcut also emits images that its Markdown conversion may omit.
            // Keep them with their own note instead of silently dropping an unattached export.
            if let prefix {
                for asset in assets where (asset.name as NSString).lastPathComponent.hasPrefix(prefix) && !used.contains(asset.name) {
                    let alias = attachment(asset)
                    body += "\n\n![](" + alias + ")"
                }
            }
            return Note(id: id, title: title, folder: folder == "." ? "" : folder, markdown: body, assets: attached, legacyCreatedAt: created)
        }
        let unlinked = assets.filter { !usedInExport.contains($0.name) }
        if !unlinked.isEmpty {
            let kept = unlinked.map { Asset(path: "sync-asset/" + Self.hash(Data($0.name.utf8)).prefix(12) + "-" + Self.safeComponent(($0.name as NSString).lastPathComponent), data: $0.data) }
            let body = kept.map { "![](" + $0.path + ")" }.joined(separator: "\n\n")
            notes.append(Note(id: "export:unlinked-attachments", title: ANSyncText.text("Imported attachments"),
                              markdown: body, assets: kept))
        }
        return Snapshot(completeInventory: true, notes: notes)
    }

    func enqueue(kind: Outbound.Kind, sourceNoteID: String?, title: String, markdown: String, requestID: String) throws -> Outbound {
        guard UUID(uuidString: requestID) != nil, !markdown.isEmpty, markdown.utf8.count <= 8 * 1024 * 1024,
              kind != .append || (sourceNoteID ?? "").hasPrefix("created:") else {
            throw Failure.invalid(ANSyncText.text("Choose a note and enter text to send."))
        }
        return try locked {
            var state = try load(); try recover(&state)
            if kind == .append {
                let created = String((sourceNoteID ?? "").dropFirst("created:".count))
                guard !(state.ambiguousCreationDates ?? []).contains(created),
                      state.entries.values.filter({ $0.legacyCreatedAt == created }).count == 1 else {
                    throw Failure.invalid(ANSyncText.text("This source identity is ambiguous. Create a copy instead."))
                }
            }
            if let existing = state.outbox.first(where: { $0.id == requestID }) {
                guard existing.kind == kind, existing.sourceNoteID == sourceNoteID,
                      existing.title == title, existing.markdown == markdown else {
                    throw Failure.invalid(ANSyncText.text("A queued change ID was reused with different contents."))
                }
                return existing
            }
            guard !state.acknowledged.contains(requestID) else {
                throw Failure.invalid(ANSyncText.text("This change has already been acknowledged."))
            }
            let change = Outbound(id: requestID, kind: kind, sourceNoteID: sourceNoteID, title: title, markdown: markdown)
            state.outbox.append(change); try store(state)
            return change
        }
    }

    func sourceID(for localURL: URL) throws -> String? {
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

    func pendingChanges() throws -> [Outbound] { try locked { try load().outbox } }

    /// A claimed batch has no timeout: a paused Shortcuts permission dialog can outlive any lease.
    /// The owner can explicitly recover an interrupted run only after confirming that it has ended.
    func claimPendingChanges(now _: Date = Date()) throws -> [Outbound] {
        try locked {
            var state = try load()
            guard (state.outboxLeaseIDs ?? []).isEmpty else { return [] }
            let pending = state.outbox.filter { operation in
                guard operation.kind == .append else { return true }
                let created = String((operation.sourceNoteID ?? "").dropFirst("created:".count))
                return !(state.ambiguousCreationDates ?? []).contains(created)
                    && state.entries.values.filter({ $0.legacyCreatedAt == created }).count == 1
            }
            guard !pending.isEmpty else { return [] }
            state.outboxLeaseIDs = pending.map(\.id)
            try store(state)
            return pending
        }
    }

    func resumeInterruptedSend() throws {
        try locked {
            var state = try load()
            state.outboxLeaseIDs = nil
            try store(state)
        }
    }

    func acknowledge(_ ids: [String]) throws {
        try locked {
            var state = try load()
            let known = Set(state.outbox.map(\.id)).union(state.acknowledged)
            guard Set(ids).isSubset(of: known) else { throw Failure.invalid(ANSyncText.text("The acknowledgement names an unknown change.")) }
            state.outbox.removeAll { ids.contains($0.id) }
            state.acknowledged = Array(Set(state.acknowledged).union(ids))
            state.outboxLeaseIDs = state.outboxLeaseIDs?.filter { !ids.contains($0) }
            try store(state)
        }
    }
}
