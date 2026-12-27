import Foundation
import CryptoKit

/// The original renderer remaps its own opaque document and instance identities for an independent copy.
public typealias NotebookEmbeddedContentDuplicateRemapper = @MainActor (String, NoteSyntax) throws -> String

@MainActor
struct NotebookEmbeddedContentConfiguration {
    let allowedAppIDs: Set<String>
    let factory: @MainActor (EditorController) -> NotebookEmbeddedContentFactory
    let remapDuplicate: NotebookEmbeddedContentDuplicateRemapper?
}

/// Serializes native ownership changes. Cancelling a caller never releases an in-flight renderer or file write.
/// Navigation has a separate generation: a newer destination can supersede an older destination, but never its write.
@MainActor
final class NotebookEmbeddedContentLifecycle {
    var configuration: NotebookEmbeddedContentConfiguration?
    private(set) var pending = 0
    private(set) var navigation: UInt64 = 0
    var applying = false
    var fileMutations = 0
    var saveAfterMutation = false
    var waitingForMutation: [CheckedContinuation<Void, Never>] = []
    #if DEBUG
    var onFailure: ((Error) -> Void)?
    #endif
    private var tail: Task<Void, Never>?

    func nextNavigation() -> UInt64 {
        navigation &+= 1
        return navigation
    }

    func enqueue<T: Sendable>(_ operation: @escaping @MainActor () async throws -> T) -> Task<T, Error> {
        let previous = tail
        pending += 1
        let task = Task { @MainActor in
            await previous?.value
            defer { self.pending -= 1 }
            return try await operation()
        }
        tail = Task { @MainActor in _ = await task.result }
        return task
    }

    func apply(_ action: () -> Void) {
        let wasApplying = applying
        applying = true
        defer { applying = wasApplying }
        action()
    }
}

enum NotebookEmbeddedContentLifecycleError: Error {
    case changedDocument
    case changedConflict
    case supersededNavigation
    case duplicateNeedsRemapper
    case invalidDuplicate
}

/// A copy is prepared before the original coordinated writer runs. Every copied note is byte-checked while that
/// writer still owns the destination, including ordinary notes that could otherwise gain a block in the meantime.
struct NotebookEmbeddedContentCopyPlan: Sendable {
    struct File: Sendable {
        let path: String
        let digest: Data
        let replacement: Data?
    }
    let files: [File]

    nonisolated static func notes(in root: URL) throws -> [(path: String, url: URL)] {
        let keys: Set<URLResourceKey> = [.isDirectoryKey, .isRegularFileKey, .isSymbolicLinkKey]
        let values = try root.resourceValues(forKeys: keys)
        guard values.isSymbolicLink != true else { return [] }
        guard values.isDirectory == true else {
            return NoteSyntax.isNote(pathExtension: root.pathExtension) ? [("", root)] : []
        }
        var failure: Error?
        guard let enumerator = FileManager.default.enumerator(at: root, includingPropertiesForKeys: Array(keys), options: [],
            errorHandler: { _, error in failure = error; return false }) else {
            throw NotebookEmbeddedContentLifecycleError.invalidDuplicate
        }
        var result: [(path: String, url: URL)] = []
        let prefix = root.standardizedFileURL.path + "/"
        for case let url as URL in enumerator {
            let attributes = try url.resourceValues(forKeys: keys)
            if attributes.isSymbolicLink == true { enumerator.skipDescendants(); continue }
            guard attributes.isRegularFile == true, NoteSyntax.isNote(pathExtension: url.pathExtension) else { continue }
            let path = url.standardizedFileURL.path
            guard path.hasPrefix(prefix) else { throw NotebookEmbeddedContentLifecycleError.invalidDuplicate }
            result.append((String(path.dropFirst(prefix.count)), url))
        }
        if let failure { throw failure }
        return result.sorted { $0.path < $1.path }
    }

    nonisolated func apply(to copy: URL) throws {
        let actual = try Self.notes(in: copy)
        guard actual.map(\.path) == files.map(\.path) else { throw NotebookEmbeddedContentLifecycleError.invalidDuplicate }
        for (expected, actual) in zip(files, actual) {
            let data = try Data(contentsOf: actual.url)
            guard Data(SHA256.hash(data: data)) == expected.digest else { throw NotebookEmbeddedContentLifecycleError.invalidDuplicate }
            if let replacement = expected.replacement { try FileOperations.replace(actual.url, with: replacement) }
        }
    }
}

extension Workspace {
    /// Installs the original renderer for every native Notebook editor. Initial installation is synchronous.
    /// Replacing a live authority first joins its pending input and native writes; a failure keeps the old authority.
    public func installEmbeddedContent(allowedAppIDs: Set<String>, factory: @escaping NotebookEmbeddedContentFactory,
                                      remapDuplicate: NotebookEmbeddedContentDuplicateRemapper? = nil) {
        let next = NotebookEmbeddedContentConfiguration(allowedAppIDs: allowedAppIDs, factory: { _ in factory },
                                                       remapDuplicate: remapDuplicate)
        installEmbeddedContent(next)
    }

    /// Issues a capability from each actual native editor, including separate FileWindows.
    /// A Workspace-wide factory must not capture the main editor on behalf of another window.
    public func installBoundEmbeddedContent(allowedAppIDs: Set<String>,
                                           factory: @escaping NotebookEmbeddedContentBoundFactory,
                                           remapDuplicate: NotebookEmbeddedContentDuplicateRemapper? = nil) {
        let next = NotebookEmbeddedContentConfiguration(
            allowedAppIDs: allowedAppIDs,
            factory: { target in target.makeBoundEmbeddedContentFactory(factory) },
            remapDuplicate: remapDuplicate)
        installEmbeddedContent(next)
    }

    private func installEmbeddedContent(_ next: NotebookEmbeddedContentConfiguration) {
        guard embeddedContentLifecycle.configuration != nil || embeddedContentLifecycle.pending > 0 else {
            embeddedContentLifecycle.configuration = next
            bindOpenEmbeddedContent()
            return
        }
        let task = embeddedContentLifecycle.enqueue { [self] in
            do {
                try await closeAllEmbeddedContent()
                embeddedContentLifecycle.configuration = next
                bindOpenEmbeddedContent()
            } catch {
                // A previously drained window can safely regain its old factory from its saved source.
                bindOpenEmbeddedContent()
                throw error
            }
        }
        reportEmbeddedContentResult(task)
    }

    /// Joins original input frontiers and the native atomic persistence receipts in all open note windows.
    public func flushEmbeddedContent() async throws {
        try await embeddedContentLifecycle.enqueue { [self] in
            try await editor.flushWorkspaceContent()
            #if os(macOS)
            try await FileWindows.shared.flushEmbeddedContent()
            #endif
        }.value
    }

    /// No mini app has input to join and nothing waits in the queue: notes are saved at once, as without mini apps.
    var savesWithoutEmbeddedContent: Bool {
        !editor.needsEmbeddedContentDrain && !hasEmbeddedContentFileWindows
            && embeddedContentLifecycle.pending == 0 && embeddedContentLifecycle.fileMutations == 0
    }

    /// The lifecycle-aware background/termination boundary. A rejected drain never marks the workspace as quit.
    public func saveAllWithEmbeddedContent(quitting: Bool = false) async throws {
        let completed = try await embeddedContentLifecycle.enqueue { [self] in
            if embeddedContentLifecycle.fileMutations > 0 {
                guard !quitting else { return false }
                guard !editor.needsEmbeddedContentDrain, !hasEmbeddedContentFileWindows else {
                    throw NotebookEmbeddedContentError.notDurable
                }
                // Protect the draft under the native background task even if the scene lease ends first.
                embeddedContentLifecycle.saveAfterMutation = true
                embeddedContentLifecycle.apply { saveAll() }
                return true
            }
            if quitting {
                do { try await closeAllEmbeddedContent() }
                catch { bindOpenEmbeddedContent(); throw error }
            } else {
                try await editor.flushWorkspaceContent()
                #if os(macOS)
                try await FileWindows.shared.flushEmbeddedContent()
                #endif
            }
            embeddedContentLifecycle.apply { saveAll(quitting: quitting) }
            return true
        }.value
        if !completed {
            // Wait outside the lifecycle queue so a nested file operation can finish.
            if embeddedContentLifecycle.fileMutations > 0 {
                await withCheckedContinuation { embeddedContentLifecycle.waitingForMutation.append($0) }
            }
            try await saveAllWithEmbeddedContent(quitting: quitting)
        }
    }

    /// Uses the existing native problem presentation; no private payload or renderer diagnostic is shown.
    func reportEmbeddedContentFailure(_ error: Error) {
        if case NotebookEmbeddedContentLifecycleError.supersededNavigation = error { return }
        #if DEBUG
        if let observe = embeddedContentLifecycle.onFailure { observe(error); return }
        #endif
        let message: String
        switch error {
        case NotebookEmbeddedContentLifecycleError.changedConflict:
            message = String(localized: "This note changed again. Your draft is kept. Review the latest version before choosing.", bundle: .module)
        case NotebookEmbeddedContentLifecycleError.duplicateNeedsRemapper,
             NotebookEmbeddedContentLifecycleError.invalidDuplicate:
            message = String(localized: "This mini app cannot be duplicated yet. The original note is unchanged.", bundle: .module)
        default:
            message = String(localized: "Your changes could not be saved. Keep this note open and try again.", bundle: .module)
        }
        report(String(localized: "The note is still open.", bundle: .module), message)
    }

    func reportEmbeddedContentResult(_ task: Task<Void, Error>) {
        Task { @MainActor [weak self] in
            do { try await task.value }
            catch { self?.reportEmbeddedContentFailure(error) }
        }
    }

    func bindEmbeddedContent(_ document: NoteDocument, editor target: EditorController) {
        guard let configuration = embeddedContentLifecycle.configuration,
              embeddedContentLifecycle.fileMutations == 0,
              document.isEmbeddedContentWritable, !target.isReadOnly, !target.isWaitingForText else { return }
        do {
            // The original editor may have typed ahead of its note when configuration is first installed.
            document.update(text: target.text)
            try target.configureEmbeddedContent(document: document, allowedAppIDs: configuration.allowedAppIDs,
                                                factory: configuration.factory(target))
        } catch { reportEmbeddedContentFailure(error) }
    }

    func bindOpenEmbeddedContent() {
        if let note { bindEmbeddedContent(note, editor: editor) }
        #if os(macOS)
        FileWindows.shared.bindEmbeddedContent()
        #endif
    }

    private func closeAllEmbeddedContent() async throws {
        try await editor.closeEmbeddedContentForTransition()
        #if os(macOS)
        try await FileWindows.shared.closeEmbeddedContent()
        #endif
    }

    var hasEmbeddedContentFileWindows: Bool {
        #if os(macOS)
        FileWindows.shared.needsEmbeddedContentDrain
        #else
        false
        #endif
    }

    /// Removing a location releases shared authority, including any note from it open in a separate Mac window.
    func deferEmbeddedContentAuthorityChange(_ action: @escaping @MainActor () -> Void) -> Bool {
        guard !embeddedContentLifecycle.applying,
              editor.needsEmbeddedContentDrain || hasEmbeddedContentFileWindows || embeddedContentLifecycle.pending > 0 else { return false }
        let task = embeddedContentLifecycle.enqueue { [self] in
            do {
                try await closeAllEmbeddedContent()
                embeddedContentLifecycle.apply(action)
                bindOpenEmbeddedContent()
            } catch {
                bindOpenEmbeddedContent()
                throw error
            }
        }
        reportEmbeddedContentResult(task)
        return true
    }

    /// Returns true only when the caller must return now. The captured mutation is replayed after a successful join.
    /// Synchronous callers retain their existing behavior for ordinary notes without a live embedded frontier.
    func deferEmbeddedContentTransition(_ action: @escaping @MainActor () -> Void) -> Bool {
        guard !embeddedContentLifecycle.applying else { return false }
        let request = embeddedContentLifecycle.nextNavigation()
        guard editor.needsEmbeddedContentDrain || embeddedContentLifecycle.pending > 0 else { return false }
        let expectedNote = note
        let expectedLoad = editor.loadCount
        let task = embeddedContentLifecycle.enqueue { [self] in
            guard request == embeddedContentLifecycle.navigation else { return }
            guard note === expectedNote, editor.loadCount == expectedLoad else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            do {
                try await editor.closeEmbeddedContentForTransition()
                guard note === expectedNote, editor.loadCount == expectedLoad else {
                    throw NotebookEmbeddedContentLifecycleError.changedDocument
                }
                guard request == embeddedContentLifecycle.navigation else {
                    bindOpenEmbeddedContent()
                    return
                }
                embeddedContentLifecycle.apply(action)
                bindOpenEmbeddedContent()
            } catch {
                bindOpenEmbeddedContent()
                throw error
            }
        }
        reportEmbeddedContentResult(task)
        return true
    }

    /// A specific editor's Undo, version restoration or close. This operation is ordered, never silently superseded.
    func deferEmbeddedContentMutation(editor target: EditorController, isCurrent: @escaping @MainActor () -> Bool,
                                      _ action: @escaping @MainActor () -> Void) -> Bool {
        guard !embeddedContentLifecycle.applying,
              target.needsEmbeddedContentDrain || embeddedContentLifecycle.pending > 0 else { return false }
        let expectedLoad = target.loadCount
        let task = embeddedContentLifecycle.enqueue { [self] in
            guard isCurrent(), target.loadCount == expectedLoad else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            do {
                try await target.closeEmbeddedContentForTransition()
                guard isCurrent(), target.loadCount == expectedLoad else {
                    throw NotebookEmbeddedContentLifecycleError.changedDocument
                }
                embeddedContentLifecycle.apply(action)
                bindOpenEmbeddedContent()
            } catch {
                bindOpenEmbeddedContent()
                throw error
            }
        }
        reportEmbeddedContentResult(task)
        return true
    }

    /// File operations already have an original serial queue. Join affected renderer input before it begins moving,
    /// closing or copying any native document; the caller rebinds after the original file operation finishes.
    func prepareEmbeddedContentFileMutation(atOrInside url: URL, forCopy: Bool = false) async throws {
        try await embeddedContentLifecycle.enqueue { [self] in
            do {
                if let note, FileNode.isSameOrInside(note.url, url) {
                    try await editor.closeEmbeddedContentForTransition(forCopy: forCopy)
                }
                #if os(macOS)
                try await FileWindows.shared.closeEmbeddedContent(atOrInside: url, forCopy: forCopy)
                #endif
                embeddedContentLifecycle.fileMutations += 1
            } catch {
                bindOpenEmbeddedContent()
                throw error
            }
        }.value
    }

    func finishEmbeddedContentFileMutation() {
        precondition(embeddedContentLifecycle.fileMutations > 0)
        embeddedContentLifecycle.fileMutations -= 1
        guard embeddedContentLifecycle.fileMutations == 0 else { return }
        bindOpenEmbeddedContent()
        if embeddedContentLifecycle.saveAfterMutation {
            embeddedContentLifecycle.saveAfterMutation = false
            saveAll()
        }
        let waiting = embeddedContentLifecycle.waitingForMutation
        embeddedContentLifecycle.waitingForMutation = []
        for waiter in waiting { waiter.resume() }
    }

    /// A new native note is created only after the current input is safe. A later user destination can supersede
    /// opening the newly created file without cancelling either the input write or the file creation.
    func prepareEmbeddedContentCreation(_ request: UInt64) async throws {
        let expectedNote = note
        let expectedLoad = editor.loadCount
        try await embeddedContentLifecycle.enqueue { [self] in
            guard request == embeddedContentLifecycle.navigation else { throw NotebookEmbeddedContentLifecycleError.supersededNavigation }
            guard note === expectedNote, editor.loadCount == expectedLoad else { throw NotebookEmbeddedContentLifecycleError.changedDocument }
            try await editor.closeEmbeddedContentForTransition()
            guard request == embeddedContentLifecycle.navigation else { throw NotebookEmbeddedContentLifecycleError.supersededNavigation }
            guard note === expectedNote, editor.loadCount == expectedLoad else { throw NotebookEmbeddedContentLifecycleError.changedDocument }
        }.value
    }

    /// A conflict is an explicit user decision. Drain into the existing local draft before the original resolver
    /// keeps this version, both versions or the other version. This input-only join is never a durability ACK.
    func resolveEmbeddedContentConflict(_ resolution: NoteDocument.Resolution, document: NoteDocument,
                                        editor target: EditorController, approvedConflict: NoteDocument.Conflict,
                                        isCurrent: @escaping @MainActor () -> Bool) {
        let expectedLoad = target.loadCount
        let task = embeddedContentLifecycle.enqueue { [self] in
            guard isCurrent(), target.loadCount == expectedLoad else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            guard sameEmbeddedContentConflict(document.conflict, approvedConflict) else {
                throw NotebookEmbeddedContentLifecycleError.changedConflict
            }
            try await target.drainEmbeddedContentInput()
            guard isCurrent(), target.loadCount == expectedLoad else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            // A newer remote version can arrive while its original fields are being drained. A decision approved
            // for the previous version never authorizes accepting or overwriting that new conflict.
            guard sameEmbeddedContentConflict(document.conflict, approvedConflict) else {
                throw NotebookEmbeddedContentLifecycleError.changedConflict
            }
            document.update(text: target.text)
            let resolved = document.resolve(resolution)
            target.reload(text: resolved)
            bindEmbeddedContent(document, editor: target)
            try await target.flushWorkspaceContent()
        }
        reportEmbeddedContentResult(task)
    }

    private func sameEmbeddedContentConflict(_ current: NoteDocument.Conflict?, _ approved: NoteDocument.Conflict) -> Bool {
        guard let current else { return false }
        return current.date == approved.date && current.otherText.utf8.elementsEqual(approved.otherText.utf8)
            && current.source.utf8.elementsEqual(approved.source.utf8)
    }

    /// Validates that a host remapper did not leave any active identity shared with the original note.
    func sourceForEmbeddedContentDuplicate(_ source: String, syntax: NoteSyntax) throws -> String {
        let original = NotebookEmbeddedContentFormat.scan(source, syntax: syntax)
        guard original.documentID != nil || !original.blocks.isEmpty || !original.issues.isEmpty else { return source }
        guard !original.hasInvalidDocumentIdentity, original.issues.isEmpty,
              let originalID = original.documentID,
              let remap = embeddedContentLifecycle.configuration?.remapDuplicate else {
            throw NotebookEmbeddedContentLifecycleError.duplicateNeedsRemapper
        }
        let result = try remap(source, syntax)
        let copied = NotebookEmbeddedContentFormat.scan(result, syntax: syntax)
        let oldInstances = Set(original.blocks.map { $0.content.reference.instanceID })
        let newInstances = Set(copied.blocks.map { $0.content.reference.instanceID })
        guard !copied.hasInvalidDocumentIdentity, copied.issues.isEmpty,
              let copyID = copied.documentID, copyID != originalID,
              copied.blocks.count == original.blocks.count, newInstances.count == copied.blocks.count,
              oldInstances.isDisjoint(with: newInstances),
              zip(original.blocks, copied.blocks).allSatisfy({ pair in
                  pair.0.content.reference.appID.utf8.elementsEqual(pair.1.content.reference.appID.utf8)
              }) else { throw NotebookEmbeddedContentLifecycleError.invalidDuplicate }
        return result
    }

    func prepareEmbeddedContentCopy(from url: URL) async throws -> NotebookEmbeddedContentCopyPlan {
        let notes = try await Task.detached(priority: .userInitiated) { try NotebookEmbeddedContentCopyPlan.notes(in: url) }.value
        var files: [NotebookEmbeddedContentCopyPlan.File] = []
        for note in notes {
            let read = try await Task.detached(priority: .userInitiated) { () -> (digest: Data, source: String?) in
                let data = try Data(contentsOf: note.url)
                let text = NoteDocument.decode(data)
                let candidate = text.flatMap { $0.contains("notebook-document:") || $0.contains("notebook-miniapp:") ? $0 : nil }
                return (Data(SHA256.hash(data: data)), candidate)
            }.value
            let remapped = try read.source.map { try sourceForEmbeddedContentDuplicate($0, syntax: NoteSyntax(url: note.url)) }
            let replacement = remapped.flatMap { text in
                read.source?.utf8.elementsEqual(text.utf8) == true ? nil : Data(text.utf8)
            }
            files.append(.init(path: note.path, digest: read.digest, replacement: replacement))
        }
        return .init(files: files)
    }
}

extension EditorController {
    /// An inactive readable fallback owns no uncommitted renderer fields. Staged native edits still require a receipt.
    var needsEmbeddedContentDrain: Bool {
        guard let binding = embeddedContentBinding else { return false }
        return binding.isFlushing || !binding.staged.isEmpty || binding.mounts.values.contains { $0.session.active }
    }

    // Layout may not have mounted a new block yet. Even an inactive or malformed block keeps the strict path.
    private var plainBinding: NotebookEmbeddedContentBinding? {
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              binding.document?.isEmbeddedContentWritable == true, !needsEmbeddedContentDrain,
              binding.mounts.isEmpty, embeddedContentScan.metadataLines.isEmpty else { return nil }
        return binding
    }

    func closeEmbeddedContentForTransition(forCopy: Bool = false) async throws {
        // Copies still require the exact source, including any input during the save.
        if forCopy { return try await closeEmbeddedContent() }
        try await flushWorkspaceContent()
        retireEmbeddedContent()
    }

    func flushWorkspaceContent() async throws {
        guard let binding = plainBinding, let document = binding.document else {
            return try await flushEmbeddedContent()
        }
        do {
            binding.isFlushing = true
            defer { binding.isFlushing = false }
            try await document.saveWorkspaceSnapshot(from: self)
        }
        guard plainBinding === binding else { throw NotebookEmbeddedContentError.notDurable }
        if document.hasUnsavedChanges { document.saveNow() }
    }
}
