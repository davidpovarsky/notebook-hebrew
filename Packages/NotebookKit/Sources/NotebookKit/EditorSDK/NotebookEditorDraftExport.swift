import Foundation

/// Complete bytes from an ORIGINAL nonterminal Notebook checkpoint. This is a
/// transfer value, never a saved document, write acknowledgement, owner or asset grant.
/// The host retains the original source session/checkpoint until its target's
/// original receipt has been validated. Decoding bytes does not recreate that authority.
public struct NotebookEditorDraftExport: Sendable, Equatable {
    public static let format = "com.notebook.editor-draft"
    public static let formatVersion = 1

    public let bytes: Data
    public let checkpointID: UUID
    public let context: NotebookEditorCheckpointContext
    public let title: String
    public let source: String
    public let syntax: NoteSyntax
    public let selection: NSRange

    /// Reads only this original, complete versioned representation. Provider opaque
    /// bytes are copied verbatim; unknown envelope fields/versions are refused.
    public init(bytes: Data) throws {
        do {
            let wire = try JSONDecoder().decode(Wire.self, from: bytes)
            let encoder = Self.encoder()
            guard wire.format == Self.format, wire.version == Self.formatVersion,
                  try encoder.encode(wire) == bytes,
                  let syntax = NoteSyntax(rawValue: wire.syntax),
                  let title = String(data: wire.title, encoding: .utf8),
                  let source = String(data: wire.source, encoding: .utf8) else {
                throw NotebookEditorCheckpointError.invalidCheckpoint
            }
            let length = (source as NSString).length
            guard wire.selectionLocation != NSNotFound, wire.selectionLocation >= 0,
                  wire.selectionLength >= 0, wire.selectionLocation <= length,
                  wire.selectionLength <= length - wire.selectionLocation else {
                throw NotebookEditorCheckpointError.invalidCheckpoint
            }
            let context: NotebookEditorCheckpointContext
            switch (wire.saved, wire.unsaved) {
            case let (saved?, nil):
                let document = try saved.document()
                guard document.syntax == syntax else { throw NotebookEditorCheckpointError.invalidCheckpoint }
                context = .saved(document)
            case let (nil, unsaved?):
                let draft = try unsaved.draft()
                guard draft.syntax == syntax else { throw NotebookEditorCheckpointError.invalidCheckpoint }
                context = .unsaved(draft)
            default:
                throw NotebookEditorCheckpointError.invalidCheckpoint
            }
            self.bytes = bytes
            checkpointID = wire.checkpointID
            self.context = context
            self.title = title
            self.source = source
            self.syntax = syntax
            selection = NSRange(location: wire.selectionLocation, length: wire.selectionLength)
        } catch {
            throw NotebookEditorCheckpointError.invalidCheckpoint
        }
    }

    init(checkpoint: NotebookEditorDraftCheckpoint) throws {
        let wire = Wire(checkpoint)
        try self.init(bytes: Self.encoder().encode(wire))
    }

    public static func == (lhs: Self, rhs: Self) -> Bool { lhs.bytes == rhs.bytes }

    private static func encoder() -> JSONEncoder {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return encoder
    }

    private static func text(_ bytes: Data) throws -> String {
        guard let value = String(data: bytes, encoding: .utf8) else {
            throw NotebookEditorCheckpointError.invalidCheckpoint
        }
        return value
    }

    /// UTF-8 fields are encoded as data so canonical Unicode equality cannot erase
    /// a provider identity/source distinction. Opaque provider payloads stay opaque.
    private struct Wire: Codable {
        let format: String
        let version: Int
        let checkpointID: UUID
        let saved: Saved?
        let unsaved: Unsaved?
        let title: Data
        let source: Data
        let syntax: String
        let selectionLocation: Int
        let selectionLength: Int

        init(_ value: NotebookEditorDraftCheckpoint) {
            format = NotebookEditorDraftExport.format
            version = NotebookEditorDraftExport.formatVersion
            checkpointID = value.checkpointID
            switch value.context {
            case let .saved(document): saved = Saved(document); unsaved = nil
            case let .unsaved(draft): saved = nil; unsaved = Unsaved(draft)
            }
            title = Data(value.title.utf8)
            source = Data(value.source.utf8)
            syntax = value.syntax.rawValue
            selectionLocation = value.selection.location
            selectionLength = value.selection.length
        }
    }

    private struct Saved: Codable {
        let documentID: Data
        let projectionID: Data
        let revision: Data
        let title: Data
        let source: Data
        let syntax: String
        let assetBaseURL: Data?
        let opaqueState: Data
        let capabilities: Int

        init(_ value: NotebookEditorDocument) {
            documentID = Data(value.documentID.utf8)
            projectionID = Data(value.projectionID.utf8)
            revision = Data(value.revision.utf8)
            title = Data(value.title.utf8)
            source = Data(value.source.utf8)
            syntax = value.syntax.rawValue
            assetBaseURL = value.assetBaseURL.map { Data($0.absoluteString.utf8) }
            opaqueState = value.opaqueState
            capabilities = value.capabilities.rawValue
        }

        func document() throws -> NotebookEditorDocument {
            let identity = try NotebookEditorDraftExport.text(documentID)
            let projection = try NotebookEditorDraftExport.text(projectionID)
            let revision = try NotebookEditorDraftExport.text(revision)
            guard !identity.isEmpty, !projection.isEmpty, !revision.isEmpty,
                  let syntax = NoteSyntax(rawValue: syntax) else {
                throw NotebookEditorCheckpointError.invalidCheckpoint
            }
            let asset: URL?
            if let assetBaseURL {
                let raw = try NotebookEditorDraftExport.text(assetBaseURL)
                guard let parsed = URL(string: raw), parsed.absoluteString.utf8.elementsEqual(raw.utf8) else {
                    throw NotebookEditorCheckpointError.invalidCheckpoint
                }
                asset = parsed
            } else { asset = nil }
            return .init(documentID: identity, projectionID: projection, revision: revision,
                title: try NotebookEditorDraftExport.text(title),
                source: try NotebookEditorDraftExport.text(source), syntax: syntax,
                assetBaseURL: asset, opaqueState: opaqueState,
                capabilities: .init(rawValue: capabilities))
        }
    }

    private struct Unsaved: Codable {
        let documentID: Data
        let projectionID: Data
        let operationID: UUID
        let title: Data
        let source: Data
        let syntax: String
        let opaqueContext: Data
        let capabilities: Int

        init(_ value: NotebookEditorDraft) {
            documentID = Data(value.documentID.utf8)
            projectionID = Data(value.projectionID.utf8)
            operationID = value.operationID
            title = Data(value.title.utf8)
            source = Data(value.source.utf8)
            syntax = value.syntax.rawValue
            opaqueContext = value.opaqueContext
            capabilities = value.capabilities.rawValue
        }

        func draft() throws -> NotebookEditorDraft {
            let identity = try NotebookEditorDraftExport.text(documentID)
            let projection = try NotebookEditorDraftExport.text(projectionID)
            let support = NotebookEditorCapabilities(rawValue: capabilities)
            guard !identity.isEmpty, !projection.isEmpty,
                  support.subtracting(.textEditing).isEmpty,
                  let syntax = NoteSyntax(rawValue: syntax) else {
                throw NotebookEditorCheckpointError.invalidCheckpoint
            }
            return .init(documentID: identity, projectionID: projection, operationID: operationID,
                title: try NotebookEditorDraftExport.text(title),
                source: try NotebookEditorDraftExport.text(source), syntax: syntax,
                opaqueContext: opaqueContext, capabilities: support)
        }
    }
}

/// Issued only by the original target session after its original provider independently
/// loaded the exact saved baseline and the full exported draft was retained in memory.
/// It is not a canonical Save/ACK/CAS or a receipt for a different editor's importer.
public struct NotebookEditorDraftImportReceipt: Sendable {
    public let receiptID: UUID
    public let exportedDraft: NotebookEditorDraftExport
    let targetSessionID: UUID
    let stamp: NotebookEditorCheckpointStamp
}
