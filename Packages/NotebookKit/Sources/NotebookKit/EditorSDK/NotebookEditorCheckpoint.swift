import Foundation

/// One complete original editor projection retained in memory for a coordinated editor change.
/// Saved provider state is kept verbatim. An unsaved reservation is not a saved revision.
public enum NotebookEditorCheckpointContext: Sendable {
    case saved(NotebookEditorDocument)
    case unsaved(NotebookEditorDraft)
}

/// A nonterminal capture of the original editor, including its unsaved rich source and selection.
/// It is not a document format, storage receipt, asset permission or serialization API. Only an
/// original session can issue it. The source stays alive and frozen until cancellation or an
/// explicitly validated transfer; callers retain this value if target preparation fails.
public struct NotebookEditorDraftCheckpoint: Sendable {
    public let checkpointID: UUID
    public let context: NotebookEditorCheckpointContext
    public let title: String
    public let source: String
    public let syntax: NoteSyntax
    public let selection: NSRange
    let sourceSessionID: UUID
    let stamp: NotebookEditorCheckpointStamp
}

/// A receipt issued only after another ORIGINAL Notebook session has retained the complete
/// checkpoint. It acknowledges in-memory retention, never a Save, CAS or remote/native commit.
/// Keep both original sessions alive until completeDraftCheckpointTransfer validates this receipt.
public struct NotebookEditorDraftRetentionReceipt: Sendable {
    public let receiptID: UUID
    public let checkpoint: NotebookEditorDraftCheckpoint
    let targetSessionID: UUID
    let stamp: NotebookEditorCheckpointStamp
}

public enum NotebookEditorCheckpointError: Error, Equatable {
    case inProgress
    case unavailable
    case invalidCheckpoint
    case staleCheckpoint
    case incompatibleContext
    case invalidRetention
}

struct NotebookEditorCheckpointStamp: Sendable, Equatable {
    let editGeneration: Int
    let loadCount: Int
    let nativeGeneration: UInt64
    let configurationGeneration: UInt64
}
