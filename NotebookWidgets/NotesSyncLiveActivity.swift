#if os(iOS)
import ActivityKit
import AppIntents
import NotebookCapture
import SwiftUI
import WidgetKit

struct NotesSyncLiveActivity: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: NotesSyncActivityAttributes.self) { context in
            NotesSyncActivityView(state: context.state, isStale: context.isStale)
                .padding(16)
                .activityBackgroundTint(Color(uiColor: .secondarySystemBackground))
                .activitySystemActionForegroundColor(.primary)
                .widgetURL(NotesSyncViewState.settingsURL)
        } dynamicIsland: { context in
            DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    Image(systemName: context.state.symbol).font(.title2).accessibilityHidden(true)
                }
                DynamicIslandExpandedRegion(.trailing) {
                    NotesSyncSavedCount(state: context.state).font(.headline)
                }
                DynamicIslandExpandedRegion(.bottom) {
                    NotesSyncActivityView(state: context.state, isStale: context.isStale, compact: true)
                }
            } compactLeading: {
                Image(systemName: context.state.symbol).accessibilityLabel(Text(context.state.statusTitle))
            } compactTrailing: {
                Text(context.state.committedCount, format: .number).monospacedDigit()
                    .contentTransition(.numericText())
            } minimal: {
                Image(systemName: context.isStale ? "clock.badge.exclamationmark" : context.state.symbol)
                    .accessibilityLabel(Text(context.isStale ? NotesSyncViewState.text("No recent update") : context.state.statusTitle))
            }
            .widgetURL(NotesSyncViewState.settingsURL)
            .keylineTint(.accentColor)
        }
    }
}

private struct NotesSyncSavedCount: View {
    let state: NotesSyncViewState
    var body: some View {
        Group {
            if let total = state.totalCount { Text("\(state.committedCount) / \(total)") }
            else { Text(state.committedCount, format: .number) }
        }
        .monospacedDigit().contentTransition(.numericText())
        .accessibilityLabel(Text("Notes saved"))
        .accessibilityValue(Text(state.committedCount, format: .number))
    }
}

private struct NotesSyncActivityView: View {
    let state: NotesSyncViewState
    let isStale: Bool
    var compact = false

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .firstTextBaseline, spacing: 10) {
                if !compact {
                    Image(systemName: isStale ? "clock.badge.exclamationmark" : state.symbol)
                        .foregroundStyle(.tint).symbolEffect(.pulse, value: state.committedCount)
                        .accessibilityHidden(true)
                }
                Text(isStale ? NotesSyncViewState.text("No recent update") : state.statusTitle)
                    .font(.headline).lineLimit(2)
                Spacer(minLength: 0)
                if !compact { NotesSyncSavedCount(state: state).font(.headline) }
            }
            if let fraction = state.fraction {
                ProgressView(value: fraction).tint(.accentColor)
                    .accessibilityLabel(Text("Saved progress"))
            } else if state.isWriting && !isStale {
                ProgressView().accessibilityLabel(Text(state.statusTitle))
            }
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 3) {
                    if state.batchNumber > 0 { Text("Batch \(state.batchNumber)").font(.caption) }
                    HStack(spacing: 4) {
                        Text("Updated")
                        Text(state.updatedAt, style: .relative)
                    }.font(.caption).foregroundStyle(.secondary)
                }
                Spacer(minLength: 8)
            }
            HStack(spacing: 8) {
                if state.canResume && !state.isWriting && !state.isTerminal {
                    Button(intent: ResumeNotesSyncIntent(sessionID: state.sessionID, leaseEpoch: state.leaseEpoch)) {
                        Label("Resume Sync", systemImage: "play.fill")
                    }
                    .buttonStyle(.borderedProminent)
                    .accessibilityIdentifier("notesSync.activity.resume")
                } else if state.canPause {
                    Button(intent: PauseNotesSyncIntent(sessionID: state.sessionID, leaseEpoch: state.leaseEpoch)) {
                        Label("Pause sync", systemImage: "pause.fill")
                    }
                    .buttonStyle(.bordered)
                    .accessibilityIdentifier("notesSync.activity.pause")
                }
                if state.canCancel {
                    Button(intent: CancelNotesSyncIntent(sessionID: state.sessionID, leaseEpoch: state.leaseEpoch)) {
                        Label("Cancel sync", systemImage: "stop.fill")
                    }
                    .buttonStyle(.bordered)
                    .tint(.red)
                    .accessibilityIdentifier("notesSync.activity.cancel")
                }
                if isStale || state.cancelRequested == true
                    || (!state.canResume && ["paused", "blocked", "retryableFailure"].contains(state.phase)) {
                    Link(destination: NotesSyncViewState.settingsURL) {
                        Label("Open Notebook", systemImage: "arrow.up.forward.app")
                    }
                    .labelStyle(.iconOnly)
                    .buttonStyle(.bordered)
                }
            }
            .controlSize(.small)
        }
        .animation(.easeInOut(duration: 0.25), value: state.committedCount)
    }
}
#endif
