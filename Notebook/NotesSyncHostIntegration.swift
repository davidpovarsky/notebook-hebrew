#if os(iOS)
import AppIntents
import Foundation
import OSLog
import NotebookCapture
import NotebookKit
import NotesSyncKit
import iTorahShortcutsKit

/// The only app-specific adapter. Storage, native associated content and notification lifecycle come from
/// iTorahShortcutsKit at the pinned revision; the notebook's sync ledger still decides whether a batch may run.
@MainActor
enum NotesSyncHostIntegration {
    private static var installed = false
    private static var queuing = Set<String>()
    private static let receiptKey = "NotesSync.triggerReceipts.v2"
    private static let shortcutName = "Notebook Notes Sync"
    // The old installed workflows filter by their former titles. A new request
    // must never be claimed by an older automation after a Shortcuts Replace.
    private static let probeTitle = "Notebook connection verification v3"
    private static let probeTitles: Set<String> = ["Notebook connection verification v3", "בדיקת חיבור למחברת v3"]
    private static let syncTitle = "Notebook sync request v3"
    private static let syncTitles: Set<String> = ["Notebook sync request v3", "בקשת סנכרון מחברת v3", "Notes sync", "סנכרון פתקים"]

    private typealias TriggerReceipt = NotesSyncTriggerBudget.Receipt

    private struct ConnectionProbe: Codable, Equatable {
        let kind: String
        let nonce: UUID

        init() {
            kind = "notebook-notes-connection-v3"
            nonce = UUID()
        }
    }

    private struct TriggerRoute: Decodable {
        let schemaVersion: Int
        let purpose: String
        let sessionID: String
        let leaseEpoch: Int
        let requestID: String
        let syncRequestKey: String
    }
    private struct SDKTrigger {
        let route: TriggerRoute
        let committedCount: Int
        let id: String
        let status: String
        let createdAt: Date
        let expiresAt: Date
    }

    static func install() {
        guard !installed else { return }
        installed = true
        let presentation = NotesSyncPresentation.shared
        presentation.authorizeContinuation = { try await iTorahBridge.shared.requestAuthorization() }
        presentation.notificationPresentation = { await iTorahBridge.shared.presentationOptions(for: $0) }
        presentation.probeShortcutConnection = { try await probeShortcutConnection() }
        presentation.requestStart = { try await requestStart() }
        presentation.requestContinuation = { try await request(sessionID: $0, leaseEpoch: $1, purpose: $2) }
        presentation.cancelContinuation = {
            let bridge = iTorahBridge.shared
            for row in (try? await bridge.requests()) ?? [] where row.action.hasPrefix("notebook.notes-sync.") && row.status == "scheduled" {
                _ = try? await bridge.cancel(id: row.id)
            }
        }
        ResumeNotesSyncIntent.resume = { sessionID, epoch in
            guard NotesSyncPresentation.shared.automaticContinuation else {
                throw NotesSyncPresentation.PresentationFailure.automation
            }
            try await request(sessionID: sessionID, leaseEpoch: epoch, purpose: "resume")
        }
        PauseNotesSyncIntent.pause = { sessionID, epoch in
            _ = try await AppleNotesSyncService.shared.pauseBatchSync(sessionID: sessionID, leaseEpoch: epoch)
        }
        CancelNotesSyncIntent.cancel = { sessionID, epoch in
            // Request only: an external Shortcut may still own the current batch.
            // Confirmation that it ended remains an explicit in-app recovery action.
            _ = try await AppleNotesSyncService.shared.requestBatchCancellation(sessionID: sessionID, leaseEpoch: epoch)
        }
        AppleNotesSyncService.shared.progressHandler = { progress in
            await presentation.update(progress)
            await finishConsumedRequests(progress)
        }
        // Only explicit continueSync reaches this hook, after the SDK rereads its durable checkpoint and verifies the exact ACK.
        AppleNotesSyncService.shared.continuationHandler = { progress in
            guard presentation.automaticContinuation else { return }
            do { try await request(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch, purpose: "nextBatch") }
            catch { presentation.triggerMessage = error.localizedDescription; presentation.needsAutomationAttention = true }
        }
        Task {
            let service = AppleNotesSyncService.shared
            let destination = service.destinationIdentifier
            do {
                let progress = try await service.refreshBatchProgress()
                if progress == nil, service.destinationIdentifier == destination {
                    await presentation.clearProgress()
                }
            } catch {
                // The settings surface reports bookmark or ledger errors when opened.
            }
        }
    }

    private static func probeShortcutConnection() async throws -> NotesSyncPresentation.ShortcutConnection {
        let bridge = iTorahBridge.shared
        // The system prompts once and returns its stored decision on later visits.
        let allowed = try await bridge.requestAuthorization()
        try Task.checkCancellation()
        guard allowed else { return .notificationsDisabled }

        let probe = ConnectionProbe()
        var payload = BridgePayload()
        payload.json = String(decoding: try JSONEncoder().encode(probe), as: UTF8.self)
        let row = try await iTorahHostBridge.submit(BridgeSubmission(action: "notebook.notes-sync.connection",
            title: text(probeTitle), delivery: .silent, sound: false, delay: 1, expiresAfter: 125,
            shortcutRoute: .init(name: shortcutName, input: .json), payload: payload))

        do {
            let connected = try await waitForRequest(row.id, timeout: .seconds(110)) { row in
                guard row.status == "completed", let json = row.result?.json else { return false }
                return (try? JSONDecoder().decode(ConnectionProbe.self, from: Data(json.utf8))) == probe
            }
            if connected { return .connected }
            _ = try? await bridge.cancel(id: row.id)
            return .noResponse
        } catch {
            _ = try? await bridge.cancel(id: row.id)
            throw error
        }
    }

    /// The first and only typed AppEntity input comes directly from Associated Content.
    /// Never ask Shortcuts to project a deferred property or reserialize the entity.
    static func receiveNotification(_ request: TriggerRequestEntity) async throws -> String {
        guard request.id != TriggerRequestEntity.unboundID,
              let host = Bundle.main.bundleIdentifier, request.sourceApp == host else {
            throw BridgeFailure.missingLinkedContent
        }
        let bridge = iTorahBridge.shared
        let original = try await bridge.request(request.id)
        guard original.sourceApp == host,
              NotesSyncTransportReceipt.actions.contains(original.action),
              original.shortcutRoute?.name == shortcutName,
              original.shortcutRoute?.input == .json,
              let route = original.payload.json,
              !route.isEmpty, route.utf8.count <= 64 * 1024 else {
            throw BridgeFailure.invalidRequest
        }
        // Validate the connection nonce before acknowledging any request.
        if original.action == "notebook.notes-sync.connection" {
            guard probeTitles.contains(original.title), let probe = try? JSONDecoder().decode(ConnectionProbe.self, from: Data(route.utf8)),
                  probe.kind == "notebook-notes-connection-v3" else {
                throw BridgeFailure.invalidPayload
            }
        } else {
            guard syncTitles.contains(original.title) else { throw BridgeFailure.invalidRequest }
        }
        // Receive enforces exact ID, due time, expiry, duplicate protection and notification cleanup.
        let row = try await bridge.receive(id: original.id, remove: true)
        if row.action == "notebook.notes-sync.connection" {
            var receipt = BridgePayload()
            receipt.json = route
            _ = try await bridge.complete(id: row.id, payload: receipt)
            let language = row.title == "בדיקת חיבור למחברת v3" ? "he" :
                (row.title == probeTitle ? "en" : "other")
            Logger(subsystem: "com.davidpovarsky.NotebookHebrew", category: "NotesSyncTransport")
                .notice("Native connection receipt accepted; titleLanguage=\(language, privacy: .public)")
        }
        // Keep the original trigger attached through prepareSync, even when late.
        // Never turn a stale notification into an unscoped manual invocation.
        // The durable prepare bridge returns a read-only wait for obsolete epochs.
        // For sync, the original durable batch/checkpoint path still owns completion.
        return route
    }

    /// Complete only the uniquely matched, already-received app-owned transport request.
    /// Shortcuts passes the immutable JSON string; no AppEntity is reserialized between actions.
    static func finishNotification(_ payload: String?) async throws -> String {
        guard let payload, let host = Bundle.main.bundleIdentifier,
              !payload.isEmpty, payload.utf8.count <= 64 * 1024 else {
            throw BridgeFailure.invalidInput
        }
        let bridge = iTorahBridge.shared
        let rows = try await bridge.requests().filter { row in
            NotesSyncTransportReceipt.matches(
                payload: payload, storedPayload: row.payload.json, action: row.action,
                sourceApp: row.sourceApp, hostBundleID: host, shortcutName: row.shortcutRoute?.name,
                status: row.status, cleanup: row.cleanup)
        }
        guard rows.count == 1, let row = rows.first else { throw BridgeFailure.invalidRequest }
        // Connection receipts are exclusively completed by the direct v3 receiver.
        // An older shortcut cannot make this build report a false positive.
        guard row.action != "notebook.notes-sync.connection" else {
            throw BridgeFailure.invalidRequest
        }
        let result = BridgePayload()
        if row.status == "completed" {
            guard row.result?.json == result.json else { throw BridgeFailure.invalidState }
            return payload
        }
        do {
            _ = try await bridge.complete(id: row.id, payload: result)
        } catch {
            // Repeated/concurrent receipt delivery must not change the result.
            let current = try await bridge.request(row.id)
            guard current.status == "completed", current.result?.json == result.json else { throw error }
        }
        return payload
    }

    private static func waitForRequest(_ id: String, timeout: Duration = .seconds(55),
                                       until accepts: (BridgeRequest) -> Bool) async throws -> Bool {
        let clock = ContinuousClock()
        // Shortcuts may process the notification after iOS has delivered it.
        let expires = clock.now.advanced(by: timeout)
        let bridge = iTorahBridge.shared
        repeat {
            try Task.checkCancellation()
            let row = try await bridge.request(id)
            if accepts(row) { return true }
            if ["completed", "cancelled", "failed", "send failed"].contains(row.status) { return false }
            try await Task.sleep(for: .milliseconds(500))
        } while clock.now < expires
        return false
    }

    private static func requestStart() async throws {
        let service = AppleNotesSyncService.shared
        let destination = service.destinationIdentifier
        guard queuing.insert("start|" + destination).inserted else { return }
        defer { queuing.remove("start|" + destination) }
        let bridge = iTorahBridge.shared
        let now = Date()
        let rows = try await bridge.requests()
        let outstanding = rows.first { row in
            guard row.action == "notebook.notes-sync.start", row.expiresAt > now,
                  let json = row.payload.json,
                  let route = try? JSONDecoder().decode(NotesSyncStartRequest.self, from: Data(json.utf8)),
                  route.destinationID == destination, route.isValid(now: now) else { return false }
            return row.status == "scheduled" || (row.status == "acknowledged" && now.timeIntervalSince(row.createdAt) < 180)
        }
        guard service.destinationIdentifier == destination else { throw NotesSyncResumeError.openNotebook }
        let row: BridgeRequest
        if let outstanding {
            row = outstanding
        } else {
            var payload = BridgePayload()
            let start = NotesSyncStartRequest(destinationID: destination, requestID: UUID().uuidString,
                                              expiresAtUnix: now.timeIntervalSince1970 + 15 * 60)
            payload.json = String(decoding: try JSONEncoder().encode(start), as: UTF8.self)
            row = try await iTorahHostBridge.submit(BridgeSubmission(action: "notebook.notes-sync.start",
                title: text(syncTitle), body: text("Ready to continue syncing your notes."), delivery: .silent,
                sound: false, delay: 1, expiresAfter: 15 * 60,
                shortcutRoute: .init(name: shortcutName, input: .json), payload: payload))
        }
        guard try await waitForRequest(row.id, until: { ["acknowledged", "completed"].contains($0.status) }) else {
            throw NotesSyncPresentation.PresentationFailure.shortcutDidNotRespond
        }
    }

    private static func receipts() -> [String: TriggerReceipt] {
        guard let data = UserDefaults.standard.data(forKey: receiptKey) else { return [:] }
        return (try? JSONDecoder().decode([String: TriggerReceipt].self, from: data)) ?? [:]
    }

    private static func save(_ receipt: TriggerReceipt) throws {
        var all = receipts(); all[receipt.key] = receipt
        // Keep the newest bounded local index. The SDK's durable request rows retain the independent receipts.
        if all.count > 64 {
            let retained = all.values.sorted { $0.updatedAt > $1.updatedAt }.prefix(64)
            all = Dictionary(uniqueKeysWithValues: retained.map { ($0.key, $0) })
        }
        UserDefaults.standard.set(try JSONEncoder().encode(all), forKey: receiptKey)
    }

    private static func request(sessionID: String, leaseEpoch: Int, purpose: String) async throws {
        guard ["resume", "nextBatch"].contains(purpose), UUID(uuidString: sessionID) != nil else {
            throw NotesSyncResumeError.openNotebook
        }
        guard NotesSyncPresentation.shared.automaticContinuation else {
            throw NotesSyncPresentation.PresentationFailure.automation
        }
        // Prevent reentrant progress callbacks from creating two notifications for the same transition.
        guard queuing.insert(sessionID).inserted else { return }
        defer { queuing.remove(sessionID) }
        let service = AppleNotesSyncService.shared
        guard var progress = try await service.refreshBatchProgress(), progress.sessionID == sessionID,
              progress.leaseEpoch == leaseEpoch, progress.canResume else { throw NotesSyncResumeError.openNotebook }
        let originalProgress = progress
        let retained = receipts()
        let bridge = iTorahBridge.shared
        let owned = try await bridge.requests()
        // Recover only coherent app-owned routes for this exact progress step,
        // including prior lease epochs. A lost local send receipt still counts.
        let sdkTriggers = owned.compactMap { row -> SDKTrigger? in
            guard let json = row.payload.json, json.utf8.count <= 64 * 1024,
                  let data = json.data(using: .utf8),
                  let route = try? JSONDecoder().decode(TriggerRoute.self, from: data),
                  route.schemaVersion == 2, ["resume", "nextBatch"].contains(route.purpose),
                  row.action == "notebook.notes-sync.\(route.purpose)",
                  route.sessionID == progress.sessionID, UUID(uuidString: route.requestID) != nil,
                  route.leaseEpoch >= 0 else { return nil }
            let pieces = route.syncRequestKey.split(separator: "|", omittingEmptySubsequences: false)
            guard pieces.count == 3, let count = Int(pieces[2]), count == progress.committedCount,
                  route.syncRequestKey == "\(route.sessionID)|\(route.leaseEpoch)|\(count)" else { return nil }
            return .init(route: route, committedCount: count, id: row.id, status: row.status,
                         createdAt: row.createdAt, expiresAt: row.expiresAt)
        }
        let grouped = Dictionary(grouping: sdkTriggers, by: { $0.route.syncRequestKey })
        var recovered = retained
        for (key, rows) in grouped {
            guard let newest = rows.max(by: { $0.createdAt < $1.createdAt }) else { continue }
            var receipt = recovered[key] ?? TriggerReceipt(key: key, requestID: newest.route.requestID,
                sessionID: newest.route.sessionID, leaseEpoch: newest.route.leaseEpoch,
                committedCount: newest.committedCount, sdkRequestID: nil, attempts: 0, updatedAt: .distantPast)
            receipt.recoverSDKRequest(id: newest.id, createdAt: newest.createdAt, matchingCount: rows.count)
            recovered[key] = receipt
            try save(receipt)
        }

        // Predict the same dispatch key the fenced native resume will return.
        // Nothing advances the lease until a NEW send passes both budget views.
        var dispatchEpoch = progress.leaseEpoch
        if purpose == "resume" {
            guard dispatchEpoch < Int.max else { throw NotesSyncResumeError.openNotebook }
            dispatchEpoch += 1
        }
        let key = "\(progress.sessionID)|\(dispatchEpoch)|\(progress.committedCount)"
        let matched = (grouped[key] ?? []).sorted { $0.createdAt > $1.createdAt }
        let found = matched.first
        let scheduled = found.map { $0.status == "scheduled" && $0.expiresAt > Date() } ?? false
        let received = found.map { $0.status == "acknowledged" || $0.status == "completed" } ?? false
        if !scheduled && !received {
            // A failed existing notification needs an explicit manual action.
            if found != nil && purpose != "resume" { throw TriggerFailure.retryManually }
            let now = Date()
            try requireBudget(retained, progress: originalProgress, now: now)
            try requireBudget(recovered, progress: originalProgress, now: now)
        }
        if purpose == "resume" {
            progress = try await service.resumeBatchSync(sessionID: sessionID, leaseEpoch: leaseEpoch)
        }
        guard progress.sessionID == originalProgress.sessionID,
              progress.committedCount == originalProgress.committedCount,
              progress.leaseEpoch == dispatchEpoch, progress.canResume,
              !["exporting", "committing", "discovering"].contains(progress.status.rawValue) else {
            throw NotesSyncResumeError.openNotebook
        }
        if scheduled {
            NotesSyncPresentation.shared.triggerMessage = text("Continuation requested. Waiting for the shortcut.")
            return
        }
        if received {
            NotesSyncPresentation.shared.triggerMessage = text("Request received. The next batch has not been confirmed yet.")
            return
        }
        if let found, found.status == "scheduled" { _ = try await bridge.cancel(id: found.id) }
        var receipt = recovered[key] ?? TriggerReceipt(key: key, requestID: UUID().uuidString,
            sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch, committedCount: progress.committedCount,
            sdkRequestID: nil, attempts: 0, updatedAt: .distantPast)
        receipt.attempts += 1; receipt.updatedAt = Date(); try save(receipt)
        let route: [String: Any] = ["schemaVersion": 2, "purpose": purpose, "sessionID": progress.sessionID,
            "leaseEpoch": progress.leaseEpoch, "requestID": receipt.requestID, "syncRequestKey": key]
        var payload = BridgePayload()
        payload.json = String(decoding: try JSONSerialization.data(withJSONObject: route, options: [.sortedKeys]), as: UTF8.self)
        let draft = BridgeSubmission(action: "notebook.notes-sync.\(purpose)", title: text(syncTitle),
            body: text("Ready to continue syncing your notes."), delivery: .silent, sound: false, delay: 1,
            expiresAfter: 15 * 60, shortcutRoute: .init(name: shortcutName, input: .json), payload: payload)
        let result = try await iTorahHostBridge.submit(draft)
        receipt.sdkRequestID = result.id; try save(receipt)
        NotesSyncPresentation.shared.triggerMessage = text("Continuation requested. Waiting for the shortcut.")
    }

    private static func requireBudget(_ receipts: [String: TriggerReceipt],
                                      progress: NotesSyncProgress, now: Date) throws {
        switch NotesSyncTriggerBudget.admission(receipts: Array(receipts.values),
            sessionID: progress.sessionID, committedCount: progress.committedCount, now: now) {
        case .allowed: return
        case .waitUntil(_): throw TriggerFailure.retryManually
        case .exhausted: throw TriggerFailure.retryLimit
        }
    }

    private static func finishConsumedRequests(_ progress: NotesSyncProgress) async {
        let bridge = iTorahBridge.shared
        for receipt in receipts().values where receipt.sessionID == progress.sessionID {
            guard let id = receipt.sdkRequestID,
                  progress.leaseEpoch > receipt.leaseEpoch ||
                    progress.committedCount > receipt.committedCount ||
                    ["completed", "paused", "cancelled"].contains(progress.status.rawValue),
                  let row = try? await bridge.request(id) else { continue }
            if row.status == "scheduled" {
                // A manual run can overtake a pending event. Cancel only this proven obsolete app-owned request.
                _ = try? await bridge.cancel(id: id)
            }
            // The dispatcher owns Return result after checkpoint persistence. Do not complete its request early.
        }
    }

    nonisolated private static func text(_ key: String) -> String {
        String(localized: String.LocalizationValue(key))
    }
    private enum TriggerFailure: Error, LocalizedError {
        case retryManually, retryLimit
        var errorDescription: String? {
            switch self {
            case .retryManually: NotesSyncHostIntegration.text("The continuation request needs attention. Run the Notes shortcut directly or try Resume again.")
            case .retryLimit: NotesSyncHostIntegration.text("Automatic continuation is waiting. Run the Notes shortcut directly to continue safely.")
            }
        }
    }
}
#endif
