import AppIntents
import NotebookKit
#if os(iOS)
import NotebookManagedWorkspace
#endif
import SwiftUI

@main
struct NotebookApp: App {
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #endif

    init() {
        NotebookSettings.importFolioSettings()
        QuickCapture.start()
        #if os(iOS)
        NotesSyncHostIntegration.install()
        NotebookManagedWorkspaceIntegration.install()
        #endif
        NotebookShortcuts.updateAppShortcutParameters()
    }

    var body: some Scene {
        NotebookScene()
    }
}
