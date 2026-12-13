import Foundation
import PinkhaAnyHost
import UnifiedDocumentsSDK

extension NotebookNativeManagedEditor {
    /// Discover typed rich reads independently of mutation qualification.
    public func readExportRichCapabilities(
        in document: UnifiedDocumentReference
    ) async throws -> AnyStructuralRichReadCapabilities {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.nativeRichReadCapabilities(document)
        }
    }

    /// Read the original rich styles and complete native window under the
    /// current child, signed document identity and existing native owner.
    /// An explicit epoch stays bound to the original document/renderer. Omitting
    /// it uses only the native reader's locked sole-active-epoch discovery;
    /// this method never creates or activates an epoch.
    public func readExportRichDocument(
        in document: UnifiedDocumentReference, epochCID: String? = nil
    ) async throws -> AnyStructuralRichReadObservation {
        try requireExportScope(document)
        return try await operations.withOperation { adapter, _ in
            try await adapter.readNativeRichDocument(document, epochCID: epochCID)
        }
    }

    /// Stage one coherent rich window with its original typed asset references
    /// and bounded content. The existing structural exporter retains the asset
    /// loop, digest checks, final asset window check and per-callback child fence.
    ///
    /// Rich styles and references must join the same original window before the
    /// first caller callback. A final typed rich read checks the window again.
    /// The caller must preserve every opaque/unsupported row and leave any
    /// partial result staged if this method throws. No new format, journal,
    /// atomic transaction, batch acknowledgement or publication is introduced.
    @discardableResult
    public func stageRichExport(
        in document: UnifiedDocumentReference,
        epochCID: String? = nil,
        stageWindow: @escaping @Sendable (
            AnyStructuralRichReadObservation, AnyStructuralManagedAssetReferenceRead
        ) async throws -> Void,
        stageAsset: @escaping @Sendable (AnyStructuralManagedAssetReferenceReadRow, Data) async throws -> Void
    ) async throws -> AnyStructuralRichReadObservation {
        let rich = try await readExportRichDocument(in: document, epochCID: epochCID)
        // Discovery occurs only in the first original read. Every later read
        // must use that returned epoch, even if the active epoch changes.
        let selectedEpoch = rich.window.editor.epochCID
        _ = try await stageStructuralExport(in: document, epochCID: selectedEpoch,
            stageWindow: { assets in
                try rich.requireSameWindow(assets.window)
                try await stageWindow(rich, assets)
            }, stageAsset: stageAsset)
        let current = try await readExportRichDocument(in: document, epochCID: selectedEpoch)
        try rich.requireSameWindow(current)
        return rich
    }
}
