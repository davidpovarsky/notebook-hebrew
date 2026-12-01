import Foundation
import Observation

/// UI ownership for one immutable authenticated workspace generation. Lists
/// are display projections. A separate local-input store may retain recovery;
/// native document authority and creation remain with the injected owners.
@MainActor @Observable
public final class ManagedNotebookWorkspaceController {
    public typealias Document = ManagedNotebookWorkspaceOperations.Document
    public typealias Creation = ManagedNotebookWorkspaceOperations.Creation
    public typealias CreationRecovery = ManagedNotebookWorkspaceOperations.CreationRecovery

    public typealias RecoveredDraft = ManagedNotebookRecoveredDraft
    public typealias Recovery = ManagedNotebookRecovery

    public enum ListingPhase: Equatable {
        case notLoaded, loading, ready, failed, sessionEnded
    }
    public enum CreationPhase: Equatable {
        case idle, editing, creating, checking, resuming, uncertain
    }

    public private(set) var listingPhase: ListingPhase = .notLoaded
    public private(set) var documents: [Document] = []
    public private(set) var nextCursor: String?
    public private(set) var priorCreations: [ManagedNotebookWorkspaceOperations.PendingCreation] = []
    public private(set) var recoveredDraft: RecoveredDraft?
    public private(set) var selectedEditor: ManagedNotebookDocumentController?
    public private(set) var pendingSelection: Document?
    public private(set) var creation: Creation?
    public private(set) var creationPhase: CreationPhase = .idle
    public private(set) var creationStorageAcknowledged = false
    public private(set) var creationResumeAcknowledged = false
    public private(set) var creationRecoveryResult: CreationRecovery?
    public private(set) var priorCreationRecoveries: [UUID: CreationRecovery] = [:]
    public private(set) var checkingPriorCreationID: UUID?
    public private(set) var priorCreationChecksFailed: Set<UUID> = []
    public private(set) var lastRecoveredCreation: CreationRecovery?
    public private(set) var awaitsLeaveDecision = false
    public private(set) var isSessionActive = true
    public private(set) var navigationIsBusy = false

    @ObservationIgnored private let operations: ManagedNotebookWorkspaceOperations
    @ObservationIgnored private var listGeneration = UUID()
    @ObservationIgnored private var creationGeneration = UUID()
    @ObservationIgnored private var recoveryGeneration = UUID()
    @ObservationIgnored private var creationWasSubmitted = false
    @ObservationIgnored private var consumedCursors = Set<String>()
    @ObservationIgnored private var leaveContinuation: CheckedContinuation<Bool, Never>?

    public init(operations: ManagedNotebookWorkspaceOperations) {
        self.operations = operations
    }

    public var scope: ManagedNotebookDocumentClient.Scope { operations.scope }
    public var displayName: String { operations.displayName }
    public var isCreating: Bool { creationPhase == .creating || creationPhase == .checking || creationPhase == .resuming }
    public var hasUnsavedDraft: Bool { selectedEditor?.hasUnsavedDraft == true }
    public var hasPendingCreation: Bool { creation != nil }
    public var canCreate: Bool {
        listingPhase == .ready && priorCreations.isEmpty && recoveredDraft == nil && isSessionActive && operations.isCurrent() && !isCreating
            && selectedEditor?.phase != .saving && !hasUnsavedDraft && creation == nil && !awaitsLeaveDecision
    }
    public var canLoadMore: Bool {
        isSessionActive && listingPhase == .ready && nextCursor != nil
    }
    public var creationInputIsValid: Bool {
        guard let creation else { return false }
        return !creation.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
            && creation.title.utf8.count <= 512
            && !creation.title.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains)
            && !creation.initialParagraph.utf8.contains(0)
            && creation.initialParagraph.utf8.count <= ManagedNotebookDocumentController.maximumParagraphBytes
    }
    public var canSubmitCreation: Bool {
        isSessionActive && operations.isCurrent() && listingPhase == .ready && priorCreations.isEmpty
            && recoveredDraft == nil && !hasUnsavedDraft && selectedEditor?.phase != .saving
            && creationPhase == .editing && creationInputIsValid && creationStorageAcknowledged
    }

    public var canResumeOriginalCreation: Bool {
        guard let intent = creation, let result = creationRecoveryResult else { return false }
        return isSessionActive && operations.isCurrent() && creationWasSubmitted
            && creationPhase == .uncertain && result.scope == scope && result.creationID == intent.id
            && result.canResumeOriginal && operations.resumeOriginalCreation != nil
            && creationInputIsValid && creationResumeAcknowledged && !awaitsLeaveDecision
            && !hasUnsavedDraft && recoveredDraft == nil && selectedEditor?.phase != .saving
    }

    public func acknowledgeOriginalResumeStorage(_ acknowledged: Bool) {
        guard requireCurrent(), creationPhase == .uncertain,
              creationRecoveryResult?.creationID == creation?.id,
              creationRecoveryResult?.canResumeOriginal == true else { return }
        creationResumeAcknowledged = acknowledged
    }

    public func canCheckPriorCreation(_ id: UUID) -> Bool {
        isSessionActive && operations.isCurrent() && operations.creationRecovery != nil
            && checkingPriorCreationID == nil && !isCreating
            && priorCreations.contains { $0.id == id }
    }

    public func loadInitial() async {
        guard listingPhase == .notLoaded else { return }
        await refresh()
    }

    public func refresh() async { await loadPage(cursor: nil, replacing: true) }

    public func loadMore() async {
        guard canLoadMore, let nextCursor else { return }
        await loadPage(cursor: nextCursor, replacing: false)
    }

    private func loadPage(cursor: String?, replacing: Bool) async {
        guard requireCurrent() else { return }
        let generation = UUID()
        listGeneration = generation
        listingPhase = .loading
        do {
            try await operations.validateLease()
            guard acceptsList(generation) else { return }
            let page = try await operations.list(cursor)
            guard acceptsList(generation) else { return }
            let pending = try await operations.pendingCreations()
            try await operations.validateLease()
            guard acceptsList(generation) else { return }
            guard page.scope == scope else { invalidateSession(); return }
            guard page.documents.count <= 100,
                  page.documents.allSatisfy({ Self.validID($0.objectID) && $0.title.utf8.count <= 16_384 }),
                  Set(page.documents.map(\.objectID)).count == page.documents.count,
                  page.nextCursor.map({ !$0.isEmpty && $0.utf8.count <= 16_384 }) ?? true,
                  page.nextCursor != cursor || page.nextCursor == nil else {
                listingPhase = .failed
                return
            }
            guard pending.count <= 10_000, Set(pending.map(\.id)).count == pending.count,
                  pending.allSatisfy({ $0.objectID.map(Self.validID) ?? true }) else {
                listingPhase = .failed
                return
            }
            var seen = replacing ? Set<String>() : consumedCursors
            if let cursor { seen.insert(cursor) }
            guard page.nextCursor.map({ !seen.contains($0) }) ?? true else {
                listingPhase = .failed
                return
            }
            var combined = replacing ? [] : documents
            for document in page.documents {
                if let existing = combined.firstIndex(where: { $0.objectID == document.objectID }) {
                    combined[existing] = document
                } else {
                    combined.append(document)
                }
            }
            guard combined.count <= 10_000 else { listingPhase = .failed; return }
            documents = combined
            priorCreations = pending
            let pendingIDs = Set(pending.map(\.id))
            priorCreationRecoveries = priorCreationRecoveries.filter { pendingIDs.contains($0.key) }
            priorCreationChecksFailed.formIntersection(pendingIDs)
            nextCursor = page.nextCursor
            consumedCursors = seen
            listingPhase = .ready
        } catch {
            guard acceptsList(generation) else { return }
            listingPhase = .failed
        }
    }

    public func open(_ document: Document) async {
        guard requireCurrent(), !awaitsLeaveDecision, Self.validID(document.objectID),
              recoveredDraft == nil || recoveredDraft?.objectID == document.objectID else { return }
        guard !isCreating, selectedEditor?.phase != .saving else {
            navigationIsBusy = true
            return
        }
        navigationIsBusy = false
        guard selectedEditor?.objectID != document.objectID else { return }
        if hasUnsavedDraft {
            pendingSelection = document
            return
        }
        await openAfterDecision(document)
    }

    public func resolveSelection(discardDraft: Bool) async {
        guard let document = pendingSelection else { return }
        pendingSelection = nil
        guard discardDraft, requireCurrent(), !isCreating,
              selectedEditor?.phase != .saving else { return }
        selectedEditor?.discardDraft()
        await openAfterDecision(document)
    }

    private func openAfterDecision(_ document: Document) async {
        guard requireCurrent() else { return }
        if let selectedEditor {
            _ = await selectedEditor.openDocument(document.objectID, discardingDraft: false)
        } else {
            let editor = ManagedNotebookDocumentController(client: operations.documentClient,
                                                            objectID: document.objectID)
            selectedEditor = editor
            await editor.loadInitial()
        }
    }

    @discardableResult
    public func beginCreation() -> Bool {
        guard canCreate else { return false }
        creation = .init(id: UUID(), title: "", initialParagraph: "")
        creationRecoveryResult = nil
        creationResumeAcknowledged = false
        lastRecoveredCreation = nil
        creationWasSubmitted = false
        creationStorageAcknowledged = false
        creationPhase = .editing
        return true
    }

    public func acknowledgeCreationStorage(_ acknowledged: Bool) {
        guard requireCurrent(), creationPhase == .editing else { return }
        creationStorageAcknowledged = acknowledged
    }

    public func updateCreation(title: String, initialParagraph: String) {
        guard isSessionActive, creationPhase == .editing, let creation else { return }
        self.creation = .init(id: creation.id, title: title, initialParagraph: initialParagraph)
    }

    /// Only an intent that has never been submitted may be discarded here.
    /// Uncertain attempts remain available for explicit reconciliation.
    public func discardUnsubmittedCreation() {
        guard creationPhase == .editing, !creationWasSubmitted else { return }
        creation = nil
        creationWasSubmitted = false
        creationStorageAcknowledged = false
        creationResumeAcknowledged = false
        creationRecoveryResult = nil
        creationPhase = .idle
    }

    public func submitCreation() async {
        guard canSubmitCreation, let creation else { return }
        await performCreation(creation)
    }

    private func performCreation(_ intent: Creation) async {
        guard requireCurrent(), !isCreating else { return }
        let generation = UUID()
        creationGeneration = generation
        creationPhase = .creating
        var dispatched = false
        var preparationStarted = false
        do {
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else { return }
            try Task.checkCancellation()
            preparationStarted = true
            try await operations.prepareCreation(intent)
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else {
                await operations.abortPreparedCreation(intent)
                return
            }
            try Task.checkCancellation()
            // No suspension between recording dispatch and invoking the owner.
            creationWasSubmitted = true
            dispatched = true
            let receipt = try await operations.create(intent)
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else { return }
            await accept(receipt, for: intent)
        } catch {
            if preparationStarted && !dispatched { await operations.abortPreparedCreation(intent) }
            guard acceptsCreation(generation, intent: intent) else { return }
            creationPhase = dispatched ? .uncertain : .editing
        }
    }

    public func checkCreation() async {
        guard creationPhase == .uncertain, let intent = creation, requireCurrent() else { return }
        if operations.creationRecovery != nil {
            await checkNativeCreation(intent)
            return
        }
        let generation = UUID()
        creationGeneration = generation
        creationPhase = .checking
        do {
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else { return }
            let result = try await operations.reconcile(intent)
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else { return }
            switch result {
            case .verified(let receipt): await accept(receipt, for: intent)
            case .unresolved: creationPhase = .uncertain
            }
        } catch {
            guard acceptsCreation(generation, intent: intent) else { return }
            creationPhase = .uncertain
        }
    }

    private func accept(_ receipt: ManagedNotebookWorkspaceOperations.Receipt, for intent: Creation) async {
        guard receipt.state.isComplete else { creationPhase = .uncertain; return }
        if receipt.state == .completeModified {
            let result = CreationRecovery(scope: receipt.scope, creationID: receipt.creationID,
                state: .completeModified, objectID: receipt.document.objectID,
                firstParagraphID: receipt.firstParagraphID)
            guard validateRecovery(result, expectedID: intent.id) else { return }
            creationRecoveryResult = result
            await acceptCurrentRecoveredDocument(result, for: intent, generation: creationGeneration)
            return
        }
        guard receipt.scope == scope else { invalidateSession(); return }
        guard receipt.creationID == intent.id,
              Self.validID(receipt.document.objectID), Self.validID(receipt.firstParagraphID),
              receipt.document.title.utf8.count <= 16_384 else {
            creationPhase = .uncertain
            return
        }
        if let index = documents.firstIndex(where: { $0.objectID == receipt.document.objectID }) {
            documents[index] = receipt.document
        } else {
            documents.append(receipt.document)
        }
        creation = nil
        creationWasSubmitted = false
        creationStorageAcknowledged = false
        creationPhase = .idle
        priorCreations.removeAll { $0.id == receipt.creationID }
        priorCreationRecoveries.removeValue(forKey: receipt.creationID)
        creationRecoveryResult = nil
        creationResumeAcknowledged = false
        lastRecoveredCreation = nil
        await openAfterDecision(receipt.document)
        if let editor = selectedEditor, editor.objectID == receipt.document.objectID {
            _ = editor.beginEditing(blockID: receipt.firstParagraphID)
        }
    }

    /// Status reads use only protected metadata. Original input is never
    /// reconstructed, rewritten or submitted by Check.
    private func checkNativeCreation(_ intent: Creation) async {
        guard let recover = operations.creationRecovery else { return }
        let generation = UUID()
        creationGeneration = generation
        creationPhase = .checking
        creationRecoveryResult = nil
        creationResumeAcknowledged = false
        do {
            try await operations.validateLease()
            try Task.checkCancellation()
            guard acceptsCreation(generation, intent: intent) else { return }
            let result = try await recover(intent.id)
            try await operations.validateLease()
            try Task.checkCancellation()
            guard acceptsCreation(generation, intent: intent) else { return }
            guard validateRecovery(result, expectedID: intent.id) else {
                if isSessionActive { creationPhase = .uncertain }
                return
            }
            creationRecoveryResult = result
            if result.state == .legacyUnresolved {
                // Preserved v1 reconciliation reads its known child receipts;
                // it cannot adopt the UUID into a new v2 native reservation.
                let legacy = try await operations.reconcile(intent)
                try await operations.validateLease()
                try Task.checkCancellation()
                guard acceptsCreation(generation, intent: intent) else { return }
                switch legacy {
                case .verified(let receipt): await accept(receipt, for: intent)
                case .unresolved: creationPhase = .uncertain
                }
            } else if result.state.isComplete {
                await acceptCurrentRecoveredDocument(result, for: intent, generation: generation)
            } else {
                creationPhase = .uncertain
            }
        } catch {
            guard acceptsCreation(generation, intent: intent) else { return }
            creationPhase = .uncertain
        }
    }

    /// A prior journal row can be inspected without a local title or paragraph.
    /// This never manufactures a Creation value or enables a resume by itself.
    public func checkPriorCreation(_ id: UUID) async {
        guard canCheckPriorCreation(id), let recover = operations.creationRecovery else { return }
        let generation = UUID()
        recoveryGeneration = generation
        checkingPriorCreationID = id
        priorCreationChecksFailed.remove(id)
        priorCreationRecoveries.removeValue(forKey: id)
        defer {
            if recoveryGeneration == generation { checkingPriorCreationID = nil }
        }
        do {
            try await operations.validateLease()
            try Task.checkCancellation()
            guard requireCurrent(), recoveryGeneration == generation,
                  priorCreations.contains(where: { $0.id == id }) else { return }
            let result = try await recover(id)
            try await operations.validateLease()
            try Task.checkCancellation()
            guard requireCurrent(), recoveryGeneration == generation,
                  let pending = priorCreations.first(where: { $0.id == id }) else { return }
            guard validateRecovery(result, expectedID: id) else {
                if isSessionActive { priorCreationChecksFailed.insert(id) }
                return
            }
            if let known = pending.objectID, let found = result.objectID,
               !known.utf8.elementsEqual(found.utf8) {
                priorCreationChecksFailed.insert(id)
                return
            }
            priorCreationRecoveries[id] = result
        } catch {
            // Keep the original journal row and its missing input unresolved.
            if requireCurrent(), recoveryGeneration == generation,
               priorCreations.contains(where: { $0.id == id }) {
                priorCreationChecksFailed.insert(id)
            }
        }
    }

    /// Explicit original-input continuation. The native owner performs another
    /// protected fingerprint and partial-history check before its resume route.
    public func resumeOriginalCreation() async {
        guard canResumeOriginalCreation, let intent = creation,
              let resume = operations.resumeOriginalCreation else { return }
        let generation = UUID()
        creationGeneration = generation
        creationPhase = .resuming
        creationRecoveryResult = nil
        creationResumeAcknowledged = false
        var prepared = false
        var dispatched = false
        do {
            try await operations.validateLease()
            try Task.checkCancellation()
            guard acceptsCreation(generation, intent: intent) else { return }
            prepared = true
            try await operations.prepareCreation(intent)
            try await operations.validateLease()
            guard acceptsCreation(generation, intent: intent) else {
                await operations.abortPreparedCreation(intent)
                return
            }
            try Task.checkCancellation()
            // The original create was already submitted. A cancelled resume
            // must never reclassify this retained intent as an unsent draft.
            creationWasSubmitted = true
            dispatched = true
            let receipt = try await resume(intent)
            try await operations.validateLease()
            try Task.checkCancellation()
            guard acceptsCreation(generation, intent: intent) else { return }
            await accept(receipt, for: intent)
        } catch {
            if prepared && !dispatched { await operations.abortPreparedCreation(intent) }
            guard acceptsCreation(generation, intent: intent) else { return }
            creationPhase = .uncertain
        }
    }

    private func validateRecovery(_ result: CreationRecovery, expectedID: UUID) -> Bool {
        guard result.scope == scope else { invalidateSession(); return false }
        guard result.creationID == expectedID,
              result.objectID.map(Self.validID) ?? true,
              result.firstParagraphID.map(Self.validID) ?? true else { return false }
        switch result.state {
        case .absent:
            return result.objectID == nil && result.firstParagraphID == nil
        case .legacyUnresolved:
            return result.firstParagraphID == nil
        case .complete, .completeModified, .completeDeleted:
            return result.objectID != nil && result.firstParagraphID != nil
        default:
            return result.objectID != nil && result.firstParagraphID == nil
        }
    }

    /// A historical receipt is not a current body. Read into a separate
    /// controller, then adopt only under the same UI generation and after
    /// checking that no other local draft became dirty while the read awaited.
    private func acceptCurrentRecoveredDocument(_ result: CreationRecovery, for intent: Creation,
                                                 generation: UUID) async {
        guard result.state.isComplete, let objectID = result.objectID,
              let paragraphID = result.firstParagraphID,
              acceptsCreation(generation, intent: intent), !hasUnsavedDraft,
              recoveredDraft == nil, selectedEditor?.phase != .saving else {
            if isSessionActive { creationPhase = .uncertain }
            return
        }
        let candidate = ManagedNotebookDocumentController(client: operations.documentClient, objectID: objectID)
        var adopted = false
        defer { if !adopted { candidate.invalidateSession() } }
        await candidate.loadInitial()
        guard acceptsCreation(generation, intent: intent) else { return }
        guard !Task.isCancelled, !hasUnsavedDraft, recoveredDraft == nil,
              selectedEditor?.phase != .saving, candidate.phase == .ready,
              let snapshot = candidate.snapshot, snapshot.scope == scope,
              snapshot.objectID == objectID else {
            creationPhase = .uncertain
            return
        }
        let document = Document(objectID: objectID, title: snapshot.title)
        if let index = documents.firstIndex(where: { $0.objectID == objectID }) {
            documents[index] = document
        } else { documents.append(document) }
        selectedEditor?.invalidateSession()
        selectedEditor = candidate
        adopted = true
        creation = nil
        creationWasSubmitted = false
        creationStorageAcknowledged = false
        creationResumeAcknowledged = false
        creationRecoveryResult = nil
        creationPhase = .idle
        priorCreations.removeAll { $0.id == intent.id }
        priorCreationRecoveries.removeValue(forKey: intent.id)
        lastRecoveredCreation = result
        if result.state == .complete {
            _ = candidate.beginEditing(blockID: paragraphID)
        }
        // completeModified deliberately stays on the freshly read native body.
        // No original creation title/paragraph is copied into its editor.
    }

    /// The parent presentation calls this for normal user close/account/Space
    /// changes. Forced revocation must call invalidateSession() without waiting
    /// for a dialog. No live owner change is authorized by these display values.
    public func requestLeave() async -> Bool {
        guard isSessionActive else { return true }
        guard !isCreating, selectedEditor?.phase != .saving else {
            navigationIsBusy = true
            return false
        }
        guard hasUnsavedDraft || recoveredDraft != nil || creation != nil else { return true }
        guard leaveContinuation == nil else { return false }
        pendingSelection = nil
        return await withTaskCancellationHandler {
            guard !Task.isCancelled else { return false }
            return await withCheckedContinuation { continuation in
                leaveContinuation = continuation
                awaitsLeaveDecision = true
            }
        } onCancel: {
            Task { @MainActor [weak self] in self?.resolveLeave(discardLocalDraft: false) }
        }
    }

    public func resolveLeave(discardLocalDraft: Bool) {
        guard let continuation = leaveContinuation else { return }
        leaveContinuation = nil
        awaitsLeaveDecision = false
        if discardLocalDraft {
            selectedEditor?.discardDraft()
            recoveredDraft = nil
            discardUnsubmittedCreation()
            // An uncertain creation is deliberately not cleared. The native
            // journal remains responsible for its later reconciliation.
        }
        continuation.resume(returning: discardLocalDraft)
    }

    /// Synchronous parent-owner hook. The view must hide its document content
    /// immediately; retained drafts/intent objects grant no authority to a new
    /// account or generation, and are never automatically replayed.
    public func invalidateSession() {
        guard isSessionActive else { return }
        isSessionActive = false
        listGeneration = UUID()
        creationGeneration = UUID()
        recoveryGeneration = UUID()
        checkingPriorCreationID = nil
        priorCreationRecoveries = [:]
        priorCreationChecksFailed = []
        creationRecoveryResult = nil
        creationResumeAcknowledged = false
        lastRecoveredCreation = nil
        if isCreating { creationPhase = creationWasSubmitted ? .uncertain : .editing }
        selectedEditor?.invalidateSession()
        documents = []
        priorCreations = []
        nextCursor = nil
        pendingSelection = nil
        listingPhase = .sessionEnded
        resolveLeave(discardLocalDraft: false)
    }

    /// Called before synchronous owner revocation. Only unresolved local input
    /// is carried across a fresh authenticated generation of the same account
    /// and Space within the same app/runtime-store coordinator.
    public func recoverySnapshot() -> Recovery? {
        let draft: RecoveredDraft?
        if let editor = selectedEditor, let local = editor.draft, local.isModified {
            draft = .init(objectID: editor.objectID, title: editor.snapshot?.title ?? "",
                          blockID: local.blockID, text: local.text, baseVersion: local.baseVersion,
                          mayHaveBeenSubmitted: editor.phase != .editing)
        } else {
            draft = recoveredDraft
        }
        guard draft != nil || creation != nil else { return nil }
        return .init(accountID: scope.accountID, spaceID: scope.spaceID, draft: draft,
                     creation: creation, creationWasSubmitted: creationWasSubmitted)
    }

    @discardableResult
    public func offerRecovery(_ recovery: Recovery) -> Bool {
        guard requireCurrent(), recovery.accountID == scope.accountID,
              recovery.spaceID == scope.spaceID, recoveredDraft == nil,
              creation == nil, selectedEditor == nil else { return false }
        recoveredDraft = recovery.draft
        creation = recovery.creation
        creationWasSubmitted = creation != nil && recovery.creationWasSubmitted
        creationStorageAcknowledged = false
        if creation != nil { creationPhase = creationWasSubmitted ? .uncertain : .editing }
        return true
    }

    public func readForRecovery() async {
        guard let draft = recoveredDraft, requireCurrent() else { return }
        if let editor = selectedEditor, editor.objectID == draft.objectID {
            await editor.reload(.discardDraft)
        } else {
            await open(.init(objectID: draft.objectID, title: draft.title))
        }
    }

    public var canRestoreRecoveredDraft: Bool {
        guard let draft = recoveredDraft, let editor = selectedEditor,
              isSessionActive, editor.objectID == draft.objectID,
              editor.phase == .ready else { return false }
        return editor.editableBlocks.contains { $0.id == draft.blockID }
    }

    /// Explicit choice after displaying the latest paragraph beside the retained
    /// text. This only creates a new local draft; it never writes automatically.
    @discardableResult
    public func restoreRecoveredDraftAfterReview() -> Bool {
        guard requireCurrent(), canRestoreRecoveredDraft,
              let draft = recoveredDraft, let editor = selectedEditor,
              editor.beginEditing(blockID: draft.blockID) else { return false }
        editor.updateDraft(draft.text)
        recoveredDraft = nil
        return true
    }

    public func discardRecoveredDraft() {
        guard isSessionActive else { return }
        recoveredDraft = nil
    }

    private func requireCurrent() -> Bool {
        guard isSessionActive else { return false }
        guard operations.isCurrent() else { invalidateSession(); return false }
        return true
    }

    private func acceptsList(_ generation: UUID) -> Bool {
        requireCurrent() && generation == listGeneration
    }

    private func acceptsCreation(_ generation: UUID, intent: Creation) -> Bool {
        requireCurrent() && generation == creationGeneration && creation == intent
    }

    private nonisolated static func validID(_ value: String) -> Bool {
        !value.isEmpty && value.utf8.count <= 1024
            && value.utf8.allSatisfy { $0 >= 0x21 && $0 <= 0x7e }
    }
}
