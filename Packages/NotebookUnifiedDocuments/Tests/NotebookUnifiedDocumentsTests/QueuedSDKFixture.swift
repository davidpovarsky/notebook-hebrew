import Foundation
import PinkhaAnyHost
@testable import UnifiedDocumentsSDK

// Only the original queued-entry value still lacks a public fixture initializer.
// Production and the other external consumer fixtures use public SDK APIs only.
@MainActor
extension OriginalSDKFixtures {
    func queued(operationID: UUID, state: AnyManagedDocumentOutboxState, text: String) -> UnifiedQueuedTextEdit {
        .init(operationID: operationID, document: reference, blockID: "paragraph", text: text,
              originalNativeVersion: readable.nativeVersion, originalResponses: readable.responses,
              state: state, attemptedNativeRequest: state == .captured ? nil : Data("original retained request".utf8),
              nativeReceipt: state == .nativeAccepted ? Data("original retained receipt".utf8) : nil)
    }

}
