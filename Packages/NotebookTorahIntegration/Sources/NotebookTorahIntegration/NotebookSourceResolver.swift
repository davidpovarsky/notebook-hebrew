import PinkhaKit
import TorahInspectorCore

/// Uses provider-returned boundaries for both source providers. No source
/// address parser, HTTP client or shared corpus reader is duplicated here.
@MainActor
enum NotebookSourceResolver {
    static func resolve(_ query: String, providerID: String, workspace: AnytypeTorahWorkspace,
                        repository: TorahInspectorRepository,
                        validate: () throws -> Void) async throws -> TorahInspectorSelection {
        try validate()
        let resolved = try await workspace.resolveReference(query, providerID: providerID)
        try validate()
        let reference: String
        if resolved.isEmbeddableSource { reference = resolved.canonical }
        else if let section = resolved.firstAvailableSectionRef, !section.isEmpty { reference = section }
        else { throw TorahError.referenceTooBroad }
        let document = try await repository.document(for: reference, providerID: providerID)
        try validate()
        guard document.providerID.utf8.elementsEqual(providerID.utf8) else {
            throw NotebookTorahFailure.sourceMismatch
        }
        let preferred = document.segments.first(where: {
            $0.canonicalRef.utf8.elementsEqual(resolved.canonical.utf8)
        })?.canonicalRef
        return TorahInspectorSelection(providerID: document.providerID,
            canonicalRef: document.sectionRef, preferredSegmentRef: preferred,
            scope: preferred == nil ? .section : .segment,
            displayMetadata: .init(english: resolved.labelEn, hebrew: resolved.labelHe))
    }
}
