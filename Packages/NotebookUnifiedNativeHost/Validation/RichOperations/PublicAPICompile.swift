// Compile-only consumer of the public modules; not an XCTest or a native run.
// The original hosted consumer build must explicitly include this file before
// public API compilation can be claimed. No test setup or writer is substituted.
import NotebookUnifiedNativeHost
import PinkhaAnyHost
import UnifiedDocumentsSDK

@MainActor
func notebookOriginalRichPublicAPI(
    editor: NotebookNativeManagedEditor,
    reference: UnifiedDocumentReference,
    captured: AnyStructuralRichCaptureRequest
) async throws -> AnyStructuralRichOperationObservation {
    let _: AnyStructuralRichCapabilities = try await editor.richOperationCapabilities(in: reference)
    return try await editor.withOriginalRichDocument(in: reference) { document in
        let _: UnifiedDocumentReference = await document.document
        let _: Bool = await document.isCurrent
        let _: AnyStructuralRichReadObservation = try await document.readRich()
        let _: AnyStructuralRichOperationObservation = try await document.prepareRich(captured)
        let _: AnyStructuralRichRetainedInput = try await document.retainedRichInput(
            operationID: captured.operationID)
        let _: AnyStructuralRichOperationObservation = try await document.prepareRich(
            operationID: captured.operationID)
        let _: AnyStructuralRichOperationObservation = try await document.commitRich(
            operationID: captured.operationID)
        return try await document.richStatus(operationID: captured.operationID)
    }
}
