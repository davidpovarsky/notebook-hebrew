import Foundation
import HanlinExternalBridgeUI
import NotebookKit
import NotebookTorahIntegration
import SwiftUI
import TorahInspectorUI
#if os(iOS)
import UIKit
#endif

/// Original app/window composition. Connection setup runs only after explicit
/// Connect. The native owner supplies its genuine authority and checked drain;
/// the default displays the original unconfigured settings only.
@MainActor
public enum NotebookHanlinWorkspace {
    public typealias MakeBridgeInstallation = @MainActor @Sendable (Workspace) async throws -> HanlinBridgeHostInstallation

    public static func workspaceExtension(torahHost: NotebookWorkspaceTorahHost,
                                          makeBridgeInstallation: MakeBridgeInstallation? = nil) -> NotebookWorkspaceExtension {
        torahHost.workspaceExtension.decoratingRoot { content, workspace in
            content.modifier(OriginalBridgeRoot(workspace: workspace, makeInstallation: makeBridgeInstallation))
        }
    }

    public static func makeAI(for binding: NotebookWorkspaceEditBinding) -> TorahInspectorAICapability? {
        #if canImport(AI_Hanlin)
        return NotebookHanlinRendererHost.shared.capability(for: binding)
        #else
        return nil // This build does not contain the original full renderer.
        #endif
    }
}

@MainActor
private struct OriginalBridgeRoot: ViewModifier {
    let workspace: Workspace
    @State private var scene: HanlinBridgeHostScene
    @Environment(\.scenePhase) private var phase

    init(workspace: Workspace, makeInstallation: NotebookHanlinWorkspace.MakeBridgeInstallation?) {
        self.workspace = workspace
        #if os(iOS)
        let deviceName = UIDevice.current.name
        #else
        let deviceName = ProcessInfo.processInfo.hostName
        #endif
        let factory: HanlinBridgeHostScene.InstallationFactory?
        if let makeInstallation { factory = { try await makeInstallation(workspace) } }
        else { factory = nil }
        _scene = State(initialValue: HanlinBridgeHostScene(appDisplayName: "Notebook",
            deviceDisplayName: deviceName, makeInstallation: factory))
    }

    private struct SourceIdentity: Hashable {
        let note: ObjectIdentifier?
        let url: URL?
    }
    private var source: SourceIdentity {
        .init(note: workspace.note.map { ObjectIdentifier($0) }, url: workspace.currentURL)
    }

    func body(content: Content) -> some View {
        content
            .hanlinBridgeHost(scene, settingsPlacement: .topInset)
            .onChange(of: ObjectIdentifier(workspace)) { _, _ in _ = scene.retire() }
            .onChange(of: source) { _, _ in _ = scene.suspend() }
            .task(id: source) {
                await scene.contextChanged()
                guard !Task.isCancelled else { return }
                await scene.setAvailability(phase == .active ? .visible : .background)
            }
    }
}
