import NotebookUnifiedDocuments
import PinkhaAnyHost
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Read the original native declaration. It is not a writer lease or an
    /// application acceptance receipt; the original SDK checks it again on entry.
    public func richOperationCapabilities(
        in document: UnifiedDocumentReference
    ) async throws -> AnyStructuralRichCapabilities {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.nativeRichCapabilities(document)
        }
    }

    /// Keep one original rich document Store for this editor's awaited scope.
    /// The authenticated native owner, signed identity, mutation qualification,
    /// original journal and Store busy guard remain authoritative.
    ///
    /// The host keeps this body suspended for its actual rich-editor work and
    /// cancels/joins its caller before unregistering the editor. Every document
    /// method checks this child's admission before entering the original operation
    /// and before delivery. An already admitted effect can complete after retirement.
    /// Return/error retires the borrowed facade; the original SDK then revokes
    /// and drains the Store. No Store is exposed to escape this scope.
    ///
    /// This scope neither activates an epoch nor resumes or commits an operation.
    /// The caller explicitly uses the original captured request/operation ID.
    /// An error after a native write does not roll it back or authorize a new ID:
    /// original durable input and native observations remain in the same journal.
    /// No item/batch/sync acknowledgement or whole-document import is introduced.
    ///
    /// Do not close/drain the workspace or start unjoined tasks from this body.
    public func withOriginalRichDocument<Value: Sendable>(
        in document: UnifiedDocumentReference,
        _ body: @escaping @Sendable (NotebookNativeRichDocument) async throws -> Value
    ) async throws -> Value {
        try requireExportScope(document)
        let workspaceID = scope.workspaceID
        let operations = self.operations
        return try await operations.withRichDocumentOperation { service, journal in
            let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: workspaceID)
            return try await adapter.withNativeRichDocument(document, journal: journal) { store in
                let borrowed = await NotebookNativeRichDocument(
                    document: document, store: store, operations: operations)
                return try await borrowed.performBody(body)
            }
        }
    }
}

/// This editor's temporary access to the ORIGINAL scoped rich Store.
/// All inputs/results are original public SDK types. No engine, store, journal,
/// identity, operation envelope or recovery policy is implemented here.
@MainActor
public final class NotebookNativeRichDocument {
    public let document: UnifiedDocumentReference
    public var isCurrent: Bool { store != nil && operations?.isCurrent == true }

    private var store: AnyStructuralDocumentStore?
    private weak var operations: NotebookNativeWorkspaceOperations?

    fileprivate init(
        document: UnifiedDocumentReference,
        store: AnyStructuralDocumentStore,
        operations: NotebookNativeWorkspaceOperations
    ) {
        self.document = document
        self.store = store
        self.operations = operations
    }

    /// Uses only the original reader's epoch selection. Captured requests retain
    /// their exact epoch/window; no retry refreshes their comparison inputs.
    public func readRich(epochCID: String? = nil) async throws
        -> AnyStructuralRichReadObservation {
        try await withCurrentStore { try await $0.readRich(epochCID: epochCID) }
    }

    /// Original capture/preparation only; it does not commit the proposed change.
    public func prepareRich(_ input: AnyStructuralRichCaptureRequest) async throws
        -> AnyStructuralRichOperationObservation {
        try await withCurrentStore { try await $0.prepareRich(input) }
    }

    /// Continue the first retained request without capturing replacement input.
    public func prepareRich(operationID: String) async throws
        -> AnyStructuralRichOperationObservation {
        try await withCurrentStore { try await $0.prepareRich(operationID: operationID) }
    }

    public func commitRich(operationID: String) async throws
        -> AnyStructuralRichOperationObservation {
        try await withCurrentStore { try await $0.commitRich(operationID: operationID) }
    }

    /// Original status/reconciliation; no capture, prepare or append is inferred.
    public func richStatus(operationID: String) async throws
        -> AnyStructuralRichOperationObservation {
        try await withCurrentStore { try await $0.richStatus(operationID: operationID) }
    }

    public func retainedRichInput(operationID: String) async throws
        -> AnyStructuralRichRetainedInput {
        try await withCurrentStore { try await $0.retainedRichInput(operationID: operationID) }
    }

    private func requireCurrentStore() throws -> AnyStructuralDocumentStore {
        guard isCurrent, let store else { throw NotebookUnifiedEditorError.ownerRevoked }
        try Task.checkCancellation()
        return store
    }

    private func withCurrentStore<Value: Sendable>(
        _ operation: @Sendable (AnyStructuralDocumentStore) async throws -> Value
    ) async throws -> Value {
        let original = try requireCurrentStore()
        let value = try await operation(original)
        // The original journal already owns any captured/native outcome. This
        // delivery fence must not be treated as rollback of a committed effect.
        _ = try requireCurrentStore()
        return value
    }

    fileprivate func performBody<Value: Sendable>(
        _ body: @Sendable (NotebookNativeRichDocument) async throws -> Value
    ) async throws -> Value {
        do {
            _ = try requireCurrentStore()
            let value = try await body(self)
            _ = try requireCurrentStore()
            store = nil
            return value
        } catch {
            store = nil
            throw error
        }
    }
}
