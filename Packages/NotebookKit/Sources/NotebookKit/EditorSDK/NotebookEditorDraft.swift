import Foundation

/// Unsaved local editor content with host-reserved identity. No saved revision or native document
/// is manufactured. The host owns reservation and storage; beginDraft never calls that storage.
public struct NotebookEditorDraft: Sendable {
    public let documentID: String
    /// Presentation identity before creation. A provider may assign a different real block ID.
    public let projectionID: String
    public let operationID: UUID
    public let title: String
    public let source: String
    public let syntax: NoteSyntax
    public let opaqueContext: Data
    /// Unsaved drafts support text/title editing only. Assets require a saved authorized context.
    public let capabilities: NotebookEditorCapabilities

    public init(documentID: String, projectionID: String = "draft", operationID: UUID = UUID(),
                title: String, source: String = "", syntax: NoteSyntax = .markdown,
                opaqueContext: Data = Data(), capabilities: NotebookEditorCapabilities = .textEditing) {
        self.documentID = documentID
        self.projectionID = projectionID
        self.operationID = operationID
        self.title = title
        self.source = source
        self.syntax = syntax
        self.opaqueContext = opaqueContext
        self.capabilities = capabilities
    }
}

/// An authored commit whose original owner cannot deliver any CURRENT document content.
/// The host validates the provider's original proof; source similarity is never commit proof.
public struct NotebookEditorCommittedWithoutOwnership: Sendable {
    public let operationID: UUID
    public let documentID: String
    /// The pending editor projection; for creation, its reserved presentation projection.
    public let projectionID: String
    public let receipt: Data

    public init(operationID: UUID, documentID: String, projectionID: String, receipt: Data) {
        self.operationID = operationID
        self.documentID = documentID
        self.projectionID = projectionID
        self.receipt = receipt
    }
}

/// Original submitted input; a saved baseline remains historical after owner retirement.
public enum NotebookEditorRecoveryOperation: Sendable {
    case create(draft: NotebookEditorDraft, request: NotebookEditorCreateRequest)
    case save(basedOn: NotebookEditorDocument, changes: NotebookEditorChanges)
}

/// Explicit in-memory handoff to the host's EXISTING recovery persistence. No SDK serializer,
/// journal, database, replay loop or restoration of a retired storage authority is supplied.
public struct NotebookEditorRecoveryHandoff: Sendable {
    public let handoffID: UUID
    public let commit: NotebookEditorCommittedWithoutOwnership
    public let operation: NotebookEditorRecoveryOperation
    public let localTitle: String
    public let localSource: String
    public let syntax: NoteSyntax
    public let selection: NSRange
}

/// The host confirms exact durable recovery capture. This is not a current document revision
/// or an acknowledgement from a remote peer.
public struct NotebookEditorRecoveryAcknowledgement: Sendable {
    public let handoffID: UUID
    public let operationID: UUID
    public let durableReceipt: Data
    public init(handoffID: UUID, operationID: UUID, durableReceipt: Data) {
        self.handoffID = handoffID
        self.operationID = operationID
        self.durableReceipt = durableReceipt
    }
}

@MainActor
public protocol NotebookEditorRecoveryPersistence: AnyObject {
    /// Persist/recover idempotently by handoffID. Return only after the exact operation,
    /// original commit proof and latest local draft are durable. Never redispatch the mutation.
    func persistEditorRecovery(_ handoff: NotebookEditorRecoveryHandoff) async throws -> NotebookEditorRecoveryAcknowledgement
}


/// In-memory recovery values for an unknown first creation. The submitted request and later local
/// draft are separate; the host persists them through its existing recovery mechanism.
public struct NotebookEditorPendingCreationRecovery: Sendable {
    public let request: NotebookEditorCreateRequest
    public let latestDraft: NotebookEditorDraft
    public let selection: NSRange
    public init(request: NotebookEditorCreateRequest, latestDraft: NotebookEditorDraft, selection: NSRange) {
        self.request = request
        self.latestDraft = latestDraft
        self.selection = selection
    }
}
