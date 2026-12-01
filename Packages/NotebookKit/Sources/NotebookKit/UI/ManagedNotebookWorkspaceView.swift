import SwiftUI

/// Notebook's document list and editor, mounted only after the parent runtime
/// supplies an authenticated workspace. The parent owns account/Space controls
/// and registers requestLeave/invalidateSession with its lifetime.
@MainActor
public struct ManagedNotebookWorkspaceView: View {
    @Bindable private var controller: ManagedNotebookWorkspaceController
    private let persistence: ManagedNotebookDraftPersistence?
    @State private var creationSheet: CreationSheetID?
    @State private var preferredCompactColumn: NavigationSplitViewColumn = .sidebar

    public init(controller: ManagedNotebookWorkspaceController, persistence: ManagedNotebookDraftPersistence? = nil) {
        self.controller = controller
        self.persistence = persistence
    }

    public var body: some View {
        Group {
            if controller.isSessionActive {
                NavigationSplitView(preferredCompactColumn: $preferredCompactColumn) {
                    documentList
                } detail: {
                    if let draft = controller.recoveredDraft {
                        ManagedNotebookDraftRecoveryView(controller: controller, draft: draft)
                    } else if let editor = controller.selectedEditor {
                        ManagedNotebookDocumentEditor(controller: editor)
                            .id(editor.objectID)
                    } else {
                        ContentUnavailableView(
                            String(localized: "Choose a managed document", bundle: .module),
                            systemImage: "doc.text",
                            description: Text(String(localized: "Open a document from this Space, or create one.", bundle: .module)))
                    }
                }
                .tint(Color.theme(Theme.accent))
            } else {
                ContentUnavailableView(
                    String(localized: "Workspace session ended", bundle: .module),
                    systemImage: "person.crop.circle.badge.xmark",
                    description: Text(String(localized: "Choose an account and Space again before opening documents.", bundle: .module)))
            }
        }
        .safeAreaInset(edge: .bottom, spacing: 0) {
            if controller.isSessionActive, let persistence {
                ManagedNotebookLocalDraftStatus(persistence: persistence)
            }
        }
        .onChange(of: controller.recoverySnapshot(), initial: true) { _, recovery in
            persistence?.observe(recovery)
        }
        .task { await controller.loadInitial() }
        .onChange(of: controller.selectedEditor?.objectID) { _, objectID in
            if objectID != nil { preferredCompactColumn = .detail }
        }
        .onChange(of: controller.recoveredDraft?.objectID, initial: true) { _, objectID in
            if objectID != nil { preferredCompactColumn = .detail }
        }
        .sheet(item: $creationSheet) { item in
            ManagedNotebookCreationView(controller: controller, creationID: item.id, persistence: persistence)
        }
        .alert(String(localized: "Leave this draft?", bundle: .module),
               isPresented: Binding(get: { controller.pendingSelection != nil }, set: { _ in })) {
            Button(String(localized: "Discard draft and open document", bundle: .module), role: .destructive) {
                Task { await controller.resolveSelection(discardDraft: true) }
            }
            Button(String(localized: "Keep editing", bundle: .module), role: .cancel) {
                Task { await controller.resolveSelection(discardDraft: false) }
            }
        } message: {
            Text(String(localized: "Your unsaved paragraph will be discarded. This does not undo a write that may already have completed.", bundle: .module))
        }
        .alert(String(localized: "Leave the managed workspace?", bundle: .module),
               isPresented: Binding(get: { controller.awaitsLeaveDecision }, set: { _ in })) {
            Button(String(localized: "Discard local draft and leave", bundle: .module), role: .destructive) {
                controller.resolveLeave(discardLocalDraft: true)
            }
            Button(String(localized: "Keep editing", bundle: .module), role: .cancel) {
                controller.resolveLeave(discardLocalDraft: false)
            }
        } message: {
            Text(String(localized: "Unsaved local text will be discarded. An unconfirmed creation or write is not cancelled by leaving.", bundle: .module))
        }
    }

    private var documentList: some View {
        List {
            Section {
                Text(verbatim: controller.displayName)
                    .font(.headline)
                Text(String(localized: "Experimental shared documents are readable by the server. Use synthetic content here.", bundle: .module))
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }

            if controller.listingPhase == .loading {
                ProgressView(String(localized: "Reading managed documents…", bundle: .module))
                    .accessibilityIdentifier("managed.workspace.loading")
            }
            if controller.listingPhase == .failed {
                Section {
                    Text(String(localized: "The document list could not be refreshed. Previously shown items may be out of date.", bundle: .module))
                    Button(String(localized: "Read the list again", bundle: .module)) {
                        Task { await controller.refresh() }
                    }
                }
            }
            if controller.navigationIsBusy {
                Text(String(localized: "Wait for the current save or creation to finish before leaving.", bundle: .module))
                    .foregroundStyle(.secondary)
            }
            if controller.documents.isEmpty && controller.listingPhase == .ready && controller.nextCursor == nil {
                Text(String(localized: "No managed documents in this Space yet.", bundle: .module))
                    .foregroundStyle(.secondary)
                    .accessibilityIdentifier("managed.workspace.empty")
            }

            if !controller.priorCreations.isEmpty {
                Section(String(localized: "Unconfirmed creations", bundle: .module)) {
                    Text(String(localized: "An earlier creation is still recorded in this Space. Refresh to check its status. A replacement request will not be sent.", bundle: .module))
                        .font(.footnote)
                    ForEach(controller.priorCreations) { pending in
                        if let objectID = pending.objectID {
                            Button(String(localized: "Read known document", bundle: .module)) {
                                Task {
                                    await controller.open(.init(
                                        objectID: objectID,
                                        title: String(localized: "Unconfirmed creation", bundle: .module)))
                                }
                            }
                            .disabled(controller.isCreating || controller.selectedEditor?.phase == .saving
                                      || controller.recoveredDraft != nil)
                        } else {
                            Label(String(localized: "The document identity could not be confirmed.", bundle: .module),
                                  systemImage: "questionmark.folder")
                        }
                    }
                    Text(String(localized: "Earlier creation status comes from the native journal. Only a matching local draft can restore its title and paragraph; missing text is never reconstructed or resent.", bundle: .module))
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }

            Section(String(localized: "Documents", bundle: .module)) {
                ForEach(controller.documents) { document in
                    Button {
                        Task { await controller.open(document) }
                    } label: {
                        HStack {
                            Label {
                                Text(verbatim: document.title.isEmpty
                                     ? String(localized: "Untitled document", bundle: .module) : document.title)
                                    .lineLimit(2)
                            } icon: {
                                Image(systemName: "doc.text")
                            }
                            Spacer()
                            if controller.selectedEditor?.objectID == document.objectID {
                                Image(systemName: "checkmark").accessibilityHidden(true)
                            }
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                    }
                    .tint(.primary)
                    .disabled(controller.isCreating || controller.selectedEditor?.phase == .saving
                              || (controller.recoveredDraft != nil && controller.recoveredDraft?.objectID != document.objectID))
                    .accessibilityIdentifier("managed.workspace.document")
                }
                if controller.canLoadMore {
                    Button(String(localized: "Load more documents", bundle: .module)) {
                        Task { await controller.loadMore() }
                    }
                    .accessibilityIdentifier("managed.workspace.more")
                }
            }
        }
        .navigationTitle(String(localized: "Managed Workspace", bundle: .module))
        .toolbar {
            ToolbarItemGroup(placement: .primaryAction) {
                Button {
                    Task { await controller.refresh() }
                } label: {
                    Label(String(localized: "Refresh", bundle: .module), systemImage: "arrow.clockwise")
                }
                .disabled(controller.listingPhase == .loading)
                .accessibilityIdentifier("managed.workspace.refresh")
                Button {
                    if controller.hasPendingCreation || controller.beginCreation(),
                       let creation = controller.creation {
                        creationSheet = .init(id: creation.id)
                    }
                } label: {
                    Label(controller.hasPendingCreation
                          ? String(localized: "Review document creation", bundle: .module)
                          : String(localized: "New managed document", bundle: .module),
                          systemImage: "square.and.pencil")
                }
                .disabled(!controller.hasPendingCreation && !controller.canCreate)
                .accessibilityIdentifier("managed.workspace.create")
            }
        }
    }

    private struct CreationSheetID: Identifiable {
        let id: UUID
    }
}

@MainActor
private struct ManagedNotebookCreationView: View {
    @Bindable var controller: ManagedNotebookWorkspaceController
    let creationID: UUID
    let persistence: ManagedNotebookDraftPersistence?
    @Environment(\.dismiss) private var dismiss
    @State private var confirmsDiscard = false

    var body: some View {
        NavigationStack {
            Group {
                if controller.isSessionActive, controller.creation?.id == creationID {
                    creationForm
                } else {
                    ContentUnavailableView(String(localized: "Workspace session ended", bundle: .module),
                                           systemImage: "person.crop.circle.badge.xmark")
                }
            }
            .navigationTitle(String(localized: "New managed document", bundle: .module))
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(String(localized: "Close", bundle: .module)) { dismiss() }
                        .disabled(controller.isCreating)
                }
            }
        }
        .safeAreaInset(edge: .bottom, spacing: 0) {
            if controller.isSessionActive, let persistence {
                ManagedNotebookLocalDraftStatus(persistence: persistence)
            }
        }
        .interactiveDismissDisabled(controller.isCreating)
        .onChange(of: controller.creation?.id) { _, id in
            if id != creationID { dismiss() }
        }
        .onChange(of: controller.isSessionActive) { _, active in
            if !active { dismiss() }
        }
        .alert(String(localized: "Discard this unsent draft?", bundle: .module), isPresented: $confirmsDiscard) {
            Button(String(localized: "Discard draft", bundle: .module), role: .destructive) {
                controller.discardUnsubmittedCreation()
            }
            Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
        }
    }

    private var creationForm: some View {
        Form {
            Section {
                TextField(String(localized: "Title", bundle: .module), text: Binding(
                    get: { controller.creation?.title ?? "" },
                    set: { controller.updateCreation(title: $0, initialParagraph: controller.creation?.initialParagraph ?? "") }))
                    .accessibilityIdentifier("managed.creation.title")
                TextEditor(text: Binding(
                    get: { controller.creation?.initialParagraph ?? "" },
                    set: { controller.updateCreation(title: controller.creation?.title ?? "", initialParagraph: $0) }))
                    .frame(minHeight: 160)
                    .accessibilityLabel(String(localized: "First paragraph", bundle: .module))
                    .accessibilityIdentifier("managed.creation.paragraph")
            } header: {
                Text(String(localized: "First paragraph", bundle: .module))
            } footer: {
                Text(String(localized: "Use a title up to 512 bytes and a first paragraph up to 64 KiB. Existing rich blocks remain read-only in this experiment.", bundle: .module))
            }
            .disabled(controller.creationPhase != .editing)

            switch controller.creationPhase {
            case .editing:
                Section {
                    Toggle(String(localized: "I understand that the server can read this document.", bundle: .module),
                           isOn: Binding(get: { controller.creationStorageAcknowledged },
                                         set: { controller.acknowledgeCreationStorage($0) }))
                        .accessibilityIdentifier("managed.creation.storage-consent")
                    Button(String(localized: "Create document", bundle: .module)) {
                        Task { await controller.submitCreation() }
                    }
                    .disabled(!controller.canSubmitCreation || persistence?.canDispatch == false)
                    .accessibilityIdentifier("managed.creation.submit")
                    Button(String(localized: "Discard unsent draft", bundle: .module), role: .destructive) {
                        confirmsDiscard = true
                    }
                }
            case .creating, .checking:
                ProgressView(String(localized: "Verifying document creation…", bundle: .module))
                    .accessibilityIdentifier("managed.creation.pending")
            case .uncertain:
                Section {
                    Text(String(localized: "Creation could not be confirmed. Check whether the earlier request completed.", bundle: .module))
                    Button(String(localized: "Check earlier creation", bundle: .module)) {
                        Task { await controller.checkCreation() }
                    }
                    .accessibilityIdentifier("managed.creation.reconcile")
                }
            case .idle:
                EmptyView()
            }
        }
    }
}


@MainActor
private struct ManagedNotebookDraftRecoveryView: View {
    @Bindable var controller: ManagedNotebookWorkspaceController
    let draft: ManagedNotebookWorkspaceController.RecoveredDraft
    @State private var confirmsDiscard = false

    private var currentParagraph: ManagedNotebookDocumentClient.Block? {
        guard let editor = controller.selectedEditor, editor.objectID == draft.objectID,
              editor.phase == .ready else { return nil }
        return editor.editableBlocks.first { $0.id == draft.blockID }
    }

    var body: some View {
        Form {
            Section {
                if !draft.title.isEmpty { Text(verbatim: draft.title).font(.headline) }
                Text(String(localized: "This is retained local text. Read the current document, then choose whether to restore it as a draft. Nothing is sent automatically.", bundle: .module))
            }
            if draft.mayHaveBeenSubmitted {
                Text(String(localized: "An earlier save may have completed. Compare the current paragraph with your retained text before saving again.", bundle: .module))
                    .foregroundStyle(.secondary)
            }
            Section(String(localized: "Retained text", bundle: .module)) {
                Text(verbatim: draft.text).textSelection(.enabled)
                    .accessibilityIdentifier("managed.recovery.retained")
            }
            Section(String(localized: "Current paragraph", bundle: .module)) {
                if let paragraph = currentParagraph {
                    Text(verbatim: paragraph.text ?? "").textSelection(.enabled)
                } else if controller.selectedEditor?.isBusy == true {
                    ProgressView(String(localized: "Reading managed document…", bundle: .module))
                } else if controller.selectedEditor?.phase == .ready {
                    Text(String(localized: "The original paragraph is no longer available for editing. Keep or copy the retained text before discarding it.", bundle: .module))
                } else {
                    Text(String(localized: "Read the current document before restoring this draft.", bundle: .module))
                }
                Button(String(localized: "Read current document", bundle: .module)) {
                    Task { await controller.readForRecovery() }
                }
                .disabled(controller.selectedEditor?.isBusy == true || controller.isCreating)
                .accessibilityIdentifier("managed.recovery.read")
            }
            Section {
                Button(String(localized: "Restore as local draft", bundle: .module)) {
                    _ = controller.restoreRecoveredDraftAfterReview()
                }
                .disabled(!controller.canRestoreRecoveredDraft)
                .accessibilityIdentifier("managed.recovery.restore")
                Button(String(localized: "Discard retained text", bundle: .module), role: .destructive) {
                    confirmsDiscard = true
                }
                Text(String(localized: "Restoring a draft does not save it. Review it in the editor and save explicitly.", bundle: .module))
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle(String(localized: "Recovered paragraph", bundle: .module))
        .alert(String(localized: "Discard retained text?", bundle: .module), isPresented: $confirmsDiscard) {
            Button(String(localized: "Discard retained text", bundle: .module), role: .destructive) {
                controller.discardRecoveredDraft()
            }
            Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
        }
    }
}


@MainActor
private struct ManagedNotebookLocalDraftStatus: View {
    let persistence: ManagedNotebookDraftPersistence

    var body: some View {
        HStack(spacing: 12) {
            if persistence.hasStorageFailure {
                Label(String(localized: "Local recovery could not be saved. Keep this text open until saving succeeds.", bundle: .module),
                      systemImage: "exclamationmark.triangle")
                    .accessibilityIdentifier("managed.draft.storage-failed")
                Button(String(localized: "Retry local save", bundle: .module)) {
                    Task { _ = await persistence.flushCurrent() }
                }
                .accessibilityIdentifier("managed.draft.retry")
            } else if persistence.hasPendingChanges || persistence.status == .saving {
                ProgressView()
                Text(String(localized: "Saving local recovery…", bundle: .module))
            } else {
                Label(String(localized: "Local recovery saved on this device. Document changes still require Save.", bundle: .module),
                      systemImage: "internaldrive")
                    .accessibilityIdentifier("managed.draft.saved")
            }
        }
        .font(.footnote)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding()
        .background(.bar)
    }
}
