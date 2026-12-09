import Foundation
import NotebookKit
import UnifiedDocumentsSDK

/// The host chooses an existing native block ID, never a list index or a new document ID.
/// A full native Markdown view stays read-only when no supported block is selected.
public enum NotebookUnifiedProjectionSelection: Sendable, Equatable {
    case singleTextBlock
    case block(String)
    case readOnlyDocument
}

public enum NotebookUnifiedEditorError: Error, Equatable, Sendable {
    case busy
    case ownerRevoked
    case invalidDocumentID
    case invalidReference
    case invalidProjection
    case invalidAcknowledgement(UUID)
    case unresolvedWrite(UUID)
    case unresolvedCreation(UUID)
    case reconciliationUnavailable(UUID)
    case acknowledgedCurrentStateUnavailable(UUID)
    case committedButAdvanced(operationID: UUID, currentRevision: String)
}

/// Connects Notebook's original editor to the existing shared native document owner.
/// One instance belongs to one editor session. It keeps only that session's captured read
/// and pending operation; all durable identity, content, receipts and recovery stay native.
@MainActor
public final class NotebookUnifiedEditorStorage: NotebookEditorStorage {
    public typealias ReferenceResolver = @MainActor (UUID) async throws -> UnifiedDocumentReference
    public typealias ReferenceRegistration = @MainActor (UnifiedDocumentReference) async throws -> Void
    public typealias AssetBaseResolver = @MainActor (UnifiedDocumentSnapshot) -> URL?

    public let selection: NotebookUnifiedProjectionSelection
    public let syntax: NoteSyntax
    /// Revocation fences admission/publication; it never discards a pending native intention.
    public private(set) var isRevoked = false
    public var currentSnapshot: UnifiedDocumentSnapshot? { capture?.snapshot }
    /// A separately observed native current state; it is never a fabricated receipt/CAS.
    public private(set) var latestObservedSnapshot: UnifiedDocumentSnapshot?
    /// Original journal entries, including their exact retained draft and receipt.
    /// No second body journal is created by this consumer.
    public private(set) var retainedNativeEdits: [UnifiedQueuedTextEdit] = []
    public private(set) var lastRecoveredNativeEdit: UnifiedQueuedTextEdit?
    public var hasUnresolvedSave: Bool { pending != nil }
    public var hasUnresolvedCreation: Bool { pendingCreation != nil }
    /// Kept at its original strength. A native/historical receipt is not peer convergence.
    public private(set) var lastAcknowledgement: UnifiedAcknowledgement?

    private let client: NotebookUnifiedClient
    private let resolveReference: ReferenceResolver
    private let registerReference: ReferenceRegistration
    private let assetBaseURL: AssetBaseResolver
    private var capture: Capture?
    private var pending: Pending?
    private var committedResolution: Capture?
    private var pendingCreation: NotebookEditorCreateRequest?
    private var committedCreationResolution: Capture?
    private var isBusy = false

    private struct Capture {
        let snapshot: UnifiedDocumentSnapshot
        let projection: UnifiedEditorProjection?
        let document: NotebookEditorDocument
        let capabilities: UnifiedDocumentCapabilities
    }
    private struct Pending {
        let changes: NotebookEditorChanges
        let baseline: NotebookEditorDocument
        let edit: UnifiedTextEdit
        let capabilities: UnifiedDocumentCapabilities
    }

    /// resolveReference uses the host's existing logical-ID registry. registerReference
    /// durably registers the verified identity returned by native creation in that same
    /// registry. If it fails after native commit, retry the identical creation request.
    ///
    /// syntax is the host's established source-format classification. This adapter does
    /// not invent a persisted format field. Assets may resolve through an already
    /// authorized local materialization; binary ingestion uses the original asset API.
    /// This initializer requires directly owned adapter/queue lifetimes. Do not pass
    /// facades borrowed from performEditorOperation; use the scoped initializer below.
    public convenience init(store: ManagedDocumentsAdapter,
                            queue: ManagedDocumentsOfflineQueue,
                            queueDrainPolicy: NotebookUnifiedQueueDrainPolicy = .hostManaged,
                            resolveReference: @escaping ReferenceResolver,
                            registerReference: @escaping ReferenceRegistration,
                            selection: NotebookUnifiedProjectionSelection = .singleTextBlock,
                            syntax: NoteSyntax = .markdown,
                            assetBaseURL: @escaping AssetBaseResolver = { _ in nil }) {
        self.init(client: NotebookUnifiedClient(store, queue: queue, drainPolicy: queueDrainPolicy), resolveReference: resolveReference,
                  registerReference: registerReference, selection: selection, syntax: syntax,
                  assetBaseURL: assetBaseURL)
    }

    /// Uses the host's original borrower for every SDK and registry operation.
    /// scope is the existing logical mapping, not an authority grant. The provider
    /// must construct its facades from the current original owner inside each call.
    public convenience init(scope: UnifiedDocumentScope,
                            operations: any NotebookUnifiedOperationProvider,
                            queueDrainPolicy: NotebookUnifiedQueueDrainPolicy = .hostManaged,
                            resolveReference: @escaping ReferenceResolver,
                            registerReference: @escaping ReferenceRegistration,
                            selection: NotebookUnifiedProjectionSelection = .singleTextBlock,
                            syntax: NoteSyntax = .markdown,
                            assetBaseURL: @escaping AssetBaseResolver = { _ in nil }) {
        self.init(client: NotebookUnifiedClient(scope: scope, operations: operations,
                                               drainPolicy: queueDrainPolicy),
                  resolveReference: resolveReference, registerReference: registerReference,
                  selection: selection, syntax: syntax, assetBaseURL: assetBaseURL)
    }

    /// Called synchronously by the ORIGINAL workspace's registered revoke callback.
    /// The host also unmounts/revokes its original editor UI. Pending IDs, captures
    /// and already observed receipts remain available for original reconciliation.
    /// This does not close the owner or claim that an uncertain write rolled back.
    public func revoke() {
        isRevoked = true
    }

    private func requireCurrent() throws {
        guard !isRevoked else { throw NotebookUnifiedEditorError.ownerRevoked }
        try client.requireCurrent()
        try Task.checkCancellation()
    }

    init(client: NotebookUnifiedClient,
         resolveReference: @escaping ReferenceResolver,
         registerReference: @escaping ReferenceRegistration,
         selection: NotebookUnifiedProjectionSelection = .singleTextBlock,
         syntax: NoteSyntax = .markdown,
         assetBaseURL: @escaping AssetBaseResolver = { _ in nil }) {
        self.client = client
        self.resolveReference = resolveReference
        self.registerReference = registerReference
        self.selection = selection
        self.syntax = syntax
        self.assetBaseURL = assetBaseURL
    }

    public static func documentID(for logicalID: UUID) -> String {
        logicalID.uuidString.lowercased()
    }

    public func load(documentID: String) async throws -> NotebookEditorDocument {
        try beginReplacement()
        defer { isBusy = false }
        guard let logicalID = UUID(uuidString: documentID),
              Self.exact(documentID, Self.documentID(for: logicalID)) else {
            throw NotebookUnifiedEditorError.invalidDocumentID
        }
        let reference = try await client.performHostOperation {
            try await self.resolveReference(logicalID)
        }
        try requireCurrent()
        guard reference.scope == client.scope, reference.logicalID == logicalID else {
            throw NotebookUnifiedEditorError.invalidReference
        }
        let capabilities = try await client.capabilities()
        try requireCurrent()
        guard capabilities.supports(.read) else { throw NotebookEditorStorageError.permissionDenied }
        let snapshot = try await client.read(reference)
        try requireCurrent()
        guard snapshot.reference == reference else { throw NotebookUnifiedEditorError.invalidReference }
        let retained = try await client.retainedEdits(reference)
        try requireCurrent()
        let unresolved = retained.contains { $0.state == .captured || $0.state == .attempted }
        let next = try await makeCapture(snapshot, capabilities: capabilities, forcingReadOnly: unresolved)
        try requireCurrent()
        retainedNativeEdits = retained
        capture = next
        committedResolution = nil
        latestObservedSnapshot = snapshot
        return next.document
    }

    public func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        if let pending { throw NotebookUnifiedEditorError.unresolvedWrite(pending.changes.operationID) }
        if let previous = pendingCreation, !Self.sameCreation(previous, request) {
            throw NotebookUnifiedEditorError.unresolvedCreation(previous.operationID)
        }
        // Original managed creation binds logicalID to the operation UUID. Refuse a host
        // reservation this contract cannot honor before capability checks or native dispatch.
        if let reserved = request.reservedDocumentID,
           !Self.exact(reserved, Self.documentID(for: request.operationID)) {
            throw NotebookEditorStorageError.unsupportedProjection
        }
        guard request.syntax == syntax, request.opaqueContext.isEmpty else {
            throw NotebookEditorStorageError.unsupportedProjection
        }
        isBusy = true
        defer { isBusy = false }
        let alreadyAttempted = pendingCreation != nil
        let capabilities: UnifiedDocumentCapabilities
        do { capabilities = try await client.capabilities() }
        catch {
            if alreadyAttempted { throw NotebookUnifiedEditorError.unresolvedCreation(request.operationID) }
            throw error
        }
        try requireCurrent()
        guard capabilities.supports(.create) else {
            if alreadyAttempted { throw NotebookUnifiedEditorError.unresolvedCreation(request.operationID) }
            throw NotebookEditorStorageError.permissionDenied
        }
        pendingCreation = request
        let result: UnifiedCreationResult
        do {
            // Native managed creation v2 owns idempotency. The logical ID is the
            // caller's original operation UUID; a retry never allocates another one.
            result = try await client.create(.init(logicalID: request.operationID,
                title: request.title, initialParagraph: request.source))
        } catch UnifiedDocumentFailure.invalidInput(_) where !alreadyAttempted {
            pendingCreation = nil
            throw NotebookEditorStorageError.unsupportedProjection
        } catch {
            // The native create may already exist. Preserve the request, including if
            // identity readback or host registration fails after its authored receipt.
            if error is NotebookEditorStorageError {
                throw NotebookUnifiedEditorError.unresolvedCreation(request.operationID)
            }
            throw error
        }
        let acknowledgement = result.acknowledgement
        guard acknowledgement.operationID == request.operationID,
              acknowledgement.document.logicalID == request.operationID,
              acknowledgement.document.scope == client.scope,
              acknowledgement.document == result.snapshot.reference,
              acknowledgement.strength == .historicalCreation,
              acknowledgement.observedEditorVersion == result.snapshot.nativeVersion,
              !acknowledgement.nativeResponse.isEmpty else {
            throw NotebookUnifiedEditorError.invalidAcknowledgement(request.operationID)
        }
        lastAcknowledgement = acknowledgement
        try requireCurrent()
        // A replayed creation can have newer content from another editor. It still
        // opens the same authored identity; it never rewrites that content to the seed.
        do {
            let next = try await makeCapture(result.snapshot, capabilities: capabilities,
                                       preferCreatedSingleBlock: true)
            try await client.performHostOperation {
                try await self.registerReference(result.snapshot.reference)
            }
            try requireCurrent()
            latestObservedSnapshot = result.snapshot
            if request.reservedDocumentID != nil,
               !Self.exact(next.document.source, request.source)
                || !Self.exact(next.document.title, request.title)
                || next.document.syntax != request.syntax {
                // The original reserved draft still owns its uncertain creation. Keep
                // both sides pending until the host explicitly chooses how to retain
                // that draft alongside the separately proven current native content.
                committedCreationResolution = next
                throw NotebookUnifiedEditorError.committedButAdvanced(
                    operationID: request.operationID, currentRevision: result.snapshot.nativeVersion)
            }
            capture = next
            pendingCreation = nil
            committedCreationResolution = nil
            return next.document
        } catch {
            // A host registration/readback error follows a validated authored native ACK.
            // Never reclassify that creation as a pre-dispatch refusal.
            if error is NotebookEditorStorageError {
                throw NotebookUnifiedEditorError.unresolvedCreation(request.operationID)
            }
            throw error
        }
    }

    public func save(changes: NotebookEditorChanges,
                     basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        if let pendingCreation { throw NotebookUnifiedEditorError.unresolvedCreation(pendingCreation.operationID) }
        if let original = pending {
            guard changes.operationID == original.changes.operationID,
                  Self.sameChanges(changes, original.changes),
                  Self.sameDocument(basedOn, original.baseline) else {
                throw NotebookUnifiedEditorError.unresolvedWrite(original.changes.operationID)
            }
            guard let reconcile = client.reconcile else {
                throw NotebookUnifiedEditorError.reconciliationUnavailable(original.changes.operationID)
            }
            isBusy = true
            defer { isBusy = false }
            // The original queue alone decides status reconciliation versus resume of
            // a durable never-attempted capture. No original attempted write is replayed.
            let result: NotebookUnifiedClient.SaveResult
            do {
                result = try await reconcile(original.edit)
            } catch UnifiedDocumentFailure.conflict {
                // A terminal original-queue conflict is definitive no-write evidence.
                pending = nil
                throw NotebookEditorStorageError.conflict(currentRevision: nil)
            }
            return try await accept(result, pending: original)
        }

        guard let capture, Self.sameDocument(basedOn, capture.document),
              let projection = capture.projection,
              basedOn.capabilities.contains(.editSource) else {
            throw NotebookEditorStorageError.unsupportedProjection
        }
        guard changes.title == nil else { throw NotebookEditorStorageError.unsupportedProjection }
        guard let source = changes.source else { return basedOn }
        if Self.exact(source, basedOn.source) { return basedOn }

        // Preparation now re-enters the original async owner. Retain admission
        // throughout that await so a second save/load cannot replace its baseline.
        isBusy = true
        defer { isBusy = false }
        let edit: UnifiedTextEdit
        do {
            edit = try await client.prepare(projection, source, changes.operationID)
        } catch is CancellationError {
            throw CancellationError()
        } catch NotebookUnifiedEditorError.ownerRevoked {
            throw NotebookUnifiedEditorError.ownerRevoked
        } catch UnifiedDocumentFailure.wrongOwner {
            throw NotebookEditorStorageError.permissionDenied
        } catch {
            // Preparing an intent has no side effects. These refusals release no
            // uncertain native operation because none has been dispatched.
            throw NotebookEditorStorageError.unsupportedProjection
        }
        try requireCurrent()
        guard edit.operationID == changes.operationID,
              edit.original.reference == capture.snapshot.reference,
              Self.exact(edit.original.nativeVersion, basedOn.revision),
              Self.exact(edit.blockID, basedOn.projectionID),
              Self.exact(edit.text, source) else {
            throw NotebookEditorStorageError.unsupportedProjection
        }
        let operation = Pending(changes: changes, baseline: basedOn,
                                edit: edit, capabilities: capture.capabilities)
        pending = operation
        let result: NotebookUnifiedClient.SaveResult
        do {
            result = try await client.apply(edit)
        } catch UnifiedDocumentFailure.conflict {
            // On the first dispatch only, the owner defines this as a definitive
            // CAS/native no-write refusal. Recovery errors above never clear pending.
            pending = nil
            throw NotebookEditorStorageError.conflict(currentRevision: nil)
        }
        return try await accept(result, pending: operation)
    }

    /// Recovers an ORIGINAL retained intention after reopening a storage/session.
    /// The host then explicitly reloads the current document and presents the retained
    /// draft if it differs. This method never creates a new edit from a fresh projection
    /// under an old UUID, never replaces the current editor, and never serializes a body.
    @discardableResult
    public func recoverQueuedEdit(operationID: UUID) async throws -> UnifiedAcknowledgement {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        if let pending { throw NotebookUnifiedEditorError.unresolvedWrite(pending.changes.operationID) }
        if let pendingCreation { throw NotebookUnifiedEditorError.unresolvedCreation(pendingCreation.operationID) }
        guard let capture,
              let original = retainedNativeEdits.first(where: {
                  $0.operationID == operationID && $0.document == capture.snapshot.reference
              }) else { throw NotebookUnifiedEditorError.invalidReference }
        isBusy = true
        defer { isBusy = false }
        let result: NotebookUnifiedClient.SaveResult
        do {
            result = try await client.recoverQueued(operationID, original.document)
        } catch {
            // Retain the exact original draft even when the native queue now records
            // conflict or remains attempted. A host can show it without inventing a write.
            retainedNativeEdits = (try? await client.retainedEdits(original.document)) ?? retainedNativeEdits
            throw error
        }
        let acknowledgement = result.acknowledgement
        guard acknowledgement.operationID == original.operationID,
              acknowledgement.document == original.document,
              [.historicalMutation, .nativeReadbackVerified].contains(acknowledgement.strength),
              !(acknowledgement.nativeVersionID?.isEmpty ?? true),
              !acknowledgement.nativeResponse.isEmpty,
              result.currentSnapshot == nil || result.currentSnapshot?.reference == original.document else {
            throw NotebookUnifiedEditorError.invalidAcknowledgement(operationID)
        }
        lastAcknowledgement = acknowledgement
        try requireCurrent()
        let retained = try await client.retainedEdits(original.document)
        try requireCurrent()
        latestObservedSnapshot = result.currentSnapshot
        lastRecoveredNativeEdit = original
        retainedNativeEdits = retained
        return acknowledgement
    }

    private func beginReplacement() throws {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        if let pending { throw NotebookUnifiedEditorError.unresolvedWrite(pending.changes.operationID) }
        if let pendingCreation { throw NotebookUnifiedEditorError.unresolvedCreation(pendingCreation.operationID) }
        isBusy = true
    }

    private func makeCapture(_ snapshot: UnifiedDocumentSnapshot,
                             capabilities: UnifiedDocumentCapabilities,
                             preferCreatedSingleBlock: Bool = false,
                             requiredBlockID: String? = nil,
                             forcingReadOnly: Bool = false) async throws -> Capture {
        try requireCurrent()
        guard snapshot.reference.scope == client.scope, !snapshot.nativeVersion.isEmpty else {
            throw NotebookUnifiedEditorError.invalidReference
        }
        let onlyBlock = snapshot.blocks.count == 1 ? snapshot.editableTextBlocks.first : nil
        let selected: String?
        if let requiredBlockID {
            selected = requiredBlockID
        } else if selection == .readOnlyDocument {
            selected = nil
        } else if preferCreatedSingleBlock, let onlyBlock {
            selected = onlyBlock.id
        } else {
            switch selection {
            case .singleTextBlock: selected = onlyBlock?.id
            case .block(let id): selected = id
            case .readOnlyDocument: selected = nil
            }
        }
        let block = selected.flatMap { id in
            snapshot.editableTextBlocks.first(where: { Self.exact($0.id, id) })
        }
        let projection: UnifiedEditorProjection?
        let document: NotebookEditorDocument
        let baseURL = assetBaseURL(snapshot).flatMap { $0.isFileURL ? $0 : nil }
        // AsciiDoc is preserved as an existing paragraph's exact source. This does
        // not claim a rich native block conversion or flatten surrounding blocks.
        if let block, syntax != .asciidoc || block.type == "paragraph" {
            let value = try await client.project(snapshot, block.id)
            try requireCurrent()
            guard value.document == snapshot.reference,
                  Self.exact(value.projectionID, block.id),
                  Self.exact(value.revision, snapshot.nativeVersion),
                  Self.exact(value.title, snapshot.title),
                  Self.exact(value.source, block.text),
                  !value.opaqueState.isEmpty else {
                throw NotebookUnifiedEditorError.invalidProjection
            }
            projection = value
            let writable = !forcingReadOnly && capabilities.supports(.editText) && capabilities.supports(.opaquePreservation)
                && capabilities.supports(.durableOfflineQueue)
                && capabilities.supports(.uncertainWriteReconciliation)
            document = .init(documentID: Self.documentID(for: snapshot.reference.logicalID),
                projectionID: value.projectionID, revision: value.revision, title: value.title,
                source: value.source, syntax: syntax, assetBaseURL: baseURL,
                opaqueState: value.opaqueState, capabilities: writable ? [.editSource] : .readOnly)
        } else {
            guard requiredBlockID == nil else { throw NotebookUnifiedEditorError.invalidProjection }
            projection = nil
            document = .init(documentID: Self.documentID(for: snapshot.reference.logicalID),
                projectionID: "notebook.native-document.read-only", revision: snapshot.nativeVersion,
                title: snapshot.title, source: snapshot.markdown, syntax: .markdown,
                assetBaseURL: baseURL, opaqueState: snapshot.responses.blockQuery, capabilities: .readOnly)
        }
        try requireCurrent()
        return Capture(snapshot: snapshot, projection: projection,
                       document: document, capabilities: capabilities)
    }

    /// Reconciles a reserved creation whose original historical receipt already names
    /// newer native content. The original editor owns the explicit draft policy; this
    /// method performs no native write and never grants authority or retries creation.
    public func resolveCommittedCreation(in session: NotebookEditorSession,
                                         draftPolicy: NotebookEditorCommittedDraftPolicy = .keepLocalDraft) throws {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        guard let operation = pendingCreation, operation.reservedDocumentID != nil,
              let next = committedCreationResolution,
              let editorRequest = session.pendingCreateRequest,
              Self.sameCreation(operation, editorRequest),
              let acknowledgement = lastAcknowledgement,
              acknowledgement.operationID == operation.operationID,
              acknowledgement.document.logicalID == operation.operationID,
              acknowledgement.document.scope == client.scope,
              acknowledgement.document == next.snapshot.reference,
              acknowledgement.strength == .historicalCreation,
              acknowledgement.observedEditorVersion == next.snapshot.nativeVersion,
              !acknowledgement.nativeResponse.isEmpty else {
            throw NotebookEditorError.invalidCommittedResolution
        }
        // Publish adapter state before the original synchronous resolution event.
        // A session refusal restores the exact adapter capture and pending creation.
        let previous = capture
        capture = next
        pendingCreation = nil
        committedCreationResolution = nil
        do {
            try session.resolveCommittedCreation(operationID: operation.operationID,
                currentDocument: next.document, draftPolicy: draftPolicy)
        } catch {
            capture = previous
            pendingCreation = operation
            committedCreationResolution = next
            throw error
        }
    }

    /// Explicit host reconciliation for a historical commit followed by a newer native
    /// state. Both adapter and original editor are updated on the same main-actor turn.
    /// No native write, retry, automatic merge or new operation is performed here.
    public func resolveCommittedSave(in session: NotebookEditorSession,
                                     draftPolicy: NotebookEditorCommittedDraftPolicy = .keepLocalDraft) throws {
        try requireCurrent()
        guard !isBusy else { throw NotebookUnifiedEditorError.busy }
        guard let operation = pending, let next = committedResolution,
              let acknowledgement = lastAcknowledgement,
              acknowledgement.operationID == operation.changes.operationID,
              acknowledgement.document == next.snapshot.reference,
              next.snapshot.reference == operation.edit.original.reference else {
            throw NotebookEditorError.invalidCommittedResolution
        }
        // Set the adapter first so the session's synchronous resolution event observes
        // consistent state. Roll back if the session rejects an operation/scope/lifecycle.
        let previous = capture
        capture = next
        pending = nil
        committedResolution = nil
        do {
            try session.resolveCommittedSave(operationID: operation.changes.operationID,
                currentDocument: next.document, draftPolicy: draftPolicy)
        } catch {
            capture = previous
            pending = operation
            committedResolution = next
            throw error
        }
    }

    private func accept(_ result: NotebookUnifiedClient.SaveResult, pending operation: Pending) async throws -> NotebookEditorDocument {
        let acknowledgement = result.acknowledgement
        guard acknowledgement.operationID == operation.changes.operationID,
              acknowledgement.document == operation.edit.original.reference,
              !(acknowledgement.nativeVersionID?.isEmpty ?? true),
              !acknowledgement.nativeResponse.isEmpty else {
            throw NotebookUnifiedEditorError.invalidAcknowledgement(operation.changes.operationID)
        }
        switch acknowledgement.strength {
        case .historicalMutation, .nativeReadbackVerified: break
        case .historicalCreation, .nativeAccepted, .remotePeerObserved:
            throw NotebookUnifiedEditorError.unresolvedWrite(operation.changes.operationID)
        }
        lastAcknowledgement = acknowledgement
        // Keep the valid historical receipt even when cancellation/revocation
        // refuses delivery. Pending is cleared only after a current final capture.
        try requireCurrent()
        guard let snapshot = result.currentSnapshot else {
            throw NotebookUnifiedEditorError.acknowledgedCurrentStateUnavailable(operation.changes.operationID)
        }
        guard snapshot.reference == acknowledgement.document, !snapshot.nativeVersion.isEmpty,
              !Self.exact(snapshot.nativeVersion, operation.baseline.revision) else {
            throw NotebookUnifiedEditorError.invalidAcknowledgement(operation.changes.operationID)
        }
        latestObservedSnapshot = snapshot
        if acknowledgement.strength == .nativeReadbackVerified {
            guard let observed = acknowledgement.observedEditorVersion, Self.exact(observed, snapshot.nativeVersion) else {
                throw NotebookUnifiedEditorError.invalidAcknowledgement(operation.changes.operationID)
            }
        }
        let next = try await makeCapture(snapshot, capabilities: operation.capabilities,
                                   requiredBlockID: operation.baseline.projectionID)
        guard Self.exact(next.document.source, operation.changes.source ?? operation.baseline.source),
              Self.exact(next.document.title, operation.baseline.title),
              next.document.syntax == operation.baseline.syntax else {
            if acknowledgement.strength == .historicalMutation {
                committedResolution = next
                throw NotebookUnifiedEditorError.committedButAdvanced(
                    operationID: operation.changes.operationID, currentRevision: snapshot.nativeVersion)
            }
            throw NotebookUnifiedEditorError.invalidAcknowledgement(operation.changes.operationID)
        }
        capture = next
        pending = nil
        committedResolution = nil
        return next.document
    }

    private static func exact(_ lhs: String, _ rhs: String) -> Bool {
        lhs.utf8.elementsEqual(rhs.utf8)
    }
    private static func sameDocument(_ lhs: NotebookEditorDocument, _ rhs: NotebookEditorDocument) -> Bool {
        lhs == rhs && exact(lhs.source, rhs.source) && exact(lhs.title, rhs.title)
            && exact(lhs.documentID, rhs.documentID) && exact(lhs.projectionID, rhs.projectionID)
            && exact(lhs.revision, rhs.revision)
    }
    private static func sameChanges(_ lhs: NotebookEditorChanges, _ rhs: NotebookEditorChanges) -> Bool {
        lhs == rhs && exact(lhs.source ?? "", rhs.source ?? "")
            && exact(lhs.title ?? "", rhs.title ?? "")
    }
    private static func sameCreation(_ lhs: NotebookEditorCreateRequest, _ rhs: NotebookEditorCreateRequest) -> Bool {
        let reservationMatches: Bool
        switch (lhs.reservedDocumentID, rhs.reservedDocumentID) {
        case (nil, nil): reservationMatches = true
        case let (a?, b?): reservationMatches = exact(a, b)
        default: reservationMatches = false
        }
        return reservationMatches && lhs == rhs && exact(lhs.title, rhs.title) && exact(lhs.source, rhs.source)
    }
}
