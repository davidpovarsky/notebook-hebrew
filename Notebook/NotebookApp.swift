import NotebookKit
import SwiftUI

/// Trial only, never merged: the app without the assistant, whose SDK is private. The note, its window and the conflict
/// question are NotebookKit's own, unchanged.
@main
struct NotebookApp: App {
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #endif

    init() {
        NotebookSettings.importFolioSettings()
        QuickCapture.start()
    }

    var body: some Scene { NotebookScene(workspaceExtensions: [], settingsContributions: []) }
}
