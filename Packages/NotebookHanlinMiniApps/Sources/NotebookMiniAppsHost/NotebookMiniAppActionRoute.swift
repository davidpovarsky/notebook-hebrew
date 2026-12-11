import Foundation
import HanlinPresentationKit
import NotebookInlineMiniApps
import NotebookKit

/// A native invocation boundary only. It owns no renderer, runtime, document
/// store, provider permissions or external conversation identity.
@MainActor
final class NotebookMiniAppActionRoute {
    let id = UUID()
    let identity: PresentationMessageIdentity
    private weak var host: NotebookMiniAppsHost?
    private weak var workspace: Workspace?
    private weak var note: NoteDocument?
    private let scope: NotebookWorkspacePresentationScope?
    private let mount: UUID?
    private let editorLoad: Int
    private let editorDocumentID: UUID?
    private var generation = UUID()
    private var isRetired = false
    private var activeBindings: [UUID: NotebookWorkspaceEditBinding] = [:]

    init(host: NotebookMiniAppsHost, workspace: Workspace,
         identity: PresentationMessageIdentity, scope: NotebookWorkspacePresentationScope?) {
        self.host = host
        self.workspace = workspace
        note = workspace.note
        self.identity = identity
        self.scope = scope
        mount = scope.flatMap { host.actionMount(in: $0, for: workspace) }
        editorLoad = workspace.editor.loadCount
        editorDocumentID = workspace.editor.embeddedDocumentID
        host.retainActionRoute(self)
    }

    /// Retires the original native validator synchronously. A genuine service
    /// must invoke it at its own precommit boundary; checking
    /// a returned result cannot undo side effects the service already performed.
    func invalidate() {
        generation = UUID()
        let bindings = activeBindings.values
        activeBindings.removeAll()
        for binding in bindings { binding.invalidate() }
    }

    func retire() {
        isRetired = true
        invalidate()
    }

    func belongs(to scope: NotebookWorkspacePresentationScope, mount: UUID) -> Bool {
        self.scope === scope && self.mount == mount
    }

    func perform(_ identity: PresentationMessageIdentity,
                 _ action: PresentationAction) async throws -> PresentationValue {
        guard let host, let factory = host.actionHandlerFactory else {
            throw NotebookInlineMiniAppError.actionNotAuthorized
        }
        guard Self.exact(identity, self.identity), Self.exact(action.identity, self.identity) else {
            throw NotebookInlineMiniAppError.identityMismatch
        }
        let routeGeneration = generation
        let configuration = host.actionConfiguration
        let workspace = try validate(routeGeneration, configuration: configuration)
        guard let scope else { throw NotebookWorkspaceEditError.unavailableWindow }
        let binding = try scope.captureNativeSelection(in: workspace)
        let invocation = UUID()
        activeBindings[invocation] = binding
        defer {
            activeBindings[invocation] = nil
            binding.invalidate()
        }
        do {
            let handler = try factory { [weak self] in
                guard let self else { throw NotebookInlineMiniAppError.revoked }
                _ = try self.validate(routeGeneration, configuration: configuration)
                try binding.validate()
            }
            _ = try validate(routeGeneration, configuration: configuration)
            try binding.validate()
            let value = try await handler(identity, action)
            _ = try validate(routeGeneration, configuration: configuration)
            try binding.validate()
            return value
        } catch {
            // A live provider's permission/error is preserved exactly. An old
            // provider cannot publish that error into a replacement context.
            _ = try validate(routeGeneration, configuration: configuration)
            try binding.validate()
            throw error
        }
    }

    private func validate(_ expected: UUID, configuration: UUID) throws -> Workspace {
        try Task.checkCancellation()
        guard !isRetired, generation == expected, let host,
              host.actionConfiguration == configuration, host.actionHandlerFactory != nil,
              let workspace, let note, workspace.note === note,
              workspace.editor.loadCount == editorLoad,
              workspace.editor.embeddedDocumentID == editorDocumentID else {
            throw NotebookInlineMiniAppError.revoked
        }
        guard let scope, let mount, host.isActionRootAttached(scope, to: workspace, mount: mount),
              scope.containsEditor(in: workspace) else {
            throw NotebookWorkspaceEditError.unavailableWindow
        }
        return workspace
    }

    private static func exact(_ lhs: PresentationMessageIdentity,
                              _ rhs: PresentationMessageIdentity) -> Bool {
        lhs.appID.utf8.elementsEqual(rhs.appID.utf8)
            && lhs.conversationID == rhs.conversationID && lhs.messageID == rhs.messageID
    }
}

@MainActor
final class NotebookMiniAppWeakActionRoute {
    weak var value: NotebookMiniAppActionRoute?
    init(_ value: NotebookMiniAppActionRoute) { self.value = value }
}

@MainActor
final class NotebookMiniAppActionRoot {
    weak var workspace: Workspace?
    weak var scope: NotebookWorkspacePresentationScope?
    let mount: UUID
    init(workspace: Workspace, scope: NotebookWorkspacePresentationScope, mount: UUID) {
        self.workspace = workspace
        self.scope = scope
        self.mount = mount
    }
}
