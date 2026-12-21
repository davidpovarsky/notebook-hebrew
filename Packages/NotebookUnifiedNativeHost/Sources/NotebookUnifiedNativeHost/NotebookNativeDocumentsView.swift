import Foundation
import NotebookKit
import NotebookUnifiedDocuments
import Observation
import PinkhaAnyNative
import SwiftUI
import UnifiedDocumentsSDK

/// Resolves the host's existing importer/workspace mapping for this actual owner.
/// The callback is awaited inside an original workspace operation. It must not
/// close the owner, start unawaited work, or invent an account/document mapping.
public typealias NotebookNativeWorkspaceIDResolver =
    @MainActor @Sendable (AnyNativeManagedWorkspace) async throws -> String

/// Embeds Notebook's original editor in the original authenticated Any root.
///
/// Supply the scene's existing presentation, created with managedWorkspace:true.
/// Account, backup, Space selection, native runtime and background suspension
/// remain owned by that presentation. The host must deactivate it and await
/// suspendAndWait() before dismissing the whole surface or replacing its owner.
/// A transient SwiftUI disappearance is not a completed native teardown.
///
/// This entry reads existing signed documents only. It never creates a reference
/// registry, chooses a shared identity provider, enables native read policy, or
/// starts a shared writer. The complete native observation remains in the
/// original Notebook storage while its document Markdown is rendered read-only.
@MainActor
public struct NotebookNativeDocumentsView: View {
    private let presentation: AnyNativePresentationSession
    private let isActive: Bool
    private let resolveWorkspaceID: NotebookNativeWorkspaceIDResolver
    private let assetBaseURL: NotebookUnifiedEditorStorage.AssetBaseResolver

    public init(
        presentation: AnyNativePresentationSession,
        isActive: Bool = true,
        resolveWorkspaceID: @escaping NotebookNativeWorkspaceIDResolver,
        assetBaseURL: @escaping NotebookUnifiedEditorStorage.AssetBaseResolver = { _ in nil }
    ) {
        self.presentation = presentation
        self.isActive = isActive
        self.resolveWorkspaceID = resolveWorkspaceID
        self.assetBaseURL = assetBaseURL
    }

    public var body: some View {
        AnyNativeRootView(session: presentation, isActive: isActive) { workspace in
            NotebookNativeDocumentsWorkspaceView(
                workspace: workspace,
                resolveWorkspaceID: resolveWorkspaceID,
                assetBaseURL: assetBaseURL)
        }
        // The original root stores its model in State. A replacement authority
        // at this same position must create a new root after the host drains it.
        .id(ObjectIdentifier(presentation))
    }
}

@MainActor
private struct NotebookNativeDocumentsWorkspaceView: View {
    @State private var model: NotebookNativeDocumentsModel

    init(
        workspace: AnyNativeManagedWorkspace,
        resolveWorkspaceID: @escaping NotebookNativeWorkspaceIDResolver,
        assetBaseURL: @escaping NotebookUnifiedEditorStorage.AssetBaseResolver
    ) {
        _model = State(initialValue: NotebookNativeDocumentsModel(
            workspace: workspace,
            resolveWorkspaceID: resolveWorkspaceID,
            assetBaseURL: assetBaseURL))
    }

    var body: some View {
        NavigationStack {
            Group {
                if model.isRetired {
                    ProgressView(String(localized: "Closing Space", bundle: .module))
                } else if let editor = model.presentedEditor {
                    NotebookEditorView(session: editor.session, showsToolbar: false)
                        .navigationTitle(editor.session.document?.title ?? "")
                        .safeAreaInset(edge: .bottom) {
                            Text(String(localized: "Read Only", bundle: .module))
                                .font(.caption)
                                .foregroundStyle(.secondary)
                                .padding(.vertical, 4)
                        }
                } else {
                    documentList
                        .navigationTitle(model.workspace.displayName.isEmpty
                            ? String(localized: "Documents", bundle: .module)
                            : model.workspace.displayName)
                }
            }
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    if model.presentedEditor != nil {
                        Button {
                            model.showDocuments()
                        } label: {
                            Label(String(localized: "Documents", bundle: .module),
                                  systemImage: "chevron.backward")
                        }
                        .disabled(model.isWorking)
                    } else {
                        Button(String(localized: "Choose Another Space", bundle: .module)) {
                            model.chooseAnotherSpace()
                        }
                        .disabled(model.isWorking || model.isRetired)
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    if model.presentedEditor == nil {
                        Button {
                            model.refresh()
                        } label: {
                            Label(String(localized: "Refresh", bundle: .module),
                                  systemImage: "arrow.clockwise")
                        }
                        .disabled(model.isWorking || model.isRetired)
                    }
                }
            }
            .overlay {
                if model.isWorking && !model.isRetired { ProgressView() }
            }
            .alert(String(localized: "Unable to Open Documents", bundle: .module),
                   isPresented: Binding(
                    get: { model.errorMessage != nil },
                    set: { if !$0 { model.errorMessage = nil } }
                   )) {
                Button(String(localized: "Close", bundle: .module), role: .cancel) {
                    model.errorMessage = nil
                }
            } message: {
                Text(model.errorMessage ?? "")
            }
        }
        .task { model.refreshIfNeeded() }
    }

    private var documentList: some View {
        List {
            // The offset is presentation identity within this single page only.
            // Opening always carries the row's complete original signed reference.
            ForEach(Array(model.rows.enumerated()), id: \.offset) { _, row in
                Button {
                    model.open(row)
                } label: {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(row.title)
                        if row.identityMigrationRequired {
                            Text(String(localized: "Document Requires Identity Migration", bundle: .module))
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }
                .disabled(row.reference == nil || model.isWorking || model.isRetired)
            }
            if model.hasLoadedPage && model.rows.isEmpty && model.nextCursor == nil {
                Text(String(localized: "No Documents", bundle: .module))
                    .foregroundStyle(.secondary)
            }
            if model.nextCursor != nil {
                Button(String(localized: "Next Page", bundle: .module)) {
                    model.loadNextPage()
                }
                .disabled(model.isWorking || model.isRetired)
            }
        }
    }
}

/// Presentation state only; original native objects and signed references remain
/// the data authority. One caller task is retained at a time. The original parent
/// cancels and drains its native operations; this consumer never waits for those
/// same operations from the parent's registered drain.
@MainActor @Observable
final class NotebookNativeDocumentsModel {
    let workspace: AnyNativeManagedWorkspace
    private(set) var rows: [UnifiedDocumentSummary] = []
    private(set) var nextCursor: String?
    private(set) var hasLoadedPage = false
    private(set) var isWorking = false
    private(set) var isRetired = false
    private(set) var presentedEditor: NotebookNativeManagedEditor?
    var errorMessage: String?

    @ObservationIgnored private let resolveWorkspaceID: NotebookNativeWorkspaceIDResolver
    @ObservationIgnored private let assetBaseURL: NotebookUnifiedEditorStorage.AssetBaseResolver
    @ObservationIgnored private var workspaceID: String?
    @ObservationIgnored private var registration: UUID?
    @ObservationIgnored private var retainedEditor: NotebookNativeManagedEditor?
    @ObservationIgnored private var caller: Task<Void, Never>?

    init(
        workspace: AnyNativeManagedWorkspace,
        resolveWorkspaceID: @escaping NotebookNativeWorkspaceIDResolver,
        assetBaseURL: @escaping NotebookUnifiedEditorStorage.AssetBaseResolver
    ) {
        self.workspace = workspace
        self.resolveWorkspaceID = resolveWorkspaceID
        self.assetBaseURL = assetBaseURL
    }

    func refreshIfNeeded() {
        guard !hasLoadedPage else { return }
        refresh()
    }

    func refresh() {
        perform { try await self.loadPage(after: nil) }
    }

    func loadNextPage() {
        guard let nextCursor else { return }
        perform { try await self.loadPage(after: nextCursor) }
    }

    func open(_ row: UnifiedDocumentSummary) {
        guard let reference = row.reference else { return }
        perform { try await self.open(reference) }
    }

    func showDocuments() {
        guard !isWorking, !isRetired else { return }
        do {
            try disposeEditorAfterCallerDrain()
        } catch {
            errorMessage = error.localizedDescription
        }
    }

    func chooseAnotherSpace() {
        guard !isWorking, !isRetired else { return }
        retire()
        isWorking = true
        // This close is deliberately outside a borrowed native operation.
        caller = Task { @MainActor in
            await workspace.requestClose()
            isWorking = false
            caller = nil
        }
    }

    private func perform(_ operation: @escaping @MainActor () async throws -> Void) {
        guard !isWorking, !isRetired else { return }
        isWorking = true
        errorMessage = nil
        caller = Task { @MainActor in
            defer {
                isWorking = false
                caller = nil
            }
            do {
                try requireCurrent()
                if registration == nil {
                    registration = try workspace.register(
                        revoke: { [weak self] in self?.retire() },
                        drain: {})
                }
                try await operation()
            } catch {
                if !isRetired, workspace.isCurrent, !Task.isCancelled {
                    errorMessage = error.localizedDescription
                }
            }
        }
    }

    private func loadPage(after cursor: String?) async throws {
        try disposeEditorAfterCallerDrain()
        // A failed refresh must not leave a previous mapping/page actionable.
        rows = []
        nextCursor = nil
        hasLoadedPage = false
        let workspace = workspace
        let resolver = resolveWorkspaceID
        let existingID = workspaceID
        let result = try await workspace.performEditorOperation { service, _ in
            let resolvedID = try await resolver(workspace)
            if let existingID, !existingID.utf8.elementsEqual(resolvedID.utf8) {
                throw UnifiedDocumentFailure.wrongOwner
            }
            let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: resolvedID)
            let page = try await adapter.list(.init(afterCursor: cursor))
            return (resolvedID, page)
        }
        try requireCurrent()
        workspaceID = result.0
        rows = result.1.documents
        nextCursor = result.1.nextCursor
        hasLoadedPage = true
    }

    private func open(_ reference: UnifiedDocumentReference) async throws {
        try disposeEditorAfterCallerDrain()
        guard let workspaceID,
              workspaceID.utf8.elementsEqual(reference.scope.workspaceID.utf8),
              rows.contains(where: { $0.reference == reference }) else {
            throw UnifiedDocumentFailure.invalidReference
        }
        let editor = try await NotebookNativeManagedEditor.attach(
            workspace: workspace,
            workspaceID: workspaceID,
            resolveReference: { logicalID in
                guard logicalID == reference.logicalID else {
                    throw UnifiedDocumentFailure.invalidReference
                }
                return reference
            },
            registerReference: { _ in
                // Read-only selection is not a durable reference registration.
                throw UnifiedDocumentFailure.unsupported(.create)
            },
            selection: .readOnlyDocument,
            assetBaseURL: assetBaseURL,
            configuration: .init(
                isReadOnly: true,
                supportedCommands: [],
                toolbarCommands: [],
                showsWritingBar: false),
            revokeOriginalPresentation: { [weak self] in
                self?.presentedEditor = nil
            })
        retainedEditor = editor
        do {
            guard editor.scope == reference.scope else {
                throw UnifiedDocumentFailure.wrongOwner
            }
            try await editor.session.open(
                documentID: NotebookUnifiedEditorStorage.documentID(for: reference.logicalID))
            try requireCurrent()
            guard editor.isCurrent else { throw NotebookUnifiedEditorError.ownerRevoked }
            presentedEditor = editor
        } catch {
            editor.revoke()
            // Keep the fenced binding until the caller has actually returned.
            // A later explicit action can unregister it after that drain.
            throw error
        }
    }

    private func disposeEditorAfterCallerDrain() throws {
        guard let editor = retainedEditor else { return }
        try editor.unregisterAfterCallerDrain()
        retainedEditor = nil
        presentedEditor = nil
    }

    private func requireCurrent() throws {
        try Task.checkCancellation()
        guard !isRetired, workspace.isCurrent else {
            throw NotebookUnifiedEditorError.ownerRevoked
        }
    }

    private func retire() {
        guard !isRetired else { return }
        isRetired = true
        caller?.cancel()
        retainedEditor?.revoke()
        presentedEditor = nil
        rows = []
        nextCursor = nil
    }
}
