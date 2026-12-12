#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation
import NotebookKit
import Observation
import SwiftUI
import TorahInspectorUI

public enum NotebookHanlinEmbeddingError: Error, Sendable {
    case originalHostUnavailable
    case staleSource
    case alreadyOwned
}

/// One existing ORIGINAL conversation, its producer-supplied displayed lifetime,
/// and the actual host-services scope. The factory supplies all three; this
/// adapter creates no principal, directory, context, conversation or runtime.
@MainActor
public final class NotebookHanlinInstallation {
    public let lifetime: HanlinConversationLifetime
    public var context: HanlinApplicationContext { lifetime.context }
    public var conversationID: UUID { lifetime.conversationID }

    // A handle may be claimed once, including before its original ChatView
    // mounts. Weak entries neither retain a conversation nor grant authority.
    private final class Claim {
        weak var lifetime: HanlinConversationLifetime?
        init(_ lifetime: HanlinConversationLifetime) { self.lifetime = lifetime }
    }
    private static var claims: [ObjectIdentifier: Claim] = [:]

    private let validateOriginalScope: @MainActor () throws -> Void
    private let revokeOriginalScope: @MainActor () -> Void
    private let drainOriginalScope: @MainActor () async throws -> Void
    private var claimed = false
    private var retired = false
    private var retirement: Task<Void, any Error>?

    /// The supplied revoker closes new service admission. Any captured writer
    /// still requires its genuine canonical authority during the lifetime's
    /// final flush; the service drain runs afterward. If that authority is
    /// actually withdrawn, its original failure must be retained, not bypassed.
    public init(lifetime: HanlinConversationLifetime,
                validateOriginalScope: @escaping @MainActor () throws -> Void,
                revokeOriginalScope: @escaping @MainActor () -> Void,
                drainOriginalScope: @escaping @MainActor () async throws -> Void) throws {
        guard lifetime.context.configuration.hostServices != nil else {
            throw NotebookHanlinEmbeddingError.originalHostUnavailable
        }
        _ = try lifetime.context.conversation(lifetime.conversationID)
        self.lifetime = lifetime
        self.validateOriginalScope = validateOriginalScope
        self.revokeOriginalScope = revokeOriginalScope
        self.drainOriginalScope = drainOriginalScope
    }

    func claim() throws {
        guard !claimed, !retired, !lifetime.isBound, !lifetime.isInvalidated else {
            throw NotebookHanlinEmbeddingError.alreadyOwned
        }
        Self.claims = Self.claims.filter { $0.value.lifetime != nil }
        let identity = ObjectIdentifier(lifetime)
        guard Self.claims[identity]?.lifetime == nil else {
            throw NotebookHanlinEmbeddingError.alreadyOwned
        }
        // No supplied callback runs between the identity check and claim.
        Self.claims[identity] = Claim(lifetime)
        claimed = true
    }

    func validate() throws {
        guard claimed, !retired else { throw NotebookHanlinEmbeddingError.staleSource }
        try validateOriginalScope()
        try lifetime.validateSource()
        guard !retired else { throw NotebookHanlinEmbeddingError.staleSource }
        _ = try context.conversation(conversationID)
    }

    /// Revoke the same displayed owner and host services synchronously, then
    /// join both original barriers even when one fails. A transient view
    /// disappearance is not terminal retirement or a persistence receipt.
    @discardableResult
    func retire() -> Task<Void, any Error> {
        if let retirement { return retirement }
        retired = true
        let lifetime = lifetime
        let drain = drainOriginalScope
        let task = Task { @MainActor in
            var failure: (any Error)?
            do { try await lifetime.invalidateAndDrain() } catch { failure = error }
            do { try await drain() } catch { failure = failure ?? error }
            if let failure { throw failure }
        }
        // Cache the join before either original revoker can reenter.
        retirement = task
        lifetime.invalidate()
        revokeOriginalScope()
        return task
    }
}

/// This scope is data plus existing validators, not a grant. The original
/// factory must retain and check it around its own asynchronous host operations.
@MainActor
public struct NotebookHanlinSourceScope {
    public let binding: NotebookWorkspaceEditBinding
    public let inspector: TorahInspectorAIContext

    public func validate() throws {
        try binding.validate()
        try inspector.validate()
    }
}

/// Consumer lifecycle only. Rendering, tools, model execution and persistence
/// remain in the original Hanlin application/context and native host factory.
@MainActor @Observable
public final class NotebookHanlinRendererHost {
    public typealias InstallationFactory = @MainActor (NotebookHanlinSourceScope) async throws -> NotebookHanlinInstallation
    public static let shared = NotebookHanlinRendererHost()

    private var factory: InstallationFactory?
    private var generation = UUID()
    @ObservationIgnored private var attempted = Set<UUID>()
    @ObservationIgnored private var retired = Set<UUID>()
    @ObservationIgnored private var preparing: [UUID: Task<Void, Never>] = [:]
    @ObservationIgnored private var retirement: [UUID: Task<Void, any Error>] = [:]
    @ObservationIgnored private var drainFailures: [UUID: any Error] = [:]
    private var installed: [UUID: NotebookHanlinInstallation] = [:]
    private var failures = Set<UUID>()

    public init() {}

    /// Called only by the existing canonical identity/session owner. Replacing
    /// it waits for the actual old native and persistence barriers; failure
    /// leaves the factory unavailable and prevents a replacement.
    public func install(_ factory: InstallationFactory?) async throws {
        self.factory = nil
        generation = UUID()
        let ticket = generation
        retireAll()
        try await drainRetired()
        try Task.checkCancellation()
        guard ticket == generation else { throw NotebookHanlinEmbeddingError.staleSource }
        self.factory = factory
    }

    public func retireAndDrain() async throws {
        factory = nil
        generation = UUID()
        retireAll()
        try await drainRetired()
    }

    public func capability(for binding: NotebookWorkspaceEditBinding) -> TorahInspectorAICapability? {
        guard factory != nil, (try? binding.validate()) != nil else { return nil }
        let ticket = generation
        return TorahInspectorAICapability(id: "notebook-original-hanlin-" + ticket.uuidString + "-" + binding.selection.id.uuidString,
            onContextRetired: { [weak self] in _ = self?.retire($0) }) { [weak self] inspector in
                if let self {
                    OriginalConversationSurface(owner: self, scope: .init(binding: binding, inspector: inspector),
                        generation: ticket)
                } else {
                    OriginalConversationUnavailable()
                }
            }
    }

    private func validate(_ scope: NotebookHanlinSourceScope, generation ticket: UUID) throws {
        try Task.checkCancellation()
        guard generation == ticket, factory != nil, !retired.contains(scope.inspector.id) else {
            throw NotebookHanlinEmbeddingError.staleSource
        }
        try scope.validate()
        guard generation == ticket, !retired.contains(scope.inspector.id) else {
            throw NotebookHanlinEmbeddingError.staleSource
        }
    }

    fileprivate func prepare(_ scope: NotebookHanlinSourceScope, generation ticket: UUID) async {
        let id = scope.inspector.id
        do { try validate(scope, generation: ticket) }
        catch { failures.insert(id); return }
        if let existing = installed[id] {
            do { try existing.validate(); try validate(scope, generation: ticket) }
            catch { _ = retire(id); failures.insert(id) }
            return
        }
        if let pending = preparing[id] { await pending.value; return }
        guard attempted.insert(id).inserted, let originalFactory = factory else {
            failures.insert(id); return
        }
        for old in Set(installed.keys).union(preparing.keys) where old != id { _ = retire(old) }
        // Capture only predecessors. A later retire(id) joins this preparation;
        // this preparation must never wait for that same retirement task.
        let predecessors = retirement
        let task = Task { @MainActor [weak self] in
            guard let self else { return }
            var owned: NotebookHanlinInstallation?
            do {
                // The native binding/Kit source was captured before this wait.
                // No later source, selection or history record is substituted.
                try self.validate(scope, generation: ticket)
                try await self.drainRetired(predecessors)
                try self.validate(scope, generation: ticket)
                let candidate = try await originalFactory(scope)
                // A rejected duplicate must not revoke another original owner.
                try candidate.claim()
                owned = candidate
                try self.validate(scope, generation: ticket)
                try candidate.validate()
                try self.validate(scope, generation: ticket)
                self.installed[id] = candidate
            } catch {
                if let owned {
                    do { try await owned.retire().value }
                    catch { self.drainFailures[id] = error }
                }
                self.failures.insert(id)
            }
        }
        preparing[id] = task
        await task.value
        preparing[id] = nil
    }

    @discardableResult
    fileprivate func retire(_ id: UUID) -> Task<Void, any Error> {
        if let existing = retirement[id] { return existing }
        retired.insert(id)
        let pending = preparing[id]
        pending?.cancel()
        let original = installed.removeValue(forKey: id)
        // Install the checked join before invoking any reentrant native revoker.
        let task = Task<Void, any Error> { [self] in
            if let pending { await pending.value }
            if let original { try await original.retire().value }
            if let error = drainFailures[id] { throw error }
        }
        retirement[id] = task
        _ = original?.retire()
        return task
    }

    private func retireAll() {
        for id in Set(installed.keys).union(preparing.keys) { _ = retire(id) }
    }

    private func drainRetired(_ predecessors: [UUID: Task<Void, any Error>]? = nil) async throws {
        let original = predecessors ?? retirement
        var failure: (any Error)?
        for (id, task) in original {
            do { try await task.value; retirement[id] = nil }
            catch { failure = failure ?? error }
        }
        if let failure { throw failure }
        if let failure = drainFailures.values.first { throw failure }
    }

    @MainActor
    private struct OriginalConversationSurface: View {
        let owner: NotebookHanlinRendererHost
        let scope: NotebookHanlinSourceScope
        let generation: UUID

        var body: some View {
            Group {
                if let installation = owner.installed[scope.inspector.id] {
                    HanlinConversationView(lifetime: installation.lifetime)
                } else if owner.failures.contains(scope.inspector.id) {
                    OriginalConversationUnavailable()
                } else { ProgressView() }
            }
            .task(id: scope.inspector.id) { await owner.prepare(scope, generation: generation) }
            // Kit's terminal onContextRetired callback and actual factory/source
            // retirement own this boundary. Child sheets may disappear transiently.
        }
    }
}

@MainActor
private struct OriginalConversationUnavailable: View {
    var body: some View {
        ContentUnavailableView(String(localized: "Hanlin AI", bundle: .module), systemImage: "bubble.left",
            description: Text(String(localized: "This original conversation is not available for the current note and source.", bundle: .module)))
    }
}
#endif
