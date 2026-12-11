import Foundation
import Observation
import SwiftUI
import NotebookKit
import NotebookInlineMiniApps
import HanlinPresentationKit
import HanlinRichUI
import HanlinChatUI

/// Notebook owns the native document and its save queue. Authoring and rendering
/// are the original Hanlin components, with no independent editor or state store.
@MainActor @Observable
public final class NotebookMiniAppsHost {
    @ObservationIgnored private weak var attachedWorkspace: Workspace?
    fileprivate var composer: NotebookMiniAppComposer?
    fileprivate var composerScope: NotebookWorkspacePresentationScope?
    fileprivate var openErrorID: UUID?
    fileprivate var openErrorScope: NotebookWorkspacePresentationScope?

    public init() {}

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

    fileprivate func attach(_ workspace: Workspace) {
        guard attachedWorkspace !== workspace else { return }
        attachedWorkspace = workspace
        workspace.installEmbeddedContent(
            allowedAppIDs: [NotebookInlineMiniApps.appID],
            factory: NotebookInlineMiniApps.factory(),
            remapDuplicate: { source, syntax in
                try NotebookEmbeddedContentFormat.duplicating(source, syntax: syntax) { content, documentID, instanceID in
                    try NotebookInlineMiniApps.duplicate(content, documentID: documentID, instanceID: instanceID).payload
                }
            })
    }

    fileprivate func close(_ composer: NotebookMiniAppComposer, in scope: NotebookWorkspacePresentationScope) {
        guard composerScope === scope, self.composer === composer else { return }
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
            let composer = try NotebookMiniAppComposer(workspace: workspace, binding: binding)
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

    var body: some View {
        content
            .onAppear { host.attach(workspace) }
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
    var document: HanlinRichDocument
    let controller = HanlinRichDocumentController()
    var isSaving = false
    private(set) var inserted = false
    var showsSaveError = false
    @ObservationIgnored private weak var workspace: Workspace?
    @ObservationIgnored private weak var note: NoteDocument?
    @ObservationIgnored private let binding: NotebookWorkspaceEditBinding

    init(workspace: Workspace, binding: NotebookWorkspaceEditBinding) throws {
        guard let note = workspace.note else { throw NotebookWorkspaceEditError.noActiveNote }
        self.workspace = workspace
        self.note = note
        self.binding = binding
        let content = try NotebookInlineMiniApps.makeContent(
            documentID: workspace.editor.embeddedDocumentID ?? UUID(),
            title: String(localized: "Mini App", bundle: .module))
        document = try NotebookInlineMiniApps.validatedDocument(content)
    }

    var hasDraft: Bool { !document.parts.isEmpty || controller.hasPendingChanges }
    var canInsert: Bool { inserted || !document.parts.isEmpty }

    func save() async -> Bool {
        guard !isSaving else { return false }
        isSaving = true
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
                        perform: { _ in throw NotebookInlineMiniAppError.actionNotAuthorized })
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
