import Foundation
import Observation

/// One authenticated mount's local-save worker. It never calls a native API.
/// The host owns the real account lifetime and supplies the recovery snapshot.
@MainActor @Observable
public final class ManagedNotebookDraftPersistence {
    public enum Status: Equatable, Sendable { case loading, saved, saving, failed, closed }

    public struct Operations: Sendable {
        public let claim: @Sendable () async throws -> ManagedNotebookDraftStore.Claim
        public let save: @Sendable (ManagedNotebookRecovery?, UInt64, ManagedNotebookDraftStore.Claim) async throws -> Void
        public let release: @Sendable (ManagedNotebookDraftStore.Claim) async -> Void

        public init(claim: @escaping @Sendable () async throws -> ManagedNotebookDraftStore.Claim,
                    save: @escaping @Sendable (ManagedNotebookRecovery?, UInt64, ManagedNotebookDraftStore.Claim) async throws -> Void,
                    release: @escaping @Sendable (ManagedNotebookDraftStore.Claim) async -> Void) {
            self.claim = claim; self.save = save; self.release = release
        }
    }

    public private(set) var status: Status = .loading
    public private(set) var isLoaded = false
    public private(set) var isTrackingInput = false
    public private(set) var hasStorageFailure = false
    public private(set) var hasPendingChanges = false
    @ObservationIgnored private var recoveryProvider: (@MainActor () -> ManagedNotebookRecovery?)?

    @ObservationIgnored private let operations: Operations
    @ObservationIgnored private var claim: ManagedNotebookDraftStore.Claim?
    @ObservationIgnored private var opening: Task<ManagedNotebookDraftStore.Claim, Error>?
    @ObservationIgnored private var worker: Task<Void, Never>?
    @ObservationIgnored private var closingTask: Task<Void, Never>?
    @ObservationIgnored private var latest: ManagedNotebookRecovery?
    @ObservationIgnored private var latestRevision: UInt64 = 0
    @ObservationIgnored private var savedRevision: UInt64 = 0
    @ObservationIgnored private var preparedCreationID: UUID?
    @ObservationIgnored private var isClosing = false

    public init(operations: Operations) { self.operations = operations }

    public var canDispatch: Bool {
        isLoaded && isTrackingInput && !isClosing && !hasStorageFailure && status != .closed
    }

    /// The host validates the live native owner before and after awaiting this.
    /// No loaded value is shown to an account/Space before that second check.
    public func load() async throws -> ManagedNotebookRecovery? {
        guard !isLoaded, opening == nil, !isClosing else { throw ManagedNotebookDraftStore.Failure.staleOwner }
        let operations = operations
        let task = Task { try await operations.claim() }
        opening = task
        do {
            let claimed = try await task.value
            opening = nil
            guard !isClosing else {
                await operations.release(claimed)
                throw ManagedNotebookDraftStore.Failure.staleOwner
            }
            claim = claimed
            latestRevision = claimed.revision
            savedRevision = claimed.revision
            latest = claimed.recovery
            isLoaded = true
            status = .saved
            return claimed.recovery
        } catch {
            opening = nil
            if !isClosing {
                hasStorageFailure = true
                status = .failed
            }
            throw error
        }
    }

    /// Activate only after the host has revalidated the same native owner and
    /// installed the selected disk/in-memory recovery into its empty controller.
    public func activate(provider: @escaping @MainActor () -> ManagedNotebookRecovery?) {
        guard isLoaded, !isClosing, !isTrackingInput else { return }
        recoveryProvider = provider
        isTrackingInput = true
        observe(provider())
    }

    /// Called for observed input changes, including an explicit discard or a
    /// verified native success. Snapshot equality compares exact UTF-8 bytes.
    public func observe(_ recovery: ManagedNotebookRecovery?) {
        guard isLoaded, isTrackingInput, !isClosing else { return }
        enqueue(recovery, preservePreparedCreation: true)
    }

    private func enqueue(_ recovery: ManagedNotebookRecovery?, preservePreparedCreation: Bool) {
        var next = recovery
        if preservePreparedCreation, let preparedCreationID,
           recovery?.creation?.id == preparedCreationID {
            next = recovery?.markingCreationSubmitted()
        } else if recovery?.creation?.id != preparedCreationID || !preservePreparedCreation {
            preparedCreationID = nil
        }
        guard next != latest else { return }
        guard latestRevision < UInt64.max else {
            hasStorageFailure = true; status = .failed
            return
        }
        latestRevision += 1
        latest = next
        hasPendingChanges = true
        status = hasStorageFailure ? .failed : .saving
        startWorker()
    }

    private func startWorker() {
        guard worker == nil, isLoaded, claim != nil, latestRevision > savedRevision else { return }
        worker = Task<Void, Never> { @MainActor [weak self] in
            guard let self else { return }
            await self.writePending()
        }
    }

    private func writePending() async {
        defer { worker = nil }
        while let claim, isLoaded, latestRevision > savedRevision {
            let revision = latestRevision
            let snapshot = latest
            do {
                try await operations.save(snapshot, revision, claim)
            } catch {
                guard self.claim?.ownerID == claim.ownerID else { return }
                hasStorageFailure = true
                status = .failed
                hasPendingChanges = true
                // A newer edit is a new local-save request, not a retry of a
                // native operation. A failed unchanged revision waits for Retry.
                if revision != latestRevision { continue }
                return
            }
            guard self.claim?.ownerID == claim.ownerID else { return }
            savedRevision = max(savedRevision, revision)
            if revision == latestRevision {
                hasStorageFailure = false
                hasPendingChanges = false
                status = .saved
            }
        }
    }

    /// Joins only this worker's file I/O. It never waits for a native operation,
    /// so it is safe inside the existing sequential presentation drain.
    @discardableResult
    public func flush() async -> Bool {
        guard isLoaded else { return false }
        startWorker()
        if let worker { await worker.value }
        return savedRevision == latestRevision && !hasStorageFailure
    }

    /// Normal navigation uses this before teardown. Editing should be suspended
    /// by the host while this final snapshot is captured and flushed.
    @discardableResult
    public func flushCurrent() async -> Bool {
        guard !isClosing, isLoaded, isTrackingInput, let recoveryProvider else { return false }
        observe(recoveryProvider())
        return await flush()
    }

    /// Persist conservative crash-window state BEFORE the real creator may
    /// run. A crash after this point cannot turn the same intent into a new one.
    /// The controller separately records actual invocation without suspension.
    public func prepareCreation(_ intent: ManagedNotebookWorkspaceOperations.Creation) async throws {
        guard canDispatch, let snapshot = recoveryProvider?(),
              let original = snapshot.creation, original.id == intent.id,
              original.title.utf8.elementsEqual(intent.title.utf8),
              original.initialParagraph.utf8.elementsEqual(intent.initialParagraph.utf8) else {
            throw ManagedNotebookDraftStore.Failure.unavailable
        }
        preparedCreationID = intent.id
        enqueue(snapshot.markingCreationSubmitted(), preservePreparedCreation: true)
        guard await flush(), !isClosing else { throw ManagedNotebookDraftStore.Failure.unavailable }
    }

    /// A controlled pre-dispatch cancellation can retain the proven unsent
    /// state. A process crash cannot make that claim and restores conservatively.
    public func abortPreparedCreation(_ intent: ManagedNotebookWorkspaceOperations.Creation) async {
        guard !isClosing, preparedCreationID == intent.id else { return }
        preparedCreationID = nil
        enqueue(recoveryProvider?(), preservePreparedCreation: false)
        _ = await flush()
    }

    /// This runs before forwarding an already-admitted paragraph PATCH. The
    /// existing controller is in saving state; its exact local input is stored
    /// for review if the native acknowledgement is subsequently lost.
    public func prepareParagraphDispatch() async throws {
        guard canDispatch, let snapshot = recoveryProvider?(), snapshot.draft != nil else {
            throw ManagedNotebookDraftStore.Failure.unavailable
        }
        observe(snapshot)
        guard await flush(), !isClosing else { throw ManagedNotebookDraftStore.Failure.unavailable }
    }

    /// Capture synchronously BEFORE invalidating/hiding the old account view.
    /// This final snapshot is authoritative for whether create was invoked.
    /// Later callbacks from the retired mount cannot schedule saves or clears.
    public func beginClosing(with recovery: ManagedNotebookRecovery?) {
        guard !isClosing else { return }
        if isLoaded && isTrackingInput { enqueue(recovery, preservePreparedCreation: false) }
        isClosing = true
    }

    public func close() async {
        if let closingTask { await closingTask.value; return }
        if !isClosing { beginClosing(with: recoveryProvider?()) }
        let task = Task { @MainActor in
            if let opening = self.opening {
                if case .success(let lateClaim) = await opening.result, self.claim == nil {
                    await self.operations.release(lateClaim)
                }
            }
            if self.isLoaded { _ = await self.flush() }
            if let claim = self.claim { await self.operations.release(claim) }
            self.claim = nil
            self.isLoaded = false
            self.isTrackingInput = false
            if !self.hasStorageFailure { self.status = .closed }
        }
        closingTask = task
        await task.value
        closingTask = nil
    }
}
