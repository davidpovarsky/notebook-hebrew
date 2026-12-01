import NotebookCapture
import NotesSyncKit
import SwiftUI
import UniformTypeIdentifiers

/// The existing settings form stays the single place for connection, progress and recovery.
/// Notes access and personal automations are configured by the owner in Shortcuts.
public struct AppleNotesSyncSettings: View {
    let workspace: Workspace
    @Environment(\.openURL) private var openURL
    @State private var service = AppleNotesSyncService.shared
    @State private var presentation = NotesSyncPresentation.shared
    @State private var choosingDestination = false
    @State private var showingFolderPicker = false
    @State private var pending: [AppleNotesSyncEngine.Outbound] = []
    @State private var currentSourceID: String?
    @State private var appendText = ""
    @State private var message: String?
    @State private var queues = false
    @State private var confirmingRecovery = false
    @State private var confirmingBatchRecovery = false
    @State private var cancellationControl: BatchControl?
    @State private var cancellationRetirementControl: BatchControl?
    @State private var cancelledRestartControl: BatchControl?
    @State private var showingAdvanced = false
    private let shortcutURL = URL(string: "shortcuts://run-shortcut?name=Notebook%20Notes%20Sync")!
    private struct BatchControl {
        let destination: String
        let progress: NotesSyncViewState
    }
    private struct Selection: Hashable {
        let destination: String
        let note: URL?
    }
    private var selection: Selection {
        Selection(destination: service.destinationIdentifier, note: workspace.currentURL)
    }

    public init(workspace: Workspace) { self.workspace = workspace }
    private func text(_ value: String) -> String { String(localized: String.LocalizationValue(value), bundle: .module) }

    public var body: some View {
        Form {
            Section {
                Button { choosingDestination = true; showingFolderPicker = true } label: {
                    LabeledContent(text("Import destination"), value: service.destinationName.isEmpty ? text("Choose a folder") : service.destinationName)
                }.disabled(service.isRunning || presentation.progress?.isWriting == true)
                Picker(text("Sync direction"), selection: $service.syncDirection) {
                    Text(text("Import and send queued changes")).tag("both")
                    Text(text("Import only")).tag("importOnly")
                }.disabled(service.isRunning || presentation.progress?.isWriting == true)
            } header: { Text(text("Apple Notes connection")) }

            Section {
                TimelineView(.periodic(from: .now, by: 30)) { _ in statusView }
                    .accessibilityIdentifier("notesSync.progress")
                HStack {
                    if let progress = presentation.progress, progress.phase == "cancelled" {
                        Button {
                            cancelledRestartControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                        } label: { Label(text("Restart cancelled sync"), systemImage: "play.fill") }
                            .disabled(queues || !service.hasDestination)
                            .accessibilityIdentifier("notesSync.restartCancelled")
                    } else if let progress = presentation.progress, progress.canResume, !progress.isTerminal {
                        Button { resume(progress) } label: { Label(text("Resume sync"), systemImage: "play.fill") }
                            .disabled(queues || !service.hasDestination)
                            .accessibilityIdentifier("notesSync.resume")
                    } else if presentation.progress?.isWriting != true {
                        Button { openURL(shortcutURL) } label: { Label(text("Start sync"), systemImage: "play.fill") }
                            .disabled(!service.hasDestination || queues)
                            .accessibilityIdentifier("notesSync.start")
                    }
                    if let progress = presentation.progress, !progress.isTerminal,
                       progress.phase != "paused", progress.cancelRequested != true {
                        Button {
                            perform { try await service.pauseBatchSync() }
                        } label: { Label(text("Pause sync"), systemImage: "pause") }
                            .disabled(queues)
                            .accessibilityIdentifier("notesSync.pause")
                    }
                }
                if let progress = presentation.progress, !progress.isTerminal, progress.cancelRequested != true {
                    Button(role: .destructive) {
                        cancellationControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                    } label: { Label(text("Cancel sync"), systemImage: "stop.circle") }
                        .disabled(queues || !service.hasDestination)
                        .accessibilityIdentifier("notesSync.cancel")
                }
                if let error = service.lastError { Text(error).foregroundStyle(.red) }
            } header: { Text(text("Sync status")) }
              footer: { Text(text("Progress counts only notes saved by Notebook. Each round handles at most 100 notes.")) }

            Section {
                Link(destination: URL(string: "https://github.com/davidpovarsky/notebook-hebrew/blob/feat/hebrew-localization/Documentation/Apple-Notes-Sync.md")!) {
                    Label(text("Install or update the Notes shortcut"), systemImage: "square.and.arrow.down")
                }
                #if os(iOS)
                Toggle(text("Continue automatically between batches"), isOn: Binding(
                    get: { presentation.automaticContinuation },
                    set: { value in perform { try await presentation.setAutomaticContinuation(value) } }
                )).disabled(queues)
                Toggle(text("Show live progress"), isOn: Binding(
                    get: { presentation.liveActivityEnabled },
                    set: { value in Task { await presentation.setLiveActivity(value) } }
                ))
                if let activityMessage = presentation.activityMessage { Text(activityMessage).font(.footnote).foregroundStyle(.secondary) }
                #endif
                DisclosureGroup(text("Set up automatic continuation")) {
                    Text(text("1. Install Notebook Notes Sync and run it once. Allow Notes and Notebook access when asked."))
                    #if os(iOS)
                    Text(text("2. Use a supported automation on your device to pass the original associated content to Notebook Notes Resume. If this route is unavailable, resume from Notebook."))
                    Text(text("3. Choose Run Immediately when available, then enable automatic continuation here. Keep only one Notes sync automation enabled."))
                    Text(text("You can also run Notebook Notes Sync when Notes closes. The system controls whether an automation can run while locked or in the background."))
                        .font(.footnote).foregroundStyle(.secondary)
                    #else
                    Text(text("Progress counts only notes saved by Notebook. Each round handles at most 100 notes."))
                        .font(.footnote).foregroundStyle(.secondary)
                    #endif
                }
            } header: { Text(text("Shortcut setup")) }
              footer: { Text(text("The Notes shortcut selects a batch and passes the files to Notebook. Notebook saves and verifies the checkpoint before continuing.")) }

            if service.syncDirection == "both" {
                Section {
                    Button { queueCurrentCopy() } label: {
                        Label(text("Create a copy of the open note in Apple Notes"), systemImage: "square.and.arrow.up")
                    }.disabled(!service.hasDestination || workspace.currentURL == nil || queues || service.isRunning)
                        .accessibilityIdentifier("notesSync.createCopy")
                    if currentSourceID?.hasPrefix("created:") == true {
                        DisclosureGroup(text("Append to the original note")) {
                            TextField(text("Text to append to the original note"), text: $appendText, axis: .vertical).lineLimit(3...8)
                                .accessibilityIdentifier("notesSync.appendText")
                            Button(text("Queue append to original note")) {
                                guard let url = workspace.currentURL else { return }
                                let value = appendText, title = workspace.currentTitle
                                perform {
                                    try await service.enqueueAppend(to: url, title: title, markdown: value,
                                                                    requestID: UUID().uuidString)
                                    appendText = ""; try await refreshPending()
                                }
                            }.disabled(appendText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
                                       || workspace.currentURL == nil || queues || service.isRunning)
                                .accessibilityIdentifier("notesSync.queueAppend")
                        }.accessibilityIdentifier("notesSync.append")
                    }
                    if !pending.isEmpty {
                        DisclosureGroup(text("Queued changes") + " (\(pending.count))") {
                            ForEach(pending) { operation in
                                LabeledContent(operation.title, value: operation.kind == .create ? text("Create") : text("Append"))
                            }
                        }
                    }
                } header: { Text(text("Send supported changes")) }
                  footer: { Text(text("Outgoing changes transfer Markdown text. Files linked from the notebook are not uploaded to Notes.")) }
            }

            Section {
                DisclosureGroup(text("Advanced"), isExpanded: $showingAdvanced) {
                    Stepper(value: $service.batchSize, in: 1...100) {
                        LabeledContent(text("Notes per batch"), value: service.batchSize.formatted())
                    }.disabled(service.isRunning || presentation.progress?.isWriting == true)
                    Button { choosingDestination = false; showingFolderPicker = true } label: {
                        LabeledContent(text("Export folder"), value: service.sourceName.isEmpty ? text("Optional") : service.sourceName)
                    }.disabled(service.isRunning)
                    Toggle(text("Import when Notebook opens"), isOn: $service.automatically)
                        .disabled(!service.hasDestination || !service.hasSource)
                    if service.hasSource {
                        Button {
                            workspace.saveAll(); perform { try await service.synchronizeExports() }
                        } label: { Label(text("Sync exported folder now"), systemImage: "arrow.triangle.2.circlepath") }
                            .disabled(!service.hasDestination || service.isRunning)
                    }
                    Text(text("An export folder is only needed for files saved by another shortcut."))
                        .font(.footnote).foregroundStyle(.secondary)
                    if let progress = presentation.progress, progress.cancelRequested == true {
                        Button(text("Finish cancelling an ended shortcut")) {
                            cancellationRetirementControl = BatchControl(destination: service.destinationIdentifier, progress: progress)
                        }.disabled(queues || service.isRunning)
                            .accessibilityIdentifier("notesSync.finishCancellation")
                    } else if let progress = presentation.progress,
                              progress.isWriting || progress.phase == "stale" || progress.phase == "blocked" {
                        Button(text("Recover interrupted batch")) { confirmingBatchRecovery = true }.disabled(queues || service.isRunning)
                    }
                    if !pending.isEmpty {
                        Button(text("Resume interrupted send")) { confirmingRecovery = true }.disabled(queues || service.isRunning)
                    }
                    if let last = service.lastSync {
                        LabeledContent(text("Last completed sync")) { Text(last, format: .dateTime.day().month().hour().minute()) }
                    }
                    if !service.status.isEmpty { Text(service.status).font(.callout) }
                    if let trigger = presentation.triggerMessage { Text(trigger).font(.footnote) }
                    if let code = presentation.activityErrorCode { LabeledContent(text("Live progress diagnostic"), value: code).font(.caption) }
                    Text(text("A local edit and a changed source are kept as two files. Missing notes are reported; they are never automatically deleted."))
                        .font(.footnote).foregroundStyle(.secondary)
                }.accessibilityIdentifier("notesSync.advanced")
            }
        }
        .accessibilityIdentifier("notesSync.settings")
        .navigationTitle(text("Apple Notes Sync"))
        .fileImporter(isPresented: $showingFolderPicker, allowedContentTypes: [.folder]) { result in
            do {
                let url = try result.get()
                if choosingDestination { try service.chooseDestination(url); workspace.addLocation(url) }
                else { try service.chooseSource(url) }
            } catch { message = error.localizedDescription }
        }
        .confirmationDialog(text("Resume interrupted send"), isPresented: $confirmingRecovery) {
            Button(text("The previous shortcut has ended — resume")) {
                perform { try await service.resumeInterruptedSend(); try await refreshPending() }
            }
            Button(text("Cancel"), role: .cancel) {}
        } message: { Text(text("End the previous Notes shortcut first, including any permission dialog. Resuming while it is still running can send a change twice. Pending changes and their retry markers are retained.")) }
        .confirmationDialog(text("Recover interrupted batch"), isPresented: $confirmingBatchRecovery) {
            Button(text("The previous shortcut has ended — resume")) { recoverBatch() }
            Button(text("Cancel"), role: .cancel) {}
        } message: { Text(text("End the previous Notes shortcut first, including any permission dialog. Notebook will retain saved notes and retry only the unfinished batch. Old callbacks will be rejected.")) }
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
        .alert(text("Apple Notes Sync"), isPresented: Binding(get: { message != nil }, set: { if !$0 { message = nil } })) {
            Button(text("OK")) { message = nil }
        } message: { Text(message ?? "") }
        .onChange(of: selection) { _, _ in appendText = "" }
        .task(id: selection) {
            try? await refreshPending()
            if let progress = try? await service.refreshBatchProgress() { await presentation.update(progress) }
        }
        .onChange(of: service.batchProgress?.updatedAt) { _, _ in
            if let progress = service.batchProgress { Task { await presentation.update(progress) } }
        }
    }

    @ViewBuilder private var statusView: some View {
        if let progress = presentation.progress {
            HStack {
                Image(systemName: progress.isStale ? "clock.badge.exclamationmark" : progress.symbol).foregroundStyle(.tint)
                Text(progress.isStale ? text("No recent update") : progress.statusTitle).font(.headline)
            }
            if let fraction = progress.fraction { ProgressView(value: fraction).accessibilityLabel(Text(text("Saved progress"))) }
            LabeledContent(text("Notes saved")) {
                if let total = progress.totalCount { Text("\(progress.committedCount) / \(total)").monospacedDigit().contentTransition(.numericText()) }
                else { Text(progress.committedCount, format: .number).monospacedDigit() }
            }
            if let deferred = service.batchProgress?.deferredCount, deferred > 0 {
                LabeledContent(text("Notes needing attention"), value: deferred.formatted())
                    .foregroundStyle(.secondary)
            }
            HStack {
                if progress.batchNumber > 0 { Text(text("Batch") + " \(progress.batchNumber)") }
                Spacer()
                Text(progress.updatedAt, style: .relative)
            }.font(.caption).foregroundStyle(.secondary)
            if progress.cancelRequested == true {
                Text(text("Cancellation is waiting for the current batch. If the shortcut has ended, use Advanced to finish cancelling."))
                    .font(.footnote).foregroundStyle(.secondary)
            }
            if progress.isStale {
                Text(text("No recent update does not mean the shortcut has stopped. Check it before recovering the batch."))
                    .font(.footnote).foregroundStyle(.secondary)
            }
        } else {
            Text(text("Ready to sync"))
            Text(text("Choose a destination and run the Notes shortcut to begin."))
                .font(.footnote).foregroundStyle(.secondary)
        }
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
    private func recoverBatch() {
        guard let progress = presentation.progress else { return }
        perform {
            _ = try await service.recoverInterruptedBatch(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch,
                                                        confirmedPreviousRunEnded: true)
            openURL(shortcutURL)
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
        pending = []; currentSourceID = nil
        guard service.hasDestination else { return }
        let operations = try await service.pending()
        let source: String?
        if let current = captured.note { source = try await service.sourceID(for: current) }
        else { source = nil }
        guard !Task.isCancelled, captured == selection else { return }
        pending = operations
        currentSourceID = source
    }
    private func perform(_ action: @escaping @MainActor () async throws -> Void) {
        queues = true
        Task {
            defer { queues = false }
            do { try await action() } catch { message = text(error.localizedDescription) }
        }
    }
    private func queueCurrentCopy() {
        guard let url = workspace.currentURL, ["md", "markdown"].contains(url.pathExtension.lowercased()) else {
            message = text("Open a Markdown note to send it to Apple Notes."); return
        }
        let title = workspace.currentTitle
        workspace.saveAll()
        perform {
            try await service.enqueueCopy(of: url, title: title, requestID: UUID().uuidString)
            try await refreshPending()
        }
    }
}
