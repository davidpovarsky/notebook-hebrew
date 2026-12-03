import NotebookCapture
import NotesSyncKit
import SwiftUI
import UniformTypeIdentifiers

/// A compact native sync surface; advanced configuration and diagnostics live on a separate screen.
/// Notes permissions and automations remain under user control.
public struct AppleNotesSyncSettings: View {
    let workspace: Workspace
    @Environment(\.openURL) private var openURL
    @State private var service = AppleNotesSyncService.shared
    @State private var presentation = NotesSyncPresentation.shared
    @State private var showingFolderPicker = false
    @State private var pending: [AppleNotesSyncEngine.Outbound] = []
    @State private var undoableIDs: Set<String> = []
    @State private var outgoingClaim: NotesSyncEngine.OutboundClaim?
    @State private var outboxDestination: String?
    @State private var message: String?
    @State private var queues = false
    @State private var sendRecoveryControl: SendRecoveryControl?
    @State private var batchRecoveryControl: BatchControl?
    @State private var cancellationControl: BatchControl?
    @State private var cancellationRetirementControl: BatchControl?
    @State private var cancelledRestartControl: BatchControl?
    @State private var showingAdvanced = false
    private let shortcutURL = URL(string: "shortcuts://run-shortcut?name=Notebook%20Notes%20Sync")!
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
    private var selection: Selection {
        Selection(destination: service.destinationIdentifier, configured: service.hasDestination, enabled: service.isSyncEnabled)
    }

    public init(workspace: Workspace) { self.workspace = workspace }
    private func text(_ value: String) -> String { String(localized: String.LocalizationValue(value), bundle: .module) }

    public var body: some View {
        Form {
            Section {
                VStack(spacing: 12) {
                    HStack(spacing: 18) {
                        connectionIcon("book.closed.fill", color: .accentColor)
                        Image(systemName: "arrow.left.arrow.right")
                            .font(.title2.weight(.medium))
                            .foregroundStyle(.secondary)
                            .accessibilityHidden(true)
                        connectionIcon("note.text", color: .orange)
                    }
                    .accessibilityHidden(true)
                    Text(text("Your notes in both apps"))
                        .font(.title2.bold())
                        .multilineTextAlignment(.center)
                    Text(text("Keep your Notebook and Apple Notes in sync."))
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                }
                .padding(.vertical, 16)
                .frame(maxWidth: .infinity)
                .listRowBackground(Color.clear)
            }

            Section {
                Toggle(text("Sync notes"), isOn: Binding(
                    get: { service.isSyncEnabled },
                    set: { enabled in
                        perform {
                            try await service.setSyncEnabled(enabled)
                            service.showManagedDestination(in: workspace)
                            workspace.refresh()
                            try await refreshPending()
                        }
                    }
                ))
                .disabled(queues || service.isRunning || hasUnfinishedSession || outgoingClaim != nil)
                .accessibilityIdentifier("notesSync.enabled")
                LabeledContent(text("Last sync update")) {
                    if let last = service.lastSync {
                        Text(last, format: .dateTime.day().month().hour().minute())
                            .foregroundStyle(.secondary)
                    } else {
                        Text(text("Not yet synced")).foregroundStyle(.secondary)
                    }
                }
            }

            if service.isSyncEnabled || hasUnfinishedSession {
                Section {
                    TimelineView(.periodic(from: .now, by: 15)) { _ in
                        VStack(alignment: .leading, spacing: 14) {
                            statusView
                                .accessibilityIdentifier("notesSync.progress")
                            syncControls
                        }
                        .padding(.vertical, 5)
                    }
                    if outgoingClaim != nil, let claim = outgoingClaim, let destination = outboxDestination {
                        Button {
                            sendRecoveryControl = SendRecoveryControl(destination: destination, claim: claim)
                        } label: { Label(text("Resume interrupted send"), systemImage: "arrow.clockwise") }
                        .disabled(queues || service.isRunning)
                    }
                    if service.lastError != nil {
                        Button { showingAdvanced = true } label: {
                            Label(text("Sync needs attention"), systemImage: "exclamationmark.circle")
                                .foregroundStyle(.orange)
                        }
                    }
                }
            }

            Section {
                Link(destination: URL(string: "https://github.com/davidpovarsky/notebook-hebrew/blob/feat/hebrew-localization/Documentation/Apple-Notes-Sync.md")!) {
                    Label(text("Install or update the Notes shortcut"), systemImage: "square.and.arrow.down")
                }
                Button { showingAdvanced = true } label: {
                    HStack {
                        Label(text("Advanced"), systemImage: "gearshape")
                        Spacer()
                        Image(systemName: "chevron.forward").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
                    }
                }
                .accessibilityIdentifier("notesSync.advanced")
            }
        }
        .accessibilityIdentifier("notesSync.settings")
        .navigationTitle(text("Apple Notes Sync"))
        .sheet(isPresented: $showingAdvanced) {
            NavigationStack { advancedSettings }
            #if os(macOS)
            .frame(width: 540, height: 510)
            #endif
        }
        .confirmationDialog(text("Resume interrupted send"), isPresented: Binding(
            get: { sendRecoveryControl != nil }, set: { if !$0 { sendRecoveryControl = nil } }),
            presenting: sendRecoveryControl) { control in
            Button(text("The previous shortcut has ended — resume")) {
                perform { try await service.resumeInterruptedSend(destination: control.destination, claim: control.claim) }
            }
            Button(text("Cancel"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Resuming while it is still running can send a change twice. Pending changes and their retry markers are retained."))
        }
        .confirmationDialog(text("Recover interrupted batch"), isPresented: Binding(
            get: { batchRecoveryControl != nil }, set: { if !$0 { batchRecoveryControl = nil } }),
            presenting: batchRecoveryControl) { control in
            Button(text("The previous shortcut has ended — resume")) { recoverBatch(control) }
            Button(text("Cancel"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Notebook will retain saved notes and retry only the unfinished batch. Old callbacks will be rejected."))
        }
        .confirmationDialog(text("Cancel sync"), isPresented: Binding(
            get: { cancellationControl != nil }, set: { if !$0 { cancellationControl = nil } }),
            presenting: cancellationControl) { control in
            Button(text("Cancel sync"), role: .destructive) { cancelBatch(control) }
            Button(text("Keep syncing"), role: .cancel) {}
        } message: { _ in
            Text(text("Saved notes are kept. The current batch may finish, then no further batches will start. Queued outgoing changes and uncertain sends are retained."))
        }
        .confirmationDialog(text("Finish cancelling an ended shortcut"), isPresented: Binding(
            get: { cancellationRetirementControl != nil }, set: { if !$0 { cancellationRetirementControl = nil } }),
            presenting: cancellationRetirementControl) { control in
            Button(text("The previous shortcut has ended — cancel remaining sync"), role: .destructive) {
                cancelBatch(control, confirmedEnded: true)
            }
            Button(text("Keep waiting"), role: .cancel) {}
        } message: { _ in
            Text(text("End the previous Notes shortcut first, including any permission dialog. Saved notes and incomplete work are kept. Late callbacks will be rejected. This does not retry or acknowledge an uncertain outgoing send."))
        }
        .confirmationDialog(text("Restart cancelled sync"), isPresented: Binding(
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
        .task(id: selection) {
            let destination = service.destinationIdentifier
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
        .task(id: OutboxSelection(selection: selection, revision: service.outboxRevision)) {
            try? await refreshPending()
        }
        .onChange(of: service.batchProgress?.updatedAt) { _, _ in
            if let progress = service.batchProgress { Task { await presentation.update(progress) } }
        }
    }

    private var hasUnfinishedSession: Bool {
        if let progress = presentation.progress { return !progress.isTerminal && progress.phase != "idle" }
        return false
    }

    private func connectionIcon(_ symbol: String, color: Color) -> some View {
        Image(systemName: symbol)
            .font(.system(size: 28, weight: .semibold))
            .foregroundStyle(color)
            .frame(width: 58, height: 58)
            .background(color.opacity(0.10), in: RoundedRectangle(cornerRadius: 15))
    }

    @ViewBuilder private var syncControls: some View {
        if let progress = presentation.progress, !progress.isTerminal, progress.phase != "idle" {
            if progress.cancelRequested == true {
                Button {
                    cancellationRetirementControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                } label: {
                    Label(text("Finish cancelling an ended shortcut"), systemImage: "stop.circle")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.bordered)
                .disabled(queues || service.isRunning)
                .accessibilityIdentifier("notesSync.finishCancellation")
            } else {
                if progress.isStale || progress.phase == "blocked" || (progress.phase == "retryableFailure" && !progress.canResume) {
                    Button {
                        batchRecoveryControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                    } label: {
                        Label(text("Recover interrupted batch"), systemImage: "arrow.clockwise")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(queues || service.isRunning)
                    .accessibilityIdentifier("notesSync.recover")
                } else if progress.canResume {
                    Button { resume(progress) } label: {
                        Label(text("Resume sync"), systemImage: "play.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(queues || service.isRunning || !service.hasDestination)
                    .accessibilityIdentifier("notesSync.resume")
                }
                HStack(spacing: 12) {
                    if progress.phase != "paused" && !progress.isStale {
                        Button { perform { try await service.pauseBatchSync() } } label: {
                            Label(text("Pause sync"), systemImage: "pause")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(.bordered)
                        .disabled(queues)
                        .accessibilityIdentifier("notesSync.pause")
                    }
                    Button(role: .destructive) {
                        cancellationControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                    } label: {
                        Label(text("Cancel sync"), systemImage: "stop.circle")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.bordered)
                    .disabled(queues || !service.hasDestination)
                    .accessibilityIdentifier("notesSync.cancel")
                }
            }
        } else if let progress = presentation.progress, progress.phase == "cancelled" {
            Button {
                cancelledRestartControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
            } label: {
                Label(text("Restart cancelled sync"), systemImage: "play.fill")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.large)
            .disabled(queues || service.isRunning || !service.isSyncEnabled)
            .accessibilityIdentifier("notesSync.restartCancelled")
        } else {
            Button { startSync() } label: {
                Label(text("Sync now"), systemImage: "arrow.triangle.2.circlepath")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.large)
            .disabled(queues || service.isRunning || !service.isSyncEnabled)
            .accessibilityIdentifier("notesSync.start")
        }
    }

    @ViewBuilder private var statusView: some View {
        if let progress = presentation.progress {
            HStack(spacing: 8) {
                Image(systemName: progress.isStale ? "clock.badge.exclamationmark" : progress.symbol)
                    .foregroundStyle(progress.isStale ? Color.orange : Color.accentColor)
                Text(progress.isStale ? text("No recent update") : progress.statusTitle).font(.headline)
                Spacer(minLength: 0)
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
                    Text("\(progress.committedCount) / \(total)")
                        .monospacedDigit().contentTransition(.numericText())
                } else {
                    Text(progress.committedCount, format: .number).monospacedDigit()
                }
            }
            if let deferred = service.batchProgress?.deferredCount, deferred > 0 {
                LabeledContent(text("Notes needing attention"), value: deferred.formatted())
                    .foregroundStyle(.secondary)
            }
            if progress.isStale && progress.cancelRequested != true {
                Text(text("No recent update does not mean the shortcut has stopped. Check it before recovering the batch."))
                    .font(.footnote).foregroundStyle(.secondary)
            }
            if progress.cancelRequested == true {
                Text(text("Waiting for the current batch to finish."))
                    .font(.footnote).foregroundStyle(.secondary)
            }
        } else {
            Label(text("Ready to sync"), systemImage: "checkmark.circle")
                .font(.headline)
        }
    }

    private func startSync() {
        perform {
            guard service.isSyncEnabled else { return }
            _ = try service.ensureDestination()
            service.showManagedDestination(in: workspace)
            openURL(shortcutURL) { accepted in
                if !accepted { message = text("Install or update the Notes shortcut") }
            }
        }
    }

    private var advancedSettings: some View {
        Form {
            Section {
                if service.hasDestination {
                    LabeledContent(text("Import destination"), value: service.destinationName)
                        .accessibilityIdentifier("notesSync.destinationInfo")
                }
                Picker(text("Sync direction"), selection: $service.syncDirection) {
                    Text(text("Import and send queued changes")).tag("both")
                    Text(text("Import only")).tag("importOnly")
                }
                .disabled(queues || service.isRunning || hasUnfinishedSession || outgoingClaim != nil)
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
                DisclosureGroup(text("Set up automatic continuation")) {
                    Text(text("1. Install Notebook Notes Sync and run it once. Allow Notes and Notebook access when asked."))
                    Text(text("2. Use a supported automation on your device to pass the original associated content to Notebook Notes Resume. If this route is unavailable, resume from Notebook."))
                    Text(text("3. Choose Run Immediately when available, then enable automatic continuation here. Keep only one Notes sync automation enabled."))
                    Text(text("You can also run Notebook Notes Sync when Notes closes. The system controls whether an automation can run while locked or in the background."))
                        .font(.footnote).foregroundStyle(.secondary)
                }
                #endif
            } header: { Text(text("Apple Notes connection")) }

            if !pending.isEmpty {
                Section(text("Queued changes") + " (\(pending.count))") {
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
                                    .disabled(queues || service.isRunning)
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
              footer: { Text(text("An export folder is only needed for files saved by another shortcut.")) }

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
                Text(text("A local edit and a changed source are kept as two files. Missing notes are reported; they are never automatically deleted."))
                    .font(.footnote).foregroundStyle(.secondary)
                Text(text("Outgoing changes transfer Markdown text. Files linked from the notebook are not uploaded to Notes."))
                    .font(.footnote).foregroundStyle(.secondary)
            } header: { Text(text("Diagnostics")) }
        }
        .navigationTitle(text("Advanced"))
        .toolbar {
            ToolbarItem(placement: .confirmationAction) {
                Button(text("Done")) { showingAdvanced = false }
            }
        }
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
        perform {
            #if os(iOS)
            if presentation.automaticContinuation {
                try await presentation.continueFrom(progress)
                return
            }
            #endif
            _ = try await service.resumeBatchSync(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch)
            openURL(shortcutURL)
        }
    }
    private func recoverBatch(_ control: BatchControl) {
        perform {
            guard control.destination == service.destinationIdentifier else { throw NotesSyncBatchError.unknownSession }
            _ = try await service.recoverInterruptedBatch(sessionID: control.progress.sessionID, leaseEpoch: control.progress.leaseEpoch,
                                                          confirmedPreviousRunEnded: true)
            if control.destination == service.destinationIdentifier { openURL(shortcutURL) }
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
            if progress.canResume, control.destination == service.destinationIdentifier { openURL(shortcutURL) }
        }
    }
    private func refreshPending() async throws {
        let captured = selection
        let revision = service.outboxRevision
        pending = []
        undoableIDs = []; outgoingClaim = nil; outboxDestination = nil
        guard service.hasDestination else { return }
        let snapshot = try await service.pendingChangeSnapshot()
        guard !Task.isCancelled, captured == selection, revision == service.outboxRevision else { return }
        pending = snapshot.changes
        undoableIDs = snapshot.undoableIDs
        outgoingClaim = snapshot.claim
        outboxDestination = captured.destination
    }
    private func perform(_ action: @escaping @MainActor () async throws -> Void) {
        queues = true
        Task {
            defer { queues = false }
            do { try await action() } catch { message = text(error.localizedDescription) }
        }
    }
}
