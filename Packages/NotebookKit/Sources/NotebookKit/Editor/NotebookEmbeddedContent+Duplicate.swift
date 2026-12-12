import Foundation

public extension NotebookEmbeddedContentFormat {
    /// Makes an independent native copy in one source transaction. Only the original payload
    /// owner may reidentify its bytes; Notebook never edits the Hanlin JSON or rewrites other text.
    @MainActor
    static func duplicating(
        _ source: String, syntax: NoteSyntax = .markdown, documentID: UUID = UUID(),
        remapPayload: @MainActor (NotebookEmbeddedContent, UUID, UUID) throws -> Data
    ) throws -> String {
        let text = source as NSString
        let parsed = MarkdownParser.parse(source, syntax: syntax)
        let original = scan(text, document: parsed)
        guard !original.hasInvalidDocumentIdentity, original.issues.isEmpty else {
            throw NotebookEmbeddedContentError.invalidMetadata
        }
        guard let oldDocumentID = original.documentID else { return source }
        guard documentID != oldDocumentID else { throw NotebookEmbeddedContentError.foreignDocument }

        let marker = syntax == .markdown ? "<!-- notebook-document:" : "// notebook-document:"
        let metadata = original.metadataLines.compactMap { index -> NSRange? in
            guard parsed.lines.indices.contains(index) else { return nil }
            let range = parsed.lines[index].range
            return text.substring(with: range).trimmingCharacters(in: .whitespaces)
                .hasPrefix(marker) ? range : nil
        }
        guard metadata.count == 1 else { throw NotebookEmbeddedContentError.ambiguousDocumentIdentity }
        var changes: [(NSRange, String)] = [
            (metadata[0], documentMetadata(documentID, syntax: syntax))
        ]
        let oldInstances = Set(original.blocks.map { $0.content.reference.instanceID })
        var newInstances = Set<UUID>()
        for block in original.blocks {
            var instanceID = UUID()
            while oldInstances.contains(instanceID) || newInstances.contains(instanceID) { instanceID = UUID() }
            newInstances.insert(instanceID)
            let payload = try remapPayload(block.content, documentID, instanceID)
            let copy = try NotebookEmbeddedContent(
                documentID: documentID, instanceID: instanceID,
                appID: block.content.reference.appID, title: block.content.reference.title,
                fallbackSummary: block.content.reference.fallbackSummary, payload: payload,
                payloadFormat: block.content.payloadFormat
            )
            changes.append((block.range, try self.source(copy, syntax: syntax)))
        }

        let result = NSMutableString(string: source)
        var boundary = text.length
        for (range, replacement) in changes.sorted(by: { $0.0.location > $1.0.location }) {
            guard range.location >= 0, range.length >= 0, range.upperBound <= boundary else {
                throw NotebookEmbeddedContentError.invalidMetadata
            }
            result.replaceCharacters(in: range, with: replacement)
            boundary = range.location
        }
        let copied = scan(result as String, syntax: syntax)
        guard !copied.hasInvalidDocumentIdentity, copied.issues.isEmpty,
              copied.documentID == documentID, copied.blocks.count == original.blocks.count,
              Set(copied.blocks.map { $0.content.reference.instanceID }) == newInstances else {
            throw NotebookEmbeddedContentError.invalidMetadata
        }
        return result as String
    }
}
