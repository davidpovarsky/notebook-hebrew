import Foundation
import UnifiedDocumentsSDK

/// The original queue can contain intentions from other document views. A host
/// either owns its on-demand whole-queue drain or keeps its existing scheduler.
public enum NotebookUnifiedQueueDrainPolicy: Sendable, Equatable {
    case hostManaged
    case drainOwnedQueue
}

/// Failure injection composes ORIGINAL SDK values; production is public-API only.
@MainActor
struct NotebookUnifiedClient {
    typealias SaveResult = (acknowledgement: UnifiedAcknowledgement, currentSnapshot: UnifiedDocumentSnapshot?)
    let scope: UnifiedDocumentScope
    private let operations: (any NotebookUnifiedOperationProvider)?
    let capabilities: () async throws -> UnifiedDocumentCapabilities
    let read: (UnifiedDocumentReference) async throws -> UnifiedDocumentSnapshot
    let create: (UnifiedDocumentCreationIntent) async throws -> UnifiedCreationResult
    let project: (UnifiedDocumentSnapshot, String) async throws -> UnifiedEditorProjection
    let prepare: (UnifiedEditorProjection, String, UUID) async throws -> UnifiedTextEdit
    let apply: (UnifiedTextEdit) async throws -> SaveResult
    let reconcile: ((UnifiedTextEdit) async throws -> SaveResult)?
    let retainedEdits: (UnifiedDocumentReference) async throws -> [UnifiedQueuedTextEdit]
    let recoverQueued: (UUID, UnifiedDocumentReference) async throws -> SaveResult

    init(_ store: ManagedDocumentsAdapter, queue: ManagedDocumentsOfflineQueue,
         drainPolicy: NotebookUnifiedQueueDrainPolicy) {
        scope = store.scope
        operations = nil
        capabilities = { try await queue.capabilities(using: store) }
        read = { try await store.read($0) }
        create = { try await store.create($0) }
        project = { try store.editorProjection(in: $0, blockID: $1) }
        prepare = { try store.prepareTextEdit(from: $0, source: $1, operationID: $2) }
        apply = { try await Self.perform($0, using: store, queue: queue, policy: drainPolicy, enqueue: true) }
        reconcile = { try await Self.perform($0, using: store, queue: queue, policy: drainPolicy, enqueue: false) }
        retainedEdits = { reference in
            try await queue.pendingEdits(includeTerminal: true).filter { $0.document == reference }
        }
        recoverQueued = { operationID, reference in
            try await Self.requireReconciliation(using: store, queue: queue)
            guard let entry = try await queue.pendingEdits(includeTerminal: true).first(where: {
                $0.operationID == operationID && $0.document == reference
            }) else { throw UnifiedDocumentFailure.unresolvedWrite(operationID) }
            return try await Self.finish(entry, using: store, queue: queue, policy: drainPolicy)
        }
    }

    init(scope: UnifiedDocumentScope,
         capabilities: @escaping () async throws -> UnifiedDocumentCapabilities,
         read: @escaping (UnifiedDocumentReference) async throws -> UnifiedDocumentSnapshot,
         create: @escaping (UnifiedDocumentCreationIntent) async throws -> UnifiedCreationResult,
         project: @escaping (UnifiedDocumentSnapshot, String) async throws -> UnifiedEditorProjection,
         prepare: @escaping (UnifiedEditorProjection, String, UUID) async throws -> UnifiedTextEdit,
         apply: @escaping (UnifiedTextEdit) async throws -> SaveResult,
         reconcile: ((UnifiedTextEdit) async throws -> SaveResult)? = nil,
         retainedEdits: @escaping (UnifiedDocumentReference) async throws -> [UnifiedQueuedTextEdit] = { _ in [] },
         recoverQueued: @escaping (UUID, UnifiedDocumentReference) async throws -> SaveResult = {
             id, _ in throw UnifiedDocumentFailure.unresolvedWrite(id)
         }) {
        self.scope = scope; self.operations = nil; self.capabilities = capabilities; self.read = read
        self.create = create; self.project = project; self.prepare = prepare
        self.apply = apply; self.reconcile = reconcile
        self.retainedEdits = retainedEdits; self.recoverQueued = recoverQueued
    }

    /// Keeps only the host's original operation provider. Each closure borrows
    /// fresh SDK facades inside the fully awaited original owner slot.
    init(scope: UnifiedDocumentScope, operations: any NotebookUnifiedOperationProvider,
         drainPolicy: NotebookUnifiedQueueDrainPolicy) {
        self.scope = scope
        self.operations = operations
        capabilities = {
            try await Self.borrow(operations, scope: scope) { store, queue in
                try await queue.capabilities(using: store)
            }
        }
        read = { reference in
            try await Self.borrow(operations, scope: scope) { store, _ in
                try await store.read(reference)
            }
        }
        create = { intent in
            try await Self.borrow(operations, scope: scope) { store, _ in
                try await store.create(intent)
            }
        }
        project = { snapshot, blockID in
            try await Self.borrow(operations, scope: scope) { store, _ in
                try store.editorProjection(in: snapshot, blockID: blockID)
            }
        }
        prepare = { projection, source, operationID in
            try await Self.borrow(operations, scope: scope) { store, _ in
                try store.prepareTextEdit(from: projection, source: source, operationID: operationID)
            }
        }
        apply = { edit in
            try await Self.borrow(operations, scope: scope) { store, queue in
                try await Self.perform(edit, using: store, queue: queue,
                                       policy: drainPolicy, enqueue: true)
            }
        }
        reconcile = { edit in
            try await Self.borrow(operations, scope: scope) { store, queue in
                try await Self.perform(edit, using: store, queue: queue,
                                       policy: drainPolicy, enqueue: false)
            }
        }
        retainedEdits = { reference in
            try await Self.borrow(operations, scope: scope) { _, queue in
                try await queue.pendingEdits(includeTerminal: true).filter { $0.document == reference }
            }
        }
        recoverQueued = { operationID, reference in
            try await Self.borrow(operations, scope: scope) { store, queue in
                try await Self.requireReconciliation(using: store, queue: queue)
                guard let entry = try await queue.pendingEdits(includeTerminal: true).first(where: {
                    $0.operationID == operationID && $0.document == reference
                }) else { throw UnifiedDocumentFailure.unresolvedWrite(operationID) }
                return try await Self.finish(entry, using: store, queue: queue, policy: drainPolicy)
            }
        }
    }

    func requireCurrent() throws {
        if let operations, !operations.isCurrent {
            throw NotebookUnifiedEditorError.ownerRevoked
        }
    }

    /// Registry callbacks also finish inside an original owner slot. A late
    /// callback cannot outlive native teardown or publish into a replacement.
    func performHostOperation<Value: Sendable>(
        _ operation: @escaping @MainActor @Sendable () async throws -> Value
    ) async throws -> Value {
        guard let operations else { return try await operation() }
        return try await Self.borrow(operations, scope: scope) { _, _ in
            try await operation()
        }
    }

    private static func borrow<Value: Sendable>(
        _ operations: any NotebookUnifiedOperationProvider,
        scope: UnifiedDocumentScope,
        _ operation: @escaping @Sendable (
            ManagedDocumentsAdapter, ManagedDocumentsOfflineQueue
        ) async throws -> Value
    ) async throws -> Value {
        try Task.checkCancellation()
        guard operations.isCurrent else { throw NotebookUnifiedEditorError.ownerRevoked }
        let result = try await operations.withOperation { store, queue in
            let queueScope = await queue.scope
            guard store.scope == scope, queueScope == scope else {
                throw UnifiedDocumentFailure.wrongOwner
            }
            return try await operation(store, queue)
        }
        try Task.checkCancellation()
        guard operations.isCurrent else { throw NotebookUnifiedEditorError.ownerRevoked }
        return result
    }

    private static func requireReconciliation(using store: ManagedDocumentsAdapter,
                                              queue: ManagedDocumentsOfflineQueue) async throws {
        let support = try await queue.capabilities(using: store)
        guard support.supports(.uncertainWriteReconciliation) else {
            throw UnifiedDocumentFailure.unsupported(.uncertainWriteReconciliation)
        }
    }

    private static func perform(_ edit: UnifiedTextEdit, using store: ManagedDocumentsAdapter,
                                queue: ManagedDocumentsOfflineQueue, policy: NotebookUnifiedQueueDrainPolicy,
                                enqueue: Bool) async throws -> SaveResult {
        try await requireReconciliation(using: store, queue: queue)
        if enqueue { _ = try await queue.enqueue(edit) }
        guard let entry = try await queue.pendingEdits(includeTerminal: true).first(where: {
            $0.operationID == edit.operationID
        }), entry.document == edit.original.reference,
            exact(entry.blockID, edit.blockID), exact(entry.text, edit.text),
            exact(entry.originalNativeVersion, edit.original.nativeVersion),
            entry.originalResponses.identity == edit.original.responses.identity,
            entry.originalResponses.object == edit.original.responses.object,
            entry.originalResponses.blockQuery == edit.original.responses.blockQuery,
            entry.originalResponses.markdown == edit.original.responses.markdown else {
            throw UnifiedDocumentFailure.unresolvedWrite(edit.operationID)
        }
        return try await finish(entry, using: store, queue: queue, policy: policy)
    }

    private static func finish(_ entry: UnifiedQueuedTextEdit, using store: ManagedDocumentsAdapter,
                               queue: ManagedDocumentsOfflineQueue,
                               policy: NotebookUnifiedQueueDrainPolicy) async throws -> SaveResult {
        switch entry.state {
        case .captured, .attempted:
            guard policy == .drainOwnedQueue else {
                // The existing host scheduler owns this whole queue. Retain the exact
                // intention and let a later call observe its authoritative outcome.
                throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
            }
            // Only never-attempted captures may dispatch. Attempted entries reconcile
            // using their original request, enforced inside the original queue owner.
            for outcome in try await queue.drain(using: store) {
                switch outcome {
                case .acknowledged(let id, let acknowledgement) where id == entry.operationID:
                    return await observed(acknowledgement, using: store)
                case .conflict(let id) where id == entry.operationID:
                    throw UnifiedDocumentFailure.conflict
                case .unresolved(let id) where id == entry.operationID:
                    throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
                case .deferredBeforeDispatch(let id, _) where id == entry.operationID:
                    throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
                default: continue
                }
            }
            throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
        case .nativeAccepted:
            // A previous drain durably retained the ACK before this editor received
            // it. Ask the ORIGINAL owner using its exact retained request. This is
            // input-byte preservation, not a wire-byte claim; the owner encodes JSON.
            guard entry.nativeReceipt?.isEmpty == false,
                  let request = entry.attemptedNativeRequest, !request.isEmpty else {
                throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
            }
            let acknowledgement = try await store.reconcileNativeMutation(in: entry.document,
                operationID: entry.operationID, originalNativeRequest: request)
            return await observed(acknowledgement, using: store)
        case .conflict:
            throw UnifiedDocumentFailure.conflict // Retained definitive no-write outcome.
        case .cancelledBeforeAttempt:
            // Cancellation is terminal in the original queue, never a new intention.
            throw UnifiedDocumentFailure.unresolvedWrite(entry.operationID)
        }
    }

    private static func observed(_ acknowledgement: UnifiedAcknowledgement,
                                 using store: ManagedDocumentsAdapter) async -> SaveResult {
        // Historical nativeVersionID is NEVER a current editor CAS.
        (acknowledgement, try? await store.read(acknowledgement.document))
    }

    private static func exact(_ a: String, _ b: String) -> Bool { a.utf8.elementsEqual(b.utf8) }
}
