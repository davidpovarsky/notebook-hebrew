import NotebookCapture
import NotesSyncKit
import SwiftUI
import UniformTypeIdentifiers
#if os(iOS)
import UIKit
#endif

/// A read failure is not evidence that an outgoing claim has disappeared.
struct AppleNotesSyncOutboxPresentation {
    typealias Snapshot = (changes: [AppleNotesSyncEngine.Outbound], undoableIDs: Set<String>, claim: NotesSyncEngine.OutboundClaim?)

    struct Request: Equatable {
        let destination: String
        let revision: Int
        let id: UUID
    }
    private enum Phase { case unknown, loading, ready, failed }
    private var phase = Phase.unknown
    private var request: Request?
    private(set) var destination: String?
    private(set) var snapshot: Snapshot?

    var isKnown: Bool { phase == .ready }
    var isRefreshing: Bool { phase == .loading }
    var refreshFailed: Bool { phase == .failed }

    mutating func begin(destination: String, revision: Int) -> Request {
        if self.destination != destination { snapshot = nil }
        self.destination = destination
        let next = Request(destination: destination, revision: revision, id: UUID())
        request = next
        phase = .loading
        return next
    }

    mutating func receive(_ snapshot: Snapshot, for request: Request) {
        guard self.request == request else { return }
        self.snapshot = snapshot
        self.request = nil
        phase = .ready
    }

    mutating func fail(_ request: Request) {
        guard self.request == request else { return }
        self.request = nil
        phase = .failed
    }

    mutating func cancel(_ request: Request) {
        guard self.request == request else { return }
        self.request = nil
        phase = .unknown
    }
}

/// A compact native sync surface; advanced configuration and diagnostics live on a separate screen.
/// Notes permissions and automations remain under user control.
public struct AppleNotesSyncSettings: View {
    let workspace: Workspace
    @Environment(\.openURL) private var openURL
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scenePhase
    @State private var service = AppleNotesSyncService.shared
    @State private var presentation = NotesSyncPresentation.shared
    @State private var shortcuts = NotebookShortcutDistribution.shared
    @State private var showingFolderPicker = false
    #if DEBUG && os(macOS)
    @State private var showingQADestinationPicker = false
    #endif
    @State private var outbox = AppleNotesSyncOutboxPresentation()
    @State private var message: String?
    @State private var queues = false
    @State private var sendRecoveryControl: SendRecoveryControl?
    @State private var batchRecoveryControl: BatchControl?
    @State private var cancellationControl: BatchControl?
    @State private var cancellationRetirementControl: BatchControl?
    @State private var cancelledRestartControl: BatchControl?
    @State private var showingAdvanced = false
    private let shortcutURL = URL(string: "shortcuts://run-shortcut?name=Notebook%20Notes%20Sync")!
    private let shortcutGuideURL = URL(string: "https://github.com/davidpovarsky/notebook-hebrew/blob/feat/hebrew-localization/Documentation/Apple-Notes-Sync.md")!
    private struct SendRecoveryControl {
        let destination: String
        let claim: NotesSyncEngine.OutboundClaim
    }
    private struct BatchControl {
        let destination: String
        let progress: NotesSyncViewState
    }
    private struct Selection: Hashable {
        let destination: String
        let configured: Bool
        let enabled: Bool
    }
    private struct OutboxSelection: Equatable {
        let selection: Selection
        let revision: Int
    }
    private var pending: [AppleNotesSyncEngine.Outbound] { outbox.snapshot?.changes ?? [] }
    private var undoableIDs: Set<String> { outbox.snapshot?.undoableIDs ?? [] }
    private var outgoingClaim: NotesSyncEngine.OutboundClaim? { outbox.snapshot?.claim }
    private var outboxDestination: String? { outbox.snapshot == nil ? nil : outbox.destination }
    private var selection: Selection {
        Selection(destination: service.destinationIdentifier, configured: service.hasDestination, enabled: service.isSyncEnabled)
    }

    public init(workspace: Workspace) { self.workspace = workspace }
    private func text(_ value: String) -> String { String(localized: String.LocalizationValue(value), bundle: .module) }

    public var body: some View {
        // Whether progress is stale depends on the clock, so the form is looked at again now and then. The whole form,
        // not one row: each status and action is a row of its own, as in Notebook's other settings.
        TimelineView(.periodic(from: .now, by: 15)) { _ in settingsForm }
        .navigationTitle(text("Apple Notes Sync"))
        .task { await shortcuts.refresh() }
        #if os(iOS)
        .task { await presentation.checkShortcutConnection() }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { Task { await presentation.checkShortcutConnection() } }
        }
        #endif
        #if os(macOS)
        // The Mac's settings are tabs, with nothing to push a page onto.
        .sheet(isPresented: $showingAdvanced) {
            NavigationStack { advancedSettings }
                .frame(width: 540, height: 510)
        }
        #endif
        .alert(text("Resume interrupted send"), isPresented: Binding(
            get: { sendRecoveryControl != nil }, set: { if !$0 { sendRecoveryControl = nil } }),
            presenting: sendRecoveryControl) { control in
            Button(text("The previous shortcut has ended — resume")) {
                perform { try await service.resumeInterruptedSend(destination: control.destination, claim: control.claim) }
            }
            Button(text("Cancel"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Resuming while it is still running can send a change twice. Pending changes and their retry markers are retained."))
        }
        .alert(text("Recover interrupted batch"), isPresented: Binding(
            get: { batchRecoveryControl != nil }, set: { if !$0 { batchRecoveryControl = nil } }),
            presenting: batchRecoveryControl) { control in
            Button(text("The previous shortcut has ended — resume")) { recoverBatch(control) }
            Button(text("Cancel"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Notebook will retain saved notes and retry only the unfinished batch. Old callbacks will be rejected."))
        }
        .alert(text("Cancel sync"), isPresented: Binding(
            get: { cancellationControl != nil }, set: { if !$0 { cancellationControl = nil } }),
            presenting: cancellationControl) { control in
            Button(text("Cancel sync"), role: .destructive) { cancelBatch(control) }
            Button(text("Keep syncing"), role: .cancel) {}
        } message: { _ in
            Text(text("Saved notes are kept. The current batch may finish, then no further batches will start. Queued outgoing changes and uncertain sends are retained."))
        }
        .alert(text("Finish cancelling an ended shortcut"), isPresented: Binding(
            get: { cancellationRetirementControl != nil }, set: { if !$0 { cancellationRetirementControl = nil } }),
            presenting: cancellationRetirementControl) { control in
            Button(text("The previous shortcut has ended — cancel remaining sync"), role: .destructive) {
                cancelBatch(control, confirmedEnded: true)
            }
            Button(text("Keep waiting"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Saved notes and incomplete work are kept. Late callbacks will be rejected. This does not retry or acknowledge an uncertain outgoing send."))
        }
        .alert(text("Restart cancelled sync"), isPresented: Binding(
            get: { cancelledRestartControl != nil }, set: { if !$0 { cancelledRestartControl = nil } }),
            presenting: cancelledRestartControl) { control in
            Button(text("Restart remaining sync")) { restartCancelledBatch(control) }
            Button(text("Keep cancelled"), role: .cancel) {}
        } message: { _ in
            Text(text("Continue the same inventory from its saved progress. Already saved notes are not imported again. Outgoing retry markers are kept."))
        }
        .alert(text("Apple Notes Sync"), isPresented: Binding(get: { message != nil && !showingAdvanced }, set: { if !$0 { message = nil } })) {
            Button(text("OK")) { message = nil }
        } message: { Text(message ?? "") }
        .task(id: OutboxSelection(selection: selection, revision: service.outboxRevision)) {
            let destination = service.destinationIdentifier
            // These reads use separate engine actors but the same nonblocking state lock.
            // Finish the outgoing read before starting the incoming read.
            await reloadPending()
            guard !Task.isCancelled, destination == service.destinationIdentifier else { return }
            do {
                let progress = try await service.refreshBatchProgress()
                guard !Task.isCancelled, destination == service.destinationIdentifier else { return }
                if let progress { await presentation.update(progress) }
                else { await presentation.clearProgress() }
            } catch {
                guard !Task.isCancelled, destination == service.destinationIdentifier else { return }
                await presentation.clearProgress()
                message = text(error.localizedDescription)
            }
        }
        .onChange(of: service.batchProgress?.updatedAt) { _, _ in
            if let progress = service.batchProgress { Task { await presentation.update(progress) } }
        }
    }

    private var settingsForm: some View {
        Form {
            Section {
                Toggle(text("Sync notes"), isOn: Binding(
                    get: { service.isSyncEnabled },
                    set: { enabled in
                        perform {
                            try await service.setSyncEnabled(enabled)
                            service.showDestination(in: workspace)
                            workspace.refresh()
                            try await refreshPending()
                        }
                    }
                ))
                .disabled(queues || service.isRunning || hasUnfinishedSession || !outbox.isKnown || outgoingClaim != nil)
                .accessibilityIdentifier("notesSync.enabled")
                LabeledContent(text("Last sync update")) {
                    if let last = service.lastSync {
                        Text(NotebookDates.text(last, .day(month: .abbreviated), time: true, locale: NotebookLocalization.locale))
                            .foregroundStyle(.secondary)
                    } else {
                        Text(text("Not yet synced")).foregroundStyle(.secondary)
                    }
                }
            }

            #if os(iOS)
            Section { shortcutConnectionView }
            #endif

            if service.isSyncEnabled || hasUnfinishedSession || outbox.refreshFailed {
                Section {
                    Group { statusView }
                        .accessibilityIdentifier("notesSync.progress")
                    syncControls
                    if service.hasDestination, service.lastSync != nil || (presentation.progress?.committedCount ?? 0) > 0 {
                        Button {
                            guard let folder = service.showDestination(in: workspace) else {
                                message = text("Choose a folder for imported notes.")
                                return
                            }
                            workspace.refresh(thoroughly: true)
                            workspace.openFolder(folder)
                            #if os(iOS)
                            dismiss()
                            #endif
                        } label: {
                            Label(text("Show imported notes"), systemImage: "folder")
                        }
                        .accessibilityIdentifier("notesSync.showImported")
                    }
                    if outgoingClaim != nil, let claim = outgoingClaim, let destination = outboxDestination {
                        Button {
                            sendRecoveryControl = SendRecoveryControl(destination: destination, claim: claim)
                        } label: { Label(text("Resume interrupted send"), systemImage: "arrow.clockwise") }
                        .disabled(queues || service.isRunning || !outbox.isKnown)
                    }
                    if outbox.refreshFailed {
                        Button { Task { await reloadPending() } } label: {
                            Label(text("Reload queued changes"), systemImage: "arrow.clockwise")
                        }
                        .disabled(queues || service.isRunning || outbox.isRefreshing)
                        .accessibilityIdentifier("notesSync.reloadOutbox")
                    }
                    if service.lastError != nil {
                        advancedLink {
                            Label(text("Sync needs attention"), systemImage: "exclamationmark.circle")
                                .foregroundStyle(Color.theme(Theme.warning))
                        }
                    }
                }
            }

            Section {
                Link(destination: shortcuts.installURL(for: .sync)) {
                    Label {
                        Text(verbatim: "Notebook Notes Sync")
                    } icon: {
                        Image(systemName: "square.and.arrow.down")
                    }
                }
                .accessibilityIdentifier("notesSync.installSyncShortcut")
                .contextMenu {
                    Link(destination: shortcuts.downloadURL(for: .sync)) {
                        Label(text("Download shortcut"), systemImage: "arrow.down.doc")
                    }
                    if let file = shortcuts.bundledSyncFile {
                        ShareLink(item: file) {
                            Label(text("Share bundled shortcut"), systemImage: "square.and.arrow.up")
                        }
                        .accessibilityIdentifier("notesSync.shareBundledSync")
                    }
                }
                Link(destination: shortcuts.installURL(for: .resume)) {
                    Label {
                        Text(verbatim: "Notebook Notes Resume")
                    } icon: {
                        Image(systemName: "square.and.arrow.down")
                    }
                }
                .accessibilityIdentifier("notesSync.installResumeShortcut")
                .contextMenu {
                    Link(destination: shortcuts.downloadURL(for: .resume)) {
                        Label(text("Download shortcut"), systemImage: "arrow.down.doc")
                    }
                }
            } header: {
                Text(text("Shortcuts"))
            } footer: {
                #if os(iOS)
                Text(String(
                    localized: "For large libraries: Settings → Apps → Shortcuts → Advanced → Allow Sharing Large Amounts of Data. Run the shortcut once and grant the required Notes and Notebook permissions.",
                    table: "NotebookUI", bundle: .module
                ))
                #else
                Text(String(
                    localized: "For large libraries: Shortcuts → Settings → Advanced → Allow Sharing Large Amounts of Data. Run the shortcut once and grant the required Notes and Notebook permissions.",
                    table: "NotebookUI", bundle: .module
                ))
                #endif
            }

            Section {
                advancedLink { Label(text("Advanced"), systemImage: "gearshape") }
                .accessibilityIdentifier("notesSync.advanced")
            }
        }
        .accessibilityIdentifier("notesSync.settings")
    }

    /// Pushed as Notebook's other settings pages are; a sheet on the Mac.
    @ViewBuilder private func advancedLink(@ViewBuilder label: () -> some View) -> some View {
        #if os(iOS)
        NavigationLink {
            advancedSettings
                .navigationBarTitleDisplayMode(.inline)
                // Which of the two pages shows `message`.
                .onAppear { showingAdvanced = true }
                .onDisappear { showingAdvanced = false }
        } label: { label() }
        #else
        Button { showingAdvanced = true } label: { label() }
        #endif
    }

    private var hasUnfinishedSession: Bool {
        if let progress = presentation.progress { return !progress.isTerminal && progress.phase != "idle" }
        return false
    }

    @ViewBuilder private var syncControls: some View {
        if let progress = presentation.progress, !progress.isTerminal, progress.phase != "idle" {
            if progress.cancelRequested == true {
                Button {
                    cancellationRetirementControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                } label: {
                    Label(text("Finish cancelling an ended shortcut"), systemImage: "stop.circle")
                }
                .disabled(queues || service.isRunning)
                .accessibilityIdentifier("notesSync.finishCancellation")
            } else {
                if progress.isStale || progress.phase == "blocked" || (progress.phase == "retryableFailure" && !progress.canResume) {
                    Button {
                        batchRecoveryControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                    } label: {
                        Label(text("Recover interrupted batch"), systemImage: "arrow.clockwise")
                    }
                    .disabled(queues || service.isRunning)
                    .accessibilityIdentifier("notesSync.recover")
                } else if progress.canResume {
                    Button { resume(progress) } label: {
                        Label(text("Resume sync"), systemImage: "play.fill")
                    }
                    .disabled(queues || service.isRunning || !service.hasDestination)
                    .accessibilityIdentifier("notesSync.resume")
                    #if os(iOS)
                    if presentation.automaticContinuation && !presentation.needsAutomationAttention {
                        Button { perform { try await runResumeShortcut(progress) } } label: {
                            Label(text("Run Notes shortcut directly"), systemImage: "arrow.up.forward.app")
                        }
                        .disabled(queues || service.isRunning || !service.hasDestination)
                        .accessibilityIdentifier("notesSync.resumeDirect")
                    }
                    #endif
                }
                if progress.canPause && !progress.isStale {
                    Button { perform {
                        _ = try await service.pauseBatchSync(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch)
                    } } label: {
                        Label(text("Pause sync"), systemImage: "pause")
                    }
                    .disabled(queues)
                    .accessibilityIdentifier("notesSync.pause")
                }
                Button(role: .destructive) {
                    cancellationControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                } label: {
                    Label(text("Cancel sync"), systemImage: "stop.circle")
                }
                .disabled(queues || !service.hasDestination)
                .accessibilityIdentifier("notesSync.cancel")
            }
        } else if let progress = presentation.progress, progress.phase == "cancelled" {
            Button {
                cancelledRestartControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
            } label: {
                Label(text("Restart cancelled sync"), systemImage: "play.fill")
            }
            .disabled(queues || service.isRunning || !service.isSyncEnabled)
            .accessibilityIdentifier("notesSync.restartCancelled")
        } else {
            Button { startSync() } label: {
                Label(text("Sync now"), systemImage: "arrow.triangle.2.circlepath")
            }
            .disabled(queues || service.isRunning || !service.isSyncEnabled || !outbox.isKnown || cannotStartWithShortcut)
            .accessibilityIdentifier("notesSync.start")
        }
    }

    private var cannotStartWithShortcut: Bool {
        #if os(iOS)
        return presentation.shortcutConnection != .connected
        #else
        return false
        #endif
    }

    #if os(iOS)
    @ViewBuilder private var shortcutConnectionView: some View {
        switch presentation.shortcutConnection {
        case .checking:
            ProgressView(text("Checking shortcut connection…"))
                .accessibilityIdentifier("notesSync.connectionChecking")
        case .connected:
            Label(text("Notes shortcut connected"), systemImage: "checkmark.circle")
                .accessibilityIdentifier("notesSync.connectionReady")
        case .notificationsDisabled:
            Label(text("Allow notifications for Notebook"), systemImage: "bell.slash")
            if let url = URL(string: UIApplication.openNotificationSettingsURLString) {
                Link(text("Open Notification Settings"), destination: url)
                    .accessibilityIdentifier("notesSync.openNotificationSettings")
            }
        case .unknown, .noResponse, .unavailable:
            Label(text("Notes shortcut not connected"), systemImage: "exclamationmark.circle")
            Link(text("Install Notebook Notes Sync"), destination: shortcuts.installURL(for: .sync))
                .accessibilityIdentifier("notesSync.installAfterNoResponse")
            Text(String(localized: "In Shortcuts, check the Notebook Notes Sync name and notification automation.", table: "NotebookUI", bundle: .module))
                .font(.footnote)
                .foregroundStyle(.secondary)
            Button(text("Check shortcut connection")) {
                Task { await presentation.checkShortcutConnection(force: true) }
            }
        }
    }
    #endif

    @ViewBuilder private var statusView: some View {
        if presentation.needsAutomationAttention {
            Label(text("Sync needs attention"), systemImage: "exclamationmark.circle")
                .foregroundStyle(Color.theme(Theme.warning))
        } else if presentation.waitingForStart {
            Label(text("Waiting for the Notes shortcut…"), systemImage: "clock")
                .foregroundStyle(.secondary)
        }
        if let progress = presentation.progress {
            Label {
                Text(progress.isStale ? text("No recent update") : progress.statusTitle)
            } icon: {
                Image(systemName: progress.isStale ? "clock.badge.exclamationmark" : progress.symbol)
                    .foregroundStyle(progress.isStale ? Color.theme(Theme.warning) : Color.accentColor)
            }
            if let fraction = progress.fraction, !progress.isTerminal {
                ProgressView(value: fraction)
                    .accessibilityLabel(Text(text("Saved progress")))
            } else if !progress.isTerminal && progress.isWriting && !progress.isStale {
                ProgressView()
                    .accessibilityLabel(Text(text("Sync status")))
            }
            LabeledContent(text("Notes saved")) {
                if let total = progress.totalCount, !progress.isTerminal {
                    Text(String(localized: "\(progress.committedCount) / \(total)", table: "NotebookUI", bundle: .module))
                        .monospacedDigit().contentTransition(.numericText())
                } else {
                    Text(progress.committedCount, format: .number).monospacedDigit()
                }
            }
            if let deferred = service.batchProgress?.deferredCount, deferred > 0 {
                LabeledContent(text("Notes needing attention"), value: deferred.formatted())
                    .foregroundStyle(.secondary)
            }
        } else if !presentation.needsAutomationAttention && !presentation.waitingForStart && !cannotStartWithShortcut {
            Label(text("Ready to sync"), systemImage: "checkmark.circle")
        }
    }

    private func startSync() {
        perform {
            guard service.isSyncEnabled else { return }
            _ = try service.ensureDestination()
            service.showDestination(in: workspace)
            #if os(iOS)
            await presentation.startFromApp()
            #else
            openURL(shortcutURL) { accepted in
                if !accepted { message = text("Install or update the Notes shortcut") }
            }
            #endif
        }
    }

    private var advancedSettings: some View {
        Form {
            Section {
                if service.hasDestination {
                    LabeledContent(text("Import destination"), value: service.destinationName)
                        .accessibilityIdentifier("notesSync.destinationInfo")
                }
                #if DEBUG && os(macOS)
                Button {
                    showingQADestinationPicker = true
                } label: {
                    Label(String(localized: "Choose QA import destination", table: "NotebookUI", bundle: .module), systemImage: "folder")
                }
                .disabled(queues || service.isRunning || hasUnfinishedSession)
                .accessibilityIdentifier("notesSync.qaDestinationPicker")
                .fileImporter(isPresented: $showingQADestinationPicker, allowedContentTypes: [.folder]) { result in
                    do {
                        guard !queues, !service.isRunning, !hasUnfinishedSession else {
                            throw AppleNotesSyncEngine.Failure.busy
                        }
                        try service.chooseDestination(result.get())
                    } catch { message = error.localizedDescription }
                }
                #endif
                Picker(text("Sync direction"), selection: $service.syncDirection) {
                    Text(text("Import and send queued changes")).tag("both")
                    Text(text("Import only")).tag("importOnly")
                }
                .disabled(queues || service.isRunning || hasUnfinishedSession || !outbox.isKnown || outgoingClaim != nil)
                #if os(iOS)
                Toggle(text("Continue automatically between batches"), isOn: Binding(
                    get: { presentation.automaticContinuation },
                    set: { value in perform { try await presentation.setAutomaticContinuation(value) } }
                )).disabled(queues)
                Toggle(text("Show live progress"), isOn: Binding(
                    get: { presentation.liveActivityEnabled },
                    set: { value in Task { await presentation.setLiveActivity(value) } }
                ))
                if let activityMessage = presentation.activityMessage {
                    Text(activityMessage).font(.footnote).foregroundStyle(.secondary)
                }
                Link(destination: shortcutGuideURL) {
                    Label(text("Set up automatic continuation"), systemImage: "arrow.up.right.square")
                }
                #endif
            } header: { Text(text("Apple Notes connection")) }

            if !pending.isEmpty {
                Section(String(localized: "Queued changes (\(pending.count))", table: "NotebookUI", bundle: .module)) {
                    ForEach(pending) { operation in
                        LabeledContent(operation.title) {
                            HStack {
                                Text(operation.kind == .create ? text("Create") : text("Append"))
                                if undoableIDs.contains(operation.id) {
                                    Button {
                                        guard let destination = outboxDestination else { return }
                                        perform {
                                            do {
                                                try await service.withdrawPendingChange(operation.id, destination: destination)
                                            } catch {
                                                try? await refreshPending()
                                                throw error
                                            }
                                            try await refreshPending()
                                        }
                                    } label: {
                                        Label(text("Undo queued change"), systemImage: "arrow.uturn.backward")
                                            .labelStyle(.iconOnly)
                                    }
                                    .buttonStyle(.borderless)
                                    .disabled(queues || service.isRunning || !outbox.isKnown)
                                }
                            }
                        }
                    }
                }
            }

            Section {
                Button { showingFolderPicker = true } label: {
                    LabeledContent(text("Export folder"), value: service.sourceName.isEmpty ? text("Optional") : service.sourceName)
                }
                .disabled(service.isRunning || hasUnfinishedSession)
                if service.hasSource {
                    Toggle(text("Import when Notebook opens"), isOn: $service.automatically)
                        .disabled(!service.isSyncEnabled || hasUnfinishedSession)
                    Button {
                        workspace.saveAll()
                        perform { try await service.synchronizeExports() }
                    } label: {
                        Label(text("Sync exported folder now"), systemImage: "arrow.triangle.2.circlepath")
                    }
                    .disabled(!service.isSyncEnabled || service.isRunning || hasUnfinishedSession)
                }
            } header: { Text(text("Legacy file import")) }

            Section {
                LabeledContent(text("Notes per batch"), value: service.batchSize.formatted())
                if let progress = presentation.progress {
                    LabeledContent(text("Batch"), value: progress.batchNumber.formatted())
                    LabeledContent(text("Last sync update")) { Text(progress.updatedAt, style: .relative) }
                }
                if let error = service.lastError { Text(error).foregroundStyle(.red) }
                if !service.status.isEmpty { Text(service.status).font(.callout) }
                if let trigger = presentation.triggerMessage { Text(trigger).font(.footnote) }
                if let code = presentation.activityErrorCode {
                    LabeledContent(text("Live progress diagnostic"), value: code).font(.caption)
                }
            } header: { Text(text("Diagnostics")) }
        }
        .navigationTitle(text("Advanced"))
        #if os(macOS)
        .toolbar {
            ToolbarItem(placement: .confirmationAction) {
                Button(text("Done")) { showingAdvanced = false }
            }
        }
        #endif
        .fileImporter(isPresented: $showingFolderPicker, allowedContentTypes: [.folder]) { result in
            do { try service.chooseSource(result.get()) }
            catch { message = error.localizedDescription }
        }
        .alert(text("Apple Notes Sync"), isPresented: Binding(
            get: { message != nil && showingAdvanced },
            set: { if !$0 { message = nil } }
        )) {
            Button(text("OK")) { message = nil }
        } message: { Text(message ?? "") }
    }

    private func resume(_ progress: NotesSyncViewState) {
        perform { try await resumeUsingAvailableRoute(progress) }
    }

    private func resumeUsingAvailableRoute(_ progress: NotesSyncViewState) async throws {
        #if os(iOS)
        if presentation.automaticContinuation && !presentation.needsAutomationAttention {
            await presentation.resumeFromApp(progress)
            return
        }
        #endif
        try await runResumeShortcut(progress)
    }

    private func runResumeShortcut(_ progress: NotesSyncViewState) async throws {
        let route = try await service.manualResumeURL(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch)
        openURL(route) { accepted in
            if !accepted { message = text("Install or update the Notes shortcut") }
        }
    }

    private func recoverBatch(_ control: BatchControl) {
        perform {
            guard control.destination == service.destinationIdentifier else { throw NotesSyncBatchError.unknownSession }
            let recovered = try await service.recoverInterruptedBatch(sessionID: control.progress.sessionID,
                leaseEpoch: control.progress.leaseEpoch, confirmedPreviousRunEnded: true)
            if control.destination == service.destinationIdentifier {
                await presentation.update(recovered)
                if let progress = presentation.progress { try await resumeUsingAvailableRoute(progress) }
            }
        }
    }
    private func cancelBatch(_ control: BatchControl, confirmedEnded: Bool = false) {
        perform {
            guard control.destination == service.destinationIdentifier else { throw NotesSyncBatchError.unknownSession }
            if confirmedEnded {
                _ = try await service.confirmBatchCancellation(sessionID: control.progress.sessionID,
                    leaseEpoch: control.progress.leaseEpoch, confirmedPreviousRunEnded: true)
            } else {
                _ = try await service.requestBatchCancellation(sessionID: control.progress.sessionID,
                    leaseEpoch: control.progress.leaseEpoch)
            }
        }
    }
    private func restartCancelledBatch(_ control: BatchControl) {
        perform {
            guard control.destination == service.destinationIdentifier else { throw NotesSyncBatchError.unknownSession }
            let progress = try await service.restartCancelledBatch(sessionID: control.progress.sessionID,
                leaseEpoch: control.progress.leaseEpoch, confirmedRestart: true)
            if progress.canResume, control.destination == service.destinationIdentifier {
                await presentation.update(progress)
                if let snapshot = presentation.progress { try await resumeUsingAvailableRoute(snapshot) }
            }
        }
    }
    private func reloadPending() async {
        do { try await refreshPending() }
        catch { /* The failed read exposes an inline retry, never an empty queue. */ }
    }

    private func refreshPending() async throws {
        try Task.checkCancellation()
        let captured = selection
        let revision = service.outboxRevision
        let request = outbox.begin(destination: captured.destination, revision: revision)
        guard captured.configured else {
            outbox.receive((changes: [], undoableIDs: [], claim: nil), for: request)
            return
        }
        do {
            let snapshot = try await service.pendingChangeSnapshot()
            guard !Task.isCancelled, captured == selection, revision == service.outboxRevision else {
                outbox.cancel(request)
                return
            }
            outbox.receive(snapshot, for: request)
        } catch {
            if Task.isCancelled || captured != selection || revision != service.outboxRevision {
                outbox.cancel(request)
            } else {
                outbox.fail(request)
            }
            throw error
        }
    }
    private func perform(_ action: @escaping @MainActor () async throws -> Void) {
        queues = true
        Task {
            defer { queues = false }
            do { try await action() } catch { message = text(error.localizedDescription) }
        }
    }
}
