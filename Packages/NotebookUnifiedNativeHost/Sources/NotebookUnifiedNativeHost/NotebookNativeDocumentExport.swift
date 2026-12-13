import Foundation
import PinkhaAnyEngine
import PinkhaAnyHost
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Read the original full native snapshot for the host's existing exporter.
    /// It includes the original object, rich/unknown blocks, Markdown projection
    /// and typed native responses. No new transfer format or plain-text replacement
    /// of the authoritative native object is introduced.
    public func readExportSnapshot(
        _ document: UnifiedDocumentReference
    ) async throws -> UnifiedDocumentSnapshot {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.read(document)
        }
    }

    /// Keep the original bounded asset pagination/cursor semantics. The caller
    /// stages output in its existing export destination and publishes only after
    /// its complete export succeeds; a page is not whole-document completeness.
    public func readExportAssetPage(
        in document: UnifiedDocumentReference, after cursor: String? = nil
    ) async throws -> UnifiedAssetPage {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.assets(in: document, after: cursor)
        }
    }

    /// The original adapter validates signed document identity, asset scope and
    /// downloaded content/digest. Data stays bounded by the native asset contract.
    /// The same method supports the existing image/PDF/file preview or exporter.
    public func readExportAsset(
        _ asset: AnyManagedAssetReference, in document: UnifiedDocumentReference
    ) async throws -> Data {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.readAsset(asset, in: document)
        }
    }

    /// Enter the ORIGINAL structural asset Store over this same borrowed journal.
    /// Use its existing retain/prepare/status/commit/reference phases; retain no
    /// Store/facade or escaping task after this awaited callback.
    ///
    /// Original mode, native capability, selected owner and activation checks
    /// remain authoritative. Append and reference have separate durable outcomes;
    /// this is not an atomic rich-document or cross-dataset import transaction.
    public func withOriginalStructuralAssets<Value: Sendable>(
        in document: UnifiedDocumentReference,
        _ operation: @escaping @Sendable (AnyStructuralDocumentStore) async throws -> Value
    ) async throws -> Value {
        try requireExportScope(document)
        let workspaceID = scope.workspaceID
        return try await operations.withNativeOperation { service, journal in
            let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: workspaceID)
            return try await adapter.withNativeStructuralAssets(
                document, journal: journal, operation)
        }
    }

    private func requireExportScope(_ document: UnifiedDocumentReference) throws {
        guard document.scope == scope else { throw UnifiedDocumentFailure.invalidReference }
    }
}
