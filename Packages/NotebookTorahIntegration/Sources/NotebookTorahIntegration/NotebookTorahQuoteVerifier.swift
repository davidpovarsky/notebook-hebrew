import Foundation
import TorahInspectorCore

/// The two native hosts share the original repository and one exact-verification
/// path. This adds no provider implementation, corpus or document engine.
@MainActor
enum NotebookTorahQuoteVerifier {
    static func verify(_ requested: TorahSourceTransfer,
                       repository: TorahInspectorRepository) async throws -> TorahSourceTransfer {
        guard !requested.text.isEmpty, requested.text.utf8.count <= 262_144 else {
            throw NotebookTorahFailure.sourceTooLarge
        }
        let document = try await repository.document(for: requested.sectionRef ?? requested.canonicalRef,
                                                     providerID: requested.providerID)
        try Task.checkCancellation()
        let matches = document.segments.filter {
            exact($0.canonicalRef, requested.canonicalRef) && exact($0.text, requested.text)
        }
        guard exact(document.providerID, requested.providerID), matches.count == 1,
              requested.versionTitle.map({ exact($0, document.version.versionTitle) }) ?? true else {
            throw NotebookTorahFailure.sourceMismatch
        }
        return TorahSourceTransfer(segment: matches[0], document: document)
    }

    static func insertionText(_ verified: TorahSourceTransfer) -> String {
        verified.text + "\n(" + (verified.hebrewRef ?? verified.canonicalRef) + ")"
    }

    private static func exact(_ lhs: String, _ rhs: String) -> Bool {
        lhs.utf8.elementsEqual(rhs.utf8)
    }
}
