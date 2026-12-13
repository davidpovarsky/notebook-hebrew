#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation

/// Locates the original conversation's opaque native-source metadata. This
/// creates no mapping database/entity and never manufactures a conversation ID.
/// The original producer assigns association data BEFORE its one insert/save.
@MainActor
enum NotebookHanlinConversationAssociation {
    private struct Candidate {
        let conversationID: UUID
        let expectedData: Data
        let association: NotebookHanlinNativeSource
    }

    static func resolve(in context: HanlinApplicationContext,
                        source: NotebookHanlinSourceScope) throws -> UUID {
        try source.validate()
        let captured = try NotebookHanlinNativeSource.capture(source.binding)
        var selected: Candidate?

        // Do not mutate any association until uniqueness has been established
        // across the same original store. MainActor serializes this owner's
        // windows; this is not a cross-process transactional uniqueness claim.
        for conversation in try context.conversations() {
            guard let data = try context.conversationSourceAssociation(conversation.id) else { continue }
            let association = try NotebookHanlinNativeSource.decode(data)
            guard association.identifiesSameDocument(as: captured) else {
                // Replacement at the old path (including an unqualified atomic
                // save fallback) must not silently become a first-use note or
                // inherit the old document's history.
                if association.lastKnownLocationMatches(source.binding.selection.fileURL) {
                    throw NotebookHanlinProductionError.invalidSourceAssociation
                }
                continue
            }
            guard try association.match(source.binding) != nil else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
            guard selected == nil else {
                throw NotebookHanlinProductionError.ambiguousSourceAssociation
            }
            selected = Candidate(conversationID: conversation.id,
                                 expectedData: data, association: association)
        }

        try source.validate()
        if let selected {
            // The original native binding validates the displayed document and
            // access, not an atomic filesystem lease. Recheck real file identity
            // AFTER the entire uniqueness scan; never reuse an earlier match.
            guard let finalMatch = try selected.association.match(source.binding) else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
            if let renewal = finalMatch.renewal {
                // Exact optional-Data comparison belongs to the original
                // producer. A conflict is preserved; it never creates a new row.
                try context.replaceConversationSourceAssociation(selected.conversationID,
                    with: renewal.encoded(), expected: selected.expectedData)
            }
            _ = try context.conversation(selected.conversationID)
            try source.validate()
            guard try (finalMatch.renewal ?? selected.association).match(source.binding) != nil else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
            return selected.conversationID
        }

        // Capture again immediately before the original same-save insertion.
        // External file replacement during the scan cannot be rebound by URL.
        let current = try NotebookHanlinNativeSource.capture(source.binding)
        guard current.identifiesSameDocument(as: captured) else {
            throw NotebookHanlinProductionError.unavailableSourceIdentity
        }
        let data = try current.encoded()
        guard data.count <= HanlinApplicationContext.maximumConversationSourceAssociationBytes else {
            throw NotebookHanlinProductionError.invalidSourceAssociation
        }
        try source.validate()
        let identifier = try context.createConversation(
            title: source.binding.selection.fileURL.deletingPathExtension().lastPathComponent,
            sourceAssociation: data)
        // If the native source changes at this boundary, preserve the original
        // issued row/association for reconciliation. Never delete/reassign it.
        _ = try context.conversation(identifier)
        try source.validate()
        guard try current.match(source.binding) != nil else {
            throw NotebookHanlinProductionError.unavailableSourceIdentity
        }
        return identifier
    }
}
#endif
