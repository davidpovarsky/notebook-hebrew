import AppIntents
import Foundation
import NotebookKit

/// One discoverable bridge action with explicit operations. A Notes automation runs Apple's own actions first;
/// this action receives their completed export. It never requests access to Apple's private Notes database.
struct AppleNotesSyncIntent: AppIntent {
    public static let title: LocalizedStringResource = "Synchronize Apple Notes"
    public static let description = IntentDescription("Imports exported notes, or exchanges supported changes with a Notes shortcut. Configure the destination in Notebook first.")
    public static let supportedModes: IntentModes = .background

    @Parameter(title: "Action", default: .importFiles)
    public var action: AppleNotesSyncAction

    @Parameter(title: "Exported Files")
    public var files: [IntentFile]?

    @Parameter(title: "Manifest or Acknowledgements", inputOptions: String.IntentInputOptions(multiline: true))
    public var payload: String?

    public static var parameterSummary: some ParameterSummary {
        Summary("\(\.$action)") { \.$files; \.$payload }
    }

    public init() {}

    init(action: AppleNotesSyncAction) { self.action = action }

    @MainActor
    public func perform() async throws -> some IntentResult & ReturnsValue<String> {
        #if os(iOS)
        NotesSyncHostIntegration.install()
        if action == .finishNotification {
            return .result(value: try await NotesSyncHostIntegration.finishNotification(payload))
        }
        #endif
        return .result(value: try await AppleNotesSyncBridge.perform(action: action, files: files, payload: payload))
    }
}

#if os(iOS)
// ActivityKit permits this intent to publish real sync progress while Shortcuts runs it.
extension AppleNotesSyncIntent: LiveActivityIntent {}
#endif


#if os(iOS)
/// Accept Associated Content directly and return a plain, host-validated route.
struct AppleNotesNotificationIntent: AppIntent {
    static let title: LocalizedStringResource = "Receive Notes sync notification"
    static let description = IntentDescription("Receives an exact Notebook notification and confirms a connection or returns its sync request.")
    static let supportedModes: IntentModes = .background

    @Parameter(title: "Notification request", inputConnectionBehavior: .connectToPreviousIntentResult)
    var request: TriggerRequestEntity

    static var parameterSummary: some ParameterSummary {
        Summary("Receive Notes sync notification \(\.$request)")
    }

    @MainActor
    func perform() async throws -> some IntentResult & ReturnsValue<String> {
        NotesSyncHostIntegration.install()
        return .result(value: try await NotesSyncHostIntegration.receiveNotification(request))
    }
}
#endif
