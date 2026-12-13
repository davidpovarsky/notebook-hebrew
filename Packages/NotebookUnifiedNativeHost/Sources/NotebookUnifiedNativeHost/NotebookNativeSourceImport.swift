import Foundation
import PinkhaAnyHost
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Prepare once over the current original owner and retain its exact serialized
    /// operation in the caller's EXISTING durable journal before returning.
    ///
    /// The caller supplies the real importer source ID, batch operation ID and
    /// hashes. This API neither invents those identities nor upgrades source-v1's
    /// supported title/one-paragraph import to rich or atomic batch import.
    public func prepareSourceImport(
        _ input: AnyManagedSourceInput,
        serverReadableConsent: Bool,
        retainOperation: @escaping @Sendable (AnyManagedSourceOperation, Data) async throws -> Void
    ) async throws -> AnyManagedSourceOperation {
        try requireSourceWorkspace(input.source)
        return try await operations.withNativeOperation { service, _ in
            let operation = try service.prepareManagedSource(
                input, serverReadableConsent: serverReadableConsent)
            let bytes = try operation.serialized()
            try await retainOperation(operation, bytes)
            try Task.checkCancellation()
            return operation
        }
    }

    /// Dispatch only the immutable operation actually read back from the caller's
    /// original journal. The callback must load durable retained bytes, not simply
    /// re-serialize its argument. All journal awaits stay inside the owner's slot.
    ///
    /// retainOutcome is the original producer's durable-outcome hook. It runs
    /// before the native owner's final lifetime check. A later cancellation/error
    /// cannot erase that outcome or justify a replacement mutation ID.
    public func commitSourceImport(
        _ operation: AnyManagedSourceOperation,
        serverReadableConsent: Bool,
        loadRetainedOperation: @escaping @Sendable (AnyManagedSourceOperation) async throws -> Data,
        retainOutcome: @escaping @Sendable (AnyManagedSourceOutcome) async throws -> Void
    ) async throws -> AnyManagedSourceOutcome {
        try requireSourceWorkspace(operation.input.source)
        let expected = try operation.serialized()
        let retained = try await operations.withNativeOperation { _, _ in
            try await loadRetainedOperation(operation)
        }
        guard retained == expected else {
            throw UnifiedDocumentFailure.invalidInput("original source operation not retained exactly")
        }
        // Re-enter admission after the journal await. A child retired during that
        // readback must not admit a later native dispatch while its parent lives.
        return try await operations.withNativeOperation { service, _ in
            try await service.commitManagedSource(
                operation, serverReadableConsent: serverReadableConsent,
                retainOutcome: retainOutcome)
        }
    }

    /// Reconcile the exact bytes recovered from the original caller journal.
    /// The original endpoint is read-only: it cannot apply an absent operation,
    /// refresh a captured engineStartedAt/CAS, or turn inspection into a batch ACK.
    public func recoverSourceImport(
        retainedOperation: Data,
        serverReadableConsent: Bool,
        retainOutcome: @escaping @Sendable (AnyManagedSourceOutcome) async throws -> Void
    ) async throws -> AnyManagedSourceOutcome {
        let operation = try AnyManagedSourceOperation(restoring: retainedOperation)
        try requireSourceWorkspace(operation.input.source)
        return try await operations.withNativeOperation { service, _ in
            try await service.recoverManagedSource(
                operation, serverReadableConsent: serverReadableConsent,
                retainOutcome: retainOutcome)
        }
    }

    /// Resolve original source identity without creating a replacement logical ID.
    /// A resolved identity is not a commit/asset/item/batch acknowledgement.
    public func resolveSourceImport(_ source: AnyManagedSourceKey) async throws -> AnyManagedSourceOutcome {
        try requireSourceWorkspace(source)
        return try await operations.withNativeOperation { service, _ in
            try await service.resolveManagedSource(source)
        }
    }


    /// Inspect the original source identity of an existing native document.
    /// The producer keeps identity inspectable after an editor removes the
    /// importer paragraph. Inspection grants no overwrite, new source identity
    /// or operation/batch acknowledgement; currentState remains authoritative.
    public func inspectSourceImport(
        in document: UnifiedDocumentReference
    ) async throws -> AnyManagedSourceOutcome {
        guard document.scope == scope else { throw UnifiedDocumentFailure.invalidReference }
        let workspaceID = scope.workspaceID
        return try await operations.withNativeOperation { service, _ in
            let inspected = try await service.inspectManagedSource(
                objectID: document.nativeObjectID, workspaceID: workspaceID)
            guard inspected.reference.logicalID == document.logicalID else {
                throw UnifiedDocumentFailure.invalidReference
            }
            return inspected
        }
    }

    private func requireSourceWorkspace(_ source: AnyManagedSourceKey) throws {
        guard source.workspaceID.utf8.elementsEqual(scope.workspaceID.utf8) else {
            throw UnifiedDocumentFailure.invalidReference
        }
    }
}
