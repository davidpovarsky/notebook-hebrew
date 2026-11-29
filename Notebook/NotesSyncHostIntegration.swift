#if os(iOS)
import AppIntents
import Foundation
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

    private struct TriggerReceipt: Codable {
        var key: String
        var requestID: String
        var sessionID: String
        var leaseEpoch: Int
        var committedCount: Int
        var sdkRequestID: String?
        var attempts: Int
        var updatedAt: Date
    }

    static func install() {
        guard !installed else { return }
        installed = true
        let presentation = NotesSyncPresentation.shared
        presentation.authorizeContinuation = { try await iTorahBridge.shared.requestAuthorization() }
        presentation.notificationPresentation = { await iTorahBridge.shared.presentationOptions(for: $0) }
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
        AppleNotesSyncService.shared.progressHandler = { progress in
            await presentation.update(progress)
            await finishConsumedRequests(progress)
        }
        // Only the explicit continueSync action reaches this hook, after Shortcuts saved the canonical ACK.
        AppleNotesSyncService.shared.continuationHandler = { progress in
            guard presentation.automaticContinuation else { return }
            do { try await request(sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch, purpose: "nextBatch") }
            catch { presentation.triggerMessage = error.localizedDescription; throw error }
        }
        Task {
            if let progress = try? await AppleNotesSyncService.shared.refreshBatchProgress() {
                await presentation.update(progress)
            }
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
        if purpose == "resume" {
            progress = try await service.resumeBatchSync(sessionID: sessionID, leaseEpoch: leaseEpoch)
        }
        guard progress.canResume, !["exporting", "committing", "discovering"].contains(progress.status.rawValue) else {
            throw NotesSyncResumeError.openNotebook
        }
        let key = "\(progress.sessionID)|\(progress.leaseEpoch)|\(progress.committedCount)"
        let bridge = iTorahBridge.shared
        let owned = try await bridge.requests()
        // Recover a send whose process ended before it saved the SDK receipt. Never guess the latest request.
        let matched = owned.filter { row in
            guard let json = row.payload.json, let data = json.data(using: .utf8),
                  let route = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else { return false }
            return route["syncRequestKey"] as? String == key
        }.sorted { $0.createdAt > $1.createdAt }
        var receipt = receipts()[key] ?? TriggerReceipt(key: key, requestID: UUID().uuidString,
            sessionID: progress.sessionID, leaseEpoch: progress.leaseEpoch, committedCount: progress.committedCount,
            sdkRequestID: nil, attempts: 0, updatedAt: .distantPast)
        if let found = matched.first {
            receipt.sdkRequestID = found.id; receipt.updatedAt = found.createdAt
            receipt.attempts = max(receipt.attempts, matched.count); try save(receipt)
            if found.status == "scheduled", found.expiresAt > Date() {
                NotesSyncPresentation.shared.triggerMessage = text("Continuation requested. Waiting for the shortcut.")
                return
            }
            if found.status == "acknowledged" || found.status == "completed" {
                NotesSyncPresentation.shared.triggerMessage = text("Request received. The next batch has not been confirmed yet.")
                return
            }
            // Automatic retries never generate a notification loop. A deliberate resume may retry a failed send.
            guard purpose == "resume" else { throw TriggerFailure.retryManually }
            if found.status == "scheduled" { _ = try await bridge.cancel(id: found.id) }
        }
        guard receipt.attempts < 3 else { throw TriggerFailure.retryLimit }
        let delay = pow(2, Double(receipt.attempts)) * 5
        guard Date().timeIntervalSince(receipt.updatedAt) >= delay else { throw TriggerFailure.retryManually }
        receipt.attempts += 1; receipt.updatedAt = Date(); try save(receipt)
        let route: [String: Any] = ["schemaVersion": 2, "purpose": purpose, "sessionID": progress.sessionID,
            "leaseEpoch": progress.leaseEpoch, "requestID": receipt.requestID, "syncRequestKey": key]
        var payload = BridgePayload()
        payload.json = String(decoding: try JSONSerialization.data(withJSONObject: route, options: [.sortedKeys]), as: UTF8.self)
        let draft = BridgeSubmission(action: "notebook.notes-sync.\(purpose)", title: text("Notes sync"),
            body: text("Ready to continue syncing your notes."), delivery: .silent, sound: false, delay: 1,
            expiresAfter: 15 * 60, shortcutRoute: .init(name: shortcutName, input: .json), payload: payload)
        let result = try await iTorahHostBridge.submit(draft)
        receipt.sdkRequestID = result.id; try save(receipt)
        NotesSyncPresentation.shared.triggerMessage = text("Continuation requested. Waiting for the shortcut.")
    }

    private static func finishConsumedRequests(_ progress: NotesSyncProgress) async {
        let bridge = iTorahBridge.shared
        for receipt in receipts().values where receipt.sessionID == progress.sessionID {
            guard let id = receipt.sdkRequestID,
                  progress.committedCount > receipt.committedCount || ["completed", "paused", "cancelled"].contains(progress.status.rawValue),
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
