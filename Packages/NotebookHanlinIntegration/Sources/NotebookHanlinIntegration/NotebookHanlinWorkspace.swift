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
    private static let initialBridgeConfigurationGeneration = UUID()

    /// Convenience for a factory fixed for a Workspace's lifetime. Dynamic
    /// account/callback replacement uses the explicit configuration overload.
    public static func workspaceExtension(torahHost: NotebookWorkspaceTorahHost,
                                          makeBridgeInstallation: MakeBridgeInstallation? = nil) -> NotebookWorkspaceExtension {
        let configuration = makeBridgeInstallation.map {
            NotebookHanlinBridgeConfiguration(generation: initialBridgeConfigurationGeneration,
                                              makeInstallation: $0)
        }
        return workspaceExtension(torahHost: torahHost, bridgeConfiguration: configuration)
    }

    public static func workspaceExtension(torahHost: NotebookWorkspaceTorahHost,
                                          bridgeConfiguration: NotebookHanlinBridgeConfiguration?) -> NotebookWorkspaceExtension {
        torahHost.workspaceExtension.decoratingRoot { content, workspace in
            // The bridge's settings bar takes a strip off the top of every screen. Without a bridge to connect to it has
            // nothing to offer, and the original app has no such bar, so it is there only once one is configured.
            Group {
                if let bridgeConfiguration {
                    content.modifier(OriginalBridgeRoot(workspace: workspace, configuration: bridgeConfiguration))
                } else {
                    content
                }
            }
            .modifier(NotebookHanlinExecutionSceneRoot())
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
    let configuration: NotebookHanlinBridgeConfiguration?
    @State private var owner: NotebookBridgeRootOwner
    @Environment(\.scenePhase) private var phase

    init(workspace: Workspace, configuration: NotebookHanlinBridgeConfiguration?) {
        self.workspace = workspace
        self.configuration = configuration
        #if os(iOS)
        let deviceName = UIDevice.current.name
        #else
        let deviceName = ProcessInfo.processInfo.hostName
        #endif
        _owner = State(initialValue: NotebookBridgeRootOwner(deviceDisplayName: deviceName))
    }

    private var key: NotebookBridgeMountKey {
        .init(workspace: ObjectIdentifier(workspace), generation: configuration?.generation)
    }
    private var source: NotebookBridgeSourceIdentity {
        .init(note: workspace.note.map { ObjectIdentifier($0) }, url: workspace.currentURL)
    }
    private var contextKey: NotebookBridgeContextKey { .init(mount: key, source: source) }
    private var visibility: NotebookBridgeVisibility { .init(mount: key, isActive: phase == .active) }

    @ViewBuilder
    private func navigationRegion(_ content: Content) -> some View {
        #if os(iOS)
        // NavigationStack and NavigationSplitView can extend their bars into a
        // safe-area inset. Give the navigation root the actual remaining frame
        // below the SDK button, including when the keyboard changes the proposal.
        GeometryReader { region in
            content
                .frame(width: region.size.width,
                       height: max(0, region.size.height - region.safeAreaInsets.top))
                .padding(.top, region.safeAreaInsets.top)
        }
        #else
        content
        #endif
    }

    func body(content: Content) -> some View {
        navigationRegion(content)
            .hanlinBridgeHost(owner.scene, settingsPlacement: .topInset)
            .onChange(of: key, initial: true) { _, _ in mountObservedRoot() }
            .onAppear { mountObservedRoot() }
            .onDisappear { _ = owner.retire(matching: key) }
            .onChange(of: visibility, initial: true) { _, value in owner.recordVisibility(value) }
            .onChange(of: source) { _, _ in owner.suspend(matching: key) }
            .task(id: contextKey) {
                let intention = contextKey
                do { try await mount().value } catch { return }
                guard !Task.isCancelled, contextKey == intention,
                      let current = owner.currentScene(matching: intention.mount) else { return }
                await current.contextChanged()
                guard !Task.isCancelled, contextKey == intention,
                      owner.currentScene(matching: intention.mount) === current else { return }
                await owner.restoreAvailability(matching: intention.mount, scene: current)
            }
    }

    private func mountObservedRoot() {
        _ = mount()
        // Refresh also for active-to-active Workspace/configuration replacement.
        // Async source tasks never write their captured phase into this witness.
        owner.recordVisibility(visibility)
    }

    private func mount() -> Task<Void, any Error> {
        let factory: HanlinBridgeHostScene.InstallationFactory?
        if let configuration { factory = { try await configuration.makeInstallation(workspace) } }
        else { factory = nil }
        return owner.mount(key: key, makeInstallation: factory)
    }
}
