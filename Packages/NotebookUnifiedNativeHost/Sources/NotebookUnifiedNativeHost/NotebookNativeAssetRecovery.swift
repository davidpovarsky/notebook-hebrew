import Foundation
import PinkhaAnyEngine
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Recover the status of one original managed attachment after its result or
    /// caller retention became uncertain. This requires the original producer's
    /// explicit reconcileAssetAttachment API; an older SDK cannot supply it.
    ///
    /// Keep the ORIGINAL snapshot, operation UUID, selected bytes, filename,
    /// MIME and consent. A newer document version does not refresh those inputs.
    /// The original owner generation/run and signed document identity still
    /// apply. This method creates no replacement operation or journal.
    ///
    /// Nil means the original protected journal has no identical operation.
    /// It does not invoke retainOutcome, reserve an intention, dispatch a new
    /// attachment or authorize retry with a new UUID.
    ///
    /// A non-nil original verified receipt is passed to retainOutcome inside the
    /// original workspace operation, before the final child admission fence.
    /// The host retains it under the SAME operation in its existing importer
    /// journal. Callback failure or later child retirement cannot erase a native
    /// write. Neither status nor this callback is an item/batch ACK or evidence
    /// of a new editor write or peer convergence.
    ///
    /// The callback must finish within this awaited operation. It must not close
    /// or drain the original owner or start work escaping the callback.
    public func reconcileImportedAsset(
        to originalSnapshot: UnifiedDocumentSnapshot,
        operationID: UUID,
        fileURL: URL,
        name: String,
        mime: String,
        serverReadableConsent: Bool,
        retainOutcome: @escaping @Sendable (AnyManagedAssetReference) async throws -> Void
    ) async throws -> AnyManagedAssetReference? {
        guard originalSnapshot.reference.scope == scope else {
            throw UnifiedDocumentFailure.invalidReference
        }
        return try await operations.withOperation { adapter, _ -> AnyManagedAssetReference? in
            guard let outcome = try await adapter.reconcileAssetAttachment(
                to: originalSnapshot, operationID: operationID, fileURL: fileURL,
                name: name, mime: mime, serverReadableConsent: serverReadableConsent) else {
                return nil
            }
            // Do not insert a child/cancellation fence ahead of actual retention.
            try await retainOutcome(outcome)
            return outcome
        }
    }
}
