import Foundation
import Observation

/// UI state for one authenticated runtime session. The runtime owner must call
/// invalidateSession() before replacing its account, Space, engine, or lease.
/// Construct a new controller for a new bound client. This class owns only an
/// in-memory draft; ManagedNotebookDocumentClient remains the sole transport.
@MainActor @Observable
public final class ManagedNotebookDocumentController {
    public enum Unavailability: Equatable, Sendable {
        case notLoaded, sessionInvalidated, unsupportedDocument
        case incompleteDocument, invalidIdentity, temporarilyUnavailable
    }

    public enum Conflict: Equatable, Sendable {
        case changedDocument, unverifiedWrite
        /// Latest content has been read, but using the retained draft requires
        /// another explicit user choice before a write can be enabled.
        case reviewLatest, paragraphUnavailable
    }

    public enum Phase: Equatable, Sendable {
        case loading, ready, editing, saving
        case conflict(Conflict)
        case unavailable(Unavailability)
    }

    public enum ReloadChoice: Sendable {
        case keepDraft, discardDraft
    }

    public struct Draft: Equatable, Sendable {
        public let blockID: String
        public let baseVersion: String
        public let originalText: String
        public fileprivate(set) var text: String

        public var isModified: Bool {
            !text.utf8.elementsEqual(originalText.utf8)
        }
    }

    public nonisolated static let maximumParagraphBytes = 65_536
    public private(set) var phase: Phase = .unavailable(.notLoaded)
    public private(set) var objectID: String
    public private(set) var snapshot: ManagedNotebookDocumentClient.Snapshot?
    public private(set) var draft: Draft?
    public private(set) var isSessionActive = true

    private let client: ManagedNotebookDocumentClient
    @ObservationIgnored private var requestGeneration = UUID()

    public init(client: ManagedNotebookDocumentClient, objectID: String) {
        self.client = client
        self.objectID = objectID
    }

    public var scope: ManagedNotebookDocumentClient.Scope { client.scope }

    public func logicalID(for snapshot: ManagedNotebookDocumentClient.Snapshot) async throws -> UUID {
        guard isSessionActive, self.snapshot?.scope == snapshot.scope,
              objectID == snapshot.objectID else { throw ManagedNotebookDocumentClient.Failure.wrongSession }
        let generation = requestGeneration
        let id = try await client.logicalID(for: snapshot.objectID)
        try Task.checkCancellation()
        guard generation == requestGeneration, isSessionActive, objectID == snapshot.objectID else {
            throw ManagedNotebookDocumentClient.Failure.wrongSession
        }
        return id
    }

    public var isBusy: Bool {
        phase == .loading || phase == .saving
    }

    public var hasUnsavedDraft: Bool { draft?.isModified == true }

    public var editableBlocks: [ManagedNotebookDocumentClient.Block] {
        snapshot?.editableTextBlocks ?? []
    }

    public var draftExceedsLimit: Bool {
        (draft?.text.utf8.count ?? 0) > Self.maximumParagraphBytes
    }

    public var canSave: Bool {
        isSessionActive && phase == .editing && hasUnsavedDraft
            && !draftExceedsLimit && draft?.baseVersion == snapshot?.nativeVersion
    }

    public var canReload: Bool { isSessionActive && !isBusy }

    public var latestParagraphText: String? {
        guard let draft else { return nil }
        return snapshot?.editableTextBlocks.first(where: {
            $0.id == draft.blockID && Self.isEditable($0)
        })?.text ?? (snapshot?.editableTextBlocks.contains(where: {
            $0.id == draft.blockID && Self.isEditable($0)
        }) == true ? "" : nil)
    }

    /// Called once by the injected view. Reappearing does not auto-retry reads
    /// or any write after an error/conflict.
    public func loadInitial() async {
        guard phase == .unavailable(.notLoaded), isSessionActive else { return }
        await load(retaining: nil)
    }

    /// A document switch invalidates older reads. A dirty draft and an in-flight
    /// write block navigation unless the draft is explicitly discarded after
    /// the write has settled. A session switch requires a new controller.
    @discardableResult
    public func openDocument(_ nextObjectID: String, discardingDraft: Bool = false) async -> Bool {
        guard isSessionActive, phase != .saving,
              !hasUnsavedDraft || discardingDraft else { return false }
        requestGeneration = UUID()
        objectID = nextObjectID
        snapshot = nil
        draft = nil
        await load(retaining: nil)
        return isSessionActive && objectID == nextObjectID && phase == .ready
    }

    @discardableResult
    public func beginEditing(blockID: String) -> Bool {
        guard isSessionActive, phase == .ready || phase == .editing,
              !hasUnsavedDraft,
              let snapshot, snapshot.scope == scope,
              let block = snapshot.editableTextBlocks.first(where: {
                  $0.id == blockID && Self.isEditable($0)
              }) else { return false }
        let text = block.text ?? ""
        draft = .init(blockID: blockID, baseVersion: snapshot.nativeVersion,
                      originalText: text, text: text)
        phase = .editing
        return true
    }

    /// Keep even an oversized draft so input is never silently truncated.
    /// Saving is disabled until the UTF-8 block text limit is satisfied.
    public func updateDraft(_ text: String) {
        guard isSessionActive, phase == .editing else { return }
        draft?.text = text
    }

    /// Explicit user discard only. Never discard automatically on transport,
    /// version, lease, readback, or cancellation errors.
    public func discardDraft() {
        guard isSessionActive, !isBusy else { return }
        draft = nil
        // Discard is not evidence that a previously failed read became valid.
        // Keep unavailable/conflict states fenced until a successful reload.
        if phase == .editing || phase == .conflict(.reviewLatest) {
            phase = snapshot == nil ? .unavailable(.notLoaded) : .ready
        }
    }

    /// Reload does not retry a write. Keeping a changed draft enters a review
    /// state: the user must separately accept the latest block text as its base.
    public func reload(_ choice: ReloadChoice) async {
        guard canReload else { return }
        let retained: Draft?
        switch choice {
        case .keepDraft: retained = draft
        case .discardDraft: retained = nil
        }
        await load(retaining: retained)
    }

    /// Explicitly choose the retained draft after inspecting current content.
    /// This rebases only the draft; it performs no write.
    @discardableResult
    public func continueWithRetainedDraft() -> Bool {
        guard isSessionActive, phase == .conflict(.reviewLatest),
              let previous = draft, let snapshot,
              let block = snapshot.editableTextBlocks.first(where: {
                  $0.id == previous.blockID && Self.isEditable($0)
              }) else { return false }
        draft = .init(blockID: previous.blockID, baseVersion: snapshot.nativeVersion,
                      originalText: block.text ?? "", text: previous.text)
        phase = .editing
        return true
    }

    /// True means a verified readback was accepted by this still-current UI
    /// context. False never means that a dispatched write was definitely absent.
    /// There is no automatic retry path.
    @discardableResult
    public func save() async -> Bool {
        guard canSave, let base = snapshot, let submitted = draft else { return false }
        let generation = UUID()
        requestGeneration = generation
        let target = objectID
        phase = .saving
        do {
            let result = try await client.replaceText(
                in: base, blockID: submitted.blockID, text: submitted.text)
            guard accepts(generation, objectID: target) else { return false }
            guard result.scope == scope, result.objectID == target else {
                invalidateSession()
                return false
            }
            snapshot = result
            draft = nil
            phase = .ready
            return true
        } catch {
            guard accepts(generation, objectID: target) else { return false }
            // submitted remains intact, even when PATCH may have committed.
            draft = submitted
            if let failure = error as? ManagedNotebookDocumentClient.Failure {
                switch failure {
                case .wrongSession:
                    invalidateSession()
                case .changedDocument:
                    phase = .conflict(.changedDocument)
                case .unsupportedBlock:
                    phase = .conflict(.paragraphUnavailable)
                default:
                    phase = .conflict(.unverifiedWrite)
                }
            } else {
                phase = .conflict(.unverifiedWrite)
            }
            return false
        }
    }

    /// Synchronous fencing hook for the legitimate session/runtime owner.
    /// Keep the draft in memory for owner-controlled recovery; the owner must
    /// remove this view before displaying a different account's session.
    public func invalidateSession() {
        requestGeneration = UUID()
        isSessionActive = false
        phase = .unavailable(.sessionInvalidated)
    }

    private func load(retaining retained: Draft?) async {
        guard isSessionActive else { return }
        let generation = UUID()
        requestGeneration = generation
        let target = objectID
        draft = retained
        phase = .loading
        do {
            let result = try await client.read(objectID: target)
            guard accepts(generation, objectID: target) else { return }
            guard result.scope == scope, result.objectID == target else {
                invalidateSession()
                return
            }
            snapshot = result
            if let retained {
                draft = retained
                if result.editableTextBlocks.contains(where: {
                    $0.id == retained.blockID && Self.isEditable($0)
                }) {
                    phase = .conflict(.reviewLatest)
                } else {
                    phase = .conflict(.paragraphUnavailable)
                }
            } else {
                draft = nil
                phase = .ready
            }
        } catch {
            guard accepts(generation, objectID: target) else { return }
            draft = retained
            guard let failure = error as? ManagedNotebookDocumentClient.Failure else {
                phase = .unavailable(.temporarilyUnavailable)
                return
            }
            switch failure {
            case .wrongSession: invalidateSession()
            case .notManaged, .unsupportedBlock: phase = .unavailable(.unsupportedDocument)
            case .incompleteDocument: phase = .unavailable(.incompleteDocument)
            case .invalidIdentity: phase = .unavailable(.invalidIdentity)
            case .changedDocument: phase = .conflict(.changedDocument)
            case .unverifiedWrite: phase = .conflict(.unverifiedWrite)
            }
        }
    }

    private func accepts(_ generation: UUID, objectID target: String) -> Bool {
        isSessionActive && requestGeneration == generation && objectID == target
    }

    private nonisolated static func isEditable(_ block: ManagedNotebookDocumentClient.Block) -> Bool {
        block.textKind != nil && (block.text?.utf8.count ?? 0) <= maximumParagraphBytes
    }
}
