import Foundation
import PinkhaAnyEngine
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Attach an ordinary managed asset using the original uploader, selected
    /// snapshot/CAS, operation identity, protected journal and native readback.
    /// The snapshot and file grant no authority outside their original owner.
    ///
    /// The host keeps its existing immutable import item, operation ID and source
    /// file. The original uploader owns reservation/reconciliation and the verified
    /// asset outcome. It may finish a write before a later cancellation/error;
    /// neither a thrown error nor an absent callback authorizes a replacement
    /// mutation ID or implies that the asset was not committed.
    ///
    /// retainOutcome receives the ORIGINAL verified receipt before this child's
    /// final admission check. The caller must retain that receipt under the same
    /// operation in its existing durable importer journal. Its callback may fail
    /// or this child may retire afterward without erasing the original outcome.
    /// This callback is not a new asset wire schema, atomic rich-document import,
    /// item/batch ACK or permission to publish partial import output.
    ///
    /// The callback is awaited inside the original workspace operation. It must
    /// not close/drain that owner or start work escaping the awaited callback.
    public func attachImportedAsset(
        to snapshot: UnifiedDocumentSnapshot,
        operationID: UUID,
        fileURL: URL,
        name: String,
        mime: String,
        serverReadableConsent: Bool,
        retainOutcome: @escaping @Sendable (AnyManagedAssetReference) async throws -> Void
    ) async throws -> AnyManagedAssetReference {
        guard snapshot.reference.scope == scope else {
            throw UnifiedDocumentFailure.invalidReference
        }
        return try await operations.withOperation { adapter, _ in
            let outcome = try await adapter.attachAsset(
                to: snapshot, operationID: operationID, fileURL: fileURL,
                name: name, mime: mime, serverReadableConsent: serverReadableConsent)
            // Preserve a verified original write before the final child fence.
            // No post-write cancellation check is inserted ahead of retention.
            try await retainOutcome(outcome)
            return outcome
        }
    }
}
