import AppIntents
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
    @State private var hanlin = NotebookHanlinApplication.shared
    #if os(macOS)
    @NSApplicationDelegateAdaptor(NotebookAppDelegate.self) private var appDelegate
    #endif

    init() {
        let torah = NotebookWorkspaceTorahHost()
        do {
            try torah.installSefariaIfNeeded(authorizeInsertion: { requested, _ in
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
            // registered public-source owner cannot be constructed.
            torah.notice = error.localizedDescription
        }
        _torah = State(initialValue: torah)
        NotebookSettings.importFolioSettings()
        #if os(iOS)
        NotebookSupport.shared.install()
        #endif
        #if os(iOS) && !targetEnvironment(macCatalyst)
        AppWindowMonitor.shared.start()
        #endif
        QuickCapture.start()
        #if os(iOS)
        NotesSyncHostIntegration.install()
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
                      settingsContributions: contributions)
    }

    private var contributions: [NotebookSettingsContribution] {
        #if os(iOS)
        hanlin.settingsContributions + [NotebookSupport.shared.settings]
        #else
        hanlin.settingsContributions
        #endif
    }
}

#if os(iOS)
import Core
import FeedbackUI
import UIKit

@MainActor
final class NotebookSupport: HostDiagnosticsAdapter {
    static let shared = NotebookSupport()
    static let captureKey = "Notebook.allowMenuCapture"
    private let privacy: DiagnosticsPrivacy
    private let build: UInt32
    private var foreground: DiagnosticsPrivacy.Operation?
    private var observers: [NSObjectProtocol] = []

    init(delivery: DiagnosticTransport? = nil, environment: DiagnosticScope.Environment? = nil) {
        let number = UInt32(Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? "") ?? 0
        build = number
        #if DEBUG
        let local = DiagnosticScope.Environment.debug
        #else
        let local = DiagnosticScope.Environment.production
        #endif
        let scope = DiagnosticScope(application: .machberet, environment: environment ?? local, build: number)
        if environment != nil {
            privacy = DiagnosticsPrivacy(scope: scope, delivery: delivery)
        } else if number > 0 {
            privacy = DiagnosticsPrivacy.configured(scope: scope)
        } else {
            privacy = DiagnosticsPrivacy(scope: scope)
        }
    }

    func install() {
        guard observers.isEmpty else { return }
        NotebookOperation.begin = { [weak self] kind in
            guard let self else { return nil }
            let component: DiagnosticEvent.Component
            switch kind {
            case .sync, .appleImport: component = .sync
            case .share, .widget, .capture: component = .actions
            case .load, .save: component = .database
            }
            guard let operation = self.privacy.beginOperation(component) else { return nil }
            return { [weak self] result in
                guard let self else { return }
                switch result {
                case .success: self.privacy.endOperation(operation, as: .success)
                case .failure: self.privacy.endOperation(operation, as: .failure)
                case .cancelled: self.privacy.endOperation(operation, as: .cancel)
                }
            }
        }
        let center = NotificationCenter.default
        observers.append(center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { [weak self] _ in
            MainActor.assumeIsolated {
                guard let self, self.foreground == nil else { return }
                self.foreground = self.privacy.beginOperation(.application)
            }
        })
        observers.append(center.addObserver(forName: UIApplication.didEnterBackgroundNotification, object: nil, queue: .main) { [weak self] _ in
            MainActor.assumeIsolated {
                guard let self, let foreground = self.foreground else { return }
                self.privacy.endOperation(foreground, as: .success)
                self.foreground = nil
            }
        })
    }

    func snapshot() -> HostDiagnosticsSnapshot {
        let os = ProcessInfo.processInfo.operatingSystemVersion
        let pin = HostDiagnosticsSnapshot.SDKPin(sdk: .diagnosticsKit, revision: "a4dbd03c618154c7cdbca90af11fd71bf4aa30a7")
        return .init(os: .init(major: UInt16(clamping: os.majorVersion), minor: UInt16(clamping: os.minorVersion),
                               patch: UInt16(clamping: os.patchVersion)), build: build, sdkPins: [pin].compactMap { $0 })
    }

    var settings: NotebookSettingsContribution {
        let title = String(localized: "Shortcuts and Diagnostics")
        return .init(id: "support", title: title, systemImage: "waveform.path.ecg") { dismiss in
            NavigationStack {
                Form {
                    Section { NotebookCaptureToggle() }
                    Section {
                        DiagnosticsControls(privacy: self.privacy, hostAdapter: self, reportIdentifier: "notebook.support.report")
                    }
                }
                .navigationTitle(title)
                .navigationBarTitleDisplayMode(.inline)
                .toolbar { ToolbarItem(placement: .confirmationAction) { Button(role: .confirm) { dismiss() } } }
            }
        }
    }
}

private struct NotebookCaptureToggle: View {
    @AppStorage(NotebookSupport.captureKey) private var enabled = false
    var body: some View {
        Toggle("Create Notes from Menu Items", isOn: $enabled)
            .accessibilityIdentifier("notebook.actions.capture")
    }
}
#endif
