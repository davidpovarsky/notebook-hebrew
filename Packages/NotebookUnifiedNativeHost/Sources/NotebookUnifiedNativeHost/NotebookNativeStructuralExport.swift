import Foundation
import PinkhaAnyHost
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Discover the original structural-reference reader independently of append,
    /// reference mutation, or writer activation. Availability grants no write.
    public func readExportStructuralAssetCapabilities(
        in document: UnifiedDocumentReference
    ) async throws -> AnyStructuralManagedAssetReadCapabilities {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.nativeStructuralAssetReadCapabilities(document)
        }
    }

    /// Read the original rich window and its typed image/PDF/file references.
    /// The selected epoch comes from the original renderer; it is never recaptured
    /// or replaced here. Unsupported rows and their opaque native values remain
    /// in the returned original window.
    public func readExportStructuralAssetReferences(
        in document: UnifiedDocumentReference, epochCID: String
    ) async throws -> AnyStructuralManagedAssetReferenceRead {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.readNativeStructuralAssetReferences(
                document, epochCID: epochCID)
        }
    }

    /// A retained witness is comparison data, not access authority. Check its
    /// original account/Space/object before the existing bounded native reader
    /// revalidates signed document identity, current ACL and downloaded digest.
    public func readExportStructuralAssetContent(
        _ record: AnyStructuralManagedAssetRecord,
        in document: UnifiedDocumentReference
    ) async throws -> Data {
        try requireExportScope(document)
        guard record.accountID.utf8.elementsEqual(scope.accountID.utf8),
              record.spaceID.utf8.elementsEqual(scope.spaceID.utf8),
              record.objectID.utf8.elementsEqual(document.nativeObjectID.utf8),
              record.asset.objectID.utf8.elementsEqual(document.nativeObjectID.utf8) else {
            throw UnifiedDocumentFailure.invalidReference
        }
        return try await readExportAsset(record.asset, in: document)
    }

    /// Stage the original rich window and each supported referenced asset in the
    /// caller's existing export destination. Each bounded content read and caller
    /// callback finishes before the next begins; no worker or borrowed facade
    /// escapes this call. Every callback re-enters this child's admission.
    ///
    /// The final original read must match the initial native window. Any error,
    /// cancellation, revocation or changed window leaves partial output staged;
    /// the caller must not publish it as a completed export. The callbacks must
    /// preserve opaque rows supplied to stageWindow and report their own write
    /// failures. This adds no transfer schema, atomic native transaction, batch
    /// acknowledgement or automatic publication.
    @discardableResult
    public func stageStructuralExport(
        in document: UnifiedDocumentReference,
        epochCID: String,
        stageWindow: @escaping @Sendable (AnyStructuralManagedAssetReferenceRead) async throws -> Void,
        stageAsset: @escaping @Sendable (AnyStructuralManagedAssetReferenceReadRow, Data) async throws -> Void
    ) async throws -> AnyStructuralManagedAssetReferenceRead {
        let initial = try await readExportStructuralAssetReferences(
            in: document, epochCID: epochCID)
        try await operations.withNativeOperation { _, _ in
            try await stageWindow(initial)
        }
        for row in initial.references {
            // Non-asset/unsupported native rows remain in the exact window
            // delivered above; they are never converted to replacement text.
            guard let reference = row.reference else { continue }
            let bytes = try await readExportStructuralAssetContent(
                reference.assetRecord, in: document)
            try await operations.withNativeOperation { _, _ in
                try await stageAsset(row, bytes)
            }
        }
        let current = try await readExportStructuralAssetReferences(
            in: document, epochCID: epochCID)
        try initial.requireSameWindow(current.window)
        return initial
    }
}
