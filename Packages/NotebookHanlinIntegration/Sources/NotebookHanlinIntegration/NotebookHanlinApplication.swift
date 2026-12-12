import Foundation
import NotebookKit
import NotebookTorahIntegration
import Observation
import SwiftUI
#if canImport(AI_Hanlin)
import AI_Hanlin
#endif

/// The application's one retained original Hanlin context. Every Notebook
/// window, settings sheet and displayed conversation uses this same owner.
/// Native NoteDocument remains the authority for note contents and saving.
@MainActor @Observable
public final class NotebookHanlinApplication {
    public static let shared = NotebookHanlinApplication()

    #if canImport(AI_Hanlin)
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

    /// Settings remain available without an open note. Model/provider editors,
    /// credentials and persistence are the original SDK's existing surfaces.
    public var settingsContributions: [NotebookSettingsContribution] {
        #if canImport(AI_Hanlin)
        return [.init(id: "notebook.hanlin.settings",
            title: String(localized: "Hanlin AI", bundle: .module), systemImage: "sparkles") {
                [self] dismiss in
                if let context, phase != .unavailable, phase != .failed,
                   phase != .retiring, phase != .retired {
                    HanlinSettingsView(context: context, onDone: { dismiss() })
                        .task { await activate() }
                } else {
                    ContentUnavailableView(
                        String(localized: "Hanlin AI", bundle: .module), systemImage: "bubble.left",
                        description: Text(String(localized: "Hanlin AI could not be opened.", bundle: .module)))
                }
            }]
        #else
        return []
        #endif
    }

    public func workspaceExtension(torahHost: NotebookWorkspaceTorahHost) -> NotebookWorkspaceExtension {
        NotebookHanlinWorkspace.workspaceExtension(torahHost: torahHost)
            .decoratingRoot { [self] content, _ in
                content.task { await activate(torahHost: torahHost) }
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
