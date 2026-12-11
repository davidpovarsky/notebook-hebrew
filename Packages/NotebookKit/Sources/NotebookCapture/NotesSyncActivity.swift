import AppIntents
import Foundation

/// A presentation copy of durable progress. It contains no note names, text, paths or attachment metadata.
/// The sync ledger remains authoritative; a stale activity cannot release a writer or advance a checkpoint.
public struct NotesSyncViewState: Codable, Hashable, Sendable {
    public var sessionID: String
    public var batchID: String?
    public var leaseEpoch: Int
    public var phase: String
    public var committedCount: Int
    public var totalCount: Int?
    public var batchNumber: Int
    public var updatedAt: Date
    public var canResume: Bool
    public var errorCode: String?
    /// Optional so installed activities and cached progress from older builds still decode.
    public var cancelRequested: Bool?
    /// Optional for activities created before cooperative pause was displayed.
    public var pauseRequested: Bool?

    public init(sessionID: String, batchID: String?, leaseEpoch: Int, phase: String, committedCount: Int,
                totalCount: Int?, batchNumber: Int, updatedAt: Date, canResume: Bool, errorCode: String?,
                cancelRequested: Bool? = nil, pauseRequested: Bool? = nil) {
        self.sessionID = sessionID; self.batchID = batchID; self.leaseEpoch = leaseEpoch; self.phase = phase
        self.committedCount = max(0, committedCount); self.totalCount = totalCount.map { max(0, $0) }
        self.batchNumber = max(0, batchNumber); self.updatedAt = updatedAt
        self.canResume = canResume; self.errorCode = errorCode; self.cancelRequested = cancelRequested
        self.pauseRequested = pauseRequested
    }

    /// Control identity and displayed values must bypass heartbeat throttling.
    /// updatedAt alone is a heartbeat; every other stored field is semantic,
    /// including the lease carried by the Live Activity's Resume intent.
    public func shouldPublishActivity(comparedTo previous: Self?, lastPublishedAt: Date,
                                      now: Date, force: Bool = false) -> Bool {
        guard !force, var previous = previous else { return true }
        previous.updatedAt = updatedAt
        return self != previous || now.timeIntervalSince(lastPublishedAt) >= 15
    }

    public var isWriting: Bool { cancelRequested == true || ["discovering", "exporting", "committing", "stale"].contains(phase) }
    public var isTerminal: Bool { ["completed", "cancelled"].contains(phase) }
    public var canPause: Bool {
        cancelRequested != true && pauseRequested != true
            && ["discovering", "exporting", "committing", "acknowledged", "waitingNext", "stale"].contains(phase)
    }
    public var canCancel: Bool {
        cancelRequested != true
            && ["discovering", "exporting", "committing", "acknowledged", "waitingNext", "paused", "stale", "blocked", "retryableFailure"].contains(phase)
    }
    public var staleDeadline: Date? { isWriting && !isTerminal ? updatedAt.addingTimeInterval(90) : nil }
    public var isStale: Bool { phase == "stale" || staleDeadline.map { Date() >= $0 } == true }
    public var fraction: Double? {
        guard let totalCount, totalCount > 0 else { return nil }
        return min(1, max(0, Double(committedCount) / Double(totalCount)))
    }
    public var statusTitle: String {
        if cancelRequested == true { return Self.text("Cancellation requested") }
        if pauseRequested == true && phase != "paused" && !isTerminal { return Self.text("Pause requested") }
        switch phase {
        case "discovering": return Self.text("Finding notes…")
        case "exporting": return Self.text("Exporting this batch…")
        case "committing": return Self.text("Saving this batch…")
        case "acknowledged": return Self.text("Batch saved")
        case "waitingNext": return Self.text("Ready for the next batch")
        case "completed": return Self.text("Sync complete")
        case "paused": return Self.text("Sync paused")
        case "stale": return Self.text("No recent update")
        case "blocked", "retryableFailure": return Self.text("Sync needs attention")
        case "cancelled": return Self.text("Sync cancelled")
        default: return Self.text("Ready to sync")
        }
    }
    public var symbol: String {
        switch phase {
        case "completed": "checkmark.circle"
        case "paused": "pause.circle"
        case "blocked", "retryableFailure", "stale": "exclamationmark.circle"
        case "cancelled": "stop.circle"
        default: "arrow.triangle.2.circlepath"
        }
    }
    public static let settingsURL = URL(string: "notebook-hebrew-widget:notes-sync")!
    public static func text(_ key: String) -> String { String(localized: String.LocalizationValue(key), bundle: .module) }
}

#if os(iOS)
import ActivityKit

public struct NotesSyncActivityAttributes: ActivityAttributes {
    public typealias ContentState = NotesSyncViewState
    public let sessionID: String
    public init(sessionID: String) { self.sessionID = sessionID }
}

/// ActivityKit runs a LiveActivityIntent in the app process. The app installs its handler during App.init,
/// exactly as it installs the shared New Note intent. The handler always checks the current ledger and fence.
public struct ResumeNotesSyncIntent: LiveActivityIntent {
    public static let title: LocalizedStringResource = "Resume Notes Sync"
    public static let description = IntentDescription("Requests the next saved sync batch using your configured notification automation.")
    public static let supportedModes: IntentModes = .background
    public static let isDiscoverable = false

    @Parameter(title: "Sync session") public var sessionID: String
    @Parameter(title: "Sync generation") public var leaseEpoch: Int
    @MainActor public static var resume: (@MainActor @Sendable (String, Int) async throws -> Void)?

    public init() {}
    public init(sessionID: String, leaseEpoch: Int) { self.sessionID = sessionID; self.leaseEpoch = leaseEpoch }
    @MainActor public func perform() async throws -> some IntentResult {
        guard let resume = Self.resume else { throw NotesSyncResumeError.openNotebook }
        try await resume(sessionID, leaseEpoch)
        return .result()
    }
}

/// Pause is cooperative: the current export/commit retains its claim until ACK.
public struct PauseNotesSyncIntent: LiveActivityIntent {
    public static let title: LocalizedStringResource = "Pause note sync"
    public static let supportedModes: IntentModes = .background
    public static let isDiscoverable = false

    @Parameter(title: "Sync session") public var sessionID: String
    @Parameter(title: "Sync generation") public var leaseEpoch: Int
    @MainActor public static var pause: (@MainActor @Sendable (String, Int) async throws -> Void)?

    public init() {}
    public init(sessionID: String, leaseEpoch: Int) { self.sessionID = sessionID; self.leaseEpoch = leaseEpoch }
    @MainActor public func perform() async throws -> some IntentResult {
        guard let pause = Self.pause else { throw NotesSyncResumeError.openNotebook }
        try await pause(sessionID, leaseEpoch)
        return .result()
    }
}

/// This requests cancellation; it never asserts that an uncertain external run ended.
public struct CancelNotesSyncIntent: LiveActivityIntent {
    public static let title: LocalizedStringResource = "Cancel sync"
    public static let supportedModes: IntentModes = .background
    public static let isDiscoverable = false

    @Parameter(title: "Sync session") public var sessionID: String
    @Parameter(title: "Sync generation") public var leaseEpoch: Int
    @MainActor public static var cancel: (@MainActor @Sendable (String, Int) async throws -> Void)?

    public init() {}
    public init(sessionID: String, leaseEpoch: Int) { self.sessionID = sessionID; self.leaseEpoch = leaseEpoch }
    @MainActor public func perform() async throws -> some IntentResult {
        guard let cancel = Self.cancel else { throw NotesSyncResumeError.openNotebook }
        try await cancel(sessionID, leaseEpoch)
        return .result()
    }
}

public enum NotesSyncResumeError: Error, CustomLocalizedStringResourceConvertible {
    case openNotebook
    public var localizedStringResource: LocalizedStringResource { "Open Notebook to set up or resume Notes sync." }
}
#endif
