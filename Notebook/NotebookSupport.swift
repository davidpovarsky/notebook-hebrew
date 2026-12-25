#if os(iOS)
import Core
import FeedbackUI
import NotebookKit
import SwiftUI
import UIKit

/// Settings › Shortcuts and Diagnostics. Nothing is recorded before you allow it there, and then only what kind of thing
/// was done and how it ended: no text, name or path of a note.
///
/// Fork only: the original has no diagnostics screen. It is made of what the original's `TouchSettings` and
/// `TextSettings` are made of, a system form with toggles and a confirm button, and `TouchSettings` lists it after its own
/// sections. Neither of those takes a section from outside the package, so it is a sheet of its own.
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
        // The revision the project pins iTorahDiagnosticsKit to: change both together.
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
