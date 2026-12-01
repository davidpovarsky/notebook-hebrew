import Foundation

/// A notification-attempt budget, not a native lease or permission to run a
/// Shortcut. Dispatch receipts keep their original per-generation identities.
public enum NotesSyncTriggerBudget {
    /// Keep the existing host receipt's Codable keys for installed app data.
    public struct Receipt: Codable, Sendable {
        public var key: String
        public var requestID: String
        public var sessionID: String
        public var leaseEpoch: Int
        public var committedCount: Int
        public var sdkRequestID: String?
        public var attempts: Int
        public var updatedAt: Date

        public init(key: String, requestID: String, sessionID: String, leaseEpoch: Int,
                    committedCount: Int, sdkRequestID: String?, attempts: Int, updatedAt: Date) {
            self.key = key; self.requestID = requestID; self.sessionID = sessionID
            self.leaseEpoch = leaseEpoch; self.committedCount = committedCount
            self.sdkRequestID = sdkRequestID; self.attempts = attempts; self.updatedAt = updatedAt
        }

        /// SDK rows recover sends whose local receipt was interrupted. They
        /// cannot erase a newer failed attempt's real time or count it twice.
        public mutating func recoverSDKRequest(id: String, createdAt: Date, matchingCount: Int) {
            sdkRequestID = id
            attempts = max(attempts, max(0, matchingCount))
            updatedAt = max(updatedAt, createdAt)
        }
    }

    public enum Admission: Equatable, Sendable {
        case allowed
        case waitUntil(Date)
        case exhausted
    }

    /// Lease changes fence dispatch but do not reset the same progress step's
    /// budget. Only another session or actual committed progress changes scope.
    public static func admission(receipts: [Receipt], sessionID: String,
                                 committedCount: Int, now: Date) -> Admission {
        let matching = receipts.filter {
            $0.sessionID == sessionID && $0.committedCount == committedCount
        }
        guard !sessionID.isEmpty, committedCount >= 0,
              matching.allSatisfy({ $0.attempts >= 0 }) else { return .exhausted }
        let attempts = matching.reduce(0) { min(3, $0 + min(3, $1.attempts)) }
        guard attempts < 3 else { return .exhausted }
        guard attempts > 0,
              let lastAttempt = matching.filter({ $0.attempts > 0 }).map(\.updatedAt).max() else { return .allowed }
        let nextAttempt = lastAttempt.addingTimeInterval(attempts == 1 ? 10 : 20)
        return now < nextAttempt ? .waitUntil(nextAttempt) : .allowed
    }
}
