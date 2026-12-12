import Foundation
import Observation
import SwiftUI
import NotebookKit
import NotebookInlineMiniApps
import HanlinPresentationKit
import HanlinRichUI
import HanlinChatUI
#if canImport(UIKit)
import HanlinMiniAppsUI
#endif

/// Notebook owns the native document and its save queue. Authoring and rendering
/// are the original Hanlin components, with no independent editor or state store.
@MainActor @Observable
public final class NotebookMiniAppsHost {
    @ObservationIgnored private weak var attachedWorkspace: Workspace?
    #if canImport(UIKit)
    public typealias NativeServicesFactory = @MainActor () throws -> HanlinMiniAppsServices
    @ObservationIgnored private var nativeServicesFactory: NativeServicesFactory?
    #endif
    fileprivate var composer: NotebookMiniAppComposer?
    fileprivate var composerScope: NotebookWorkspacePresentationScope?
    fileprivate var openErrorID: UUID?
    fileprivate var openErrorScope: NotebookWorkspacePresentationScope?

    /// The original service owner authorizes each action and invokes this
    /// native-context validator at its own precommit boundary, with no async gap
    /// before its effect. The validator grants neither provider permission nor a
    /// native edit capability and does not expose the selected note text.
    ///
    /// This seam supports services that leave the captured native context valid.
    /// Native text replacement consumes the original binding; accepting such an
    /// edit requires the original producer's completion receipt, which this seam
    /// does not manufacture. Post-await validation cannot undo provider effects.
    /// No service, runtime, account or permissions are created by the host.
    public typealias ActionHandlerFactory = @MainActor (
        @escaping @MainActor () throws -> Void
    ) throws -> NotebookInlineMiniAppActionHandler

    @ObservationIgnored var actionHandlerFactory: ActionHandlerFactory?
    @ObservationIgnored private(set) var actionConfiguration = UUID()
    @ObservationIgnored private var actionRoots: [ObjectIdentifier: NotebookMiniAppActionRoot] = [:]
    @ObservationIgnored private var actionRoutes: [UUID: NotebookMiniAppWeakActionRoute] = [:]

    public init(makeActionHandler: ActionHandlerFactory? = nil) {
        actionHandlerFactory = makeActionHandler
    }

    #if canImport(UIKit)
    /// The app supplies its original, app-owned context's acquisition port.
    /// This does not borrow a displayed conversation or manufacture a Session.
    public convenience init(makeActionHandler: ActionHandlerFactory? = nil,
                            makeNativeServices: @escaping NativeServicesFactory) {
        self.init(makeActionHandler: makeActionHandler)
        nativeServicesFactory = makeNativeServices
    }
    #endif

    public func installActionHandler(_ factory: ActionHandlerFactory?) {
        actionConfiguration = UUID()
        actionHandlerFactory = factory
        actionRoutes = actionRoutes.filter { $0.value.value != nil }
        for route in actionRoutes.values { route.value?.invalidate() }
    }

    func retainActionRoute(_ route: NotebookMiniAppActionRoute) {
        actionRoutes = actionRoutes.filter { $0.value.value != nil }
        actionRoutes[route.id] = NotebookMiniAppWeakActionRoute(route)
    }

    func actionMount(in scope: NotebookWorkspacePresentationScope, for workspace: Workspace) -> UUID? {
        let root = actionRoots[ObjectIdentifier(scope)]
        guard root?.scope === scope, root?.workspace === workspace else { return nil }
        return root?.mount
    }

    func isActionRootAttached(_ scope: NotebookWorkspacePresentationScope,
                              to workspace: Workspace, mount: UUID) -> Bool {
        actionMount(in: scope, for: workspace) == mount
    }

    func actionScope(for workspace: Workspace) -> NotebookWorkspacePresentationScope? {
        let roots = actionRoots.values.compactMap { root -> NotebookWorkspacePresentationScope? in
            guard root.workspace === workspace else { return nil }
            return root.scope
        }
        let mounted = roots.filter { $0.containsEditor(in: workspace) }
        if mounted.count == 1 { return mounted[0] }
        // onAppear may precede the native reader's window attachment. The sole
        // known root can be retained now; actual invocation still requires its
        // original window/capture checks. Ambiguous roots never borrow a peer.
        return mounted.isEmpty && roots.count == 1 ? roots[0] : nil
    }

    func detach(_ workspace: Workspace, in scope: NotebookWorkspacePresentationScope, mount: UUID) {
        guard isActionRootAttached(scope, to: workspace, mount: mount) else { return }
        actionRoots[ObjectIdentifier(scope)] = nil
        for route in actionRoutes.values where route.value?.belongs(to: scope, mount: mount) == true {
            route.value?.invalidate()
        }
    }

    private func presentation(_ content: NotebookEmbeddedContent,
                              access: NotebookEmbeddedContentAccess,
                              in workspace: Workspace) throws -> NotebookEmbeddedContentPresentation {
        if content.payloadFormat == .textStudioState {
            #if canImport(UIKit)
            guard let nativeServicesFactory else {
                throw NotebookEmbeddedContentError.rendererUnavailable
            }
            let services = try nativeServicesFactory()
            let owner = try NotebookTextStudioMountedPresentation(
                content: content, native: access
            ) { instanceAccess in
                try instanceAccess.requireCurrent()
                let matches = try await services.catalog().filter {
                    $0.id == instanceAccess.identity.appID
                }
                try instanceAccess.requireCurrent()
                guard matches.count == 1, let item = matches.first else {
                    throw NotebookEmbeddedContentError.rendererUnavailable
                }
                return try await services.openInstance(item, instanceAccess)
            }
            return owner.presentation()
            #else
            throw NotebookEmbeddedContentError.rendererUnavailable
            #endif
        }
        let identity = PresentationMessageIdentity(appID: content.reference.appID,
            conversationID: content.reference.documentID, messageID: content.reference.instanceID)
        let route = NotebookMiniAppActionRoute(host: self, workspace: workspace,
            identity: identity, scope: actionScope(for: workspace))
        return try NotebookInlineMiniApps.boundFactory(perform: route.perform,
            invalidateActions: route.invalidate)(content, access)
    }

    public var workspaceExtension: NotebookWorkspaceExtension {
        NotebookWorkspaceExtension(
            title: String(localized: "Add Mini App", bundle: .module),
            systemImage: "square.stack.3d.up",
            onScopedInvoke: { [weak self] result, workspace, scope in self?.open(result, in: workspace, scope: scope) }
        ) { [weak self] content, workspace, scope in
            if let self {
                NotebookMiniAppsRoot(content: content, workspace: workspace, host: self, scope: scope)
            } else {
                content
            }
        }
    }

    func attach(_ workspace: Workspace, in scope: NotebookWorkspacePresentationScope, mount: UUID) {
        if let previous = actionRoots[ObjectIdentifier(scope)],
           previous.mount != mount || previous.workspace !== workspace {
            for route in actionRoutes.values where route.value?.belongs(to: scope, mount: previous.mount) == true {
                route.value?.invalidate()
            }
        }
        actionRoots[ObjectIdentifier(scope)] = NotebookMiniAppActionRoot(workspace: workspace, scope: scope, mount: mount)
        guard attachedWorkspace !== workspace else { return }
        attachedWorkspace = workspace
        var allowedAppIDs: Set<String> = [NotebookInlineMiniApps.appID]
        #if canImport(UIKit)
        if nativeServicesFactory != nil { allowedAppIDs.insert("nativeapp.textstudio") }
        #endif
        workspace.installBoundEmbeddedContent(
            allowedAppIDs: allowedAppIDs,
            factory: { [weak self, weak workspace] content, access in
                guard let self, let workspace else { throw NotebookInlineMiniAppError.revoked }
                return try self.presentation(content, access: access, in: workspace)
            },
            remapDuplicate: { source, syntax in
                try NotebookEmbeddedContentFormat.duplicating(source, syntax: syntax) { content, documentID, instanceID in
                    switch content.payloadFormat {
                    case .hanlinRichDocument:
                        try NotebookInlineMiniApps.duplicate(
                            content, documentID: documentID, instanceID: instanceID).payload
                    case .textStudioState:
                        try NotebookTextStudioInstanceAccess.payloadForDuplicate(content)
                    }
                }
            })
    }

    fileprivate func close(_ composer: NotebookMiniAppComposer, in scope: NotebookWorkspacePresentationScope) {
        guard composerScope === scope, self.composer === composer else { return }
        composer.retire()
        self.composer = nil
        composerScope = nil
    }

    /// A native sheet may retain its old setter after this root opens again.
    /// Both the originating root and the captured composer must still match.
    fileprivate func composerBinding(in scope: NotebookWorkspacePresentationScope) -> Binding<NotebookMiniAppComposer?> {
        let captured = composerScope === scope ? composer : nil
        return Binding(get: { [weak self, weak captured] in
            guard let self, let captured, self.composerScope === scope,
                  self.composer === captured else { return nil }
            return captured
        }, set: { [weak self, weak captured] value in
            guard value == nil, let captured else { return }
            self?.close(captured, in: scope)
        })
    }

    fileprivate func openErrorBinding(in scope: NotebookWorkspacePresentationScope) -> Binding<Bool> {
        let id = openErrorID
        return Binding(get: { [weak self] in
            guard let self else { return false }
            return id != nil && self.openErrorID == id && self.openErrorScope === scope
        }, set: { [weak self] value in
            guard !value, let self, self.openErrorID == id, self.openErrorScope === scope else { return }
            self.openErrorID = nil
            self.openErrorScope = nil
        })
    }

    private func open(_ result: Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>,
                      in workspace: Workspace, scope: NotebookWorkspacePresentationScope) {
        do {
            guard composer == nil else { throw NotebookWorkspaceEditError.noActiveNote }
            let binding = try result.get()
            try binding.validate()
            let composer = try NotebookMiniAppComposer(workspace: workspace, binding: binding, host: self, scope: scope)
            composerScope = scope
            self.composer = composer
        } catch {
            if case .success(let binding) = result { binding.invalidate() }
            openErrorScope = scope
            openErrorID = UUID()
        }
    }
}

@MainActor
private struct NotebookMiniAppsRoot: View {
    let content: AnyView
    let workspace: Workspace
    @Bindable var host: NotebookMiniAppsHost
    let scope: NotebookWorkspacePresentationScope
    @State private var mount = UUID()

    var body: some View {
        content
            .onAppear { host.attach(workspace, in: scope, mount: mount) }
            .onDisappear { host.detach(workspace, in: scope, mount: mount) }
            .sheet(item: host.composerBinding(in: scope)) { composer in
                NotebookMiniAppComposerView(composer: composer) {
                    host.close(composer, in: scope)
                }
            }
            .alert(String(localized: "Mini App Unavailable", bundle: .module), isPresented: host.openErrorBinding(in: scope)) {
                Button(String(localized: "OK", bundle: .module), role: .cancel) {}
            } message: {
                Text(String(localized: "Open an editable note and try again.", bundle: .module))
            }
    }
}

/// The draft retains the captured original editor capability. A successful
/// insertion retires it immediately, so a failed save can retry without inserting
/// the same instance twice. Normal dismissal waits for native persistence ACK;
/// an explicit return after insertion leaves recovery with the original note.
@MainActor @Observable
fileprivate final class NotebookMiniAppComposer: Identifiable {
    let id = UUID()
    var title = String(localized: "Mini App", bundle: .module)
    var document: HanlinRichDocument {
        didSet { actions.invalidate() }
    }
    let controller = HanlinRichDocumentController()
    let actions: NotebookMiniAppActionRoute
    var isSaving = false
    private(set) var inserted = false
    var showsSaveError = false
    @ObservationIgnored private weak var workspace: Workspace?
    @ObservationIgnored private weak var note: NoteDocument?
    @ObservationIgnored private let binding: NotebookWorkspaceEditBinding

    init(workspace: Workspace, binding: NotebookWorkspaceEditBinding,
         host: NotebookMiniAppsHost, scope: NotebookWorkspacePresentationScope) throws {
        guard let note = workspace.note else { throw NotebookWorkspaceEditError.noActiveNote }
        self.workspace = workspace
        self.note = note
        self.binding = binding
        let content = try NotebookInlineMiniApps.makeContent(
            documentID: workspace.editor.embeddedDocumentID ?? UUID(),
            title: String(localized: "Mini App", bundle: .module))
        let document = try NotebookInlineMiniApps.validatedDocument(content)
        self.document = document
        actions = NotebookMiniAppActionRoute(host: host, workspace: workspace,
            identity: document.identity, scope: scope)
    }

    func retire() {
        actions.retire()
        binding.invalidate()
    }

    func perform(_ action: PresentationAction) async throws -> PresentationValue {
        try binding.validate()
        guard !inserted, !isSaving else { throw NotebookInlineMiniAppError.revoked }
        guard document.parts.contains(where: { part in
            guard part.id == action.partID else { return false }
            if case .openUI = part.payload { return true }
            return false
        }) else { throw NotebookInlineMiniAppError.invalidActionTarget }
        let result = try await actions.perform(document.identity, action)
        try binding.validate()
        guard !inserted, !isSaving else { throw NotebookInlineMiniAppError.revoked }
        return result
    }

    var hasDraft: Bool { !document.parts.isEmpty || controller.hasPendingChanges }
    var canInsert: Bool { inserted || !document.parts.isEmpty }

    func save() async -> Bool {
        guard !isSaving else { return false }
        isSaving = true
        actions.invalidate()
        defer { isSaving = false }
        do {
            guard let workspace, let note, workspace.note === note else {
                throw NotebookWorkspaceEditError.staleSelection
            }
            if !inserted {
                try await controller.commitPendingChanges()
                try binding.validate()
                guard workspace.note === note else { throw NotebookWorkspaceEditError.staleSelection }
                let name = title.trimmingCharacters(in: .whitespacesAndNewlines)
                let content = try NotebookInlineMiniApps.content(document: document,
                    title: name.isEmpty ? String(localized: "Mini App", bundle: .module) : name)
                _ = try workspace.editor.insertEmbeddedContent(content)
                inserted = true
                actions.invalidate()
                binding.invalidate()
            }
            // This awaits the original renderer frontier and native coordinated
            // write; a staged change alone does not dismiss the authoring sheet.
            try await workspace.flushEmbeddedContent()
            showsSaveError = false
            return true
        } catch {
            showsSaveError = true
            return false
        }
    }

    func returnToNote() -> Bool {
        // The payload already belongs to the original native draft. This exit
        // permits its existing conflict/recovery UI; it is not a durability ACK.
        inserted && !isSaving
    }

    @discardableResult
    func discard() -> Bool {
        // Once inserted, the existing native note owns the draft and recovery.
        // There is no second delete/rollback path in this consumer.
        guard !inserted, !isSaving else { return false }
        actions.invalidate()
        binding.invalidate()
        return true
    }
}

@MainActor
private struct NotebookMiniAppComposerView: View {
    @Bindable var composer: NotebookMiniAppComposer
    let close: @MainActor () -> Void
    @State private var confirmsDiscard = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    TextField(String(localized: "Title", bundle: .module), text: $composer.title)
                        .font(.title2)
                        .accessibilityIdentifier("notebook-miniapp-title")
                    HanlinRichDocumentEditor(
                        document: $composer.document,
                        controller: composer.controller,
                        configuration: .init(mediaPolicy: .bundledOnly),
                        perform: composer.perform)
                }
                .padding()
                .disabled(composer.isSaving || composer.inserted)
                if composer.showsSaveError {
                    Text(composer.inserted
                        ? String(localized: "Your mini app is in this note’s draft. Return to the note to resolve the save problem.", bundle: .module)
                        : String(localized: "Your changes could not be saved. Keep this window open and try again.", bundle: .module))
                        .foregroundStyle(.red)
                        .padding()
                        .accessibilityIdentifier("notebook-miniapp-save-error")
                }
            }
            .navigationTitle(String(localized: "Add Mini App", bundle: .module))
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    if composer.inserted {
                        Button(String(localized: "Return to Note", bundle: .module)) {
                            if composer.returnToNote() { close() }
                        }
                        .disabled(composer.isSaving)
                        .accessibilityIdentifier("notebook-miniapp-return-to-note")
                    } else {
                        Button(String(localized: "Cancel", bundle: .module)) {
                            if composer.hasDraft { confirmsDiscard = true }
                            else if composer.discard() { close() }
                        }
                        .disabled(composer.isSaving)
                    }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button(composer.inserted
                        ? String(localized: "Retry Saving", bundle: .module)
                        : String(localized: "Insert", bundle: .module)) {
                        Task { @MainActor in
                            if await composer.save() { close() }
                        }
                    }
                    .disabled(composer.isSaving || !composer.canInsert)
                    .accessibilityIdentifier("notebook-miniapp-insert")
                }
            }
        }
        .frame(minWidth: 320, idealWidth: 640, minHeight: 440, idealHeight: 680)
        .interactiveDismissDisabled(true)
        .confirmationDialog(String(localized: "Discard this mini app?", bundle: .module), isPresented: $confirmsDiscard) {
            Button(String(localized: "Discard", bundle: .module), role: .destructive) {
                if composer.discard() { close() }
            }
            Button(String(localized: "Keep Editing", bundle: .module), role: .cancel) {}
        }
    }
}
