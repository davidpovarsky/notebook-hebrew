import AppIntents
import NotebookKit
import NotebookTorahIntegration
import SwiftUI

@main
struct NotebookApp: App {
    @State private var torahHost = NotebookWorkspaceTorahHost.shared
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #endif

    init() {
        NotebookSettings.importFolioSettings()
        QuickCapture.start()
        #if os(iOS)
        NotesSyncHostIntegration.install()
        #endif
        // Creates the original source owner; network work begins only after a source action.
        try? NotebookWorkspaceTorahHost.shared.installSefariaIfNeeded()
        NotebookShortcuts.updateAppShortcutParameters()
    }

    var body: some Scene {
        NotebookScene(workspaceExtension: torahHost.workspaceExtension)
    }
}
