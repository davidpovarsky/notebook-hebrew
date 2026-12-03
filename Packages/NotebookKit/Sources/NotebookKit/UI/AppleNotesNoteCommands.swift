import SwiftUI
#if os(macOS)
import AppKit
#endif

/// Note-specific outgoing actions belong to the document, not the sync settings.
/// These still use the existing durable outbox, including its retry/undo rules.
@MainActor
enum AppleNotesNoteCommands {
    struct Identity: Hashable {
        let url: URL
        let destination: String
        let revision: Int
        let enabled: Bool
        let direction: String
    }

    static func identity(for url: URL) -> Identity {
        let service = AppleNotesSyncService.shared
        return Identity(url: url, destination: service.destinationIdentifier, revision: service.outboxRevision,
                        enabled: service.isSyncEnabled, direction: service.syncDirection)
    }

    static func isAvailable(for url: URL) -> Bool {
        let service = AppleNotesSyncService.shared
        return ["md", "markdown"].contains(url.pathExtension.lowercased())
            && service.isSyncEnabled && service.hasDestination && service.syncDirection == "both"
    }

    static func canAppend(to url: URL) async -> Bool {
        guard isAvailable(for: url) else { return false }
        let identity = identity(for: url)
        let source = try? await AppleNotesSyncService.shared.sourceID(for: url)
        return !Task.isCancelled && identity == Self.identity(for: url) && source?.hasPrefix("created:") == true
    }

    static func queueCopy(of url: URL, workspace: Workspace) {
        Task {
            do {
                let service = AppleNotesSyncService.shared
                try await service.enqueueCopy(of: url, title: url.deletingPathExtension().lastPathComponent,
                                              requestID: UUID().uuidString)
                workspace.reportInFront(ANSyncText.text("Apple Notes Sync"), ANSyncText.text("Queued for the next sync."))
            } catch {
                workspace.reportInFront(ANSyncText.text("Apple Notes Sync"), error.localizedDescription)
            }
        }
    }

    static func queueAppend(to url: URL, text: String, workspace: Workspace) async throws {
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw AppleNotesSyncEngine.Failure.invalid(ANSyncText.text("Choose a note and enter text to send."))
        }
        try await AppleNotesSyncService.shared.enqueueAppend(to: url, title: url.deletingPathExtension().lastPathComponent,
                                                            markdown: text, requestID: UUID().uuidString)
    }

    #if os(macOS)
    static func promptAppend(to url: URL, workspace: Workspace) {
        Task {
            guard await canAppend(to: url) else {
                workspace.reportInFront(ANSyncText.text("Apple Notes Sync"), ANSyncText.text("This note does not support appending to Apple Notes."))
                return
            }
            let alert = NSAlert()
            alert.messageText = ANSyncText.text("Append to the original note")
            let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 320, height: 100))
            field.placeholderString = ANSyncText.text("Text to append to the original note")
            field.cell?.wraps = true
            field.cell?.isScrollable = false
            alert.accessoryView = field
            alert.addButton(withTitle: ANSyncText.text("Queue append to original note"))
            alert.addButton(withTitle: ANSyncText.text("Cancel"))
            alert.window.initialFirstResponder = field
            workspace.present(alert) { response in
                guard response == .alertFirstButtonReturn else { return }
                let text = field.stringValue
                Task {
                    do {
                        try await queueAppend(to: url, text: text, workspace: workspace)
                        workspace.reportInFront(ANSyncText.text("Apple Notes Sync"), ANSyncText.text("Queued for the next sync."))
                    } catch {
                        workspace.reportInFront(ANSyncText.text("Apple Notes Sync"), error.localizedDescription)
                    }
                }
            }
        }
    }
    #endif
}
