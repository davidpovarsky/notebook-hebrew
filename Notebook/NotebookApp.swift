import AppIntents
import NotebookCapture
import NotebookHanlinIntegration
import NotebookKit
import NotebookMiniAppsHost
import NotebookTorahIntegration
import SwiftUI
#if os(iOS) && !targetEnvironment(macCatalyst)
import iTorahWindowActions
#endif

@main
struct NotebookApp: App {
    @State private var miniApps: NotebookMiniAppsHost = {
        let actions = NotebookMiniAppsHost.webLinkActions(in: Workspace.shared)
        #if canImport(AI_Hanlin) && canImport(UIKit)
        let application = NotebookHanlinApplication.shared
        return NotebookMiniAppsHost(
            makeActionHandler: actions,
            makeNativeServices: { try application.nativeMiniAppsServices() },
            makeNavigableLibrary: { onBack, onSelect in
                try application.nativeMiniAppsLibrary(
                    catalogFilter: NotebookMiniAppsHost.supportsNativeDocumentItem,
                    onBack: onBack, onSelect: onSelect)
            })
        #else
        return NotebookMiniAppsHost(makeActionHandler: actions)
        #endif
    }()
    @State private var torah: NotebookWorkspaceTorahHost
    @State private var torahSources: NotebookTorahSources?
    @State private var hanlin = NotebookHanlinApplication.shared
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #else
    @UIApplicationDelegateAdaptor(AppOpeningDelegate.self) private var openingDelegate
    #endif

    init() {
        let torah = NotebookWorkspaceTorahHost()
        var torahSources: NotebookTorahSources?
        do {
            torahSources = try NotebookTorahSources(host: torah, authorizeInsertion: { requested, _ in
                // The original Inspector's Insert gesture authorizes only the
                // same current native note/selection. A URL is not a shared ID.
                let current = try Workspace.shared.captureNativeSelection()
                defer { current.invalidate() }
                let selected = current.selection
                return selected.fileURL.absoluteString.utf8.elementsEqual(requested.fileURL.absoluteString.utf8)
                    && selected.lastSavedModification == requested.lastSavedModification
                    && selected.selectedRange == requested.selectedRange
                    && selected.selectedText.utf8.elementsEqual(requested.selectedText.utf8)
            }, makeAI: NotebookHanlinWorkspace.makeAI)
        } catch {
            // Preserve the original host's visible error surface if its
            // registered source owner cannot be constructed.
            torah.notice = error.localizedDescription
        }
        _torah = State(initialValue: torah)
        _torahSources = State(initialValue: torahSources)
        NotebookSettings.importFolioSettings()
        #if os(iOS)
        NotebookSupport.shared.install()
        #endif
        QuickCapture.start()
        #if os(iOS)
        NewNoteIntent.makeNote = { try await NotebookActionHost.shared.createNote($0) }
        AppOpening.shared.install(.notebook)
        NotesSyncHostIntegration.install()
        #endif
        #if os(iOS) && !targetEnvironment(macCatalyst)
        AppWindowMonitor.shared.start()
        #endif
        NotebookShortcuts.updateAppShortcutParameters()
    }

    private var editorExtensions: [NotebookWorkspaceExtension] {
        var result: [NotebookWorkspaceExtension] = []
        #if canImport(AI_Hanlin) && canImport(UIKit)
        result.append(hanlin.miniAppsBrowserExtension)
        #endif
        result.append(miniApps.workspaceExtension)
        result.append(hanlin.workspaceExtension(torahHost: torah))
        return result
    }

    var body: some Scene {
        NotebookScene(workspaceExtensions: editorExtensions,
                      settingsContributions: settingsContributions)
    }

    private var settingsContributions: [NotebookSettingsContribution] {
        var result = hanlin.settingsContributions
        if let torahSources { result.append(torahSources.settingsContribution) }
        #if os(iOS)
        result.append(NotebookSupport.shared.settings)
        #endif
        return result
    }
}
