import Foundation
import SwiftUI
import Observation
import NotebookKit
import HanlinPresentationKit
import HanlinRichUI
import HanlinChatUI

/// The original Hanlin identity is the authority scope. Notebook owns all native revisions/CAS.
public typealias NotebookInlineMiniAppActionHandler = @MainActor (
    PresentationMessageIdentity, PresentationAction
) async throws -> PresentationValue

public enum NotebookInlineMiniAppError: Error, Equatable, Sendable {
    case invalidUTF8, unsupportedOriginalFields, identityMismatch, unapprovedProfile, originalMediaPolicyUnavailable
    case revoked, actionNotAuthorized, invalidActionTarget
}

/// The native draft effect remains available if its renderer was retired while that edit
/// was being delivered. This is not a durable-save receipt or a second replay store.
public struct NotebookInlineMiniAppNativeStagingError: Error {
    public let nativeResult: NotebookEmbeddedContentStagingResult
    public let deliveryError: any Error

    public init(nativeResult: NotebookEmbeddedContentStagingResult, deliveryError: any Error) {
        self.nativeResult = nativeResult
        self.deliveryError = deliveryError
    }
}

/// A consumer of the original published Hanlin declarative document components.
/// No alternate renderer, interpreter, authoring language, state store or network bridge.
@MainActor
public enum NotebookInlineMiniApps {
    public static let appID = "notebook"

    public static func makeContent(documentID: UUID, instanceID: UUID = UUID(),
                                   title: String, source: String = "", plainText: String = "") throws -> NotebookEmbeddedContent {
        let document = try OpenUICatalogs.richDocument(appID: appID, containerID: documentID,
                                                       documentID: instanceID, source: source,
                                                       plainText: plainText, capabilities: [])
        return try content(document: document, title: title)
    }

    /// Accepts the original authoring/editor result without discarding its original snapshot.
    public static func content(document: HanlinRichDocument, title: String) throws -> NotebookEmbeddedContent {
        guard document.identity.appID == appID else { throw NotebookInlineMiniAppError.identityMismatch }
        try document.validate(expectedIdentity: document.identity)
        try validateLiveProfile(document)
        let payload = Data(try document.encodedJSON().utf8)
        return try NotebookEmbeddedContent(documentID: document.identity.conversationID,
                                           instanceID: document.identity.messageID, appID: appID,
                                           title: title, fallbackSummary: summary(document.plainText),
                                           payload: payload)
    }

    /// Explicit duplication remaps only through the original SDK. An ordinary copied source block
    /// is not silently converted into an independent app or granted another document's authority.
    public static func duplicate(_ content: NotebookEmbeddedContent, documentID: UUID,
                                 instanceID: UUID = UUID()) throws -> NotebookEmbeddedContent {
        let original = try validatedDocument(content)
        let identity = PresentationMessageIdentity(appID: appID, conversationID: documentID, messageID: instanceID)
        let copy = try original.reidentified(to: identity)
        return try self.content(document: copy, title: content.reference.title)
    }

    public static func validatedDocument(_ content: NotebookEmbeddedContent) throws -> HanlinRichDocument {
        guard content.reference.appID == appID else { throw NotebookInlineMiniAppError.identityMismatch }
        let identity = PresentationMessageIdentity(appID: appID,
            conversationID: content.reference.documentID, messageID: content.reference.instanceID)
        return try decodePreserving(content.payload, expected: identity)
    }

    /// No host action is enabled by default. A supplied handler is an explicit, per-instance grant
    /// boundary and must itself authorize each action before performing any privileged effect.
    public static func factory(perform: NotebookInlineMiniAppActionHandler? = nil,
                               onStagingError: (@MainActor (any Error) -> Void)? = nil,
                               invalidateActions: (@MainActor () -> Void)? = nil) -> NotebookEmbeddedContentFactory {
        { content, changed in
            try presentation(content: content, changed: changed, perform: perform,
                             onStagingError: onStagingError, invalidateActions: invalidateActions)
        }
    }

    /// Uses the exact native editor, note and renderer-generation capability issued by
    /// Workspace. The original RichDocument editor and lifecycle remain the renderer.
    public static func boundFactory(perform: NotebookInlineMiniAppActionHandler? = nil,
                                    onStagingError: (@MainActor (any Error) -> Void)? = nil,
                                    invalidateActions: (@MainActor () -> Void)? = nil) -> NotebookEmbeddedContentBoundFactory {
        { content, access in
            let session = try NotebookInlineMiniAppSession(content: content, access: access,
                handler: perform, onStagingError: onStagingError)
            return presentation(session: session, invalidateActions: invalidateActions)
        }
    }

    /// The original UI/lifecycle adapter used by the legacy callback factory.
    static func presentation(content: NotebookEmbeddedContent,
                             changed: @escaping NotebookEmbeddedContentChangeHandler,
                             perform: NotebookInlineMiniAppActionHandler?,
                             onStagingError: (@MainActor (any Error) -> Void)?,
                             invalidateActions: (@MainActor () -> Void)? = nil) throws -> NotebookEmbeddedContentPresentation {
        let session = try NotebookInlineMiniAppSession(content: content, changed: changed,
                                                       handler: perform, onStagingError: onStagingError)
        return presentation(session: session, invalidateActions: invalidateActions)
    }

    /// Both factories share one original controller, editor and retirement lifecycle.
    static func presentation(session: NotebookInlineMiniAppSession,
                             invalidateActions: (@MainActor () -> Void)? = nil) -> NotebookEmbeddedContentPresentation {
        NotebookEmbeddedContentPresentation(
            view: AnyView(NotebookOriginalInlineMiniAppView(session: session)),
            commitPendingChanges: { try await session.commitPendingChanges() },
            replaceDocument: { invalidateActions?(); try session.replaceDocument($0) },
            revoke: { invalidateActions?(); session.revoke() },
            hasPendingChanges: { session.controller.hasPendingChanges || session.stagingError != nil })
    }

    static func decodePreserving(_ payload: Data, expected: PresentationMessageIdentity) throws -> HanlinRichDocument {
        guard payload.count <= HanlinRichDocument.maximumDocumentBytes,
              let source = String(data: payload, encoding: .utf8) else {
            throw NotebookInlineMiniAppError.invalidUTF8
        }
        let document = try HanlinRichDocument.decodeJSON(source, expectedIdentity: expected)
        try validateLiveProfile(document)
        // Codable intentionally has no unknown-field preservation contract. Compare normalized
        // JSON structures before enabling editing; keep unrecognized input opaque in the note.
        let originalJSON = try JSONSerialization.jsonObject(with: payload)
        let emittedJSON = try JSONSerialization.jsonObject(with: Data(try document.encodedJSON().utf8))
        let options: JSONSerialization.WritingOptions = [.sortedKeys, .withoutEscapingSlashes]
        guard try JSONSerialization.data(withJSONObject: normalizedJSON(originalJSON), options: options)
                == JSONSerialization.data(withJSONObject: normalizedJSON(emittedJSON), options: options) else {
            throw NotebookInlineMiniAppError.unsupportedOriginalFields
        }
        return document
    }

    static func validateLiveProfile(_ document: HanlinRichDocument) throws {
        let host = try OpenUICatalogs.host(appID: appID, capabilities: [])
        let current = try ProfileResolver.resolve(host: host, conversationID: document.identity.conversationID)
        guard document.snapshot.profile == current else { throw NotebookInlineMiniAppError.unapprovedProfile }
    }

    /// Original public Codable types declare only these arrays as Sets. Their serialization order
    /// is not stable. Preserve order everywhere else, especially inside user state values.
    private static let setPaths: Set<String> = [
        "snapshot.expandedActivityIDs",
        "snapshot.profile.capabilities", "snapshot.profile.renderTargets",
        "snapshot.profile.profile.capabilities", "snapshot.profile.profile.renderTargets",
        "snapshot.profile.catalogs.*.renderTargets",
        "snapshot.profile.catalogs.*.componentDefinitions.*.requirements.platforms",
        "snapshot.profile.catalogs.*.componentDefinitions.*.requirements.renderTargets",
        "snapshot.profile.catalogs.*.componentDefinitions.*.requirements.requiredHostCapabilities",
        "snapshot.profile.catalogs.*.componentDefinitions.*.requirements.accessibility.requiredBehaviors"
    ]

    static func normalizedJSON(_ value: Any, path: [String] = []) -> Any {
        if let object = value as? [String: Any] {
            return object.reduce(into: [String: Any]()) { result, item in
                result[item.key] = normalizedJSON(item.value, path: path + [item.key])
            }
        }
        if let array = value as? [Any] {
            let normalized = array.map { normalizedJSON($0, path: path + ["*"]) }
            if setPaths.contains(path.joined(separator: ".")), let strings = normalized as? [String] {
                return strings.sorted { $0.utf8.lexicographicallyPrecedes($1.utf8) }
            }
            return normalized
        }
        return value
    }

    /// Only the preview is shortened; the full original fallback stays in the original payload.
    static func summary(_ text: String) -> String {
        guard text.utf8.count > 4096 else { return text }
        var result = ""
        var bytes = 0
        for character in text {
            let length = String(character).utf8.count
            guard bytes + length <= 4093 else { break }
            result.append(character)
            bytes += length
        }
        return result + "…"
    }
}

@MainActor @Observable
final class NotebookInlineMiniAppSession {
    var document: HanlinRichDocument
    let controller = HanlinRichDocumentController()
    private(set) var isRevoked = false
    @ObservationIgnored private(set) var stagingError: (any Error)?
    private(set) var generation = UUID()
    @ObservationIgnored private let identity: PresentationMessageIdentity
    @ObservationIgnored private let changed: NotebookEmbeddedContentChangeHandler?
    @ObservationIgnored private let nativeAccess: NotebookEmbeddedContentAccess?
    @ObservationIgnored private var nativeReference: NotebookEmbeddedContentReference
    @ObservationIgnored private let handler: NotebookInlineMiniAppActionHandler?
    @ObservationIgnored private let onStagingError: (@MainActor (any Error) -> Void)?

    init(content: NotebookEmbeddedContent, changed: @escaping NotebookEmbeddedContentChangeHandler,
         handler: NotebookInlineMiniAppActionHandler?,
         onStagingError: (@MainActor (any Error) -> Void)? = nil) throws {
        let document = try NotebookInlineMiniApps.validatedDocument(content)
        self.document = document
        identity = document.identity
        self.changed = changed
        nativeAccess = nil
        nativeReference = content.reference
        self.handler = handler
        self.onStagingError = onStagingError
    }

    init(content: NotebookEmbeddedContent, access: NotebookEmbeddedContentAccess,
         handler: NotebookInlineMiniAppActionHandler?,
         onStagingError: (@MainActor (any Error) -> Void)? = nil) throws {
        let document = try NotebookInlineMiniApps.validatedDocument(content)
        try access.requireSnapshot(reference: content.reference, payload: content.payload)
        self.document = document
        identity = document.identity
        changed = nil
        nativeAccess = access
        nativeReference = content.reference
        self.handler = handler
        self.onStagingError = onStagingError
    }

    /// Original renderer onChange is synchronous and non-throwing. Retain a failed native stage so
    /// the later original input commit can never turn it into a successful save/close.
    /// Retained authoring sheets must keep their captured native generation.
    /// The original editor checks this validator around input and binding writes.
    func authoringBinding() -> (document: Binding<HanlinRichDocument>,
                                validate: @MainActor () throws -> Void,
                                apply: @MainActor (HanlinRichDocument) throws -> Void) {
        let expected = generation
        return (Binding(get: { self.document }, set: { _ = self.stage($0, expected: expected) }),
                { try self.requireLive(expected) },
                { try self.stage($0, expected: expected).get() })
    }

    func receive(_ next: HanlinRichDocument) {
        _ = stage(next, expected: generation)
    }

    /// The returned result belongs to this exact native stage, even if reporting
    /// its error reenters the host. It is never a durable persistence receipt.
    private func stage(_ next: HanlinRichDocument, expected: UUID) -> Result<Void, any Error> {
        var nativeResult: NotebookEmbeddedContentStagingResult?
        do {
            try requireLive(expected)
            try next.validate(expectedIdentity: identity)
            try NotebookInlineMiniApps.validateLiveProfile(next)
            let payload = Data(try next.encodedJSON().utf8)
            let summary = NotebookInlineMiniApps.summary(next.plainText)
            if let nativeAccess {
                let current = try nativeAccess.readContent()
                // Preserve the legacy no-op behavior without adopting a newer native revision.
                if current.reference == nativeReference, current.payload == payload,
                   current.reference.fallbackSummary.utf8.elementsEqual(summary.utf8) {
                    try nativeAccess.requireSnapshot(reference: nativeReference, payload: payload)
                } else {
                    let result = nativeAccess.stage(expected: nativeReference, payload: payload,
                                                    fallbackSummary: summary, operationID: UUID())
                    nativeResult = result
                    switch result {
                    case .notApplied(let error), .unresolved(let error):
                        throw error
                    case .applied(let content, _):
                        // Native TextKit may synchronously Undo, replace, close or apply a
                        // newer edit. Keep that actual effect; publish only to this generation.
                        try requireLive(expected)
                        try nativeAccess.requireSnapshot(reference: content.reference, payload: content.payload)
                        nativeReference = content.reference
                    }
                }
            } else if let changed {
                try changed(payload, summary)
            } else {
                throw NotebookInlineMiniAppError.revoked
            }
            // A legacy callback can also synchronously retire this original emission.
            try requireLive(expected)
            document = next
            stagingError = nil
            return .success(())
        } catch {
            // This transient delivery error preserves the actual native result. The
            // original editor alone retains its staged commit and performs the disk save.
            let deliveredError: any Error
            if let nativeResult {
                deliveredError = NotebookInlineMiniAppNativeStagingError(
                    nativeResult: nativeResult, deliveryError: error)
            } else {
                deliveredError = error
            }
            // A successor generation must not inherit the retired callback's error.
            if generation == expected { stagingError = deliveredError }
            onStagingError?(deliveredError)
            return .failure(deliveredError)
        }
    }

    func commitPendingChanges() async throws {
        let expected = generation
        try requireLive(expected)
        try await controller.commitPendingChanges()
        try requireLive(expected)
        if let stagingError { throw stagingError }
        // NoteDocument's own persistence receipt follows this method in the native editor.
    }

    func replaceDocument(_ payload: Data) throws {
        try requireLive(generation)
        let next = try NotebookInlineMiniApps.decodePreserving(payload, expected: identity)
        let current = try nativeAccess?.readContent()
        if let current, current.payload != payload { throw NotebookEmbeddedContentError.staleRevision }
        try controller.replaceDocument(next)
        if let current { nativeReference = current.reference }
        generation = UUID()
        document = next
        stagingError = nil
    }

    func revoke() {
        isRevoked = true
        generation = UUID()
    }

    func perform(_ action: PresentationAction) async throws -> PresentationValue {
        let expected = generation
        try requireLive(expected)
        guard action.identity == identity else { throw NotebookInlineMiniAppError.identityMismatch }
        guard let handler else { throw NotebookInlineMiniAppError.actionNotAuthorized }
        guard document.parts.contains(where: { part in
            guard part.id == action.partID else { return false }
            if case .openUI = part.payload { return true }
            return false
        }) else { throw NotebookInlineMiniAppError.invalidActionTarget }
        let result = try await handler(identity, action)
        try requireLive(expected)
        return result
    }

    private func requireLive(_ expected: UUID) throws {
        guard !isRevoked, generation == expected else { throw NotebookInlineMiniAppError.revoked }
        try nativeAccess?.requireCurrent()
    }
}

@MainActor
private struct NotebookOriginalInlineMiniAppView: View {
    @Bindable var session: NotebookInlineMiniAppSession

    var body: some View {
        // The native note owns the retired fallback. Revocation must remove
        // this editor, never create another original renderer for the new ID.
        if !session.isRevoked {
            let authoring = session.authoringBinding()
            HanlinRichDocumentEditor(document: authoring.document, controller: session.controller,
                                     configuration: .init(mediaPolicy: .bundledOnly),
                                     validateBinding: authoring.validate,
                                     applyDocument: authoring.apply, perform: session.perform)
                // An authoritative Undo/Redo retires old editor sheets even when
                // its document bytes are identical. The validator fences callbacks
                // synchronously, before SwiftUI mounts the replacement editor.
                .id(session.generation)
        }
    }
}
