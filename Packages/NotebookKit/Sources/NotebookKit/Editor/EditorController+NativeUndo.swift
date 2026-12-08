import Foundation

/// The original manager still owns grouping, ordering and the synchronous reciprocal registrations.
/// This is only an admission gate before its undo()/redo() call begins.
enum NotebookNativeUndoDirection {
    case undo
    case redo

    @MainActor
    func perform(in manager: UndoManager) {
        switch self {
        case .undo: if manager.canUndo { manager.undo() }
        case .redo: if manager.canRedo { manager.redo() }
        }
    }
}

extension Workspace {
    /// A window's native manager may contain file changes as well as text. Join all live note owners before
    /// letting that manager enter its synchronous replay; the existing file queue still coordinates the writes.
    /// Capturing the original manager prevents a focus change during the join from redirecting the request.
    func deferNativeUndo(in manager: UndoManager, direction: NotebookNativeUndoDirection,
                         isCurrent: @escaping @MainActor () -> Bool) -> Bool {
        let expectedNote = note
        let expectedLoad = editor.loadCount
        return deferEmbeddedContentAuthorityChange { [self] in
            guard note === expectedNote, editor.loadCount == expectedLoad, isCurrent() else {
                reportEmbeddedContentFailure(NotebookEmbeddedContentLifecycleError.changedDocument)
                return
            }
            direction.perform(in: manager)
        }
    }
}

extension EditorController {
    /// Returns true when the original caller must return without touching its undo stack yet.
    /// The native text view and UIKit's manager both use this gate, including the system's Undo gestures.
    func deferNativeUndo(in manager: UndoManager, direction: NotebookNativeUndoDirection) -> Bool {
        let expectedLoad = loadCount
        let hadDelegate = delegate != nil
        let stillCurrent: @MainActor () -> Bool = { [weak self, weak manager, weak owner = delegate] in
            guard let self, let manager else { return false }
            guard !hadDelegate || owner != nil else { return false }
            return self.loadCount == expectedLoad && self.textView.undoManager === manager && self.delegate === owner
        }
        if let workspace = delegate as? Workspace {
            return workspace.deferNativeUndo(in: manager, direction: direction, isCurrent: stillCurrent)
        }
        #if os(macOS)
        if let owner = delegate as? FileWindowController {
            let note = owner.noteDocument
            return Workspace.shared.deferNativeUndo(in: manager, direction: direction) { [weak owner] in
                stillCurrent() && owner?.noteDocument === note && note.isEmbeddedContentDraftEditable
            }
        }
        #endif

        // An SDK host can bind its own native NoteDocument without a Notebook window. Use the same serial
        // coordinator, retaining that exact authority across the operation; do not substitute Workspace's note.
        guard let binding = embeddedContentBinding, needsEmbeddedContentDrain else { return false }
        let workspace = Workspace.shared
        guard !workspace.embeddedContentLifecycle.applying else { return false }
        let task = workspace.embeddedContentLifecycle.enqueue { [self] in
            guard stillCurrent(), embeddedContentBinding === binding,
                  let document = binding.document, document.isEmbeddedContentWritable,
                  !isReadOnly, !isWaitingForText else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            let originalURL = document.url
            try await closeEmbeddedContent()
            guard stillCurrent(), embeddedContentBinding == nil,
                  document.isEmbeddedContentWritable, document.url == originalURL,
                  !isReadOnly, !isWaitingForText else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            let draftBeforeReplay = document.text
            workspace.embeddedContentLifecycle.apply { direction.perform(in: manager) }

            // Original Undo callbacks are synchronous host code. They can load another editor context or
            // install a different authority; the retired renderer must never be rebound over that decision.
            guard stillCurrent(), embeddedContentBinding == nil,
                  document.isEmbeddedContentWritable, document.url == originalURL,
                  !isReadOnly, !isWaitingForText else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            let sourceAfterReplay = text
            let currentDraft = document.text
            guard currentDraft.utf8.elementsEqual(draftBeforeReplay.utf8)
                    || currentDraft.utf8.elementsEqual(sourceAfterReplay.utf8) else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            // The SDK delegate reports an edit, but need not synchronously update this native draft. Keep
            // that draft through its original update/history/save path; this is not a provider save or ACK.
            if !currentDraft.utf8.elementsEqual(sourceAfterReplay.utf8) {
                document.update(text: sourceAfterReplay)
            }
            guard stillCurrent(), embeddedContentBinding == nil,
                  document.isEmbeddedContentWritable, document.url == originalURL,
                  document.text.utf8.elementsEqual(sourceAfterReplay.utf8),
                  !isReadOnly, !isWaitingForText else {
                throw NotebookEmbeddedContentLifecycleError.changedDocument
            }
            try configureEmbeddedContent(document: document, allowedAppIDs: binding.allowedAppIDs,
                                         factory: binding.factory)
        }
        workspace.reportEmbeddedContentResult(task)
        return true
    }
}
