import NotebookKit

/// App-level opt-in composition. Ordinary builds do not install a route or load
/// a native owner; the experimental package profile supplies the verified one.
@MainActor
public enum NotebookManagedWorkspaceIntegration {
    #if os(iOS) && NOTEBOOK_MANAGED_EXPERIMENT
    private static let coordinator = NotebookManagedWorkspaceCoordinator()
    #endif

    public static func install() {
        #if os(iOS) && NOTEBOOK_MANAGED_EXPERIMENT
        let owner = coordinator
        ManagedNotebookWorkspaceRoute.shared.install(
            content: { NotebookManagedRootView(coordinator: owner) },
            invalidate: { owner.invalidatePresentation() },
            drain: { await owner.drainPresentation() })
        #endif
    }
}

#if os(iOS) && NOTEBOOK_MANAGED_EXPERIMENT
import Foundation
import Observation
import SwiftUI
import PinkhaEngineHost

@MainActor
private final class NotebookManagedWorkspaceMount {
    let owner: PinkhaEmbeddedManagedWorkspace
    let controller: ManagedNotebookWorkspaceController
    let persistence: ManagedNotebookDraftPersistence
    var registration: UUID?
    var activation: Task<Void, Error>?
    var isRetired = false

    init(owner: PinkhaEmbeddedManagedWorkspace, controller: ManagedNotebookWorkspaceController,
         persistence: ManagedNotebookDraftPersistence) {
        self.owner = owner; self.controller = controller; self.persistence = persistence
    }
}

@MainActor @Observable
private final class NotebookManagedWorkspaceCoordinator {
    private struct RecoveryKey: Hashable {
        let accountID: String
        let spaceID: String
    }
    /// A present nil is an explicit discard/verified-success tombstone. It must
    /// override older disk data if that tombstone's local flush was interrupted.
    private struct CachedRecovery { let value: ManagedNotebookRecovery? }
    private enum CompositionFailure: Error { case staleOwner, unresolvedOwnerChange, recoveryUnavailable, incompatibleRecovery }

    private(set) var presentation: PinkhaEmbeddedAnyPresentation?
    private(set) var activeMount: NotebookManagedWorkspaceMount?
    private(set) var setupFailed = false
    private(set) var isClosing = false
    private(set) var isResolvingNavigation = false
    private(set) var isFlushingForClose = false

    @ObservationIgnored private var application: PinkhaEmbeddedAnyApplication?
    @ObservationIgnored private var runtimeDirectory: URL?
    @ObservationIgnored private var runtimeNamespace: String?
    @ObservationIgnored private var draftStore: ManagedNotebookDraftStore?
    @ObservationIgnored private var openingStore: Task<ManagedNotebookDraftStore, Error>?
    @ObservationIgnored private var recoveries: [RecoveryKey: CachedRecovery] = [:]
    @ObservationIgnored private var localRetirements: [UUID: Task<Void, Never>] = [:]
    @ObservationIgnored private var drainTask: Task<Void, Never>?
    @ObservationIgnored private var needsDrain = false

    /// The selected native configuration supplies the runtime and a private draft directory.
    /// Ordinary builds keep the app's private container
    /// and credential owner. DEBUG synthetic acceptance uses the existing
    /// --native-ui-tests / --native-ui-test-scope pair, not a second auth path.
    func prepare() async {
        if let drainTask { await drainTask.value }
        guard !Task.isCancelled else { return }
        isClosing = false
        setupFailed = false
        do {
            if presentation == nil {
                let configuration = try PinkhaEmbeddedAnyLaunchConfiguration.current()
                let application = try PinkhaEmbeddedAnyApplication(
                    dataDirectory: configuration.dataDirectory,
                    credentialService: configuration.credentialService)
                self.application = application
                runtimeDirectory = configuration.localDraftDirectory
                // The exact existing launch namespace, not an auth identifier
                // invented by the draft store. No credential value is included.
                let namespace = [configuration.dataDirectory.resolvingSymlinksInPath().standardizedFileURL.path,
                                 configuration.credentialService]
                runtimeNamespace = String(decoding: try JSONEncoder().encode(namespace), as: UTF8.self)
                presentation = PinkhaEmbeddedAnyPresentation(application: application, managedWorkspace: true)
            }
            needsDrain = true
        } catch {
            setupFailed = true
        }
    }

    private func localStore() async throws -> ManagedNotebookDraftStore {
        if let draftStore { return draftStore }
        if let openingStore { return try await openingStore.value }
        guard let runtimeDirectory, let runtimeNamespace else { throw CompositionFailure.recoveryUnavailable }
        let task = Task {
            try await ManagedNotebookDraftStore.open(runtimeDirectory: runtimeDirectory, namespace: runtimeNamespace)
        }
        openingStore = task
        do {
            let store = try await task.value
            draftStore = store
            openingStore = nil
            return store
        } catch {
            openingStore = nil
            throw error
        }
    }

    func attach(_ owner: PinkhaEmbeddedManagedWorkspace) async throws -> NotebookManagedWorkspaceMount {
        guard owner.isCurrent, !isClosing, presentation != nil else { throw CompositionFailure.staleOwner }
        let scope = ManagedNotebookDocumentClient.Scope(
            accountID: owner.scope.accountID, spaceID: owner.scope.spaceID,
            engineStartedAt: owner.scope.engineStartedAt, generation: owner.scope.generation)

        if let activeMount {
            if activeMount.controller.scope == scope,
               activeMount.controller.isSessionActive, activeMount.owner.isCurrent, !activeMount.isRetired {
                return try await finishAttachment(activeMount)
            }
            guard !activeMount.controller.isSessionActive || !activeMount.owner.isCurrent else {
                throw CompositionFailure.unresolvedOwnerChange
            }
            retire(activeMount)
        }
        await drainLocalRetirements()
        try await owner.validate()
        let store = try await localStore()
        try await owner.validate()
        try Task.checkCancellation()
        guard owner.isCurrent, !isClosing else { throw CompositionFailure.staleOwner }
        // A second wrapper may have attached while local opening suspended.
        if let activeMount {
            guard activeMount.controller.scope == scope, !activeMount.isRetired else {
                throw CompositionFailure.unresolvedOwnerChange
            }
            return try await finishAttachment(activeMount)
        }

        let persistence = ManagedNotebookDraftPersistence(operations: .init(
            claim: { try await store.claim(accountID: scope.accountID, spaceID: scope.spaceID) },
            save: { recovery, revision, claim in
                _ = try await store.save(recovery, revision: revision, claim: claim)
            },
            release: { claim in await store.release(claim) }))
        let client = try ManagedNotebookDocumentClient(scope: scope,
            validateLease: { try await owner.validate() },
            transport: { request in
                // No native mutation is forwarded before its exact user input
                // has a local durability receipt. The client still owns CAS.
                if request.method == "PATCH" { try await persistence.prepareParagraphDispatch() }
                return try await owner.request(method: request.method, path: request.path, body: request.body)
            })
        let operations = ManagedNotebookWorkspaceOperations(
            documentClient: client, displayName: owner.displayName,
            validateLease: { try await owner.validate() },
            isCurrent: { owner.isCurrent },
            list: { cursor in
                let page = try await owner.list(after: cursor)
                return .init(scope: scope,
                    documents: page.documents.map { .init(objectID: $0.id, title: $0.title) },
                    nextCursor: page.nextCursor)
            },
            pendingCreations: {
                try await owner.pendingCreations().map { item in
                    guard ["pinkha-managed-document-workflow/v1", "pinkha-managed-document-creation-v2"]
                        .contains(item.contract) else { throw CompositionFailure.incompatibleRecovery }
                    return .init(id: item.creationID, objectID: item.objectID, contract: item.contract)
                }
            },
            prepareCreation: { intent in try await persistence.prepareCreation(intent) },
            abortPreparedCreation: { intent in await persistence.abortPreparedCreation(intent) },
            create: { intent in
                let receipt = try await owner.create(creationID: intent.id, title: intent.title,
                                                     initialParagraph: intent.initialParagraph)
                return .init(scope: scope, creationID: receipt.creationID,
                    document: .init(objectID: receipt.objectID, title: intent.title),
                    firstParagraphID: receipt.firstParagraphID,
                    state: try Self.recoveryState(receipt.state.rawValue))
            },
            reconcile: { intent in
                guard let receipt = try await owner.reconcile(
                    creationID: intent.id, title: intent.title, initialParagraph: intent.initialParagraph) else {
                    return .unresolved
                }
                return .verified(.init(scope: scope, creationID: receipt.creationID,
                    document: .init(objectID: receipt.objectID, title: intent.title),
                    firstParagraphID: receipt.firstParagraphID,
                    state: try Self.recoveryState(receipt.state.rawValue)))
            },
            creationRecovery: { id in
                let result = try await owner.creationRecovery(creationID: id)
                return .init(scope: scope, creationID: result.creationID,
                    state: try Self.recoveryState(result.state.rawValue),
                    objectID: result.objectID, firstParagraphID: result.firstParagraphID)
            },
            resumeOriginalCreation: { intent in
                // The real facade rechecks its protected input fingerprint and
                // current native partial state. This never calls fresh create.
                let receipt = try await owner.resumeOriginalCreation(creationID: intent.id,
                    title: intent.title, initialParagraph: intent.initialParagraph)
                return .init(scope: scope, creationID: receipt.creationID,
                    document: .init(objectID: receipt.objectID, title: intent.title),
                    firstParagraphID: receipt.firstParagraphID,
                    state: try Self.recoveryState(receipt.state.rawValue))
            })
        let controller = ManagedNotebookWorkspaceController(operations: operations)
        let mount = NotebookManagedWorkspaceMount(owner: owner, controller: controller, persistence: persistence)
        mount.registration = try owner.register(revoke: { [weak self, weak mount] in
            guard let mount else { return }
            self?.ownerRevoked(mount)
            mount.controller.invalidateSession()
        }, drain: {
            // Strongly retain only the local file worker. Waiting on a native
            // call here would cycle through the parent's sequential drain.
            await persistence.close()
        })
        activeMount = mount
        mount.activation = Task { @MainActor [weak self, weak mount] in
            guard let self, let mount else { throw CompositionFailure.staleOwner }
            try await owner.validate()
            let diskRecovery = try await persistence.load()
            try await owner.validate()
            guard self.activeMount === mount, owner.isCurrent, !mount.isRetired,
                  !self.isClosing, controller.isSessionActive else { throw CompositionFailure.staleOwner }
            let key = RecoveryKey(accountID: scope.accountID, spaceID: scope.spaceID)
            let selected: ManagedNotebookRecovery?
            if let cached = self.recoveries[key] { selected = cached.value }
            else { selected = diskRecovery }
            if let selected, !controller.offerRecovery(selected) { throw CompositionFailure.recoveryUnavailable }
            // No suspension between the lifetime check, restoration and
            // activation. A loading mount can never write an empty tombstone.
            persistence.activate(provider: { [weak controller] in controller?.recoverySnapshot() })
            self.recoveries.removeValue(forKey: key)
        }
        return try await finishAttachment(mount)
    }

    private nonisolated static func recoveryState(_ raw: String) throws -> ManagedNotebookWorkspaceOperations.CreationRecoveryState {
        guard let state = ManagedNotebookWorkspaceOperations.CreationRecoveryState(rawValue: raw) else {
            throw CompositionFailure.incompatibleRecovery
        }
        return state
    }

    private func finishAttachment(_ mount: NotebookManagedWorkspaceMount) async throws -> NotebookManagedWorkspaceMount {
        do {
            if let activation = mount.activation { try await activation.value }
            guard activeMount === mount, !mount.isRetired, mount.owner.isCurrent,
                  mount.controller.isSessionActive, mount.persistence.isTrackingInput, !isClosing else {
                throw CompositionFailure.staleOwner
            }
            return mount
        } catch {
            retire(mount)
            await drainLocalRetirements()
            throw error
        }
    }

    private func endMount(_ mount: NotebookManagedWorkspaceMount, unregister: Bool) {
        guard !mount.isRetired else { return }
        mount.isRetired = true
        let snapshot = mount.controller.recoverySnapshot()
        if mount.persistence.isTrackingInput {
            let scope = mount.controller.scope
            recoveries[RecoveryKey(accountID: scope.accountID, spaceID: scope.spaceID)] = .init(value: snapshot)
        }
        mount.persistence.beginClosing(with: snapshot)
        mount.controller.invalidateSession()
        if unregister, let registration = mount.registration { mount.owner.unregister(registration) }
        mount.registration = nil
        if activeMount === mount { activeMount = nil }
        let id = UUID(), persistence = mount.persistence
        localRetirements[id] = Task { @MainActor in await persistence.close() }
    }

    private func ownerRevoked(_ mount: NotebookManagedWorkspaceMount) {
        // Owner revocation hides the old account synchronously. Its registered
        // drain and our local-retirement join share the same idempotent worker.
        endMount(mount, unregister: false)
    }

    private func retire(_ mount: NotebookManagedWorkspaceMount) { endMount(mount, unregister: true) }

    private func drainLocalRetirements() async {
        while !localRetirements.isEmpty {
            let pending = localRetirements
            for (id, task) in pending {
                await task.value
                localRetirements.removeValue(forKey: id)
            }
        }
    }

    private func flushBeforeLeaving(_ mount: NotebookManagedWorkspaceMount) async -> Bool {
        guard activeMount === mount, mount.owner.isCurrent, !mount.isRetired else { return false }
        isFlushingForClose = true
        defer { isFlushingForClose = false }
        let saved = await mount.persistence.flushCurrent()
        return saved && activeMount === mount && mount.owner.isCurrent && !mount.isRetired
    }

    func requestWorkspaceClose() async {
        guard !isClosing, !isResolvingNavigation, let mount = activeMount else { return }
        isResolvingNavigation = true
        defer { isResolvingNavigation = false }
        guard await mount.controller.requestLeave(), await flushBeforeLeaving(mount) else { return }
        retire(mount)
        await drainLocalRetirements()
        await mount.owner.requestClose()
    }

    func requestDismissal() async -> Bool {
        guard !isClosing, !isResolvingNavigation else { return false }
        isResolvingNavigation = true
        defer { isResolvingNavigation = false }
        if let mount = activeMount {
            guard await mount.controller.requestLeave(), await flushBeforeLeaving(mount) else { return false }
        }
        invalidatePresentation()
        await drainPresentation()
        return true
    }

    /// Unexpected removal cannot wait for a prompt or prevent owner revocation.
    /// Capture first, synchronously stop old input, then drain only local I/O.
    func invalidatePresentation() {
        isClosing = true
        if let activeMount { retire(activeMount) }
    }

    func drainPresentation() async {
        if let drainTask { await drainTask.value; return }
        guard needsDrain else { await drainLocalRetirements(); return }
        needsDrain = false
        let presentation = presentation
        let task = Task<Void, Never> { @MainActor in
            await self.drainLocalRetirements()
            if let presentation { await presentation.suspendAndWait() }
        }
        drainTask = task
        await task.value
        drainTask = nil
    }
}

@MainActor
private struct NotebookManagedRootView: View {
    @Bindable var coordinator: NotebookManagedWorkspaceCoordinator
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        Group {
            if coordinator.isClosing {
                ProgressView(String(localized: "Closing managed workspace…", bundle: .main))
            } else if let presentation = coordinator.presentation {
                PinkhaEmbeddedAnyRootView(session: presentation) { owner in
                    NotebookManagedOwnerSlot(coordinator: coordinator, owner: owner)
                        .id(owner.scope.generation)
                        .disabled(coordinator.isFlushingForClose)
                }
            } else if coordinator.setupFailed {
                ContentUnavailableView(
                    String(localized: "Managed workspace could not start", bundle: .main),
                    systemImage: "exclamationmark.triangle",
                    description: Text(String(localized: "Close this view and try opening the managed workspace again.", bundle: .main)))
            } else {
                ProgressView(String(localized: "Opening managed workspace…", bundle: .main))
            }
        }
        .safeAreaInset(edge: .top, spacing: 0) {
            HStack {
                if coordinator.activeMount != nil {
                    Button(String(localized: "Choose another Space", bundle: .main)) {
                        Task { await coordinator.requestWorkspaceClose() }
                    }
                    .accessibilityIdentifier("managed.workspace.change-space")
                }
                Spacer()
                Button(String(localized: "Close", bundle: .main)) {
                    Task { if await coordinator.requestDismissal() { dismiss() } }
                }
                .accessibilityIdentifier("managed.workspace.close")
            }
            .disabled(coordinator.isClosing || coordinator.isResolvingNavigation)
            .padding()
            .background(.bar)
        }
        .task { await coordinator.prepare() }
    }
}

@MainActor
private struct NotebookManagedOwnerSlot: View {
    let coordinator: NotebookManagedWorkspaceCoordinator
    let owner: PinkhaEmbeddedManagedWorkspace
    @State private var mount: NotebookManagedWorkspaceMount?
    @State private var failed = false
    @State private var attempt = 0

    var body: some View {
        Group {
            if let mount {
                ManagedNotebookWorkspaceView(controller: mount.controller, persistence: mount.persistence) { snapshot in
                    AnyView(NotebookManagedAssetSurface(owner: mount.owner, snapshot: snapshot))
                }
            } else if failed {
                VStack {
                    ContentUnavailableView(
                        String(localized: "Local draft recovery is unavailable", bundle: .main),
                        systemImage: "exclamationmark.triangle",
                        description: Text(String(localized: "Your stored drafts have not been removed. Try again after unlocking the device or making storage available.", bundle: .main)))
                    Button(String(localized: "Retry local draft recovery", bundle: .main)) {
                        failed = false
                        attempt += 1
                    }
                }
            } else {
                ProgressView(String(localized: "Reading local drafts…", bundle: .main))
            }
        }
        .task(id: "\(owner.scope.generation.uuidString)-\(attempt)") {
            guard !Task.isCancelled else { return }
            do {
                let candidate = try await coordinator.attach(owner)
                guard !Task.isCancelled, owner.isCurrent else { return }
                mount = candidate
                failed = false
            } catch {
                // Do not present native payloads, private identities or tokens.
                mount = nil
                failed = true
            }
        }
    }
}
#endif
