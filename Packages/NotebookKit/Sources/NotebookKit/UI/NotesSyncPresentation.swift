import Foundation
import NotebookCapture
import NotesSyncKit
import Observation
import UserNotifications
#if os(iOS)
import ActivityKit
#endif

/// Host integrations are injected here; NotebookKit and the widget never copy or depend on the trigger SDK.
@MainActor @Observable
public final class NotesSyncPresentation {
    public static let shared = NotesSyncPresentation()
    public private(set) var progress: NotesSyncViewState?
    public private(set) var activityMessage: String?
    public private(set) var activityErrorCode: String?
    public var triggerMessage: String?
    public var needsAutomationAttention = false
    public var waitingForStart = false
    public private(set) var shortcutConnection: ShortcutConnection = .unknown

    public enum ShortcutConnection: Equatable, Sendable {
        case unknown, checking, connected, notificationsDisabled, noResponse, unavailable
    }
    public var opensSettings = false
    public var automaticContinuation: Bool {
        didSet { UserDefaults.standard.set(automaticContinuation, forKey: Self.automationKey) }
    }
    public var liveActivityEnabled: Bool {
        didSet { UserDefaults.standard.set(liveActivityEnabled, forKey: Self.activityKey) }
    }

    @ObservationIgnored public var authorizeContinuation: (@MainActor @Sendable () async throws -> Bool)?
    @ObservationIgnored public var probeShortcutConnection: (@MainActor @Sendable () async throws -> ShortcutConnection)?
    @ObservationIgnored public var requestStart: (@MainActor @Sendable () async throws -> Void)?
    @ObservationIgnored public var requestContinuation: (@MainActor @Sendable (String, Int, String) async throws -> Void)?
    @ObservationIgnored public var cancelContinuation: (@MainActor @Sendable () async -> Void)?
    /// Set by the host. The reminder delegate consults it only for SDK-owned identifiers.
    @ObservationIgnored public var notificationPresentation: (@MainActor @Sendable (UNNotification) async -> UNNotificationPresentationOptions?)?
    @ObservationIgnored private var connectionProbeTask: Task<Void, Never>?
    @ObservationIgnored private var connectionProbeID: UUID?
    @ObservationIgnored private var lastPublished: NotesSyncViewState?
    @ObservationIgnored private var lastPublishAt = Date.distantPast
    private static let automationKey = "NotesSync.notificationAutomation.enabled.v1"
    private static let activityKey = "NotesSync.liveActivity.enabled.v1"

    init() {
        automaticContinuation = UserDefaults.standard.bool(forKey: Self.automationKey)
        liveActivityEnabled = UserDefaults.standard.object(forKey: Self.activityKey) as? Bool ?? true
    }

    public func update(_ value: NotesSyncProgress) async {
        let snapshot = NotesSyncViewState(sessionID: value.sessionID, batchID: value.batchID,
            leaseEpoch: value.leaseEpoch, phase: value.status.rawValue, committedCount: value.committedCount,
            totalCount: value.totalCount, batchNumber: value.batchNumber, updatedAt: value.updatedAt,
            // An engine error can contain a filename. The lock-screen transport only carries a fixed category.
            canResume: value.canResume, errorCode: value.errorCode.map { _ in "sync_needs_attention" },
            cancelRequested: value.cancelRequested, pauseRequested: value.pauseRequested)
        progress = snapshot
        if !snapshot.isTerminal { waitingForStart = false }
        if snapshot.phase == "exporting" || snapshot.phase == "committing" { needsAutomationAttention = false }
        #if os(iOS)
        await publish(snapshot)
        #endif
    }

    public func clearProgress() async {
        progress = nil
        waitingForStart = false; needsAutomationAttention = false
        triggerMessage = nil
        activityMessage = nil
        activityErrorCode = nil
        lastPublished = nil
        lastPublishAt = .distantPast
        #if os(iOS)
        for activity in Activity<NotesSyncActivityAttributes>.activities {
            await activity.end(nil, dismissalPolicy: .immediate)
        }
        #endif
    }

    public func setAutomaticContinuation(_ enabled: Bool) async throws {
        if enabled {
            guard let authorizeContinuation, try await authorizeContinuation() else { throw PresentationFailure.notifications }
        }
        automaticContinuation = enabled
        if !enabled { await cancelContinuation?() }
        #if os(iOS)
        if let progress { await publish(progress, force: true) }
        #endif
    }

    public func checkShortcutConnection(force: Bool = false) async {
        guard let probeShortcutConnection else {
            shortcutConnection = .unavailable
            return
        }
        if let existing = connectionProbeTask {
            guard force else { return }
            existing.cancel()
        }
        let id = UUID()
        connectionProbeID = id
        shortcutConnection = .checking
        let task = Task { @MainActor [weak self] in
            guard let self else { return }
            let deadline = Task { @MainActor in
                do { try await Task.sleep(for: .seconds(5)) } catch { return }
                guard self.connectionProbeID == id, self.shortcutConnection == .checking else { return }
                self.shortcutConnection = .noResponse
            }
            defer {
                deadline.cancel()
                if self.connectionProbeID == id {
                    self.connectionProbeTask = nil
                    self.connectionProbeID = nil
                }
            }
            do {
                let state = try await probeShortcutConnection()
                try Task.checkCancellation()
                guard self.connectionProbeID == id else { return }
                self.shortcutConnection = state
            } catch {
                guard self.connectionProbeID == id else { return }
                self.shortcutConnection = error is CancellationError ? .noResponse : .unavailable
            }
        }
        connectionProbeTask = task
        await task.value
    }

    /// Keep the waiting state until the notification has been acknowledged by the shortcut.
    public func startFromApp() async {
        guard !waitingForStart else { return }
        waitingForStart = true; needsAutomationAttention = false; triggerMessage = nil
        defer { waitingForStart = false }
        do {
            if !automaticContinuation { try await setAutomaticContinuation(true) }
            guard let requestStart else { throw PresentationFailure.automation }
            try await requestStart()
        } catch {
            switch error as? PresentationFailure {
            case .shortcutDidNotRespond: shortcutConnection = .noResponse
            case .notifications: shortcutConnection = .notificationsDisabled
            default: needsAutomationAttention = true; triggerMessage = error.localizedDescription
            }
        }
    }

    public func resumeFromApp(_ snapshot: NotesSyncViewState) async {
        needsAutomationAttention = false; triggerMessage = nil
        do {
            if !automaticContinuation { try await setAutomaticContinuation(true) }
            try await continueFrom(snapshot)
        } catch {
            needsAutomationAttention = true; triggerMessage = error.localizedDescription
        }
    }

    public func continueFrom(_ snapshot: NotesSyncViewState, purpose: String = "resume") async throws {
        guard automaticContinuation, let requestContinuation else { throw PresentationFailure.automation }
        try await requestContinuation(snapshot.sessionID, snapshot.leaseEpoch, purpose)
    }

    public func setLiveActivity(_ enabled: Bool) async {
        liveActivityEnabled = enabled
        if !enabled { activityMessage = nil; activityErrorCode = nil }
        #if os(iOS)
        if enabled, let progress { await publish(progress, force: true) }
        else if !enabled {
            for activity in Activity<NotesSyncActivityAttributes>.activities { await activity.end(nil, dismissalPolicy: .immediate) }
        }
        #endif
    }

    #if os(iOS)
    private func publish(_ snapshot: NotesSyncViewState, force: Bool = false) async {
        guard liveActivityEnabled else { return }
        guard ActivityAuthorizationInfo().areActivitiesEnabled else {
            activityMessage = Self.text("Live Activities are off. Progress stays available here.")
            return
        }
        var shown = snapshot
        shown.canResume = snapshot.canResume && automaticContinuation
        // Every control/display change bypasses the heartbeat-only throttle.
        guard shown.shouldPublishActivity(comparedTo: lastPublished,
            lastPublishedAt: lastPublishAt, now: Date(), force: force) else { return }
        let content = ActivityContent(state: shown, staleDate: shown.staleDeadline)
        let existing = Activity<NotesSyncActivityAttributes>.activities
        for old in existing where old.attributes.sessionID != shown.sessionID {
            await old.end(nil, dismissalPolicy: .immediate)
        }
        let matches = existing.filter { $0.attributes.sessionID == shown.sessionID }
        for duplicate in matches.dropFirst() { await duplicate.end(nil, dismissalPolicy: .immediate) }
        do {
            if let activity = matches.first {
                if shown.isTerminal {
                    await activity.end(content, dismissalPolicy: .after(Date().addingTimeInterval(90)))
                } else { await activity.update(content) }
            } else if !shown.isTerminal {
                // ActivityKit can deny an ordinary background start; the app still has its durable status.
                _ = try Activity.request(attributes: NotesSyncActivityAttributes(sessionID: shown.sessionID),
                                         content: content, pushType: nil)
            }
            lastPublished = shown; lastPublishAt = Date(); activityMessage = nil; activityErrorCode = nil
        } catch {
            let failure = error as NSError
            activityErrorCode = "\(failure.domain):\(failure.code)"
            activityMessage = Self.text("Open Notebook to show live progress. Your saved progress is safe.")
        }
    }
    #endif

    nonisolated public static func text(_ key: String) -> String { String(localized: String.LocalizationValue(key), bundle: .module) }
    public enum PresentationFailure: Error, LocalizedError {
        case automation, notifications, shortcutDidNotRespond
        public var errorDescription: String? {
            switch self {
            case .automation: NotesSyncPresentation.text("Set up the notification automation, or run the Notes shortcut directly.")
            case .notifications: NotesSyncPresentation.text("Allow notifications for Notebook in Settings to use automatic continuation.")
            case .shortcutDidNotRespond: NotesSyncPresentation.text("The Notes shortcut did not respond.")
            }
        }
    }
}
