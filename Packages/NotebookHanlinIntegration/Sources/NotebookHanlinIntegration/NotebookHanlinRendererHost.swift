#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation
import NotebookKit
import Observation
import OSLog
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
    let presentation: HanlinConversationPresentation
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
        self.presentation = try HanlinConversationPresentation(context: lifetime.context,
            conversationID: lifetime.conversationID)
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

    @discardableResult
    func seedDraftIfEmpty(_ text: String) throws -> Bool {
        try validate()
        return try presentation.seedDraftIfEmpty(text, for: lifetime)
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
    /// The actual displayed root supplies this same identity to the original
    /// Hanlin environment. It is neither a capture ID nor session authority.
    public let executionSceneID: UUID
    fileprivate let validateExecutionScene: @MainActor () throws -> Void

    public func validate() throws {
        try validateExecutionScene()
        try binding.validate()
        try inspector.validate()
        try validateExecutionScene()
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
    @ObservationIgnored private var sourceScenes: [UUID: UUID] = [:]
    @ObservationIgnored private var retired = Set<UUID>()
    @ObservationIgnored private var preparing: [UUID: Task<Void, Never>] = [:]
    @ObservationIgnored private var retirement: [UUID: Task<Void, any Error>] = [:]
    @ObservationIgnored private var drainFailures: [UUID: any Error] = [:]
    private var installed: [UUID: NotebookHanlinInstallation] = [:]
    private var failures = Set<UUID>()
    /// The page says only that there is no chat. The kind of the refusal goes to the log, without a note's name or text.
    @ObservationIgnored private let log = Logger(subsystem: Bundle.main.bundleIdentifier ?? "Notebook", category: "AssistantChat")

    private func note(_ error: any Error, at step: StaticString) {
        let kind = error as NSError
        log.error("Refused at \(step.description, privacy: .public): \(kind.domain, privacy: .public) \(kind.code, privacy: .public)")
    }
    /// Refused only because the assistant has no model to answer with, which its settings can change.
    private var withoutModel = Set<UUID>()
    @ObservationIgnored private var seedTasks: [UUID: Task<Void, Never>] = [:]
    @ObservationIgnored private var seedIntentIDs: [UUID: UUID] = [:]
    private var seeding = Set<UUID>()
    private var seedFailures: [UUID: NotebookHanlinPromptFailure] = [:]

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
            title: NotebookNames.assistant,
            onContextRetired: { [weak self] in _ = self?.retire($0) }) { [weak self] inspector in
                if let self {
                    OriginalConversationSurface(owner: self, binding: binding, inspector: inspector,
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
        if let originalScene = sourceScenes[id], originalScene != scope.executionSceneID {
            _ = retire(id)
            failures.insert(id)
            return
        }
        do { try validate(scope, generation: ticket) }
        catch { note(error, at: "source"); failures.insert(id); return }
        sourceScenes[id] = scope.executionSceneID
        if let existing = installed[id] {
            do { try existing.validate(); try validate(scope, generation: ticket) }
            catch { note(error, at: "return"); _ = retire(id); failures.insert(id) }
            return
        }
        if let pending = preparing[id] { await pending.value; return }
        guard attempted.insert(id).inserted, let originalFactory = factory else {
            failures.insert(id); return
        }
        for old in Set(installed.keys).union(preparing.keys)
            where old != id && sourceScenes[old] == scope.executionSceneID { _ = retire(old) }
        // Capture only this window's predecessors. A later retire(id) joins
        // this preparation, which must not await itself or another scene.
        let predecessors = retirement.filter { sourceScenes[$0.key] == scope.executionSceneID }
        let task = Task { @MainActor [weak self] in
            guard let self else { return }
            var owned: NotebookHanlinInstallation?
            do {
                // The native binding/Kit source was captured before this wait.
                // No later source, selection or history record is substituted.
                try self.validate(scope, generation: ticket)
                try await self.drainRetired(predecessors, executionSceneID: scope.executionSceneID)
                try self.validate(scope, generation: ticket)
                let candidate = try await originalFactory(scope)
                // A rejected duplicate must not revoke another original owner.
                try candidate.claim()
                owned = candidate
                guard candidate.lifetime.executionSceneID == scope.executionSceneID else {
                    throw NotebookHanlinEmbeddingError.staleSource
                }
                try self.validate(scope, generation: ticket)
                try candidate.validate()
                try self.validate(scope, generation: ticket)
                self.installed[id] = candidate
            } catch {
                if let owned {
                    do { try await owned.retire().value }
                    catch { self.drainFailures[id] = error }
                }
                self.note(error, at: "opening")
                // Nothing was made yet, so this one may be tried again once a model is chosen; other refusals stay.
                if case HanlinApplicationError.noChatModelReady = error {
                    self.withoutModel.insert(id)
                    self.attempted.remove(id)
                } else {
                    self.failures.insert(id)
                }
            }
        }
        withoutModel.remove(id)
        preparing[id] = task
        await task.value
        preparing[id] = nil
    }

    /// Admission comes only from a user's captured menu action. In particular,
    /// prepare(), appearance, and source reactivation never call this method.
    func useText(_ intention: NotebookHanlinPromptIntent,
                 source scope: NotebookHanlinSourceScope, generation ticket: UUID) {
        let id = scope.inspector.id
        guard seedTasks[id] == nil, !retired.contains(id),
              let original = installed[id] else { return }
        seedFailures[id] = nil
        seeding.insert(id)
        seedIntentIDs[id] = intention.id
        let task = Task { @MainActor [self, original] in
            defer {
                if seedIntentIDs[id] == intention.id {
                    seedIntentIDs[id] = nil
                    seedTasks[id] = nil
                    seeding.remove(id)
                }
            }
            do {
                try validate(scope, generation: ticket)
                try original.validate()
                // Reject a pre-mount click before beginning a source read.
                try original.lifetime.validateMountedSource()
                let prompt = try await intention.prompt(for: scope)
                try validate(scope, generation: ticket)
                try original.validate()
                guard installed[id] === original, seedIntentIDs[id] == intention.id else {
                    throw NotebookHanlinEmbeddingError.staleSource
                }
                // The original endpoint rechecks its actual native getter,
                // busy state, registration and lifetime immediately before set.
                guard try original.seedDraftIfEmpty(prompt) else {
                    throw NotebookHanlinPromptFailure.existingDraft
                }
            } catch is CancellationError {
                // Retirement joins this exact task; no seed is queued to replay.
            } catch {
                if generation == ticket, !retired.contains(id),
                   installed[id] === original, seedIntentIDs[id] == intention.id {
                    seedFailures[id] = (error as? NotebookHanlinPromptFailure) ?? .unavailable
                }
            }
        }
        seedTasks[id] = task
    }

    @discardableResult
    fileprivate func retire(_ id: UUID) -> Task<Void, any Error> {
        if let existing = retirement[id] { return existing }
        retired.insert(id)
        let pending = preparing[id]
        pending?.cancel()
        let seed = seedTasks.removeValue(forKey: id)
        seed?.cancel()
        seedIntentIDs[id] = nil
        seeding.remove(id)
        seedFailures[id] = nil
        let original = installed.removeValue(forKey: id)
        // Install the checked join before invoking any reentrant native revoker.
        let task = Task<Void, any Error> { [self] in
            if let seed { await seed.value }
            if let pending { await pending.value }
            if let original { try await original.retire().value }
            if let error = drainFailures[id] { throw error }
        }
        retirement[id] = task
        _ = original?.retire()
        return task
    }

    private func retireAll() {
        for id in Set(installed.keys).union(preparing.keys).union(seedTasks.keys) { _ = retire(id) }
    }

    private func drainRetired(_ predecessors: [UUID: Task<Void, any Error>]? = nil,
                              executionSceneID: UUID? = nil) async throws {
        let original = (predecessors ?? retirement).filter {
            executionSceneID == nil || sourceScenes[$0.key] == executionSceneID
        }
        var failure: (any Error)?
        for (id, task) in original {
            do { try await task.value; retirement[id] = nil }
            catch { failure = failure ?? error }
        }
        if let failure { throw failure }
        // Failed preparation can retain a real drain error after its task
        // leaves preparing. Keep it sticky for this scene and all global joins.
        for (id, failure) in drainFailures
            where executionSceneID == nil || sourceScenes[id] == executionSceneID {
            throw failure
        }
    }

    @MainActor
    private struct OriginalConversationSurface: View {
        let owner: NotebookHanlinRendererHost
        let binding: NotebookWorkspaceEditBinding
        let inspector: TorahInspectorAIContext
        let generation: UUID
        @Environment(\.notebookHanlinExecutionSceneID) private var executionSceneID

        private struct SourceIdentity: Hashable {
            let inspectorID: UUID
            let executionSceneID: UUID?
        }

        var body: some View {
            Group {
                if let executionSceneID {
                    if let installation = owner.installed[inspector.id] {
                        if installation.lifetime.executionSceneID == executionSceneID {
                            if let conversation = try? HanlinConversationView(
                                lifetime: installation.lifetime, presentation: installation.presentation) {
                                VStack(spacing: 0) {
                                    NotebookHanlinPromptControls(
                                        hasNoteSelection: !binding.selection.selectedText
                                            .trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
                                        isPreparing: owner.seeding.contains(inspector.id),
                                        canUse: installation.lifetime.isBound &&
                                            !installation.lifetime.isInvalidated &&
                                            !installation.presentation.isRunning,
                                        failure: owner.seedFailures[inspector.id],
                                        use: { intention in
                                            owner.useText(intention, source: sourceScope(executionSceneID),
                                                generation: generation)
                                        },
                                        dismissFailure: { owner.seedFailures[inspector.id] = nil })
                                    conversation
                                }
                                .hanlinAIExecutionScene(executionSceneID)
                            } else { OriginalConversationUnavailable() }
                        } else { OriginalConversationUnavailable() }
                    } else if owner.failures.contains(inspector.id) {
                        OriginalConversationUnavailable()
                    } else if owner.withoutModel.contains(inspector.id) {
                        ConversationNeedsModel {
                            Task { await owner.prepare(sourceScope(executionSceneID), generation: generation) }
                        }
                    } else { ProgressView() }
                } else { OriginalConversationUnavailable() }
            }
            .task(id: SourceIdentity(inspectorID: inspector.id, executionSceneID: executionSceneID)) {
                guard let executionSceneID else { return }
                await owner.prepare(sourceScope(executionSceneID), generation: generation)
            }
            .onChange(of: executionSceneID) { previous, current in
                // A different root cannot adopt this context or a pending
                // supplier. This is identity replacement, not disappearance.
                if previous != nil, previous != current { _ = owner.retire(inspector.id) }
            }
            // Kit's terminal onContextRetired callback and actual factory/source
            // retirement own this boundary. Child sheets may disappear transiently.
        }

        private func sourceScope(_ executionSceneID: UUID) -> NotebookHanlinSourceScope {
            .init(binding: binding, inspector: inspector,
                executionSceneID: executionSceneID,
                validateExecutionScene: { [weak owner, inspectorID = inspector.id, generation] in
                    try Task.checkCancellation()
                    guard let owner, owner.generation == generation, owner.factory != nil,
                          !owner.retired.contains(inspectorID), !owner.failures.contains(inspectorID),
                          owner.sourceScenes[inspectorID].map({ $0 == executionSceneID }) ?? true
                    else { throw NotebookHanlinEmbeddingError.staleSource }
                })
        }
    }
}

/// Without a provider, and where Apple's own model is not on, no model can answer. The general refusal said nothing of
/// it. The page is the system's, and the button opens the assistant's original settings.
@MainActor
private struct ConversationNeedsModel: View {
    let tryAgain: () -> Void
    @State private var showsSettings = false

    var body: some View {
        ContentUnavailableView {
            Label(NotebookNames.assistant, systemImage: "bubble.left")
        } description: {
            Text(String(localized: "\(NotebookNames.assistant) has no model to answer with yet. Choose a provider in its settings.", bundle: .module))
        } actions: {
            Button(String(localized: "\(NotebookNames.assistant) Settings", bundle: .module)) { showsSettings = true }
                .accessibilityIdentifier("notebook-assistant-needs-model-settings")
        }
        .sheet(isPresented: $showsSettings, onDismiss: tryAgain) { NotebookHanlinApplication.shared.settingsPage }
    }
}

@MainActor
private struct OriginalConversationUnavailable: View {
    var body: some View {
        ContentUnavailableView(NotebookNames.assistant, systemImage: "bubble.left",
            description: Text(String(localized: "This original conversation is not available for the current note and source.", bundle: .module)))
    }
}
#endif
