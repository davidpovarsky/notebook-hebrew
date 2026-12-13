#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation
import HanlinHostContracts
import NotebookTorahIntegration

/// Binds the original services supplied for an ACTUAL original Session to the
/// already captured native note and window. This owns no Session, engine,
/// conversation store, tool catalog, permission store, or transport.
@MainActor
final class NotebookHanlinServiceScopes {
    private struct Key: Hashable {
        let conversationID: UUID
        let sceneID: UUID
    }

    private enum Phase { case active, draining, retired }

    private let policy: NotebookHanlinApplicationPolicy
    private let currentBundleIdentifier: @MainActor () -> String?
    private weak var context: HanlinApplicationContext?
    private weak var torahHost: NotebookWorkspaceTorahHost?
    private var phase = Phase.active
    private var registrations: [Key: Registration] = [:]

    init(policy: NotebookHanlinApplicationPolicy,
         currentBundleIdentifier: @escaping @MainActor () -> String?) {
        self.policy = policy
        self.currentBundleIdentifier = currentBundleIdentifier
    }

    func bind(_ original: HanlinApplicationContext) throws {
        guard context == nil, phase == .active, registrations.isEmpty else {
            throw NotebookHanlinEmbeddingError.alreadyOwned
        }
        try policy.validateCurrentHost(bundleIdentifier: currentBundleIdentifier())
        let configuration = original.configuration
        guard configuration.appIdentifier.utf8.elementsEqual(policy.appIdentifier.utf8),
              configuration.accountIdentifier.utf8.elementsEqual(policy.accountIdentifier.utf8),
              configuration.workspaceIdentifier.utf8.elementsEqual(policy.workspaceIdentifier.utf8),
              configuration.hostServices != nil else {
            throw NotebookHanlinEmbeddingError.originalHostUnavailable
        }
        context = original
    }

    /// Native MiniApps use the same configured application owner before any
    /// conversation is displayed. This check issues no Session or source grant
    /// and does not add a native-only registration to the displayed callback.
    func requireNativeApplication(_ original: HanlinApplicationContext) throws {
        try requireApplication(admitting: true)
        guard context === original else { throw HanlinHostError.staleContext }
    }

    /// The real application root supplies its already retained source owner.
    /// Repeated mounts may bind the same owner; a different owner is not a
    /// silent replacement for sources already displayed by this application.
    func bindTorahHost(_ original: NotebookWorkspaceTorahHost) throws {
        try requireApplication(admitting: true)
        guard torahHost == nil || torahHost === original else {
            throw NotebookHanlinEmbeddingError.alreadyOwned
        }
        torahHost = original
    }

    /// The SDK calls this only after creating its genuine identity and original
    /// services. Nothing here waits for a future Session before the view mounts.
    func services(for session: HanlinHostSession,
                  original: HanlinApplicationHostServices) async throws
        -> HanlinApplicationHostServices {
        try requireApplication(admitting: true)
        let namespace = session.context.namespace
        guard namespace.app.utf8.elementsEqual(policy.appIdentifier.utf8),
              namespace.account.utf8.elementsEqual(policy.accountIdentifier.utf8),
              namespace.workspace.utf8.elementsEqual(policy.workspaceIdentifier.utf8),
              let parentConversationID = UUID(uuidString: namespace.space),
              parentConversationID.uuidString.utf8.elementsEqual(namespace.space.utf8) else {
            throw HanlinHostError.staleContext
        }

        let registration: Registration
        if let origin = try original.originalDisplayedLifetime(for: session) {
            // The ORIGINAL producer validates its actual issued Session and
            // captured weak source. Workflow targets retain their own genuine
            // conversation/scene; neither is rewritten to the displayed root.
            let key = Key(conversationID: origin.conversationID,
                          sceneID: origin.executionSceneID)
            guard origin.context === context, let owned = registrations[key],
                  owned.lifetime === origin else {
                throw HanlinHostError.staleContext
            }
            registration = owned
        } else {
            // Original legacy/Home calls have no supplied displayed origin.
            // Only their exact registered root is admitted; no same-scene
            // search or inferred parentage can authorize another target.
            let key = Key(conversationID: parentConversationID, sceneID: session.context.sceneID)
            guard let owned = registrations[key] else { throw HanlinHostError.staleContext }
            registration = owned
        }
        try registration.requireActive()
        registration.servicePreparations += 1
        defer { registration.servicePreparationFinished() }

        // The original host verifies the exact parent/child Session identity.
        // Namespace text alone never creates membership or an executable grant.
        let actual = try await original.host.context(for: session)
        guard actual == session.context else { throw HanlinHostError.staleContext }
        try registration.requireActive()

        guard let torahHost else { throw NotebookHanlinEmbeddingError.originalHostUnavailable }
        let contribution = try NotebookHanlinTorahContribution(source: registration.source,
            torahHost: torahHost, session: session) { [weak registration] in
                guard let registration else { throw HanlinHostError.staleContext }
                try registration.requireActive()
            }
        // This original API returns these SAME services and retains every
        // optional protocol, observer, capability and private origin binding.
        // A duplicate old Torah route is an explicit installation refusal.
        let services = try await original.installingToolContribution(contribution, for: session)
        try registration.requireActive()
        return services
    }

    func installation(for source: NotebookHanlinSourceScope,
                      conversationID: UUID) throws -> NotebookHanlinInstallation {
        try requireApplication(admitting: true)
        try source.validate()
        guard let context else { throw NotebookHanlinEmbeddingError.originalHostUnavailable }
        _ = try context.conversation(conversationID)
        let key = Key(conversationID: conversationID, sceneID: source.executionSceneID)
        guard registrations[key] == nil else { throw NotebookHanlinEmbeddingError.alreadyOwned }
        let registration = Registration(owner: self, key: key, source: source, context: context)
        registrations[key] = registration
        do {
            let lifetime = try HanlinConversationLifetime(context: context,
                conversationID: conversationID, executionSceneID: source.executionSceneID,
                validateFinalWriteAuthority: { try registration.requireFinalWriteAuthority() },
                validateSource: { try registration.requireActive() })
            registration.lifetime = lifetime
            return try NotebookHanlinInstallation(lifetime: lifetime,
                validateOriginalScope: { try registration.requireActive() },
                revokeOriginalScope: { registration.revoke() },
                drainOriginalScope: { try await registration.drain(lifetime) })
        } catch {
            registration.revoke()
            // Construction is synchronous and the view has not received this
            // lifetime. No original service preparation can have entered.
            if registration.servicePreparations == 0, registrations[key] === registration {
                registrations.removeValue(forKey: key)
            }
            throw error
        }
    }

    func closeAdmission() {
        if phase == .active { phase = .draining }
    }

    /// Called after the renderer's real terminal joins. A failure retains the
    /// context/registrations for recovery and never releases a different owner.
    func finishRetirement() throws {
        guard phase == .draining, registrations.isEmpty else {
            throw HanlinHostError.unresolvedWrite
        }
        phase = .retired
        context = nil
        torahHost = nil
    }

    private func requireApplication(admitting: Bool) throws {
        guard phase != .retired, !admitting || phase == .active, context != nil else {
            throw NotebookHanlinProductionError.retiredApplication
        }
        try policy.validateCurrentHost(bundleIdentifier: currentBundleIdentifier())
    }

    private func owns(_ registration: Registration) -> Bool {
        registrations[registration.key] === registration && context === registration.context
    }

    @MainActor
    private final class Registration {
        private weak var owner: NotebookHanlinServiceScopes?
        let key: Key
        let source: NotebookHanlinSourceScope
        weak var context: HanlinApplicationContext?
        weak var lifetime: HanlinConversationLifetime?
        var servicePreparations = 0
        private var preparationWaiters: [CheckedContinuation<Void, Never>] = []
        private var revoked = false

        init(owner: NotebookHanlinServiceScopes, key: Key,
             source: NotebookHanlinSourceScope, context: HanlinApplicationContext) {
            self.owner = owner
            self.key = key
            self.source = source
            self.context = context
        }

        func requireActive() throws {
            guard !revoked, lifetime?.isInvalidated != true, let owner, owner.owns(self) else {
                throw NotebookHanlinEmbeddingError.staleSource
            }
            try owner.requireApplication(admitting: true)
            try source.validate()
            guard !revoked, lifetime?.isInvalidated != true, owner.owns(self) else {
                throw NotebookHanlinEmbeddingError.staleSource
            }
        }

        func requireFinalWriteAuthority() throws {
            guard let owner, owner.owns(self), let context else {
                throw NotebookHanlinEmbeddingError.staleSource
            }
            try owner.requireApplication(admitting: false)
            _ = try context.conversation(key.conversationID)
            // This validates only this original local conversation's final
            // persistence. A retired selection grants no native note mutation.
            // Hanlin's captured original writer still checks its own permit/CAS.
        }

        func revoke() { revoked = true }

        func servicePreparationFinished() {
            precondition(servicePreparations > 0)
            servicePreparations -= 1
            if servicePreparations == 0 {
                let waiters = preparationWaiters
                preparationWaiters.removeAll()
                for waiter in waiters { waiter.resume() }
            }
        }

        func drain(_ original: HanlinConversationLifetime) async throws {
            revoke()
            // Reuse the same real, cached original barrier; do not manufacture
            // completion from a cancellation request or Session callback.
            var failure: (any Error)?
            do { try await original.invalidateAndDrain() } catch { failure = error }
            while servicePreparations > 0 {
                await withCheckedContinuation { preparationWaiters.append($0) }
            }
            if let failure { throw failure }
            guard lifetime === original, let owner, owner.owns(self) else {
                throw NotebookHanlinEmbeddingError.staleSource
            }
            owner.registrations.removeValue(forKey: key)
        }
    }
}
#endif
