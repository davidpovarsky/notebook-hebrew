import SwiftUI

struct NextcloudSettingsView: View {
    let workspace: Workspace
    @State private var manager = NextcloudSyncManager.shared
    @State private var server = ""
    @State private var account = ""
    @State private var folder = ""
    @State private var password = ""
    @State private var isConnecting = false
    @State private var formError: String?
    @State private var browser: NextcloudBrowseRequest?
    @State private var confirming: NextcloudResolutionRequest?

    var body: some View {
        Form {
            Section {
                TextField(String(localized: "Server address", bundle: .module), text: $server, prompt: Text("https://cloud.example.com"))
                    .autocorrectionDisabled()
                TextField(String(localized: "Account ID", bundle: .module), text: $account)
                    .autocorrectionDisabled()
                SecureField(String(localized: "App password", bundle: .module), text: $password)
                TextField(String(localized: "Remote folder", bundle: .module), text: $folder, prompt: Text("Notes"))
                    .autocorrectionDisabled()
                Button(String(localized: "Choose server folder", bundle: .module)) {
                    do {
                        let secret = try manager.password(typed: password, server: server, account: account)
                        let connection = NextcloudConnection(server: server, account: account, folder: "")
                        browser = NextcloudBrowseRequest(client: try WebDAVClient(connection: connection, password: secret))
                        formError = nil
                    } catch { formError = error.localizedDescription }
                }
                Button {
                    isConnecting = true
                    Task {
                        defer { isConnecting = false }
                        do {
                            let secret = try manager.password(typed: password, server: server, account: account)
                            try await manager.connect(server: server, account: account, folder: folder, password: secret, workspace: workspace)
                            password = ""
                            formError = nil
                        } catch { formError = error.localizedDescription }
                    }
                } label: {
                    HStack {
                        Text(String(localized: "Test and save connection", bundle: .module))
                        if isConnecting { Spacer(); ProgressView() }
                    }
                }
            } header: {
                Text("Nextcloud")
            } footer: {
                Text(String(localized: "Use your Nextcloud account ID and an app password from Settings → Security. The password is stored securely on this device. Choose an existing folder dedicated to your notes.", bundle: .module))
            }
            .disabled(isConnecting || manager.isRunning)
            if let message = formError ?? manager.error {
                Section { Text(message).foregroundStyle(.red).textSelection(.enabled) }
            }
            if let connection = manager.connection {
                Section {
                    LabeledContent(String(localized: "Connected folder", bundle: .module), value: connection.folder.isEmpty ? "/" : connection.folder)
                    Toggle(String(localized: "Synchronize when Notebook opens", bundle: .module), isOn: Binding(get: { manager.connection?.syncOnOpen ?? false }, set: manager.setSyncOnOpen))
                    Button {
                        Task { await manager.synchronize(workspace: workspace) }
                    } label: {
                        HStack {
                            Label(manager.isPaused ? String(localized: "Resume synchronization", bundle: .module) : String(localized: "Synchronize now", bundle: .module), systemImage: "arrow.triangle.2.circlepath")
                            if manager.isRunning { Spacer(); ProgressView() }
                        }
                    }
                    .disabled(manager.isRunning || isConnecting)
                    if manager.canPause || manager.isPausing {
                        Button {
                            manager.pauseSynchronization()
                        } label: {
                            Label(manager.isPausing ? String(localized: "Pausing synchronization…", bundle: .module) : String(localized: "Pause synchronization", bundle: .module), systemImage: "pause.fill")
                        }
                        .disabled(manager.isPausing)
                    }
                    if let date = manager.lastSync { LabeledContent(String(localized: "Last synchronization", bundle: .module)) { Text(date, style: .relative) } }
                    if !manager.summary.isEmpty { Text(manager.summary).font(.footnote).foregroundStyle(.secondary) }
                } footer: {
                    Text(String(localized: "Synchronizes this folder and its attachments while Notebook is open. Changes on both sides are kept as conflicts for review. Deletions are never propagated. Keep using the local folder when offline.", bundle: .module))
                }
                if !manager.conflicts.isEmpty {
                    Section {
                        ForEach(manager.conflicts) { conflict in
                            VStack(alignment: .leading, spacing: 8) {
                                Text(conflict.path).font(.headline)
                                Text(String(localized: "Both versions are saved. Choose which version becomes the synchronized note.", bundle: .module)).font(.caption)
                                Button(String(localized: "Keep this device’s version", bundle: .module)) { confirming = .init(conflict: conflict, resolution: .local) }
                                Button(String(localized: "Use the server’s version", bundle: .module)) { confirming = .init(conflict: conflict, resolution: .server) }
                            }
                        }
                    } header: { Text(String(localized: "Conflicts", bundle: .module)) }
                    .disabled(manager.isRunning)
                }
                Section {
                    Button(String(localized: "Disconnect Nextcloud", bundle: .module), role: .destructive) { manager.disconnect() }
                        .disabled(manager.isRunning || isConnecting)
                } footer: { Text(String(localized: "Disconnecting keeps all downloaded notes and attachments.", bundle: .module)) }
            }
        }
        .navigationTitle("Nextcloud")
        .task {
            if let connection = manager.connection { server = connection.server; account = connection.account; folder = connection.folder }
        }
        .sheet(item: $browser) { request in
            NextcloudFolderBrowser(client: request.client) { selected in folder = selected; browser = nil }
        }
        .confirmationDialog(String(localized: "Resolve conflict?", bundle: .module), isPresented: Binding(get: { confirming != nil }, set: { if !$0 { confirming = nil } }), titleVisibility: .visible) {
            if let request = confirming {
                Button(String(localized: "Confirm selected version", bundle: .module)) {
                    confirming = nil
                    Task { await manager.resolve(request.conflict, keeping: request.resolution, workspace: workspace) }
                }
                Button(String(localized: "Cancel", bundle: .module), role: .cancel) { confirming = nil }
            }
        } message: {
            Text(String(localized: "The selected version will replace the synchronized note. Recovery copies are kept. If either side changed again, synchronization will stop for another review.", bundle: .module))
        }
        #if os(iOS)
        .textInputAutocapitalization(.never)
        #endif
    }
}

private struct NextcloudBrowseRequest: Identifiable {
    let id = UUID()
    let client: WebDAVClient
}

private struct NextcloudResolutionRequest {
    let conflict: NextcloudConflict
    let resolution: NextcloudSyncEngine.Resolution
}

private struct NextcloudFolderBrowser: View {
    let client: WebDAVClient
    var select: (String) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var path = ""
    @State private var entries: [WebDAVEntry] = []
    @State private var loading = false
    @State private var error: String?

    var body: some View {
        NavigationStack {
            List {
                Text(path.isEmpty ? "/" : path).font(.footnote).foregroundStyle(.secondary)
                if !path.isEmpty {
                    Button(String(localized: "Parent folder", bundle: .module)) { path = path.split(separator: "/").dropLast().joined(separator: "/") }
                }
                if loading { ProgressView() }
                if let error { Text(error).foregroundStyle(.red) }
                ForEach(entries, id: \.path) { entry in
                    Button { path = entry.path } label: { Label(entry.path.split(separator: "/").last.map(String.init) ?? entry.path, systemImage: "folder") }
                }
            }
            .navigationTitle(String(localized: "Choose server folder", bundle: .module))
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button(String(localized: "Cancel", bundle: .module)) { dismiss() } }
                ToolbarItem(placement: .confirmationAction) {
                    Button(String(localized: "Choose", bundle: .module)) { select(path) }.disabled(loading || error != nil)
                }
            }
            .task(id: path) {
                let requested = path
                loading = true
                entries = []
                error = nil
                do {
                    let listing = try await client.list(requested).filter(\.isDirectory).sorted { $0.path.localizedStandardCompare($1.path) == .orderedAscending }
                    guard !Task.isCancelled, path == requested else { return }
                    entries = listing
                } catch {
                    guard !Task.isCancelled, path == requested else { return }
                    self.error = error.localizedDescription
                }
                loading = false
            }
        }
    }
}

/// One instance at the workspace root. iOS scheduling remains foreground-driven, never a promised background daemon.
struct NextcloudForegroundSync: ViewModifier {
    let workspace: Workspace
    @Environment(\.scenePhase) private var phase
    @State private var hasHandledInitialLocations = false

    func body(content: Content) -> some View {
        content
            .task {
                if workspace.hasReadLocations && phase == .active {
                    hasHandledInitialLocations = true
                    await NextcloudSyncManager.shared.synchronize(workspace: workspace, automatic: true)
                }
            }
            .onChange(of: workspace.hasReadLocations) { _, ready in
                if ready && phase == .active && !hasHandledInitialLocations {
                    hasHandledInitialLocations = true
                    Task { await NextcloudSyncManager.shared.synchronize(workspace: workspace, automatic: true) }
                }
            }
            .onChange(of: phase) { _, phase in
                if phase == .active && workspace.hasReadLocations {
                    hasHandledInitialLocations = true
                    Task { await NextcloudSyncManager.shared.synchronize(workspace: workspace, automatic: true) }
                }
            }
    }
}
