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
    var registration: UUID?

    init(owner: PinkhaEmbeddedManagedWorkspace, controller: ManagedNotebookWorkspaceController) {
        self.owner = owner
        self.controller = controller
    }
}

@MainActor @Observable
private final class NotebookManagedWorkspaceCoordinator {
    private struct RecoveryKey: Hashable {
        let accountID: String
        let spaceID: String
    }
    private enum CompositionFailure: Error { case staleOwner, unresolvedOwnerChange }

    private(set) var presentation: PinkhaEmbeddedAnyPresentation?
    private(set) var activeMount: NotebookManagedWorkspaceMount?
    private(set) var setupFailed = false
    private(set) var isClosing = false
    private(set) var isResolvingNavigation = false

    @ObservationIgnored private var application: PinkhaEmbeddedAnyApplication?
    @ObservationIgnored private var recoveries: [RecoveryKey: ManagedNotebookWorkspaceController.Recovery] = [:]
    @ObservationIgnored private var drainTask: Task<Void, Never>?
    @ObservationIgnored private var needsDrain = false

    /// The unchanged native configuration selects this app's private container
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
                presentation = PinkhaEmbeddedAnyPresentation(application: application, managedWorkspace: true)
            }
            needsDrain = true
        } catch {
            setupFailed = true
        }
    }

    func attach(_ owner: PinkhaEmbeddedManagedWorkspace) throws -> NotebookManagedWorkspaceMount {
        guard owner.isCurrent, !isClosing, presentation != nil else { throw CompositionFailure.staleOwner }
        let scope = ManagedNotebookDocumentClient.Scope(
            accountID: owner.scope.accountID, spaceID: owner.scope.spaceID,
            engineStartedAt: owner.scope.engineStartedAt, generation: owner.scope.generation)

        if let activeMount {
            // Facade wrappers can be recreated by View evaluation. Authority
            // still comes from the actual current native owner on every call.
            if activeMount.controller.scope == scope,
               activeMount.controller.isSessionActive, activeMount.owner.isCurrent {
                return activeMount
            }
            guard !activeMount.controller.isSessionActive || !activeMount.owner.isCurrent else {
                throw CompositionFailure.unresolvedOwnerChange
            }
            retire(activeMount)
        }

        let client = try ManagedNotebookDocumentClient(scope: scope,
            validateLease: { try await owner.validate() },
            transport: { request in
                try await owner.request(method: request.method, path: request.path, body: request.body)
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
                try await owner.pendingCreations().map { .init(id: $0.creationID, objectID: $0.objectID) }
            },
            create: { intent in
                let receipt = try await owner.create(creationID: intent.id, title: intent.title,
                                                     initialParagraph: intent.initialParagraph)
                // The original title is a display projection. Opening the
                // actual object below re-reads its current native metadata.
                return .init(scope: scope, creationID: receipt.creationID,
                    document: .init(objectID: receipt.objectID, title: intent.title),
                    firstParagraphID: receipt.firstParagraphID)
            },
            reconcile: { intent in
                guard let receipt = try await owner.reconcile(
                    creationID: intent.id, title: intent.title, initialParagraph: intent.initialParagraph) else {
                    return .unresolved
                }
                return .verified(.init(scope: scope, creationID: receipt.creationID,
                    document: .init(objectID: receipt.objectID, title: intent.title),
                    firstParagraphID: receipt.firstParagraphID))
            })
        let controller = ManagedNotebookWorkspaceController(operations: operations)
        let mount = NotebookManagedWorkspaceMount(owner: owner, controller: controller)
        mount.registration = try owner.register(revoke: { [weak self, weak mount] in
            guard let mount else { return }
            self?.ownerRevoked(mount)
            mount.controller.invalidateSession()
        }, drain: {
            // All calls above are tracked/drained by the facade under the
            // parent session. Waiting on them here could form a drain cycle.
        })
        activeMount = mount
        let key = RecoveryKey(accountID: scope.accountID, spaceID: scope.spaceID)
        if let recovery = recoveries[key], controller.offerRecovery(recovery) {
            recoveries.removeValue(forKey: key)
        }
        return mount
    }

    private func retainRecovery(from mount: NotebookManagedWorkspaceMount) {
        let scope = mount.controller.scope
        let key = RecoveryKey(accountID: scope.accountID, spaceID: scope.spaceID)
        if let recovery = mount.controller.recoverySnapshot() {
            recoveries[key] = recovery
        } else {
            recoveries.removeValue(forKey: key)
        }
    }

    private func ownerRevoked(_ mount: NotebookManagedWorkspaceMount) {
        guard activeMount === mount else { return }
        retainRecovery(from: mount)
        // Invalidate before removing the mount: a still-mounted SwiftUI view
        // must synchronously stop exposing old-account content.
        mount.controller.invalidateSession()
        activeMount = nil
    }

    private func retire(_ mount: NotebookManagedWorkspaceMount) {
        retainRecovery(from: mount)
        mount.controller.invalidateSession()
        if let registration = mount.registration {
            mount.owner.unregister(registration)
            mount.registration = nil
        }
        if activeMount === mount { activeMount = nil }
    }

    func requestWorkspaceClose() async {
        guard !isClosing, !isResolvingNavigation, let mount = activeMount else { return }
        isResolvingNavigation = true
        defer { isResolvingNavigation = false }
        guard await mount.controller.requestLeave(), activeMount === mount,
              mount.owner.isCurrent else { return }
        retire(mount)
        await mount.owner.requestClose()
    }

    func requestDismissal() async -> Bool {
        guard !isClosing, !isResolvingNavigation else { return false }
        isResolvingNavigation = true
        defer { isResolvingNavigation = false }
        if let mount = activeMount {
            guard await mount.controller.requestLeave(), activeMount === mount else { return false }
        }
        invalidatePresentation()
        await drainPresentation()
        return true
    }

    /// The route calls this synchronously on unexpected presenter removal too.
    /// Forced removal cannot wait for a local navigation prompt.
    func invalidatePresentation() {
        isClosing = true
        if let activeMount { retire(activeMount) }
    }

    /// One joinable native shutdown. Normal close, disappearance and onDismiss
    /// can converge here; the route stays unavailable until this has completed.
    func drainPresentation() async {
        if let drainTask { await drainTask.value; return }
        guard needsDrain else { return }
        needsDrain = false
        let presentation = presentation
        let task = Task<Void, Never> { @MainActor in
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
                    Task {
                        if await coordinator.requestDismissal() { dismiss() }
                    }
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

    var body: some View {
        Group {
            if let mount {
                ManagedNotebookWorkspaceView(controller: mount.controller)
            } else if failed {
                ContentUnavailableView(
                    String(localized: "Managed workspace is unavailable", bundle: .main),
                    systemImage: "person.crop.circle.badge.xmark",
                    description: Text(String(localized: "Close this view before selecting the workspace again.", bundle: .main)))
            } else {
                ProgressView(String(localized: "Reading managed documents…", bundle: .main))
            }
        }
        .task(id: owner.scope.generation) {
            guard !Task.isCancelled else { return }
            do {
                mount = try coordinator.attach(owner)
                failed = false
            } catch {
                // Do not present native payloads, private identities or tokens.
                failed = true
            }
        }
    }
}
#endif
