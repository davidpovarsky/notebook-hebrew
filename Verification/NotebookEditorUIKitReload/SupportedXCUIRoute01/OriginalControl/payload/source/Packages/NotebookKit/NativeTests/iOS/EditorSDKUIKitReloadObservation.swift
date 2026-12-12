#if os(iOS)
import Foundation

/// Measurements made inside the original native app, transported only by its
/// test-only native status label. There is no activation command in this protocol.
struct EditorSDKUIKitReloadObservation: Codable {
    struct LoadCompletion: Codable {
        let documentUnchanged: Bool
        let sourceUTF8Base64: String
        let loadCount: Int
        let embeddedContentLoadCount: Int
    }

    let schema: Int
    let runID: String
    let scenario: String
    let commandSequence: Int
    let observationSequence: Int
    let phase: String
    let failure: String?
    let windowIdentifier: String
    let windowFrame: [Double]
    let applicationActive: Bool
    let sceneForegroundActive: Bool
    let keyWindow: Bool
    let windowHidden: Bool
    let editorAttachedToOwnedWindow: Bool
    let editorDescendsFromOwnedWindow: Bool
    let originalControllerRetained: Bool
    let statusAttachedToOwnedWindow: Bool
    let documentUnchanged: Bool
    let sourceUTF8Base64: String
    let initialLoadCount: Int
    let loadCount: Int
    let embeddedContentLoadCount: Int
    let created: Int
    let dismantled: Int
    let probeCount: Int
    let firstProbeAttachedToOwnedWindow: Bool
    let firstProbeDetached: Bool
    let lastProbeAttachedToOwnedWindow: Bool
    let attachedProbeCount: Int
    let editedEvents: Int
    let activationEvents: Int
    let callbackError: String?
    let writes: Int
    let editingAuthorityRevoked: Bool
    let checkpointOutcome: String
    let loadCompletion: LoadCompletion?
}
#endif
