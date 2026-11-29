import SwiftUI
import UniformTypeIdentifiers

/// The app-facing connection. Automatic extraction is a personal automation the owner installs in Shortcuts;
/// no toggle here pretends that Notebook can install an automation or read Notes without the bridge.
public struct AppleNotesSyncSettings: View {
    let workspace: Workspace
    @State private var service = AppleNotesSyncService.shared
    @State private var choosingDestination = false
    @State private var showingFolderPicker = false
    @State private var pending: [AppleNotesSyncEngine.Outbound] = []
    @State private var currentSourceID: String?
    @State private var appendText = ""
    @State private var message: String?
    @State private var queues = false
    @State private var confirmingRecovery = false

    public init(workspace: Workspace) { self.workspace = workspace }

    public var body: some View {
        Form {
            Section {
                Button { choosingDestination = true; showingFolderPicker = true } label: {
                    LabeledContent(String(localized: "Import destination", bundle: .module),
                                   value: service.destinationName.isEmpty ? String(localized: "Choose a folder", bundle: .module) : service.destinationName)
                }
                .disabled(service.isRunning)
                Button { choosingDestination = false; showingFolderPicker = true } label: {
                    LabeledContent(String(localized: "Export folder", bundle: .module),
                                   value: service.sourceName.isEmpty ? String(localized: "Optional", bundle: .module) : service.sourceName)
                }
                .disabled(service.isRunning)
                Toggle(String(localized: "Import when Notebook opens", bundle: .module), isOn: $service.automatically)
                    .disabled(!service.hasDestination || !service.hasSource)
                if service.hasSource {
                    Button {
                        workspace.saveAll()
                        perform { try await service.synchronizeExports() }
                    } label: {
                        Label(String(localized: "Sync exported folder now", bundle: .module), systemImage: "arrow.triangle.2.circlepath")
                    }
                    .disabled(!service.hasDestination || service.isRunning)
                }
            } header: {
                Text(String(localized: "Apple Notes connection", bundle: .module))
            } footer: {
                Text(String(localized: "Choose a destination once. The Notes shortcut sends completed exports directly here. An export folder is needed only to import files already saved by another shortcut.", bundle: .module))
            }

            Section {
                Link(destination: URL(string: "https://github.com/davidpovarsky/notebook-hebrew/blob/feat/hebrew-localization/Documentation/Apple-Notes-Sync.md")!) {
                    Label(String(localized: "Set up Notes shortcut", bundle: .module), systemImage: "square.and.arrow.down")
                }
                Link(destination: URL(string: "shortcuts://run-shortcut?name=Notebook%20Notes%20Sync")!) {
                    Label(String(localized: "Run Notes shortcut", bundle: .module), systemImage: "play")
                }
                Text(String(localized: "Install the Notebook Notes Sync shortcut. In Shortcuts → Automation, choose App → Notes → Is Closed → Run Immediately, then run that shortcut. You can add a second automation for Notebook → Is Opened.", bundle: .module))
                    .font(.callout)
                Text(String(localized: "Run the shortcut once to grant access. Locked notes and unsupported attachments may require opening or exporting them in Notes.", bundle: .module))
                    .font(.footnote).foregroundStyle(.secondary)
            } header: {
                Text(String(localized: "Automatic import", bundle: .module))
            }

            Section {
                if service.isRunning { ProgressView(String(localized: "Synchronizing…", bundle: .module)) }
                if let last = service.lastSync {
                    LabeledContent(String(localized: "Last completed sync", bundle: .module)) { Text(last, format: .dateTime.day().month().hour().minute()) }
                }
                if !service.status.isEmpty { Text(service.status).font(.callout) }
                if let error = service.lastError { Text(error).foregroundStyle(.red) }
                Text(String(localized: "A local edit and a changed source are kept as two files. Missing notes are reported; they are never automatically deleted.", bundle: .module))
                    .font(.footnote).foregroundStyle(.secondary)
            } header: {
                Text(String(localized: "Sync status", bundle: .module))
            }

            Section {
                Button {
                    queueCurrentCopy()
                } label: {
                    Label(String(localized: "Create a copy of the open note in Apple Notes", bundle: .module), systemImage: "square.and.arrow.up")
                }
                .disabled(!service.hasDestination || workspace.currentURL == nil || queues)
                if currentSourceID?.hasPrefix("created:") == true {
                    TextField(String(localized: "Text to append to the original note", bundle: .module), text: $appendText, axis: .vertical)
                        .lineLimit(3...8)
                    Button(String(localized: "Queue append to original note", bundle: .module)) {
                        let text = appendText, source = currentSourceID
                        perform {
                            try await service.enqueue(kind: .append, id: source, title: workspace.currentTitle,
                                                      markdown: text, requestID: UUID().uuidString)
                            appendText = ""
                            try await refreshPending()
                        }
                    }
                    .disabled(appendText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || queues)
                }
                ForEach(pending) { operation in
                    LabeledContent(operation.title,
                                   value: operation.kind == .create ? String(localized: "Create", bundle: .module) : String(localized: "Append", bundle: .module))
                }
                if !pending.isEmpty {
                    Button(String(localized: "Resume interrupted send", bundle: .module)) { confirmingRecovery = true }
                        .disabled(queues || service.isRunning)
                    Text(String(localized: "Run the Notes shortcut to send pending changes. It confirms a change only after Notes saves it.", bundle: .module))
                        .font(.footnote)
                }
            } header: {
                Text(String(localized: "Send supported changes", bundle: .module))
            } footer: {
                VStack(alignment: .leading, spacing: 8) {
                    Text(String(localized: "Creation and explicit append are supported. Replacing an existing Notes body, moving shared notes and automatic deletion are not enabled.", bundle: .module))
                    Text(String(localized: "Outgoing changes transfer Markdown text. Files linked from the notebook are not uploaded to Notes.", bundle: .module))
                }
            }
        }
        .navigationTitle(String(localized: "Apple Notes Sync", bundle: .module))
        .fileImporter(isPresented: $showingFolderPicker, allowedContentTypes: [.folder]) { result in
            do {
                let url = try result.get()
                if choosingDestination {
                    try service.chooseDestination(url)
                    workspace.addLocation(url)
                } else {
                    try service.chooseSource(url)
                }
            } catch { message = error.localizedDescription }
        }
        .confirmationDialog(String(localized: "Resume interrupted send", bundle: .module), isPresented: $confirmingRecovery) {
            Button(String(localized: "The previous shortcut has ended — resume", bundle: .module)) {
                perform { try await service.resumeInterruptedSend(); try await refreshPending() }
            }
            Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
        } message: {
            Text(String(localized: "End the previous Notes shortcut first, including any permission dialog. Resuming while it is still running can send a change twice. Pending changes and their retry markers are retained.", bundle: .module))
        }
        .alert(String(localized: "Apple Notes Sync", bundle: .module), isPresented: Binding(get: { message != nil }, set: { if !$0 { message = nil } })) {
            Button(String(localized: "OK", bundle: .module)) { message = nil }
        } message: { Text(message ?? "") }
        .task { try? await refreshPending() }
    }

    private func refreshPending() async throws {
        guard service.hasDestination else { return }
        pending = try await service.pending()
        if let current = workspace.currentURL { currentSourceID = try await service.sourceID(for: current) }
    }

    private func perform(_ action: @escaping @MainActor () async throws -> Void) {
        queues = true
        Task {
            defer { queues = false }
            do { try await action() }
            catch { message = error.localizedDescription }
        }
    }

    private func queueCurrentCopy() {
        guard let url = workspace.currentURL, ["md", "markdown"].contains(url.pathExtension.lowercased()) else {
            message = String(localized: "Open a Markdown note to send it to Apple Notes.", bundle: .module)
            return
        }
        workspace.saveAll()
        perform {
            await NoteDocument.save(atOrInside: url)
            let text = try await Task.detached(priority: .userInitiated) { try String(contentsOf: url, encoding: .utf8) }.value
            try await service.enqueue(kind: .create, id: nil, title: workspace.currentTitle,
                                      markdown: text, requestID: UUID().uuidString)
            try await refreshPending()
        }
    }
}
