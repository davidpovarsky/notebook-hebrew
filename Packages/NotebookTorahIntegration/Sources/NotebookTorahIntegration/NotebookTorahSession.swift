import Foundation
import NotebookKit
import Observation
import SwiftUI
import TorahInspectorCore
import TorahInspectorUI

/// Presentation context from the original editor. Neither these values nor the
/// selection nonce grant access to another account, document or editor session.
public struct NotebookTorahEditorContext: Sendable {
    public let id: UUID
    public let documentID: String
    public let projectionID: String
    public let revision: String
    public let selectedRange: NSRange
    public let selectedText: String
}

public enum NotebookTorahFailure: Error, Equatable {
    case unavailable
    case staleContext
    case denied
    case readOnly
    case busy
    case sourceMismatch
    case sourceTooLarge
}

/// A native draft edit, deliberately distinct from a durable storage receipt.
/// Keep the original transfer for the existing source-association owner. This
/// value does not claim the relation was persisted or a remote peer observed it.
public struct NotebookTorahInsertion: Sendable {
    public let context: NotebookTorahEditorContext
    public let source: TorahSourceTransfer
    public let insertedRange: NSRange
    public let insertedText: String
}

/// Borrows ONE existing Notebook editor. NotebookUnifiedEditorStorage can be its
/// storage provider; all saving, CAS, recovery, native undo and format parsing
/// remain in that original session. No document store or tool gateway is added.
@MainActor @Observable
public final class NotebookTorahSession {
    public typealias ValidateHost = @MainActor () throws -> Void
    public typealias AuthorizeInsertion = @MainActor (NotebookTorahEditorContext, TorahSourceTransfer) async throws -> Bool
    public typealias VerifyTransfer = @MainActor (TorahSourceTransfer) async throws -> TorahSourceTransfer

    public let editor: NotebookEditorSession
    public let repository: TorahInspectorRepository
    public var selection: TorahInspectorSelection?
    public var selectedTool: TorahStudyToolID = .commentaries
    public var selectedDetent: TorahInspectorSheetDetent = .medium
    public private(set) var lastInsertion: NotebookTorahInsertion?
    public private(set) var lastFailure: NotebookTorahFailure?

    @ObservationIgnored private let validateHost: ValidateHost
    @ObservationIgnored private let authorizeInsertion: AuthorizeInsertion
    @ObservationIgnored private let verifyTransfer: VerifyTransfer?
    @ObservationIgnored private var capture: Capture?
    @ObservationIgnored private var insertionTask: Task<Void, Never>?
    @ObservationIgnored private var insertionActionID: UUID?
    @ObservationIgnored private var insertionTaskContextID: UUID?
    private var isRetired = false
    private var isInserting = false

    private struct Capture {
        let context: NotebookTorahEditorContext
        let document: NotebookEditorDocument
        let source: String
        let nativeGeneration: UInt64
    }

    /// validateHost MUST check the original account/workspace/scene/generation
    /// and its current read/write authority. Authorization comes from the same
    /// host consent mechanism used by embedded and external tool dispatch.
    public init(editor: NotebookEditorSession, repository: TorahInspectorRepository,
                validateHost: @escaping ValidateHost,
                authorizeInsertion: @escaping AuthorizeInsertion,
                verifyTransfer: VerifyTransfer? = nil) {
        self.editor = editor
        self.repository = repository
        self.validateHost = validateHost
        self.authorizeInsertion = authorizeInsertion
        self.verifyTransfer = verifyTransfer
    }

    /// The source selection must come from an actual registered provider. The
    /// selected editor text is never guessed to be a canonical Torah reference.
    @discardableResult
    public func present(resolvedSource: TorahInspectorSelection) throws -> NotebookTorahEditorContext {
        guard !isInserting else { throw NotebookTorahFailure.busy }
        let captured = try captureCurrentSelection()
        capture = captured
        selection = resolvedSource
        lastFailure = nil
        return captured.context
    }

    /// Explicit selected-text read; merely mounting the sheet does not share
    /// the entire editor body with a model. Host authorization remains required.
    public func currentContext() throws -> NotebookTorahEditorContext {
        guard let capture else { throw NotebookTorahFailure.unavailable }
        try validate(capture)
        return capture.context
    }

    public func dismiss() {
        insertionTask?.cancel()
        insertionTask = nil
        capture = nil
        selection = nil
    }

    /// Call before retiring an original account, scene or editor owner. Old
    /// closures remain terminally unusable even if a new identical document opens.
    public func invalidate() {
        isRetired = true
        dismiss()
    }

    /// Refetch through the original repository, compare the exact source bytes,
    /// then use the original TextKit replacement. No await exists between final
    /// authority validation and the native edit. Persist using editor.save(),
    /// whose original operation UUID, CAS and uncertain-write journal are retained.
    @discardableResult
    public func insertVerifiedQuote(_ requested: TorahSourceTransfer,
                                    contextID: UUID) async throws -> NotebookTorahInsertion {
        guard !isInserting else { throw NotebookTorahFailure.busy }
        guard let captured = capture, captured.context.id == contextID else {
            throw NotebookTorahFailure.staleContext
        }
        try validate(captured)
        guard captured.document.capabilities.contains(.editSource),
              !editor.configuration.isReadOnly else { throw NotebookTorahFailure.readOnly }
        guard !requested.text.isEmpty, requested.text.utf8.count <= 262_144 else {
            throw NotebookTorahFailure.sourceTooLarge
        }
        isInserting = true
        defer { isInserting = false }
        guard try await authorizeInsertion(captured.context, requested) else {
            throw NotebookTorahFailure.denied
        }
        try validate(captured)
        let requested = try await verifyTransfer?(requested) ?? requested
        try validate(captured)
        let verified = try await NotebookTorahQuoteVerifier.verify(requested, repository: repository)
        try validate(captured)
        let text = NotebookTorahQuoteVerifier.insertionText(verified)
        try validate(captured)
        try editor.replaceSelection(with: text)
        let result = NotebookTorahInsertion(context: captured.context, source: verified,
            insertedRange: NSRange(location: captured.context.selectedRange.location,
                                   length: (text as NSString).length), insertedText: text)
        lastInsertion = result
        capture = nil // A repeated or late invocation cannot insert again.
        selection = nil
        return result
    }

    /// Bind the unchanged original Kit sheet to the exact captured editor
    /// intention. Its retained nil setter cannot retire a later presentation.
    var inspectorSelection: Binding<TorahInspectorSelection?> {
        guard let contextID = capture?.context.id, let selectionID = selection?.id else { return .constant(nil) }
        return Binding(get: { [weak self] in
            guard let self, self.ownsInspector(contextID: contextID, selectionID: selectionID,
                                               allowsDismissedSelection: true) else { return nil }
            return self.selection
        }, set: { [weak self] value in
            guard let self, self.ownsInspector(contextID: contextID, selectionID: selectionID,
                                               allowsDismissedSelection: true) else { return }
            if value == nil {
                self.dismiss()
            } else {
                self.selection = value
            }
        })
    }

    public func hostActions(ai: TorahInspectorAICapability? = nil) -> TorahInspectorHostActions {
        guard let contextID = capture?.context.id, let selectionID = selection?.id else {
            return .init(ai: ai, showsCloseButton: true)
        }
        // Project the current authority once for this original presentation.
        // No later callback substitutes a newly captured editor context.
        let canInsert = (try? currentContext())?.id == contextID
        let insertion: ((TorahSourceTransfer) -> Void)? = canInsert ? { [weak self] source in
            guard let self, self.ownsInspector(contextID: contextID, selectionID: selectionID) else { return }
            if self.insertionTask != nil, let pendingContextID = self.insertionTaskContextID,
               pendingContextID != contextID, !self.isInserting {
                // A replaced context may still own a task that has not entered
                // the native write. Retire only that obsolete pending action.
                let retiredTask = self.insertionTask
                self.insertionTask = nil
                self.insertionActionID = nil
                self.insertionTaskContextID = nil
                retiredTask?.cancel()
            }
            guard self.insertionTask == nil,
                  self.ownsInspector(contextID: contextID, selectionID: selectionID) else { return }
            let actionID = UUID()
            self.insertionActionID = actionID
            self.insertionTaskContextID = contextID
            self.insertionTask = Task { @MainActor [weak self] in
                guard let self else { return }
                defer {
                    if self.insertionActionID == actionID {
                        self.insertionTask = nil
                        self.insertionActionID = nil
                        self.insertionTaskContextID = nil
                    }
                }
                guard !Task.isCancelled,
                      self.ownsInspector(contextID: contextID, selectionID: selectionID) else { return }
                do {
                    _ = try await self.insertVerifiedQuote(source, contextID: contextID)
                    guard self.insertionActionID == actionID, !Task.isCancelled,
                          self.capture == nil, self.lastInsertion?.context.id == contextID else { return }
                    self.lastFailure = nil
                } catch is CancellationError {
                    // Dismissal/revocation never claims an insertion or save occurred.
                } catch {
                    guard self.insertionActionID == actionID, !Task.isCancelled,
                          self.ownsInspector(contextID: contextID, selectionID: selectionID) else { return }
                    self.lastFailure = error as? NotebookTorahFailure ?? .unavailable
                }
            }
        } : nil
        return TorahInspectorHostActions(
            onClose: { [weak self] in
                guard let self, self.ownsInspector(contextID: contextID, selectionID: selectionID,
                                                   allowsDismissedSelection: true) else { return }
                self.dismiss()
            },
            onInsertSegment: insertion,
            ai: ai,
            showsCloseButton: true
        )
    }

    private func ownsInspector(contextID: UUID, selectionID: String,
                               allowsDismissedSelection: Bool = false) -> Bool {
        capture?.context.id == contextID
            && (selection?.id == selectionID || (allowsDismissedSelection && selection == nil))
    }

    private func captureCurrentSelection() throws -> Capture {
        try validateAvailability()
        guard let document = editor.document else { throw NotebookTorahFailure.unavailable }
        let source = editor.source
        let range = editor.selectedRange
        let utf16 = source as NSString
        guard range.location != NSNotFound, range.location >= 0, range.length >= 0,
              range.location <= utf16.length, range.length <= utf16.length - range.location,
              Range(range, in: source) != nil else { throw NotebookTorahFailure.staleContext }
        let selectedText = utf16.substring(with: range)
        guard selectedText.utf8.count <= 32_768 else { throw NotebookTorahFailure.sourceTooLarge }
        return Capture(context: .init(id: UUID(), documentID: document.documentID,
            projectionID: document.projectionID, revision: document.revision,
            selectedRange: range, selectedText: selectedText), document: document, source: source,
            nativeGeneration: editor.controller.inspectionGeneration)
    }

    private func validateAvailability() throws {
        try Task.checkCancellation()
        guard !isRetired, !editor.isClosedForRecovery, !editor.hasPendingRecovery else {
            throw NotebookTorahFailure.staleContext
        }
        guard !editor.isBusy, !editor.hasUnacknowledgedSave, !editor.hasUnacknowledgedCreation else {
            throw NotebookTorahFailure.busy
        }
        try validateHost()
        // A real authority callback can synchronously retire this Session or
        // its editor. Recheck the same original availability before publishing
        // a capture or continuing a native operation; never invoke it twice.
        try Task.checkCancellation()
        guard !isRetired, !editor.isClosedForRecovery, !editor.hasPendingRecovery else {
            throw NotebookTorahFailure.staleContext
        }
        guard !editor.isBusy, !editor.hasUnacknowledgedSave, !editor.hasUnacknowledgedCreation else {
            throw NotebookTorahFailure.busy
        }
    }

    private func validate(_ captured: Capture) throws {
        try validateAvailability()
        guard capture?.context.id == captured.context.id,
              let current = editor.document,
              Self.exact(current.documentID, captured.document.documentID),
              Self.exact(current.projectionID, captured.document.projectionID),
              Self.exact(current.revision, captured.document.revision),
              current.opaqueState == captured.document.opaqueState,
              current.capabilities == captured.document.capabilities,
              current.syntax == captured.document.syntax,
              editor.controller.inspectionGeneration == captured.nativeGeneration,
              Self.exact(editor.source, captured.source),
              editor.selectedRange == captured.context.selectedRange else {
            throw NotebookTorahFailure.staleContext
        }
    }

    private static func exact(_ lhs: String, _ rhs: String) -> Bool {
        lhs.utf8.elementsEqual(rhs.utf8)
    }
}
