import AppIntents
import NotebookCapture
import NotebookKit

/// New Note, in Shortcuts and Spotlight without setting anything up, for Siri, and for the Action button on iPhone.
struct NotebookShortcuts: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(
            intent: NewNoteIntent(),
            phrases: [
                "New note in \(.applicationName)",
                "Make a note in \(.applicationName)",
                "Start a note in \(.applicationName)",
            ],
            shortTitle: "New Note",
            systemImageName: "square.and.pencil"
        )
        AppShortcut(
            intent: AppleNotesSyncIntent(action: .importFolder),
            phrases: [
                "Synchronize notes in \(.applicationName)",
                "Import notes into \(.applicationName)",
            ],
            shortTitle: "Synchronize Apple Notes",
            systemImageName: "arrow.triangle.2.circlepath"
        )
    }
}

/// The intents are in NotebookKit and NotebookCapture; Shortcuts learns of them through the app.
struct NotebookIntents: AppIntentsPackage {
    static var includedPackages: [any AppIntentsPackage.Type] { [NotebookKitIntents.self] }
}

#if os(iOS)
import Foundation
import iTorahShortcutsActions
import NotebookHanlinIntegration

struct ReadCurrentNoteIntent: AppIntent {
    static let title: LocalizedStringResource = "Read Current Note"
    static let authenticationPolicy: IntentAuthenticationPolicy = .requiresLocalDeviceAuthentication
    static let supportedModes: IntentModes = .foreground(.immediate)

    @MainActor
    func perform() async throws -> some IntentResult & ReturnsValue<String> {
        let text = try await NotebookActionHost.shared.readCurrentNote()
        return .result(value: text)
    }
}

/// Caller supplies a local menu. No remote catalog, note reads or inferred app grants.
struct NotebookMenuCaptureIntent: AppIntent {
    static let title: LocalizedStringResource = "Create Note from Menu Item"
    static let supportedModes: IntentModes = .foreground(.immediate)
    static let authenticationPolicy: IntentAuthenticationPolicy = .requiresLocalDeviceAuthentication
    @Parameter(title: "Menu JSON") var menu: String
    @Parameter(title: "Item ID") var itemID: String

    @MainActor
    func perform() async throws -> some IntentResult {
        guard UserDefaults.standard.bool(forKey: NotebookSupport.captureKey),
              !itemID.isEmpty, menu.utf8.count <= 1_000_000 else { throw NewNoteIntentError.notMade }
        let items = try PickerEngine.mixed(menu)
        guard let choice = items.first(where: { $0.originalID.utf8.elementsEqual(itemID.utf8) }) else {
            throw NewNoteIntentError.notMade
        }
        let text = [choice.title, choice.subtitle].filter { !$0.isEmpty }.joined(separator: "\n")
        try await requestConfirmation(dialog: "Create this note? \(text)")
        try Task.checkCancellation()
        guard UserDefaults.standard.bool(forKey: NotebookSupport.captureKey),
              let make = NewNoteIntent.makeNote else { throw NewNoteIntentError.notMade }
        try await make(text)
        return .result()
    }
}
#endif
