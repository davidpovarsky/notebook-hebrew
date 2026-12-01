import Foundation
import Observation
#if os(macOS)
import AppKit
#else
import UIKit
#endif

public struct NotebookEditorConfiguration: Sendable, Equatable {
    public var isReadOnly: Bool
    public var supportedCommands: Set<FormatCommand>
    public var toolbarCommands: [FormatCommand]
    public var showsWritingBar: Bool
    public init(isReadOnly: Bool = false,
                supportedCommands: Set<FormatCommand> = Set(FormatCommand.allCases),
                toolbarCommands: [FormatCommand] = [.bold, .italic, .checklist, .table],
                showsWritingBar: Bool = true) {
        self.isReadOnly = isReadOnly
        self.supportedCommands = supportedCommands
        self.toolbarCommands = toolbarCommands
        self.showsWritingBar = showsWritingBar
    }
}

/// An explicit host choice after the original provider proves a pending operation
/// committed and supplies an authoritative current snapshot that may have advanced.
public enum NotebookEditorCommittedDraftPolicy: Sendable, Equatable {
    case keepLocalDraft
    case adoptCurrent
}

/// Events contain presentation identity only, never opaqueState or private document contents.
/// Read session.source explicitly when the host needs a draft for its own recovery mechanism.
public enum NotebookEditorEvent {
    case documentChanged(documentID: String, projectionID: String, revision: String)
    case edited(documentID: String, projectionID: String)
    case saved(documentID: String, revision: String, hasFurtherEdits: Bool)
    case committedSaveResolved(documentID: String, projectionID: String, operationID: UUID,
                               revision: String, draftPolicy: NotebookEditorCommittedDraftPolicy,
                               hasFurtherEdits: Bool)
    case cancelled(documentID: String)
    case selectionChanged(NSRange)
    case editingChanged(Bool)
    case openLink(LinkTarget.Kind)
    case quickLook(URL)
    case showReminder
    case embeddedContentRequested(NotebookEditorEmbeddedContentReference)
    case showTodoReminder(line: Int, part: TodoPart)
}

/// Owns one instance of Notebook's original editor. Storage remains with the injected provider.
/// Keep this session alive when moving its view between a window, pane and full-screen host.
@MainActor @Observable
public final class NotebookEditorSession: NSObject, EditorControllerDelegate {
    @ObservationIgnored public let controller: EditorController
    @ObservationIgnored private let storage: any NotebookEditorStorage
    public private(set) var document: NotebookEditorDocument?
    public private(set) var isBusy = false
    public private(set) var hasUnacknowledgedSave = false
    public private(set) var draftTitle = ""
    public private(set) var selectedRange = NSRange(location: 0, length: 0)
    public var configuration: NotebookEditorConfiguration {
        didSet { applyConfiguration() }
    }
    @ObservationIgnored public var onEvent: ((NotebookEditorEvent) -> Void)?
    @ObservationIgnored public var resolveLink: ((String) -> URL?)?
    @ObservationIgnored public var linkSuggestions: ((String) -> [LinkSuggestion])?
    @ObservationIgnored public var linkToFile: ((URL) -> FileLink?)?
    /// Explicit provider/host asset permission. The SDK also checks document capabilities and the
    /// exact materialized base folder. No permission is inferred from a file URL alone.
    @ObservationIgnored public var mayWriteAssets: ((URL) -> Bool)?
    private var editGeneration = 0
    @ObservationIgnored private var applyingDocument = false
    @ObservationIgnored private var pendingSave: (changes: NotebookEditorChanges, baseline: NotebookEditorDocument)?
    @ObservationIgnored private var isLoadingDocument = false

    public init(storage: any NotebookEditorStorage,
                configuration: NotebookEditorConfiguration = .init(),
                onEvent: ((NotebookEditorEvent) -> Void)? = nil) {
        self.storage = storage
        self.configuration = configuration
        self.onEvent = onEvent
        controller = EditorController()
        super.init()
        controller.delegate = self
        applyConfiguration()
    }

    /// Exact source text. Reading it is explicit so typing does not copy a large document per key.
    public var source: String { controller.text }
    public var hasUnsavedChanges: Bool {
        _ = editGeneration
        guard let document else { return false }
        return hasUnacknowledgedSave || !Self.exactText(controller.text, document.source) || !Self.exactText(currentTitle, document.title)
    }
    private var currentTitle: String {
        document?.capabilities.contains(.editTitle) == true ? controller.titleText : draftTitle
    }
    public var canSave: Bool { document != nil && !isBusy && !configuration.isReadOnly && hasUnsavedChanges }
    /// Presentation identity for the exact unresolved save, without its private contents.
    public var pendingSaveOperationID: UUID? {
        _ = hasUnacknowledgedSave
        return pendingSave?.changes.operationID
    }

    /// Keeps the current document and its draft if loading fails or is cancelled.
    public func open(documentID: String, discardingUnsavedChanges: Bool = false) async throws {
        try prepareToOpen(discardingUnsavedChanges: discardingUnsavedChanges)
        isBusy = true
        isLoadingDocument = true
        applyConfiguration()
        defer { isBusy = false; isLoadingDocument = false; applyConfiguration() }
        let loaded = try await storage.load(documentID: documentID)
        try Task.checkCancellation()
        guard Self.exactText(loaded.documentID, documentID), !loaded.projectionID.isEmpty, !loaded.revision.isEmpty else {
            throw NotebookEditorError.invalidStorageResponse
        }
        install(loaded)
    }

    /// The caller owns/reuses the request if acknowledgement of creation is lost.
    public func create(_ request: NotebookEditorCreateRequest,
                       discardingUnsavedChanges: Bool = false) async throws {
        guard !configuration.isReadOnly else { throw NotebookEditorError.readOnly }
        try prepareToOpen(discardingUnsavedChanges: discardingUnsavedChanges)
        isBusy = true
        isLoadingDocument = true
        applyConfiguration()
        defer { isBusy = false; isLoadingDocument = false; applyConfiguration() }
        let created = try await storage.create(request: request)
        // A successful create is already durable, even if the caller cancelled during the await.
        guard !created.documentID.isEmpty, !created.projectionID.isEmpty, !created.revision.isEmpty else {
            throw NotebookEditorError.invalidStorageResponse
        }
        install(created)
    }

    /// Saves one captured edit. Typing can continue during the await; newer edits remain dirty.
    /// After an unknown error, calling again retries exactly the same operation before a later edit.
    @discardableResult
    public func save() async throws -> NotebookEditorDocument {
        guard !isBusy else { throw NotebookEditorError.busy }
        guard let baseline = document else { throw NotebookEditorError.noDocument }
        guard !configuration.isReadOnly else { throw NotebookEditorError.readOnly }
        if pendingSave == nil {
            let sourceChange = Self.exactText(controller.text, baseline.source) ? nil : controller.text
            let title = currentTitle
            let titleChange = Self.exactText(title, baseline.title) ? nil : title
            if sourceChange == nil && titleChange == nil { return baseline }
            if sourceChange != nil && !baseline.capabilities.contains(.editSource) { throw NotebookEditorError.readOnly }
            if titleChange != nil && !baseline.capabilities.contains(.editTitle) { throw NotebookEditorError.readOnly }
            draftTitle = title
            pendingSave = (NotebookEditorChanges(source: sourceChange, title: titleChange), baseline)
            hasUnacknowledgedSave = true
        }
        guard let request = pendingSave else { throw NotebookEditorError.unresolvedSave }
        isBusy = true
        defer { isBusy = false; applyConfiguration() }
        do {
            let saved = try await storage.save(changes: request.changes, basedOn: request.baseline)
            guard Self.exactText(saved.documentID, request.baseline.documentID),
                  Self.exactText(saved.projectionID, request.baseline.projectionID),
                  saved.syntax == request.baseline.syntax,
                  !saved.revision.isEmpty, !Self.exactText(saved.revision, request.baseline.revision),
                  Self.exactText(saved.source, request.changes.source ?? request.baseline.source),
                  Self.exactText(saved.title, request.changes.title ?? request.baseline.title) else {
                throw NotebookEditorError.invalidStorageResponse
            }
            let latestTitle = currentTitle
            document = saved
            pendingSave = nil
            hasUnacknowledgedSave = false
            // Do not reload: that would erase an edit/selection made while save was awaiting storage.
            draftTitle = latestTitle
            controller.updateAssetBaseURL(saved.assetBaseURL)
            editGeneration += 1
            onEvent?(.saved(documentID: saved.documentID, revision: saved.revision, hasFurtherEdits: hasUnsavedChanges))
            return saved
        } catch {
            // Only the provider's explicit no-write errors release this operation. A timeout or
            // cancellation may follow a committed write and must keep its operation ID and baseline.
            if error is NotebookEditorStorageError {
                pendingSave = nil
                hasUnacknowledgedSave = false
            }
            throw error
        }
    }

    /// Resolves a known committed operation using the provider's authoritative CURRENT
    /// snapshot, after the host has verified the original authored receipt and presented
    /// its reconciliation choice. This method does not itself prove a native commit.
    ///
    /// Keeping the local draft is the default: source/title/selection remain in the native
    /// editor, become dirty against the supplied baseline when different, and are never
    /// automatically rebased or resubmitted. adoptCurrent explicitly discards that draft.
    /// The provider must also resolve this same operation in its own adapter before a
    /// later explicit save; never translate a committed action into a no-write conflict.
    public func resolveCommittedSave(operationID: UUID, currentDocument: NotebookEditorDocument,
                                     draftPolicy: NotebookEditorCommittedDraftPolicy = .keepLocalDraft) throws {
        guard !isBusy else { throw NotebookEditorError.busy }
        guard let pendingSave, hasUnacknowledgedSave,
              pendingSave.changes.operationID == operationID,
              Self.exactText(currentDocument.documentID, pendingSave.baseline.documentID),
              Self.exactText(currentDocument.projectionID, pendingSave.baseline.projectionID),
              currentDocument.syntax == pendingSave.baseline.syntax,
              !currentDocument.revision.isEmpty else {
            throw NotebookEditorError.invalidCommittedResolution
        }
        let latestTitle = currentTitle
        self.pendingSave = nil
        hasUnacknowledgedSave = false
        switch draftPolicy {
        case .keepLocalDraft:
            document = currentDocument
            draftTitle = latestTitle
            controller.updateAssetBaseURL(currentDocument.assetBaseURL)
            editGeneration += 1
            applyConfiguration()
        case .adoptCurrent:
            install(currentDocument, notify: false)
        }
        onEvent?(.committedSaveResolved(documentID: currentDocument.documentID,
            projectionID: currentDocument.projectionID, operationID: operationID,
            revision: currentDocument.revision, draftPolicy: draftPolicy,
            hasFurtherEdits: hasUnsavedChanges))
    }

    /// Discards only uncommitted local edits. It never claims to cancel a remote write.
    public func cancelEditing() throws {
        guard !isBusy else { throw NotebookEditorError.busy }
        guard pendingSave == nil else { throw NotebookEditorError.unresolvedSave }
        guard let document else { throw NotebookEditorError.noDocument }
        install(document, notify: false)
        onEvent?(.cancelled(documentID: document.documentID))
    }

    public func perform(_ command: FormatCommand) {
        guard document?.capabilities.contains(.editSource) == true,
              !configuration.isReadOnly, !isLoadingDocument,
              configuration.supportedCommands.contains(command) else { return }
        controller.beginEditing(then: command)
    }

    /// UTF-16 source coordinates, matching TextKit and NSRange. Invalid input is rejected.
    public func select(_ range: NSRange) throws {
        guard document != nil else { throw NotebookEditorError.noDocument }
        guard controller.selectSourceRange(range) else { throw NotebookEditorError.invalidSelection }
    }

    /// An explicit host text edit uses the same undo, parsing and delegate path as native typing.
    public func replaceSelection(with text: String) throws {
        guard document != nil else { throw NotebookEditorError.noDocument }
        guard !controller.isReadOnly else { throw NotebookEditorError.readOnly }
        guard controller.replace(controller.sourceSelection, with: text) else { throw NotebookEditorError.invalidSelection }
    }

    /// The host/runtime remains the capability authority. This callback mounts only a reference
    /// belonging to this exact document projection and keeps its original instance identity.
    @discardableResult
    public func activateEmbeddedContent(_ reference: NotebookEditorEmbeddedContentReference) -> Bool {
        guard let document, Self.exactText(document.documentID, reference.documentID),
              Self.exactText(document.projectionID, reference.projectionID),
              !reference.instanceID.isEmpty else { return false }
        onEvent?(.embeddedContentRequested(reference))
        return true
    }

    /// Source and title are provider-owned exact text. Swift String equality folds
    /// canonically equivalent Unicode, which must not hide an edit or accept a
    /// normalized acknowledgement for different bytes.
    nonisolated static func exactText(_ lhs: String, _ rhs: String) -> Bool {
        lhs.utf8.elementsEqual(rhs.utf8)
    }

    private func prepareToOpen(discardingUnsavedChanges: Bool) throws {
        guard !isBusy else { throw NotebookEditorError.busy }
        guard pendingSave == nil else { throw NotebookEditorError.unresolvedSave }
        guard discardingUnsavedChanges || !hasUnsavedChanges else { throw NotebookEditorError.unsavedChanges }
    }

    private func install(_ loaded: NotebookEditorDocument, notify: Bool = true) {
        applyingDocument = true
        document = loaded
        draftTitle = loaded.title
        controller.load(text: loaded.source, folder: loaded.assetBaseURL, title: loaded.title, meta: "", syntax: loaded.syntax)
        selectedRange = controller.sourceSelection
        editGeneration += 1
        applyingDocument = false
        applyConfiguration()
        if notify { onEvent?(.documentChanged(documentID: loaded.documentID, projectionID: loaded.projectionID, revision: loaded.revision)) }
    }

    private func applyConfiguration() {
        controller.isReadOnly = configuration.isReadOnly || isLoadingDocument || document == nil
            || document?.capabilities.contains(.editSource) != true
        controller.allowsTitleEditing = document?.capabilities.contains(.editTitle) == true
        controller.supportedCommands = configuration.supportedCommands
        #if os(iOS)
        // A restricted host supplies its selected native toolbar actions; the full app writing
        // bar includes other app-level commands and is only shown for the unrestricted command set.
        controller.textView.inputAccessoryView = configuration.showsWritingBar
            && configuration.supportedCommands == Set(FormatCommand.allCases)
            ? controller.writingBar : nil
        if controller.textView.isFirstResponder { controller.textView.reloadInputViews() }
        #endif
    }

    public func editorTextDidChange(_ editor: EditorController) {
        guard !applyingDocument, let document else { return }
        editGeneration += 1
        onEvent?(.edited(documentID: document.documentID, projectionID: document.projectionID))
    }
    public func editorTitleDidChange(_ editor: EditorController) {
        guard !applyingDocument, let document, document.capabilities.contains(.editTitle),
              !configuration.isReadOnly else { return }
        draftTitle = editor.titleText
        editGeneration += 1
        onEvent?(.edited(documentID: document.documentID, projectionID: document.projectionID))
    }
    public func editorSelectionDidChange(_ editor: EditorController) {
        guard !applyingDocument else { return }
        let range = editor.sourceSelection
        guard range != selectedRange else { return }
        selectedRange = range
        onEvent?(.selectionChanged(range))
    }
    public func editor(_ editor: EditorController, commitTitle title: String) {
        guard let document, document.capabilities.contains(.editTitle), !configuration.isReadOnly else { return }
        guard !Self.exactText(draftTitle, title) else { return }
        draftTitle = title
        editor.setTitle(title)
        editGeneration += 1
        onEvent?(.edited(documentID: document.documentID, projectionID: document.projectionID))
    }
    public func editor(_ editor: EditorController, open target: LinkTarget.Kind) { onEvent?(.openLink(target)) }
    public func editor(_ editor: EditorController, quickLook url: URL) { onEvent?(.quickLook(url)) }
    public func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { linkSuggestions?(query) ?? [] }
    public func editor(_ editor: EditorController, resolve target: String) -> URL? { resolveLink?(target) }
    public func editor(_ editor: EditorController, linkTo url: URL) -> FileLink? { linkToFile?(url) }
    public func editorNoteName(_ editor: EditorController) -> String { draftTitle }
    public func editorEditingDidChange(_ editor: EditorController) { onEvent?(.editingChanged(editor.isFocused || editor.isEditingTitle)) }
    public func editorShowReminder(_ editor: EditorController) { onEvent?(.showReminder) }
    public func editor(_ editor: EditorController, showTodoReminderOnLine line: Int, part: TodoPart) {
        onEvent?(.showTodoReminder(line: line, part: part))
    }
    public func editor(_ editor: EditorController, mayWriteIn folder: URL) -> Bool {
        guard !configuration.isReadOnly, document?.capabilities.contains([.editSource, .importAttachments]) == true,
              document?.assetBaseURL?.standardizedFileURL == folder.standardizedFileURL else { return false }
        return mayWriteAssets?(folder) == true
    }
    #if os(iOS)
    public func editor(_ editor: EditorController, askToWriteIn folder: URL) async -> Bool {
        self.editor(editor, mayWriteIn: folder)
    }
    #endif
}
