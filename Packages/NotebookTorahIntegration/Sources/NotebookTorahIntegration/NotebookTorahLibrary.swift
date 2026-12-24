import Foundation
import NotebookKit
import TorahInspectorCore

/// The panel's notes and related documents: the notes in the library with a link to the source, read through
/// Notebook's own search each time. It keeps nothing of its own, and answers only while the panel that opened it is up.
@MainActor
public final class NotebookTorahLibrary {
    private weak var workspace: Workspace?
    private weak var repository: TorahInspectorRepository?

    public init() {}

    /// For the repository's initializer, which takes both only there.
    public nonisolated var notesFetcher: TorahInspectorRepository.NotesFetcher {
        { selection in try await self.notes(about: selection) }
    }

    public nonisolated var relatedDocumentsFetcher: TorahInspectorRepository.RelatedDocumentsFetcher {
        { selection in try await self.documents(citing: selection) }
    }

    func connect(_ repository: TorahInspectorRepository) { self.repository = repository }

    func attach(_ workspace: Workspace) {
        self.workspace = workspace
        // Notes may have changed since the last panel, which the repository doesn't hear of.
        forgetResults()
    }

    func detach() { workspace = nil }

    func forgetResults() {
        repository?.invalidateNotes()
        repository?.invalidateRelatedDocuments()
    }

    func query(for selection: TorahInspectorSelection) -> NoteAddressQuery {
        query(for: selection, in: cachedDocument(for: selection))
    }

    private func query(for selection: TorahInspectorSelection, in document: TorahTextDocument?) -> NoteAddressQuery {
        // Inserting a source writes "(name)" under it: those count as citing it, and stay as written.
        let names = [document.flatMap { Self.name(of: selection, in: $0) } ?? selection.displayMetadata?.hebrew,
                     selection.relationshipRef]
        return NotebookTorahSourceLink(selection).query(citations: names.compactMap { $0 }.filter { !$0.isEmpty })
    }

    private func notes(about selection: TorahInspectorSelection) async throws -> [TorahInspectorNote] {
        try await search(query(for: selection)).hits.filter(\.isSubject).map { hit in
            TorahInspectorNote(id: hit.url.path, selectedText: hit.text.isEmpty ? "" : hit.title,
                               note: hit.text.isEmpty ? hit.title : hit.text)
        }
    }

    private func documents(citing selection: TorahInspectorSelection) async throws -> TorahRelatedDocumentsSnapshot {
        // Without its text the name that Insert wrote isn't known, and the notes that quote the source would be missed.
        let document = await document(for: selection)
        try Task.checkCancellation()
        let found = try await search(query(for: selection, in: document))
        let documents = found.hits.map { hit in
            TorahRelatedDocument(id: hit.url.path, spaceID: "notebook", objectID: hit.url.path, title: hit.title,
                                 snippet: hit.isSubject ? hit.text : hit.line, sourceReference: hit.shown,
                                 kind: hit.isSubject ? .note : .document, updatedAt: hit.modified, canUnlink: hit.canUnlink)
        }
        return TorahRelatedDocumentsSnapshot(documents: documents, coverage: .spaceWide,
            limitations: (found.isPartial ? [.indexFreshnessUnverified] : []) + (found.reachedLimit ? [.resultLimitReached] : []))
    }

    private func search(_ query: NoteAddressQuery) async throws -> NoteAddressResults {
        guard let workspace else { throw CancellationError() }
        let found = try await workspace.notes(with: query)
        // The panel closed, or another opened, while the notes were read.
        guard self.workspace === workspace else { throw CancellationError() }
        return found
    }

    /// A new note about a source: its name for a title, and the link, alone on the first line.
    func draft(about selection: TorahInspectorSelection) async -> (title: String, text: String) {
        let document = await document(for: selection)
        let name = [document.flatMap { Self.name(of: selection, in: $0) }, selection.displayMetadata?.hebrew,
                    selection.displayMetadata?.english].compactMap { $0 }.first { !$0.isEmpty } ?? selection.relationshipRef
        let words = ["\\", "[", "]"].reduce(name) { $0.replacingOccurrences(of: $1, with: "\\" + $1) }
        return (name, NoteMarkup.link(NotebookTorahSourceLink(selection).address, text: words, syntax: .markdown) + "\n\n")
    }

    /// The section the panel moved on to isn't kept by the repository. Asked for as the panel itself asks, of the
    /// source's own provider: one on this device is never looked up online.
    private func document(for selection: TorahInspectorSelection) async -> TorahTextDocument? {
        if let document = cachedDocument(for: selection) { return document }
        return try? await repository?.document(for: selection)
    }

    private func cachedDocument(for selection: TorahInspectorSelection) -> TorahTextDocument? {
        let source = selection.expectedSource ?? selection.sourceContext
        return [selection.canonicalRef, selection.relationshipRef, source?.sectionRef, source?.canonicalRef].compactMap { $0 }
            .lazy.compactMap { [repository] in repository?.cachedDocument(for: $0, providerID: selection.providerID) }
            .first { Self.name(of: selection, in: $0) != nil }
    }

    private static func name(of selection: TorahInspectorSelection, in document: TorahTextDocument) -> String? {
        guard selection.scope == .segment else {
            return document.sectionRef == selection.canonicalRef ? document.hebrewSectionRef ?? document.hebrewRef
                : document.canonicalRef == selection.canonicalRef ? document.hebrewRef : nil
        }
        return document.segments.first { $0.canonicalRef == selection.relationshipRef }?.hebrewRef
    }
}

enum NotebookTorahLibraryError: LocalizedError {
    case noteMissing, unlinkFailed

    var errorDescription: String? {
        switch self {
        case .noteMissing: String(localized: "This note is no longer in your library.", bundle: .module)
        case .unlinkFailed: String(localized: "The source couldn’t be unlinked from this note.", bundle: .module)
        }
    }
}
