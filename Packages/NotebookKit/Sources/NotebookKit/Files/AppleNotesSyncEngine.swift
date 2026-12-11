import Foundation
import NotesSyncKit
import NotesRichImport

/// App adapter: retains Notebook's existing Markdown converter and legacy export contract.
/// Persistence, journal, batching and outbox have one implementation in the shared package.
actor AppleNotesSyncEngine {
    typealias Asset = NotesSyncEngine.Asset
    typealias Note = NotesSyncEngine.Note
    typealias Snapshot = NotesSyncEngine.Snapshot
    typealias Receipt = NotesSyncEngine.Receipt
    typealias ExportFile = NotesSyncEngine.ExportFile
    typealias Outbound = NotesSyncEngine.Outbound
    typealias State = NotesSyncEngine.State
    typealias Entry = NotesSyncEngine.Entry
    typealias Failure = NotesSyncEngine.Failure

    private let core: NotesSyncEngine
    init(destination: URL, stateFolder: URL) {
        core = NotesSyncEngine(destination: destination, stateFolder: stateFolder) { text, title, targets in
            AppleNotesImport.convert(text, title: title) { address in
                guard let target = targets[address.removingPercentEncoding ?? address] else { return nil }
                return .asset(target.path, isPicture: target.isPicture)
            }
        }
    }

    static func hash(_ data: Data) -> String { NotesSyncEngine.hash(data) }
    static func safeComponent(_ value: String) -> String { NotesSyncEngine.safeComponent(value) }
    static func canonicalCreationDate(_ value: String) -> String? { NotesSyncEngine.canonicalCreationDate(value) }
    func apply(_ snapshot: Snapshot) async throws -> Receipt { try await core.apply(snapshot) }
    func enqueue(kind: Outbound.Kind, sourceNoteID: String?, title: String, markdown: String, requestID: String) async throws -> Outbound {
        try await core.enqueue(kind: kind, sourceNoteID: sourceNoteID, title: title, markdown: markdown, requestID: requestID)
    }
    func sourceID(for url: URL) async throws -> String? { try await core.sourceID(for: url) }
    func pendingChanges() async throws -> [Outbound] { try await core.pendingChanges() }
    func pendingChangeSnapshot() async throws -> (changes: [Outbound], undoableIDs: Set<String>, claim: NotesSyncEngine.OutboundClaim?) {
        try await core.pendingChangeSnapshot()
    }
    func withdrawPendingChange(_ id: String) async throws { try await core.withdrawPendingChange(id) }
    func claimPendingChanges(now: Date = Date()) async throws -> [Outbound] { try await core.claimPendingChanges(now: now) }
    func resumeInterruptedSend(expectedClaim: NotesSyncEngine.OutboundClaim? = nil) async throws {
        try await core.resumeInterruptedSend(expectedClaim: expectedClaim)
    }
    func acknowledge(_ ids: [String]) async throws { try await core.acknowledge(ids) }
    func prepareBatch(_ request: NotesSyncPrepareRequest, batchSize: Int) async throws -> NotesSyncBatchEnvelope {
        try await core.prepareBatch(request, batchSize: batchSize)
    }
    func obsoleteTriggerWait(_ trigger: NotesSyncTrigger) async throws -> NotesSyncBatchEnvelope? {
        try await core.obsoleteTriggerWait(trigger)
    }
    func authorizeContinuation(_ acknowledged: NotesSyncBatchEnvelope) async throws -> NotesSyncProgress { try await core.authorizeContinuation(acknowledged) }
    func batchProgress() async throws -> NotesSyncProgress? { try await core.batchProgress() }
    func currentCheckpoint() async throws -> NotesSyncCheckpoint? { try await core.currentCheckpoint() }
    func pauseBatch() async throws -> NotesSyncProgress? { try await core.pauseBatch() }
    func pauseBatch(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        try await core.pauseBatch(sessionID: sessionID, leaseEpoch: leaseEpoch)
    }
    func resumeBatch(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        try await core.resumeBatch(sessionID: sessionID, leaseEpoch: leaseEpoch)
    }
    func recoverInterruptedBatch(sessionID: String, leaseEpoch: Int, confirmedPreviousRunEnded: Bool) async throws -> NotesSyncProgress {
        try await core.recoverInterruptedBatch(sessionID: sessionID, leaseEpoch: leaseEpoch, confirmedPreviousRunEnded: confirmedPreviousRunEnded)
    }
    func requestCancellation(sessionID: String, leaseEpoch: Int) async throws -> NotesSyncProgress {
        try await core.requestCancellation(sessionID: sessionID, leaseEpoch: leaseEpoch)
    }
    func confirmCancellationAfterRunEnded(sessionID: String, leaseEpoch: Int,
                                          confirmedPreviousRunEnded: Bool) async throws -> NotesSyncProgress {
        try await core.confirmCancellationAfterRunEnded(sessionID: sessionID, leaseEpoch: leaseEpoch,
                                                       confirmedPreviousRunEnded: confirmedPreviousRunEnded)
    }
    func restartCancelledBatch(sessionID: String, leaseEpoch: Int, confirmedRestart: Bool) async throws -> NotesSyncProgress {
        try await core.restartCancelledBatch(sessionID: sessionID, leaseEpoch: leaseEpoch, confirmedRestart: confirmedRestart)
    }
    func heartbeatBatch(_ prepared: NotesSyncBatchEnvelope) async throws -> NotesSyncProgress { try await core.heartbeatBatch(prepared) }

    func commitBatch(_ prepared: NotesSyncBatchEnvelope, files: [ExportFile]) async throws -> NotesSyncBatchEnvelope {
        let items = try await core.claimedItems(for: prepared)
        do {
            let notes = try Self.batchNotes(prepared, items: items, files: files)
            return try await core.commitBatch(prepared, notes: notes)
        } catch {
            _ = try? await core.recordBatchFailure(prepared)
            throw error
        }
    }

    /// The export names contain opaque identity hashes, not source titles. Binding is taken from the
    /// persisted reservation, so equal sanitized titles and folder names cannot attach content to the wrong note.
    static func batchNotes(_ prepared: NotesSyncBatchEnvelope, items: [NotesSyncManifestItem], files: [ExportFile]) throws -> [Note] {
        guard items.count == prepared.selectedEntries.count, items.count <= 100, files.count <= 10_000,
              files.reduce(0, { $0 + $1.data.count }) <= 128 * 1024 * 1024,
              Set(files.map(\.name)).count == files.count else { throw NotesSyncBatchError.invalidBatch }
        for file in files {
            guard !file.name.isEmpty, (file.name as NSString).lastPathComponent == file.name,
                  !file.name.contains("\u{0}"), !file.name.contains("\\") else { throw NotesSyncBatchError.invalidBatch }
        }
        let exports = Dictionary(uniqueKeysWithValues: files.map { ($0.name, $0) })
        var used = Set<String>()
        var result: [Note] = []
        for (item, selected) in zip(items, prepared.selectedEntries) {
            let basename = selected.exportBasename
            guard basename == "nsync-" + Self.hash(Data(item.identity.utf8)) else { throw NotesSyncBatchError.invalidBatch }
            // A separate explicit suffix prevents changing the interpretation of an old
            // .md + .webarchive receipt when an interrupted legacy ACK is replayed.
            if let rich = exports[basename + ".rich.webarchive"] {
                guard prepared.captureFormat == "webarchive-v1",
                      exports[basename + ".md"] == nil, exports[basename + ".webarchive"] == nil,
                      !files.contains(where: { $0.name.hasPrefix(basename + "^") }) else {
                    throw NotesSyncBatchError.invalidBatch
                }
                let converted = try NotesRichArchive.convert(rich.data)
                let attached = converted.resources.map { Asset(path: $0.path, data: $0.data) }
                guard attached.reduce(0, { $0 + $1.data.count }) <= 64 * 1024 * 1024 else {
                    throw NotesSyncBatchError.invalidBatch
                }
                used.insert(rich.name)
                result.append(Note(id: item.identity, title: item.title, folder: item.folder,
                                   markdown: converted.markdown, assets: attached, legacyCreatedAt: item.createdAt))
                continue
            }
            guard prepared.captureFormat != "webarchive-v1",
                  let markdown = exports[basename + ".md"],
                  markdown.data.count <= 8 * 1024 * 1024,
                  let text = String(data: markdown.data, encoding: .utf8) else { throw NotesSyncBatchError.missingExport }
            used.insert(markdown.name)
            let assets = files.filter { $0.name.hasPrefix(basename + "^") }
            guard assets.reduce(0, { $0 + $1.data.count }) <= 64 * 1024 * 1024 else { throw NotesSyncBatchError.invalidBatch }
            var attached: [Asset] = []
            var aliases: [String: String] = [:]
            for asset in assets {
                used.insert(asset.name)
                let original = String(asset.name.dropFirst(basename.count + 1))
                let unnumbered = original.firstIndex(of: "-").map { String(original[original.index(after: $0)...]) } ?? original
                let alias = "sync-asset/" + Self.hash(Data(asset.name.utf8)).prefix(12) + "-" + Self.safeComponent(unnumbered)
                attached.append(Asset(path: alias, data: asset.data))
                aliases[asset.name] = alias
                // An ambiguous original attachment name is kept separately, never assigned arbitrarily.
                if aliases[unnumbered] == nil { aliases[unnumbered] = alias }
                else { aliases[unnumbered] = "" }
            }
            // The matching Shortcut supplies a raw companion per reserved source.
            // PDFs stay as captured bytes; their URLs are opaque aliases, never paths
            // to open. Existing image exports keep their established conversion route.
            if let archive = exports[basename + ".webarchive"] {
                used.insert(archive.name)
                for pdf in try NotesSyncWebArchive.pdfs(in: archive.data) {
                    let stem = Self.safeComponent((pdf.filename as NSString).deletingPathExtension)
                        .components(separatedBy: CharacterSet(charactersIn: "[]()#?%<>\\\"'").union(.whitespacesAndNewlines))
                        .joined(separator: "_")
                    let key = Data((archive.name + "\u{0}" + pdf.resourcePath).utf8)
                    let alias = "sync-asset/" + Self.hash(key).prefix(12) + "-" + String(stem.prefix(80)) + ".pdf"
                    attached.append(Asset(path: alias, data: pdf.data))
                    let references = Set([pdf.sourceURL, pdf.sourceURL.removingPercentEncoding ?? pdf.sourceURL,
                                          pdf.resourcePath, pdf.filename])
                    for reference in references {
                        if let existing = aliases[reference], existing != alias { aliases[reference] = "" }
                        else if aliases[reference] == nil { aliases[reference] = alias }
                    }
                }
            }
            guard attached.reduce(0, { $0 + $1.data.count }) <= 64 * 1024 * 1024 else {
                throw NotesSyncBatchError.invalidBatch
            }
            var referenced = Set<String>()
            var body = AppleNotesImport.convert(text, title: item.title) { address in
                let decoded = address.removingPercentEncoding ?? address
                guard let alias = aliases[decoded], !alias.isEmpty else { return nil }
                referenced.insert(alias)
                return .asset(alias, isPicture: AppleNotesImport.isPicture(decoded))
            }
            for asset in attached where !referenced.contains(asset.path) {
                let picture = AppleNotesImport.isPicture(asset.path)
                body += "\n\n" + (picture ? "![]" : "[Attachment]") + "(" + asset.path + ")"
            }
            result.append(Note(id: item.identity, title: item.title, folder: item.folder, markdown: body,
                               assets: attached, legacyCreatedAt: item.createdAt))
        }
        guard used.count == files.count else { throw NotesSyncBatchError.invalidBatch }
        return result
    }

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

}
