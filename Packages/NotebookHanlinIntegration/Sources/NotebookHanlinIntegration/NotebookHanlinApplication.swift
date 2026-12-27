import Foundation
import NotebookKit
import NotebookTorahIntegration
import Observation
import SwiftUI
#if canImport(AI_Hanlin)
import AI_Hanlin
#if canImport(UIKit)
import HanlinMiniAppCore
import HanlinMiniAppsUI
import Combine
#endif
#endif

/// The application's one retained original Hanlin context. Every Notebook
/// window, settings sheet and displayed conversation uses this same owner.
/// Native NoteDocument remains the authority for note contents and saving.
@MainActor @Observable
public final class NotebookHanlinApplication {
    public static let shared = NotebookHanlinApplication()

    #if canImport(AI_Hanlin)
    #if os(iOS)
    @ObservationIgnored private let noteConnection = NotebookExternalConnection()
    #endif
    private enum Phase { case unavailable, ready, starting, active, failed, retiring, retired }
    private var phase = Phase.unavailable
    private var startupErrorDescription: String?
    @ObservationIgnored private var context: HanlinApplicationContext?
    @ObservationIgnored private var scopes: NotebookHanlinServiceScopes?
    @ObservationIgnored private var startup: Task<Void, Never>?
    @ObservationIgnored private var retirement: Task<Void, any Error>?
    @ObservationIgnored private var attemptedFactoryInstallation = false
    #endif

    private init() {
        #if canImport(AI_Hanlin)
        // Before the first of its screens: its sentences take the names from here.
        // This is its only host name; the app's own is given by NotebookBridgeRootOwner, where it is needed.
        HanlinAssistantName.host = NotebookNames.assistant
        do {
            let policy = try NotebookHanlinApplicationPolicy(bundleIdentifier: Bundle.main.bundleIdentifier)
            let scopes = NotebookHanlinServiceScopes(policy: policy,
                currentBundleIdentifier: { Bundle.main.bundleIdentifier })
            let context = try HanlinApplicationContext(configuration: policy.configuration {
                session, original in
                try await scopes.services(for: session, original: original)
            })
            try scopes.bind(context)
            self.context = context
            self.scopes = scopes
            phase = .ready
        } catch {
            startupErrorDescription = error.localizedDescription
            phase = .unavailable
        }
        #endif
    }

    #if canImport(AI_Hanlin)
    /// The assistant's own settings, for a screen of ours that has to send someone there.
    @ViewBuilder var settingsPage: some View {
        if let context { NotebookHanlinSettingsPage(context: context) }
    }
    #endif

    /// Settings remain available without an open note. Model/provider editors,
    /// credentials and persistence are the original SDK's existing surfaces.
    public var settingsContributions: [NotebookSettingsContribution] {
        #if canImport(AI_Hanlin)
        return [.init(id: "notebook.hanlin.settings",
            title: NotebookNames.assistant, systemImage: "sparkles") {
                [self] dismiss in
                if let context, phase != .unavailable, phase != .failed,
                   phase != .retiring, phase != .retired {
                    HanlinSettingsView(context: context, onDone: { dismiss() })
                        .task { await self.activate() }
                } else {
                    ContentUnavailableView(
                        NotebookNames.assistant, systemImage: "bubble.left",
                        description: Text(String(localized: "\(NotebookNames.assistant) could not be opened.", bundle: .module)))
                }
            }]
        #else
        return []
        #endif
    }

    /// Observable in NotebookApp's existing editorExtensions. The native root
    /// already suspends on source changes and drains a replaced configuration.
    private var externalBridge: NotebookHanlinBridgeConfiguration?
    // Local callback fence only. Never sent to Account or used as a session ID.
    public private(set) var bridgeRegistrationRevision = UUID()

    /// The owner revokes the old authority before replacing its installation
    /// factory. A delayed callback cannot overwrite another account's mount.
    public func replaceExternalBridge(_ next: NotebookHanlinBridgeConfiguration?,
                                      replacing expectedRevision: UUID) throws {
        #if canImport(AI_Hanlin)
        let active = phase == .active && context != nil && scopes != nil
        #else
        let active = false
        #endif
        try NotebookBridgeRegistration.checkReplacement(
            revision: bridgeRegistrationRevision, expected: expectedRevision,
            current: externalBridge?.generation, next: next?.generation,
            bundleIdentifier: Bundle.main.bundleIdentifier, active: active)
        bridgeRegistrationRevision = UUID()
        externalBridge = next
        #if os(iOS) && canImport(AI_Hanlin)
        // A supplied bridge configuration owns the mount exclusively.
        if next != nil { noteConnection.stop() }
        else if active { noteConnection.start() }
        #endif
    }

    public func workspaceExtension(torahHost: NotebookWorkspaceTorahHost) -> NotebookWorkspaceExtension {
        NotebookHanlinWorkspace.workspaceExtension(torahHost: torahHost, bridgeConfiguration: externalBridge)
            .decoratingRoot { [self] content, _ in
                content.task { await self.activate(torahHost: torahHost) }
            }
    }

    private func activate(torahHost: NotebookWorkspaceTorahHost) async {
        #if canImport(AI_Hanlin)
        guard let scopes else { return }
        do { try scopes.bindTorahHost(torahHost) }
        catch {
            // A different root must not retarget a live source. Its services
            // remain unavailable; an existing valid root is not retired here.
            startupErrorDescription = error.localizedDescription
            return
        }
        #endif
        await activate()
    }

    #if canImport(AI_Hanlin) && canImport(UIKit)
    @ObservationIgnored private let miniAppsBrowser = PassthroughSubject<NotebookMiniAppsBrowserRequest, Never>()

    /// Use the original launcher, with no document filter or insertion callback. With the words selected in a note, it
    /// shows the apps that open with a text and gives them to the one chosen.
    func launchableMiniAppsLibrary(text: String? = nil) async throws -> AnyView {
        // HanlinMiniAppsApp/MiniAppsLibrary.swift aliases this exact card grid.
        // Its own provider presents tools in-process. Only the note insertion
        // sheet below uses the filtered, selection-oriented library.
        let original = try requireNativeMiniAppsContext()
        await original.prepareApplication()
        guard try requireNativeMiniAppsContext() === original else {
            throw NotebookHanlinProductionError.retiredApplication
        }
        return AnyView(NotebookMiniAppsGrid(text: text).hanlinApplicationContext(original))
    }

    public var miniAppsBrowserExtension: NotebookWorkspaceExtension {
        NotebookWorkspaceExtension(
            title: String(localized: "Mini Apps", bundle: .module),
            systemImage: "square.grid.2x2",
            onScopedInvoke: { [weak self] selection, workspace, scope in
                // Browsing never retains document access or passes text to a tool. Only Add-Ons on selected text and
                // in the writing bar does, with a copy of the words (`openingText`).
                if case .success(let binding) = selection { binding.invalidate() }
                guard scope.containsEditor(in: workspace) else { return }
                self?.miniAppsBrowser.send(.init(scope: scope, text: nil))
            }
        ) { content, workspace, scope in
            NotebookMiniAppsBrowserRoot(content: content, scope: scope, workspace: workspace,
                requests: self.miniAppsBrowser, makeLibrary: self.launchableMiniAppsLibrary)
        }
        .openingText { [weak self] text, _, scope in
            self?.miniAppsBrowser.send(.init(scope: scope, text: text))
        }
    }

    /// Acquires the original configured services without creating a conversation
    /// or borrowing a displayed AI Session. The native document owns a returned
    /// mounted instance, including its original input drain and outer save.
    /// Request fresh services for each acquisition. An issued value keeps the
    /// SDK's registered-context checks; it is not rewritten to expire merely
    /// because Notebook later retains a terminal context for recovery.
    public func nativeMiniAppsServices() throws -> HanlinMiniAppsServices {
        try requireNativeMiniAppsContext().miniAppsServices()
    }

    /// Uses the original library, transfer screen and live transfer lock. The
    /// native host supplies its actual selection/insertion operation; the SDK
    /// library retains that operation's busy state and error presentation.
    public func nativeMiniAppsLibrary(
        catalogFilter: @escaping @MainActor (HanlinMiniAppCatalogItem) -> Bool = { _ in true },
        onBack: (@MainActor () -> Void)? = nil,
        onSelect: @escaping @MainActor (HanlinMiniAppCatalogItem) async throws -> Void
    ) throws -> AnyView {
        let original = try requireNativeMiniAppsContext()
        let services = try original.miniAppsServices()
        // Presentation support only: this projects the same original catalog
        // and forwards every operation to its unchanged original service.
        let supported = HanlinMiniAppsServices(catalog: {
            let items = try await services.catalog()
            return items.filter { catalogFilter($0) }
        }, launch: services.launch, packageManagement: services.packageManagement,
           openInstance: services.openInstance)
        let navigation = onBack.map { HanlinMiniAppsNavigationControl.back(action: $0) }
        return AnyView(HanlinMiniAppsLibrary(services: supported, navigationControl: navigation, onSelect: { [weak self, weak original] item in
            guard let self, let original else {
                throw NotebookHanlinProductionError.retiredApplication
            }
            guard catalogFilter(item) else {
                throw NativeMiniAppsSelectionError.unsupportedItem
            }
            guard try self.requireNativeMiniAppsContext() === original else {
                throw NotebookHanlinProductionError.retiredApplication
            }
            // The supplied native operation owns its source checks and any
            // applied effect. A late UI check must not relabel that effect.
            try await onSelect(item)
        }))
    }

    private enum NativeMiniAppsSelectionError: LocalizedError, Sendable {
        case unsupportedItem
        nonisolated var errorDescription: String? {
            String(localized: "This app cannot be inserted into the current note.", bundle: .module)
        }
    }

    private func requireNativeMiniAppsContext() throws -> HanlinApplicationContext {
        try Task.checkCancellation()
        guard phase == .ready || phase == .starting || phase == .active,
              let context, let scopes else {
            throw NotebookHanlinProductionError.retiredApplication
        }
        // Original Context.init already installed this process configuration and
        // registered this container. Native acquisition does not wait for an AI
        // conversation, provider readiness, or the displayed-services callback.
        try scopes.requireNativeApplication(context)
        return context
    }
    #endif

    /// A transient window/sheet disappearance does not cancel the shared
    /// application preparation or retire another window's conversation.
    func activate() async {
        #if canImport(AI_Hanlin)
        if let startup { await startup.value; return }
        guard phase == .ready, let context else { return }
        phase = .starting
        let task = Task { @MainActor [self] in
            await context.prepareApplication()
            do {
                try Task.checkCancellation()
                guard phase == .starting else { throw NotebookHanlinProductionError.retiredApplication }
                attemptedFactoryInstallation = true
                try await NotebookHanlinRendererHost.shared.install { [weak self] source in
                    guard let self else { throw NotebookHanlinProductionError.retiredApplication }
                    return try await self.makeInstallation(for: source)
                }
                try Task.checkCancellation()
                guard phase == .starting else { throw NotebookHanlinProductionError.retiredApplication }
                phase = .active
                #if os(iOS)
                if externalBridge == nil { noteConnection.start() }
                #endif
            } catch {
                if phase != .retiring, phase != .retired {
                    startupErrorDescription = error.localizedDescription
                    phase = .failed
                }
            }
        }
        startup = task
        await task.value
        #endif
    }

    #if canImport(AI_Hanlin)
    private func makeInstallation(for source: NotebookHanlinSourceScope) async throws -> NotebookHanlinInstallation {
        try source.validate()
        // install publishes the renderer factory before this owner's awaiting
        // continuation resumes. A view arriving in that narrow interval joins
        // the actual startup task; it is not rejected as a retired application.
        if phase == .starting, let startup { await startup.value }
        try source.validate()
        guard phase == .active, let context, let scopes else {
            throw NotebookHanlinProductionError.retiredApplication
        }
        try source.validate()
        let conversationID = try NotebookHanlinConversationAssociation.resolve(
            in: context, source: source)
        try source.validate()
        guard phase == .active else { throw NotebookHanlinProductionError.retiredApplication }
        return try scopes.installation(for: source, conversationID: conversationID)
    }

    /// Only a terminal application/identity owner uses this boundary. It keeps
    /// a failed original drain and the retained context available for recovery.
    /// Ordinary note changes are handled by each displayed source's own lifetime.
    func retireAndDrain() async throws {
        if let retirement { try await retirement.value; return }
        phase = .retiring
        #if os(iOS)
        noteConnection.stop()
        #endif
        bridgeRegistrationRevision = UUID()
        externalBridge = nil
        scopes?.closeAdmission()
        startup?.cancel()
        let task = Task { @MainActor [self] in
            if let startup { await startup.value }
            if attemptedFactoryInstallation {
                try await NotebookHanlinRendererHost.shared.retireAndDrain()
            }
            try scopes?.finishRetirement()
            phase = .retired
        }
        retirement = task
        try await task.value
    }
    #endif
}

#if canImport(AI_Hanlin)
@MainActor
private struct NotebookHanlinSettingsPage: View {
    let context: HanlinApplicationContext
    @Environment(\.dismiss) private var dismiss

    var body: some View { HanlinSettingsView(context: context, onDone: { dismiss() }) }
}
#endif

#if canImport(AI_Hanlin) && canImport(UIKit)
/// The library asked for in one window, with the words selected there or none.
struct NotebookMiniAppsBrowserRequest {
    let scope: NotebookWorkspacePresentationScope
    let text: String?
}

@MainActor
private struct NotebookMiniAppsGrid: View {
    let text: String?
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        HanlinMiniAppsCatalogView(navigationControl: .close(action: { dismiss() }), inputText: text,
                                  showsManagement: false)
    }
}

/// The add-ons over the note, never a full screen. A form's size, not the page's of `DocumentScreen` and `FileRows`:
/// on an iPad held upright a page fills the window's width.
struct NotebookMiniAppsLibrary: Identifiable {
    let id = UUID()
    let view: AnyView
}

extension View {
    func notebookMiniAppsSheet(_ library: Binding<NotebookMiniAppsLibrary?>) -> some View {
        sheet(item: library) { $0.view.presentationSizing(.form) }
    }
}

@MainActor
private struct NotebookMiniAppsBrowserRoot: View {
    let content: AnyView
    let scope: NotebookWorkspacePresentationScope
    let workspace: Workspace
    let requests: PassthroughSubject<NotebookMiniAppsBrowserRequest, Never>
    let makeLibrary: @MainActor (String?) async throws -> AnyView
    @State private var request: UUID?
    @State private var text: String?
    @State private var library: NotebookMiniAppsLibrary?
    @State private var showsError = false

    var body: some View {
        content
            .onReceive(requests) { asked in
                guard asked.scope === scope, request == nil, library == nil, !showsError else { return }
                text = asked.text
                request = UUID()
            }
            .task(id: request) {
                guard let current = request else { return }
                defer { if request == current { request = nil } }
                do {
                    let view = try await makeLibrary(text)
                    try Task.checkCancellation()
                    guard request == current, scope.containsEditor(in: workspace) else { return }
                    library = NotebookMiniAppsLibrary(view: view)
                } catch is CancellationError {
                    return
                } catch {
                    if !Task.isCancelled && request == current { showsError = true }
                }
            }
            .notebookMiniAppsSheet($library)
            .alert(String(localized: "Mini Apps Unavailable", bundle: .module), isPresented: $showsError) {
                Button(String(localized: "OK", bundle: .module), role: .cancel) {}
            }
    }
}
#endif
