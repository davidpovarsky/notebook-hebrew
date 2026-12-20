#if ITORAH_UNIFIED_BOARD
import Foundation
import UnifiedBoardDocuments
import iTorahBoardApple
import iTorahBoardKit

extension NotebookBoardLinks {
    /// Install only for an authenticated owner. The session resolves an already enrolled UUID.
    /// The capability callbacks recheck the active account and workspace on every invocation.
    /// Staging must be idempotent by digest, without changing the original document version.
    public func installUnifiedBoards(
        session: @escaping @MainActor (UUID) async throws -> BoardDocumentSession,
        canEdit: @escaping @MainActor (BoardDocument) async throws -> Bool,
        hasConsent: @escaping @MainActor (BoardDocument) async throws -> Bool,
        loadAssets: @escaping @MainActor (BoardDocument) async throws -> [String:Data],
        stageAssets: @escaping @MainActor (BoardDocument, [String:Data]) async throws -> Void
    ) {
        var active: (BoardDocumentSession, BoardDocumentSession.Revision)?
        resolve = { id in
            active = nil
            let store = try await session(id)
            guard let revision = try await store.read(), UUID(uuidString: revision.board.id) == id else {
                throw BoardFailure.invalidScope
            }
            let assets = try await loadAssets(revision.board)
            let editable = try await canEdit(revision.board)
            try Task.checkCancellation()
            let paper = try BoardPaperSession(document: revision.board, editable: editable, assets: assets)
            active = (store, revision)
            return paper
        }
        commit = { base, operation, assets in
            guard let (store, revision) = active, revision.board == base,
                  try await canEdit(base), try await hasConsent(base) else { throw BoardFailure.invalidScope }
            if !assets.isEmpty { try await stageAssets(base, assets) }
            try Task.checkCancellation()
            guard try await canEdit(base), try await hasConsent(base) else { throw BoardFailure.invalidScope }
            let result = try await store.apply(operation, against: revision,
                                               editableKinds: BoardDocument.portableKinds, serverReadableConsent: true)
            guard result.board.id == base.id, result.board.revision == base.revision + 1 else { throw BoardFailure.conflict }
            active = nil
        }
    }
}
#endif
