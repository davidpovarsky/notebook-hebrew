import SwiftUI
import Observation
#if os(macOS)
import AppKit
#else
import UIKit
#endif

public typealias NotebookEmbeddedContentChangeHandler = @MainActor (Data, String) throws -> Void
public typealias NotebookEmbeddedContentFactory = @MainActor (
    NotebookEmbeddedContent, @escaping NotebookEmbeddedContentChangeHandler
) throws -> NotebookEmbeddedContentPresentation


/// A result of the original native draft edit, never a disk durability ACK.
/// An applied value survives later cancellation, retirement or native-save failure.
/// Resolve an uncertain effect through the original note; do not replay it blindly.
public enum NotebookEmbeddedContentStagingResult: Sendable {
    case notApplied(error: any Error)
    case applied(content: NotebookEmbeddedContent, commit: NotebookEmbeddedContentCommit)
    case unresolved(error: any Error)
}

public typealias NotebookEmbeddedContentBoundFactory = @MainActor (
    NotebookEmbeddedContent, NotebookEmbeddedContentAccess
) throws -> NotebookEmbeddedContentPresentation

/// A renderer-generation-bound capability issued by the existing native factory.
/// It neither keeps the editor/note alive nor creates a second persistence boundary.
@MainActor
public final class NotebookEmbeddedContentAccess {
    public let initialReference: NotebookEmbeddedContentReference
    private weak var editor: EditorController?
    private weak var binding: NotebookEmbeddedContentBinding?
    private weak var note: NoteDocument?
    private weak var session: NotebookEmbeddedContentSession?
    private weak var presentation: NotebookEmbeddedContentPresentation?
    private let generation: Int
    private let rendererGeneration: UUID
    private var constructing = true

    fileprivate init(editor: EditorController, binding: NotebookEmbeddedContentBinding,
                     note: NoteDocument, session: NotebookEmbeddedContentSession) {
        initialReference = session.content.reference
        self.editor = editor
        self.binding = binding
        self.note = note
        self.session = session
        generation = binding.generation
        rendererGeneration = session.rendererGeneration
    }

    fileprivate func finishConstruction(_ presentation: NotebookEmbeddedContentPresentation?) {
        self.presentation = presentation
        constructing = false
    }

    private func currentOwner() throws -> (EditorController, NotebookEmbeddedContentSession) {
        guard let editor, let binding, let note, let session,
              editor.embeddedContentBinding === binding, binding.document === note,
              binding.generation == generation, editor.loadCount == generation,
              session.editor === editor, session.rendererGeneration == rendererGeneration,
              binding.mounts[initialReference.instanceID]?.session === session,
              binding.allowedAppIDs.contains(initialReference.appID),
              note.isEmbeddedContentDraftEditable, !editor.isReadOnly, !editor.isWaitingForText,
              (constructing && session.constructingRendererGeneration == rendererGeneration)
                  || (!constructing && session.active && presentation != nil && session.presentation === presentation)
        else { throw NotebookEmbeddedContentError.closed }
        return (editor, session)
    }

    public func requireCurrent() throws {
        try Task.checkCancellation()
        _ = try currentOwner()
    }

    /// Reads the exact current native draft, including the opaque original payload.
    public func readContent() throws -> NotebookEmbeddedContent {
        try Task.checkCancellation()
        let (editor, _) = try currentOwner()
        guard !editor.embeddedContentScan.hasInvalidDocumentIdentity,
              editor.embeddedContentScan.documentID == initialReference.documentID,
              let block = editor.embeddedContentScan.blocks.first(where: {
                  $0.content.reference.instanceID == initialReference.instanceID
              }),
              block.content.reference.appID.utf8.elementsEqual(initialReference.appID.utf8)
        else { throw NotebookEmbeddedContentError.staleRevision }
        return block.content
    }

    /// Mount/replacement validation is distinct from the original writer's replay rule.
    public func requireSnapshot(reference: NotebookEmbeddedContentReference, payload: Data) throws {
        let current = try readContent()
        guard current.reference == reference, current.payload == payload else {
            throw NotebookEmbeddedContentError.staleRevision
        }
    }

    /// Uses the existing full-reference CAS and native Undo path. This is synchronous
    /// staging, including when invoked by commitPendingChanges inside the outer flush.
    /// Only that original outer persistence boundary can confirm durability.
    public func stage(expected: NotebookEmbeddedContentReference, payload: Data,
                      fallbackSummary: String, operationID: UUID) -> NotebookEmbeddedContentStagingResult {
        do {
            try Task.checkCancellation()
            let (editor, session) = try currentOwner()
            guard expected.documentID == initialReference.documentID,
                  expected.instanceID == initialReference.instanceID,
                  expected.appID.utf8.elementsEqual(initialReference.appID.utf8) else {
                throw NotebookEmbeddedContentError.staleRevision
            }
            // No post-application throw: the returned native effect must survive
            // synchronous host reentry, cancellation and renderer retirement.
            return editor.stageEmbeddedContent(session, expected: expected, payload: payload,
                                               summary: fallbackSummary, operationID: operationID)
        } catch {
            return .notApplied(error: error)
        }
    }
}

/// A synchronous observation of this one original restore, not a receipt/replay store.
/// TextKit refresh observes the actual source before the host's text-change callback.
@MainActor
fileprivate final class NotebookEmbeddedContentStageObservation {
    let commit: NotebookEmbeddedContentCommit
    let payload: Data
    var content: NotebookEmbeddedContent?

    init(commit: NotebookEmbeddedContentCommit, payload: Data) {
        self.commit = commit
        self.payload = payload
    }

    @discardableResult
    func observe(_ scan: NotebookEmbeddedContentScan) -> Bool {
        guard content == nil, !scan.hasInvalidDocumentIdentity,
              scan.documentID == commit.reference.documentID,
              let block = scan.blocks.first(where: {
                  $0.content.reference == commit.reference
                      && $0.content.operationID == commit.operationID
                      && $0.content.payload == payload
              }) else { return false }
        content = block.content
        return true
    }
}

/// The host supplies only original renderer UI and lifecycle operations. It receives no file,
/// credential, other-note or network authority from Notebook's embedded editor seam.
@MainActor
public final class NotebookEmbeddedContentPresentation {
    public enum TransitionBehavior: Sendable {
        /// Recreate the renderer after the original input and native-save barriers.
        case recreate
        /// Keep this presentation and its native capability across inline/full-screen
        /// movement. Close, replacement and retirement still revoke the real owner.
        case preserve
    }

    public let view: AnyView
    let commitPendingChanges: @MainActor () async throws -> Void
    let replaceDocument: @MainActor (Data) throws -> Void
    let revoke: @MainActor () -> Void
    let transitionBehavior: TransitionBehavior
    let hasPendingChanges: @MainActor () -> Bool

    public init(view: AnyView,
                commitPendingChanges: @escaping @MainActor () async throws -> Void,
                replaceDocument: @escaping @MainActor (Data) throws -> Void,
                revoke: @escaping @MainActor () -> Void,
                transitionBehavior: TransitionBehavior = .recreate,
                hasPendingChanges: @escaping @MainActor () -> Bool = { false }) {
        self.view = view
        self.commitPendingChanges = commitPendingChanges
        self.replaceDocument = replaceDocument
        self.revoke = revoke
        self.transitionBehavior = transitionBehavior
        self.hasPendingChanges = hasPendingChanges
    }
}

@MainActor
final class NotebookEmbeddedContentBinding {
    weak var document: NoteDocument?
    let generation: Int
    let allowedAppIDs: Set<String>
    let factory: NotebookEmbeddedContentFactory
    var mounts: [UUID: NotebookEmbeddedContentMount] = [:]
    var isFlushing = false
    var staged: [UUID: NotebookEmbeddedContentCommit] = [:]
    fileprivate var stageObservation: NotebookEmbeddedContentStageObservation?

    init(document: NoteDocument, generation: Int, allowedAppIDs: Set<String>,
         factory: @escaping NotebookEmbeddedContentFactory) {
        self.document = document
        self.generation = generation
        self.allowedAppIDs = allowedAppIDs
        self.factory = factory
    }
}

@MainActor
fileprivate struct NotebookEmbeddedContentPresentationRequest {
    let editor: EditorController
    let binding: NotebookEmbeddedContentBinding
    let note: NoteDocument
    let instanceID: UUID
    let presentation: NotebookEmbeddedContentPresentation
    let rendererGeneration: UUID

    func ownsPresentation(_ session: NotebookEmbeddedContentSession) -> Bool {
        ownsInstance(session) && session.active && session.presentation === presentation
            && session.rendererGeneration == rendererGeneration
    }

    func ownsClosedPresentation(_ session: NotebookEmbeddedContentSession, generation: UUID) -> Bool {
        ownsInstance(session) && !session.active && session.presentation == nil
            && session.rendererGeneration == generation
    }

    func ownsActivePresentation(_ session: NotebookEmbeddedContentSession, generation: UUID) -> Bool {
        ownsInstance(session) && session.active && session.presentation != nil
            && session.rendererGeneration == generation
    }

    private func ownsInstance(_ session: NotebookEmbeddedContentSession) -> Bool {
        editor.embeddedContentBinding === binding && editor.loadCount == binding.generation
            && binding.document === note && session.editor === editor
            && binding.mounts[instanceID]?.session === session
    }
}

@MainActor @Observable
final class NotebookEmbeddedContentSession {
    var content: NotebookEmbeddedContent
    var active = false
    var error: String?
    var busy = false
    var fullScreen = false
    @ObservationIgnored weak var editor: EditorController?
    @ObservationIgnored var presentation: NotebookEmbeddedContentPresentation?
    @ObservationIgnored var applyingRendererChange = false
    @ObservationIgnored var rendererGeneration = UUID()
    @ObservationIgnored fileprivate var constructingRendererGeneration: UUID?

    init(content: NotebookEmbeddedContent, editor: EditorController) {
        self.content = content
        self.editor = editor
    }

    func activate() {
        do {
            guard let editor else { throw NotebookEmbeddedContentError.closed }
            try editor.activateEmbeddedContent(self)
            error = nil
        } catch {
            self.error = String(localized: "This mini app could not be opened.", bundle: .module)
        }
    }

    func expand() {
        transition(toFullScreen: true)
    }

    func returnToNote() {
        transition(toFullScreen: false)
    }

    private func transition(toFullScreen requestedFullScreen: Bool) {
        guard !busy, let editor,
              let request = editor.captureEmbeddedContentPresentation(self) else { return }
        busy = true
        Task { @MainActor in
            defer { busy = false }
            let activationGeneration = UUID()
            var closedGeneration: UUID?
            do {
                guard request.ownsPresentation(self), request.note.isEmbeddedContentWritable,
                      !editor.isReadOnly else { throw NotebookEmbeddedContentError.closed }
                try await editor.flushEmbeddedContent()
                guard request.ownsPresentation(self), request.note.isEmbeddedContentWritable,
                      !editor.isReadOnly else { throw NotebookEmbeddedContentError.closed }

                // A document-owned renderer may keep its real mounted handle while
                // changing only its route. The original flush and exact captured-owner
                // checks above still govern the move; no authority is rebound.
                if case .preserve = request.presentation.transitionBehavior {
                    self.fullScreen = requestedFullScreen
                    if request.ownsPresentation(self) { self.error = nil }
                    return
                }

                // Revoke the old callback before producer cleanup can synchronously
                // replace or reopen the presentation that this command captured.
                let retiredGeneration = UUID()
                closedGeneration = retiredGeneration
                self.rendererGeneration = retiredGeneration
                self.presentation = nil
                self.active = false
                request.presentation.revoke()
                guard request.ownsClosedPresentation(self, generation: retiredGeneration) else {
                    throw NotebookEmbeddedContentError.closed
                }

                // A failed recreation remains in the original inline fallback.
                // Cleanup that installed a new owner keeps its own route and status.
                self.fullScreen = false
                guard request.ownsClosedPresentation(self, generation: retiredGeneration) else {
                    throw NotebookEmbeddedContentError.closed
                }
                try editor.activateEmbeddedContent(self, rendererGeneration: activationGeneration)
                guard request.ownsActivePresentation(self, generation: activationGeneration) else {
                    throw NotebookEmbeddedContentError.closed
                }
                self.fullScreen = requestedFullScreen
                if request.ownsActivePresentation(self, generation: activationGeneration) {
                    self.error = nil
                }
            } catch {
                let ownsClosed = closedGeneration.map {
                    request.ownsClosedPresentation(self, generation: $0)
                } ?? false
                if request.ownsPresentation(self) || ownsClosed
                    || request.ownsClosedPresentation(self, generation: activationGeneration) {
                    self.error = String(localized: "Your changes could not be saved. Keep this mini app open and try again.", bundle: .module)
                }
            }
        }
    }

    func close() {
        guard !busy, let editor,
              let request = editor.captureEmbeddedContentPresentation(self) else { return }
        busy = true
        Task { @MainActor in
            defer { busy = false }
            do {
                let generation = try await editor.closeEmbeddedContent(self, request: request)
                if request.ownsClosedPresentation(self, generation: generation) { self.error = nil }
            } catch {
                // A failed input or native write belongs to this renderer. A newer
                // renderer owns its own status, even when it has the same UUID.
                if request.ownsPresentation(self) {
                    self.error = String(localized: "Your changes could not be saved. Keep this mini app open and try again.", bundle: .module)
                }
            }
        }
    }

    func retire() {
        presentation?.revoke()
        presentation = nil
        active = false
        fullScreen = false
        editor = nil
    }
}

@MainActor
private struct NotebookInlineContentView: View {
    @Bindable var session: NotebookEmbeddedContentSession

    /// The card of a file in a note, as `drawFileCard` draws it: its colours, sizes and corner, which a mini app in the
    /// note has too.
    private static let corner = RoundedRectangle(cornerRadius: 10)

    var body: some View {
        Group {
            if session.active && !session.fullScreen { opened } else { closed }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(Color.theme(Theme.card), in: Self.corner)
        .overlay(Self.corner.strokeBorder(Color.theme(Theme.cardBorder), lineWidth: 1))
        .sheet(isPresented: $session.fullScreen) {
            NavigationStack {
                ScrollView {
                    if let presentation = session.presentation {
                        presentation.view.frame(maxWidth: .infinity, alignment: .leading).padding()
                    }
                    if let error = session.error {
                        Text(error).foregroundStyle(.red).padding()
                    }
                }
                .navigationTitle(session.content.reference.title)
                #if os(iOS)
                .navigationBarTitleDisplayMode(.inline)
                #endif
                .toolbar {
                    ToolbarItem(placement: .confirmationAction) {
                        Button(String(localized: "Done", bundle: .module), action: session.returnToNote)
                            .disabled(session.busy)
                    }
                }
            }
            .interactiveDismissDisabled(true)
        }
    }

    /// The whole card opens it, as a file's card does.
    private var closed: some View {
        Button(action: session.activate) {
            HStack(spacing: 12) {
                Image(systemName: "square.stack.3d.up")
                    .font(.system(size: 22))
                    .foregroundStyle(Color.theme(Theme.accent))
                    .frame(width: 40)
                VStack(alignment: .leading, spacing: 4) {
                    Text(session.content.reference.title)
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(Color.theme(Theme.text))
                    if let error = session.error {
                        Text(error).foregroundStyle(.red).font(.system(size: 12.5))
                            .accessibilityAddTraits(.updatesFrequently)
                    } else {
                        Text(session.content.reference.fallbackSummary)
                            .font(.system(size: 12.5))
                            .foregroundStyle(Color.theme(Theme.textTertiary))
                    }
                }
                .lineLimit(1)
                Spacer(minLength: 0)
            }
            .padding(.horizontal, 10)
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
            .contentShape(Self.corner)
        }
        .buttonStyle(.plain)
        .disabled(session.fullScreen)
        .accessibilityLabel(String(localized: "Open mini app", bundle: .module))
        .accessibilityValue(session.content.reference.title)
        .accessibilityIdentifier("notebook-miniapp-open-\(session.content.reference.instanceID.uuidString.lowercased())")
    }

    private var opened: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 14) {
                Label {
                    Text(session.content.reference.title).foregroundStyle(Color.theme(Theme.text))
                } icon: {
                    Image(systemName: "square.stack.3d.up").foregroundStyle(Color.theme(Theme.accent))
                }
                .font(.system(size: 14, weight: .semibold))
                .lineLimit(1)
                Spacer(minLength: 8)
                Group {
                    Button(action: session.expand) {
                        Image(systemName: "arrow.up.left.and.arrow.down.right")
                    }
                    .accessibilityLabel(String(localized: "Open mini app full screen", bundle: .module))
                    .disabled(session.busy)
                    Button(action: session.close) {
                        Image(systemName: "xmark")
                    }
                    .accessibilityLabel(String(localized: "Close", bundle: .module))
                    .accessibilityValue(session.content.reference.title)
                    .accessibilityIdentifier("notebook-miniapp-close-\(session.content.reference.instanceID.uuidString.lowercased())")
                    .disabled(session.busy)
                }
                .buttonStyle(.plain)
                .foregroundStyle(Color.theme(Theme.textSecondary))
            }
            if let presentation = session.presentation {
                ScrollView { presentation.view.frame(maxWidth: .infinity, alignment: .leading) }
            }
            if let error = session.error {
                Text(error).font(.caption).foregroundStyle(.red)
                    .accessibilityAddTraits(.updatesFrequently)
            }
        }
        .padding(12)
    }
}

@MainActor
final class NotebookEmbeddedContentMount {
    let session: NotebookEmbeddedContentSession
    #if os(macOS)
    let view: NSHostingView<AnyView>
    #else
    let controller: UIHostingController<AnyView>
    var view: UIView { controller.view }
    #endif

    init(session: NotebookEmbeddedContentSession) {
        self.session = session
        let root = AnyView(NotebookInlineContentView(session: session))
        #if os(macOS)
        view = NSHostingView(rootView: root)
        #else
        controller = UIHostingController(rootView: root)
        controller.view.backgroundColor = .clear
        #endif
    }

    func attach(to editor: EditorController) {
        #if os(iOS)
        if controller.parent == nil {
            var responder: UIResponder? = editor.textView
            while let next = responder?.next {
                if let parent = next as? UIViewController {
                    parent.addChild(controller)
                    editor.textView.addSubview(view)
                    controller.didMove(toParent: parent)
                    return
                }
                responder = next
            }
        }
        #endif
        if view.superview !== editor.textView { editor.textView.addSubview(view) }
    }

    func remove() {
        session.retire()
        #if os(iOS)
        controller.willMove(toParent: nil)
        #endif
        view.removeFromSuperview()
        #if os(iOS)
        controller.removeFromParent()
        #endif
    }
}

extension EditorController {
    /// Adapts the existing factory without changing Workspace or native Undo rebinding.
    /// Creating this closure grants nothing: the original configure/activation gates
    /// issue a fresh capability for the exact editor and renderer generation.
    public func makeBoundEmbeddedContentFactory(
        _ factory: @escaping NotebookEmbeddedContentBoundFactory
    ) -> NotebookEmbeddedContentFactory {
        { [weak self] content, _ in
            guard let self, let binding = self.embeddedContentBinding,
                  binding.generation == self.loadCount, let note = binding.document,
                  let session = binding.mounts[content.reference.instanceID]?.session,
                  session.editor === self, session.content == content,
                  session.constructingRendererGeneration == session.rendererGeneration else {
                throw NotebookEmbeddedContentError.closed
            }
            let access = NotebookEmbeddedContentAccess(editor: self, binding: binding,
                                                       note: note, session: session)
            do {
                try access.requireSnapshot(reference: content.reference, payload: content.payload)
                let presentation = try factory(content, access)
                access.finishConstruction(presentation)
                return presentation
            } catch {
                access.finishConstruction(nil)
                throw error
            }
        }
    }

    /// Binds a loaded native note. Call after loading its text, and await closeEmbeddedContent
    /// before navigation. A source marker alone never authorizes a renderer to run.
    public func configureEmbeddedContent(document note: NoteDocument, allowedAppIDs: Set<String>,
                                         factory: @escaping NotebookEmbeddedContentFactory) throws {
        guard !isReadOnly, !isWaitingForText, note.isEmbeddedContentWritable,
              Data(note.text.utf8) == Data(text.utf8) else { throw NotebookEmbeddedContentError.readOnly }
        if let binding = embeddedContentBinding {
            guard binding.document === note, binding.generation == loadCount else {
                throw NotebookEmbeddedContentError.closed
            }
            // A live binding is not silently replaced by a new authority/factory.
            return
        }
        embeddedContentBinding = NotebookEmbeddedContentBinding(document: note, generation: loadCount,
                                                                allowedAppIDs: allowedAppIDs, factory: factory)
        // A pending original input is a draft even before its serialized snapshot arrives.
        // The weak binding makes retirement revoke this query without retaining another note.
        let binding = embeddedContentBinding
        note.hasPendingEmbeddedInput = { [weak self, weak binding] in
            guard let self, let binding, self.embeddedContentBinding === binding,
                  self.loadCount == binding.generation else { return false }
            return self.hasPendingEmbeddedContentInput
        }
        updateEmbeddedContentViews()
    }

    public var hasPendingEmbeddedContentInput: Bool {
        guard let binding = embeddedContentBinding, binding.generation == loadCount else { return false }
        return binding.mounts.values.contains { $0.session.presentation?.hasPendingChanges() == true }
    }

    public var embeddedDocumentID: UUID? { embeddedContentScan.documentID }

    /// Inserts an original validated document at the caret. The caller must use this documentID
    /// when constructing the original Hanlin identity; insertion never rewrites opaque JSON.
    public func insertEmbeddedContent(_ content: NotebookEmbeddedContent) throws -> NotebookEmbeddedContentCommit {
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              binding.document?.isEmbeddedContentWritable == true else { throw NotebookEmbeddedContentError.unconfigured }
        guard !isReadOnly, !isWaitingForText else { throw NotebookEmbeddedContentError.readOnly }
        guard binding.allowedAppIDs.contains(content.reference.appID) else { throw NotebookEmbeddedContentError.rendererUnavailable }
        guard !embeddedContentScan.hasInvalidDocumentIdentity else { throw NotebookEmbeddedContentError.ambiguousDocumentIdentity }
        if let id = embeddedContentScan.documentID, id != content.reference.documentID {
            throw NotebookEmbeddedContentError.foreignDocument
        }
        guard embeddedContentScan.blocks.count < NotebookEmbeddedContent.maximumInstances else {
            throw NotebookEmbeddedContentError.tooManyInstances
        }
        guard !embeddedContentScan.blocks.contains(where: { $0.content.reference.instanceID == content.reference.instanceID }) else {
            throw NotebookEmbeddedContentError.duplicateInstance
        }
        // Refuse an unresolved invalid block rather than accepting a colliding/foreign identity.
        guard embeddedContentScan.issues.isEmpty else { throw NotebookEmbeddedContentError.invalidMetadata }
        let addition = try NotebookEmbeddedContentFormat.source(content, syntax: syntax)
        let selectedLine = document.lineIndex(containing: min(selection.location, storage.length))
        var anchor = document.lines[safe: selectedLine]?.range.location ?? 0
        if let blockIndex = document.lines[safe: selectedLine]?.block {
            let block = document.blocks[blockIndex]
            if case .frontmatter = block.kind {
                anchor = document.lines[block.lines.upperBound].fullRange.upperBound
            } else {
                anchor = block.range.location
            }
        }
        var inserted = "\n" + addition + "\n\n"
        if embeddedContentScan.documentID == nil {
            inserted += NotebookEmbeddedContentFormat.documentMetadata(content.reference.documentID, syntax: syntax) + "\n\n"
        }
        // Whole-source restore uses original native Undo and keeps frontmatter and untouched paragraphs intact.
        let before = text
        let next = nsText.replacingCharacters(in: NSRange(location: anchor, length: 0), with: inserted)
        let receipt = NotebookEmbeddedContentCommit(reference: content.reference, operationID: content.operationID)
        let observation = NotebookEmbeddedContentStageObservation(commit: receipt, payload: content.payload)
        let previousObservation = binding.stageObservation
        binding.stageObservation = observation
        defer { binding.stageObservation = previousObservation }
        let accepted = restore(text: next, actionName: String(localized: "Insert Mini App", bundle: .module))
        if observation.content != nil {
            // The original refresh recorded this applied draft before host reentry.
            // Do not overwrite a newer operation's receipt or revive a retired owner.
            if embeddedContentBinding === binding, binding.generation == loadCount {
                updateEmbeddedContentViews()
            }
            return receipt
        }
        // AppKit can refuse restore's nested edit even when restore returns true.
        // A refused insertion must leave the caller able to retry the same content.
        if !accepted || (embeddedContentBinding === binding && binding.generation == loadCount
                         && before.utf8.elementsEqual(text.utf8)) {
            throw NotebookEmbeddedContentError.readOnly
        }
        throw NotebookEmbeddedContentError.staleRevision
    }

    /// The existing Void callback keeps its no-op behavior and uses the same typed
    /// staging path. It still cannot be interpreted as a durability ACK.
    func stageEmbeddedContent(_ session: NotebookEmbeddedContentSession, payload: Data, summary: String) throws {
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              binding.mounts[session.content.reference.instanceID]?.session === session,
              binding.document?.isEmbeddedContentDraftEditable == true, !isReadOnly else { throw NotebookEmbeddedContentError.closed }
        if session.content.payload == payload,
           session.content.reference.fallbackSummary.utf8.elementsEqual(summary.utf8) { return }
        switch stageEmbeddedContent(session, expected: session.content.reference, payload: payload,
                                    summary: summary, operationID: UUID()) {
        case .applied:
            return
        case .notApplied(let error), .unresolved(let error):
            throw error
        }
    }

    fileprivate func stageEmbeddedContent(_ session: NotebookEmbeddedContentSession,
                                          expected: NotebookEmbeddedContentReference,
                                          payload: Data, summary: String,
                                          operationID: UUID) -> NotebookEmbeddedContentStagingResult {
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              binding.mounts[session.content.reference.instanceID]?.session === session,
              session.editor === self, binding.document?.isEmbeddedContentDraftEditable == true,
              !isReadOnly, !isWaitingForText,
              expected.documentID == session.content.reference.documentID,
              expected.instanceID == session.content.reference.instanceID,
              expected.appID.utf8.elementsEqual(session.content.reference.appID.utf8)
        else { return .notApplied(error: NotebookEmbeddedContentError.closed) }

        let before = text
        let rendererGeneration = session.rendererGeneration
        let updated: (text: String, commit: NotebookEmbeddedContentCommit)
        do {
            updated = try NotebookEmbeddedContentFormat.replacing(in: before, expected: expected,
                payload: payload, fallbackSummary: summary, operationID: operationID, syntax: syntax)
        } catch {
            return .notApplied(error: error)
        }

        let observation = NotebookEmbeddedContentStageObservation(commit: updated.commit, payload: payload)
        // The original current-operation replay returns the same commit without
        // another edit, Undo registration or re-adding an already-flushed receipt.
        if observation.observe(embeddedContentScan), let content = observation.content {
            return .applied(content: content, commit: updated.commit)
        }

        let previousObservation = binding.stageObservation
        let wasApplying = session.applyingRendererChange
        binding.stageObservation = observation
        session.applyingRendererChange = true
        defer {
            binding.stageObservation = previousObservation
            session.applyingRendererChange = wasApplying
        }
        let accepted = restore(text: updated.text, actionName: String(localized: "Edit Mini App", bundle: .module))
        if let content = observation.content {
            // A synchronous delegate may already have applied a later operation or
            // replaced this owner. Never overwrite its content or staged receipt.
            if embeddedContentBinding === binding, binding.generation == loadCount,
               binding.mounts[expected.instanceID]?.session === session,
               session.editor === self, session.rendererGeneration == rendererGeneration,
               embeddedContentScan.blocks.contains(where: { $0.content == content }) {
                session.content = content
            }
            return .applied(content: content, commit: updated.commit)
        }
        // restore's Bool alone is not proof of application: the original AppKit
        // shouldChangeText gate can refuse its nested edit. Unknown reentry remains
        // unresolved rather than being represented as an applied prepared commit.
        if !accepted || (embeddedContentBinding === binding && binding.generation == loadCount
                         && before.utf8.elementsEqual(text.utf8)) {
            return .notApplied(error: NotebookEmbeddedContentError.readOnly)
        }
        return .unresolved(error: NotebookEmbeddedContentError.staleRevision)
    }

    /// Waits for the original renderer's input frontier, then the native note's coordinated atomic
    /// write. A failed/held/conflicting save throws and keeps the view and staged source available.
    public func flushEmbeddedContent() async throws {
        try await flushEmbeddedContent(moving: false)
    }

    private func flushEmbeddedContent(moving: Bool) async throws {
        guard let binding = embeddedContentBinding else { return }
        guard binding.generation == loadCount, let note = binding.document else {
            throw NotebookEmbeddedContentError.closed
        }
        guard !binding.isFlushing else { throw NotebookEmbeddedContentError.notDurable }
        binding.isFlushing = true
        defer { binding.isFlushing = false }
        // Layout may not have mounted a new block yet. Check again after the native save.
        var plain: Bool { binding.mounts.isEmpty && binding.staged.isEmpty && embeddedContentScan.metadataLines.isEmpty }
        let movingPlainNote = moving && plain
        try await drainEmbeddedContentInput(binding)
        let receipts = Array(binding.staged.values)
        try await note.persistEmbeddedContent(receipts, from: self, generation: binding.generation, movingPlainNote: movingPlainNote)
        guard !movingPlainNote || !note.hasUnsavedChanges || plain else { throw NotebookEmbeddedContentError.notDurable }
        guard embeddedContentBinding === binding, loadCount == binding.generation else {
            throw NotebookEmbeddedContentError.closed
        }
        // Original input may arrive after its frontier ACK while native I/O is
        // suspended. A saved older snapshot cannot authorize retiring that input.
        guard !hasPendingEmbeddedContentInput else { throw NotebookEmbeddedContentError.notDurable }
        for receipt in receipts where binding.staged[receipt.reference.instanceID] == receipt {
            binding.staged.removeValue(forKey: receipt.reference.instanceID)
        }
    }

    /// Joins the original input frontier into the existing native draft. This performs no
    /// durable write and issues no receipt; conflict resolution may then use the original
    /// Keep Both / Keep This / Use Other decision without discarding unacknowledged input.
    public func drainEmbeddedContentInput() async throws {
        guard let binding = embeddedContentBinding else { return }
        guard binding.generation == loadCount, binding.document != nil else {
            throw NotebookEmbeddedContentError.closed
        }
        guard !binding.isFlushing else { throw NotebookEmbeddedContentError.notDurable }
        binding.isFlushing = true
        defer { binding.isFlushing = false }
        try await drainEmbeddedContentInput(binding)
    }

    private func drainEmbeddedContentInput(_ binding: NotebookEmbeddedContentBinding) async throws {
        let active = binding.mounts.values.map(\.session).filter(\.active)
        for session in active {
            try Task.checkCancellation()
            try await session.presentation?.commitPendingChanges()
            guard embeddedContentBinding === binding, loadCount == binding.generation,
                  binding.mounts[session.content.reference.instanceID]?.session === session
            else { throw NotebookEmbeddedContentError.closed }
        }
    }

    /// Capture the actual user's command before scheduling its asynchronous work.
    fileprivate func captureEmbeddedContentPresentation(_ session: NotebookEmbeddedContentSession) -> NotebookEmbeddedContentPresentationRequest? {
        let instanceID = session.content.reference.instanceID
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              let note = binding.document, session.editor === self,
              binding.mounts[instanceID]?.session === session,
              session.active, let presentation = session.presentation else { return nil }
        return .init(editor: self, binding: binding, note: note, instanceID: instanceID,
                     presentation: presentation, rendererGeneration: session.rendererGeneration)
    }

    /// Closes one live presentation after the existing original-input and native-write
    /// receipts. The saved instance stays in the note and can be reopened unchanged.
    func closeEmbeddedContent(_ session: NotebookEmbeddedContentSession) async throws {
        guard let request = captureEmbeddedContentPresentation(session) else {
            throw NotebookEmbeddedContentError.closed
        }
        _ = try await closeEmbeddedContent(session, request: request)
    }

    fileprivate func closeEmbeddedContent(_ session: NotebookEmbeddedContentSession,
                                          request: NotebookEmbeddedContentPresentationRequest) async throws -> UUID {
        guard request.editor === self, request.ownsPresentation(session),
              request.note.isEmbeddedContentWritable, !isReadOnly else {
            throw NotebookEmbeddedContentError.closed
        }
        try await flushEmbeddedContent()
        // A durable write does not authorize closing a renderer installed while
        // its predecessor's input frontier was suspended.
        guard request.ownsPresentation(session), request.note.isEmbeddedContentWritable, !isReadOnly else {
            throw NotebookEmbeddedContentError.closed
        }
        // Revoke the old callback before invoking producer cleanup. Cleanup may
        // synchronously replace or reopen this instance and owns that new state.
        let closedGeneration = UUID()
        session.rendererGeneration = closedGeneration
        session.presentation = nil
        session.active = false
        session.fullScreen = false
        request.presentation.revoke()
        guard request.ownsClosedPresentation(session, generation: closedGeneration) else {
            throw NotebookEmbeddedContentError.closed
        }
        if let block = embeddedContentScan.blocks.first(where: { $0.content.reference.instanceID == request.instanceID }) {
            objectNeedsLayout(block.range)
        }
        updateEmbeddedContentViews()
        return closedGeneration
    }

    // Input can return to the first renderer while a later one is draining. Never revoke it on a moving target.
    func applyConflictAnswer(_ answer: NoteDocument.Resolution, to document: NoteDocument,
                             checking check: () throws -> Void) async throws -> Bool {
        defer { document.republishConflict() }
        try check()
        for _ in 0..<3 {
            try await drainEmbeddedContentInput()
            try check()
            if answer == .takeOther && hasPendingEmbeddedContentInput { continue }
            document.update(text: text)
            reload(text: document.resolve(answer))
            return true
        }
        return false
    }

    public func closeEmbeddedContent() async throws {
        try await closeEmbeddedContent(moving: false)
    }

    func closeEmbeddedContent(moving: Bool) async throws {
        try await flushEmbeddedContent(moving: moving)
        guard let binding = embeddedContentBinding else { return }
        retireEmbeddedContent()
        if moving, binding.mounts.isEmpty, binding.staged.isEmpty, embeddedContentScan.metadataLines.isEmpty {
            plainBindingForMove = binding
        }
    }

    /// Synchronous loading revokes old callbacks immediately. The host must await the public close
    /// boundary first; revocation is never represented as a successful flush.
    func retireEmbeddedContent() {
        plainBindingForMove = nil
        let binding = embeddedContentBinding
        embeddedContentBinding = nil
        if let binding {
            for mount in binding.mounts.values { mount.remove() }
        }
    }

    func activateEmbeddedContent(_ session: NotebookEmbeddedContentSession) throws {
        try activateEmbeddedContent(session, rendererGeneration: UUID())
    }

    fileprivate func activateEmbeddedContent(_ session: NotebookEmbeddedContentSession, rendererGeneration: UUID) throws {
        guard let binding = embeddedContentBinding, binding.generation == loadCount,
              binding.document?.isEmbeddedContentWritable == true, !isReadOnly,
              binding.allowedAppIDs.contains(session.content.reference.appID),
              binding.mounts[session.content.reference.instanceID]?.session === session
        else { throw NotebookEmbeddedContentError.rendererUnavailable }
        if session.active { return }
        guard binding.mounts.values.filter({ $0.session.active }).count < 4 else {
            throw NotebookEmbeddedContentError.rendererUnavailable
        }
        let generation = loadCount
        session.rendererGeneration = rendererGeneration
        session.constructingRendererGeneration = rendererGeneration
        defer {
            if session.constructingRendererGeneration == rendererGeneration {
                session.constructingRendererGeneration = nil
            }
        }
        let presentation = try binding.factory(session.content) { [weak self, weak session, weak binding] payload, summary in
            guard let self, let session, let binding, self.embeddedContentBinding === binding,
                  self.loadCount == generation, session.rendererGeneration == rendererGeneration
            else { throw NotebookEmbeddedContentError.closed }
            try self.stageEmbeddedContent(session, payload: payload, summary: summary)
        }
        // A synchronous host factory can itself close, reload or reconfigure the editor.
        // Never attach its returned presentation to a session retired during that call.
        guard embeddedContentBinding === binding, loadCount == generation,
              session.rendererGeneration == rendererGeneration,
              binding.mounts[session.content.reference.instanceID]?.session === session,
              binding.document?.isEmbeddedContentWritable == true, !isReadOnly else {
            presentation.revoke()
            throw NotebookEmbeddedContentError.closed
        }
        session.presentation = presentation
        session.active = true
        if let block = embeddedContentScan.blocks.first(where: { $0.content.reference.instanceID == session.content.reference.instanceID }) {
            objectNeedsLayout(block.range)
        }
        updateEmbeddedContentViews()
    }

    func embeddedContentHeight(for instanceID: UUID) -> CGFloat {
        embeddedContentBinding?.mounts[instanceID]?.session.active == true ? 360 : 68 // Closed, as high as a file's card.
    }

    func refreshEmbeddedContent() {
        embeddedContentScan = NotebookEmbeddedContentFormat.scan(nsText, document: document)
        if let binding = embeddedContentBinding, binding.generation == loadCount,
           let observation = binding.stageObservation, observation.observe(embeddedContentScan) {
            // Record only the actual observed original edit, before any host callback
            // can retire this binding or synchronously stage a newer operation.
            binding.staged[observation.commit.reference.instanceID] = observation.commit
        }
        var map: [Int: NotebookEmbeddedContentBlock] = [:]
        for block in embeddedContentScan.blocks {
            for line in block.lines { map[line] = block }
        }
        embeddedContentByLine = map
    }

    func scheduleEmbeddedContentLayout() {
        guard !embeddedContentLayoutScheduled else { return }
        embeddedContentLayoutScheduled = true
        DispatchQueue.main.async { [weak self] in
            guard let self else { return }
            self.embeddedContentLayoutScheduled = false
            self.updateEmbeddedContentViews()
        }
    }

    func updateEmbeddedContentViews() {
        guard let binding = embeddedContentBinding, binding.generation == loadCount, !isLoading else { return }
        let visible = Set(embeddedContentScan.blocks.map { $0.content.reference.instanceID })
        var changedMounts = false
        for (id, mount) in binding.mounts where !visible.contains(id) {
            mount.remove()
            changedMounts = true
            binding.mounts[id] = nil
            // Undo/remove discards the staged receipt for that deleted source, without deleting assets.
            binding.staged[id] = nil
        }
        for block in embeddedContentScan.blocks where binding.allowedAppIDs.contains(block.content.reference.appID) {
            let id = block.content.reference.instanceID
            let mount: NotebookEmbeddedContentMount
            if let existing = binding.mounts[id] {
                mount = existing
                if existing.session.content != block.content, !existing.session.applyingRendererChange {
                    do {
                        let wasActive = existing.session.active
                        // Let the original controller invalidate its pending frontier, then rotate
                        // the host callback generation so a late pre-Undo event cannot write back.
                        try existing.session.presentation?.replaceDocument(block.content.payload)
                        existing.session.rendererGeneration = UUID()
                        existing.session.presentation?.revoke()
                        existing.session.presentation = nil
                        existing.session.active = false
                        existing.session.content = block.content
                        binding.staged[id] = .init(reference: block.content.reference, operationID: block.content.operationID)
                        if wasActive { try activateEmbeddedContent(existing.session) }
                    } catch {
                        existing.session.error = String(localized: "This mini app could not be updated.", bundle: .module)
                        existing.session.presentation?.revoke()
                        existing.session.presentation = nil
                        existing.session.active = false
                    }
                }
            } else {
                mount = NotebookEmbeddedContentMount(session: .init(content: block.content, editor: self))
                binding.mounts[id] = mount
                changedMounts = true
            }
            guard embeddedContentBinding === binding else { return }
            layoutManager.ensureLayout(forCharacterRange: NSRange(location: 0, length: min(storage.length, block.range.location + 1)))
            guard let rect = layoutManager.blockObjectRect(at: block.range.location, origin: textOrigin) else { continue }
            mount.attach(to: self)
            mount.view.frame = rect
        }
        #if os(iOS)
        if changedMounts { textView.reader.invalidate() }
        #else
        _ = changedMounts
        #endif
    }

    func embeddedContentContains(_ point: CGPoint) -> Bool {
        embeddedContentBinding?.mounts.values.contains(where: { $0.view.frame.contains(point) }) ?? false
    }

    #if os(iOS)
    func embeddedContentView(at location: Int) -> UIView? {
        guard let block = embeddedContentScan.blocks.first(where: { $0.range.location == location }) else { return nil }
        return embeddedContentBinding?.mounts[block.content.reference.instanceID]?.view
    }
    #endif
}
