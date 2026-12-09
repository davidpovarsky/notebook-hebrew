import AppIntents
import NotebookKit
import NotebookMiniAppsHost
import SwiftUI

@main
struct NotebookApp: App {
    @State private var miniApps = NotebookMiniAppsHost()
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #endif

    init() {
        NotebookSettings.importFolioSettings()
        QuickCapture.start()
        #if os(iOS)
        NotesSyncHostIntegration.install()
        #endif
        NotebookShortcuts.updateAppShortcutParameters()
    }

    var body: some Scene {
        NotebookScene(workspaceExtension: miniApps.workspaceExtension)
    }
}
