import Foundation
import NotebookKit
import NotebookUnifiedDocuments
import PinkhaAnyNative
import PinkhaAnyHost
import UnifiedDocumentsSDK

/// One original Notebook editor attached to an already authenticated native workspace.
///
/// The host owns the original native application, account/Space selection, reference
/// registry and caller tasks. This binding creates no runtime, journal, scheduler,
/// document identity or shared-write authority. Retain it for the editor's lifetime.
@MainActor
public final class NotebookNativeManagedEditor {
    public let scope: UnifiedDocumentScope
    public let storage: NotebookUnifiedEditorStorage
    public let session: NotebookEditorSession

    public var isCurrent: Bool { registration != nil && operations.isCurrent }
    public var isRegistered: Bool { registration != nil }

    private let workspace: AnyNativeManagedWorkspace
    let operations: NotebookNativeWorkspaceOperations
    private let revokeOriginalPresentation: @MainActor () -> Void
    private var registration: UUID?

    private init(
        workspace: AnyNativeManagedWorkspace,
        operations: NotebookNativeWorkspaceOperations,
        scope: UnifiedDocumentScope,
        storage: NotebookUnifiedEditorStorage,
        session: NotebookEditorSession,
        revokeOriginalPresentation: @escaping @MainActor () -> Void
    ) {
        self.workspace = workspace
        self.operations = operations
        self.scope = scope
        self.storage = storage
        self.session = session
        self.revokeOriginalPresentation = revokeOriginalPresentation
    }

    /// Resolve the real scope inside the original owner's operation and register
    /// synchronous revocation before exposing the editor to the host for mounting.
    ///
    /// workspaceID is the host's existing logical mapping; it grants no authority.
    /// Resolver and registration awaits run inside original workspace operations.
    /// They must not close the owner or start work that escapes their awaited call.
    public static func attach(
        workspace: AnyNativeManagedWorkspace,
        workspaceID: String,
        resolveReference: @escaping NotebookUnifiedEditorStorage.ReferenceResolver,
        registerReference: @escaping NotebookUnifiedEditorStorage.ReferenceRegistration,
        selection: NotebookUnifiedProjectionSelection = .singleTextBlock,
        syntax: NoteSyntax = .markdown,
        assetBaseURL: @escaping NotebookUnifiedEditorStorage.AssetBaseResolver = { _ in nil },
        configuration: NotebookEditorConfiguration = .init(),
        onEvent: ((NotebookEditorEvent) -> Void)? = nil,
        revokeOriginalPresentation: @escaping @MainActor () -> Void
    ) async throws -> NotebookNativeManagedEditor {
        let operations = NotebookNativeWorkspaceOperations(
            workspace: workspace, workspaceID: workspaceID)
        let scope = try await operations.withOperation { adapter, _ in adapter.scope }
        try Task.checkCancellation()
        let storage = NotebookUnifiedEditorStorage(
            scope: scope,
            operations: operations,
            queueDrainPolicy: .hostManaged,
            resolveReference: resolveReference,
            registerReference: registerReference,
            selection: selection,
            syntax: syntax,
            assetBaseURL: assetBaseURL)
        let session = NotebookEditorSession(
            storage: storage, configuration: configuration, onEvent: onEvent)
        let editor = NotebookNativeManagedEditor(
            workspace: workspace, operations: operations, scope: scope,
            storage: storage, session: session,
            revokeOriginalPresentation: revokeOriginalPresentation)
        editor.registration = try workspace.register(
            revoke: { [weak operations, weak storage, weak session] in
                // Capture the actual children independently of this binding.
                // A child retained for recovery still receives the original fence.
                let shouldNotify = operations?.closeAdmission() ?? false
                storage?.revoke()
                session?.revokeEditingAuthority()
                if shouldNotify { revokeOriginalPresentation() }
            },
            drain: {
                // Every SDK/registry await already belongs to an original workspace
                // operation. Waiting for those operations here would self-deadlock.
                // The original workspace owner cancels and joins them itself.
            })
        do {
            try Task.checkCancellation()
        } catch {
            editor.revoke()
            if let token = editor.registration {
                workspace.unregister(token)
                editor.registration = nil
            }
            throw error
        }
        return editor
    }

    /// Synchronously retire this editor's admission and presentation.
    ///
    /// This is a terminal fence, not a save, rollback, task drain or destruction of
    /// pending input. Storage and session keep their original IDs, draft and receipts
    /// for the existing recovery/handoff workflow.
    public func revoke() {
        let shouldNotify = operations.closeAdmission()
        storage.revoke()
        session.revokeEditingAuthority()
        if shouldNotify { revokeOriginalPresentation() }
    }

    /// Finish an ordinary child unmount after the host resolves its existing
    /// dirty/pending navigation decision and cancels/joins its actual caller tasks.
    ///
    /// Call outside a workspace operation or registered drain. The checks refuse
    /// observable in-flight work; they do not replace the host's task join. A failed
    /// call leaves this editor fenced and registered for a later exact retry.
    /// Never call from a transient SwiftUI onDisappear.
    public func unregisterAfterCallerDrain() throws {
        revoke()
        guard operations.activeOperationCount == 0, !session.isBusy else {
            throw NotebookUnifiedEditorError.busy
        }
        guard let token = registration else { return }
        workspace.unregister(token)
        registration = nil
    }
}

/// Retains only the original workspace, never an operation's borrowed facades.
@MainActor
final class NotebookNativeWorkspaceOperations: NotebookUnifiedOperationProvider {
    private let workspace: AnyNativeManagedWorkspace
    private let workspaceID: String
    private var admitsOperations = true
    private var richDocumentScopeOpen = false
    private(set) var activeOperationCount = 0

    init(workspace: AnyNativeManagedWorkspace, workspaceID: String) {
        self.workspace = workspace
        self.workspaceID = workspaceID
    }

    var isCurrent: Bool { admitsOperations && workspace.isCurrent }

    @discardableResult
    func closeAdmission() -> Bool {
        let wasOpen = admitsOperations
        admitsOperations = false
        return wasOpen
    }

    func withOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            ManagedDocumentsAdapter, ManagedDocumentsOfflineQueue
        ) async throws -> Value
    ) async throws -> Value {
        let workspaceID = self.workspaceID
        return try await withNativeOperation { service, journal in
            let adapter = try ManagedDocumentsAdapter(
                service: service, workspaceID: workspaceID)
            let queue = try ManagedDocumentsOfflineQueue(
                scope: adapter.scope, journal: journal)
            return try await operation(adapter, queue)
        }
    }

    /// Preserve one original rich Store lifetime for this child. Other child
    /// editors retain their own independent admission and original native checks.
    func withRichDocumentOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            AnyManagedWorkspaceService, AnyStructuralIntentJournal
        ) async throws -> Value
    ) async throws -> Value {
        try requireCurrent()
        guard !richDocumentScopeOpen else { throw NotebookUnifiedEditorError.busy }
        richDocumentScopeOpen = true
        defer { richDocumentScopeOpen = false }
        return try await withNativeOperation(operation)
    }

    /// The same operation slot also hosts the original source-v1 and structural
    /// APIs. Borrowed service/journal values remain inside this awaited callback.
    func withNativeOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            AnyManagedWorkspaceService, AnyStructuralIntentJournal
        ) async throws -> Value
    ) async throws -> Value {
        try requireCurrent()
        activeOperationCount += 1
        defer { activeOperationCount -= 1 }
        let value = try await workspace.performEditorOperation(operation)
        try requireCurrent()
        return value
    }

    private func requireCurrent() throws {
        guard isCurrent else { throw NotebookUnifiedEditorError.ownerRevoked }
        try Task.checkCancellation()
    }
}
