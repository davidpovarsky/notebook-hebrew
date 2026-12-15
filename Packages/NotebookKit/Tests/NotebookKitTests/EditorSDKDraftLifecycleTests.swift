import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

@MainActor
final class EditorSDKDraftLifecycleTests: XCTestCase {
    private func makeSession(_ store: DraftLifecycleStore) -> NotebookEditorSession {
        _ = NSApplication.shared
        return NotebookEditorSession(storage: store)
    }
    private func append(_ text: String, to editor: NotebookEditorSession) throws {
        try editor.select(NSRange(location: (editor.source as NSString).length, length: 0))
        try editor.replaceSelection(with: text)
    }
    private func waitFor(_ predicate: () -> Bool) async {
        for _ in 0..<1000 {
            if predicate() { return }
            await Task.yield()
        }
        XCTFail("Expected owned fixture gate")
    }
    private func reserved(_ identity: String = "reserved-B", source: String = "A",
                          title: String = "Local title", operationID: UUID = UUID()) -> NotebookEditorDraft {
        NotebookEditorDraft(documentID: identity, projectionID: "draft-projection", operationID: operationID,
            title: title, source: source, opaqueContext: Data([0, 255, 9, 7]))
    }

    func testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        let draft = reserved(source: "שלום")
        var savedFurtherEdits: [Bool] = []
        editor.onEvent = { if case let .saved(_, _, dirty) = $0 { savedFurtherEdits.append(dirty) } }
        try editor.beginDraft(draft)
        XCTAssertFalse(editor.controller.isEditingTitle,
            "An unattached original editor has no active title field editor")
        let host = NSHostingView(rootView: NotebookEditorView(session: editor))
        host.frame = NSRect(x: 0, y: 0, width: 700, height: 500)
        host.layoutSubtreeIfNeeded()
        XCTAssertNil(editor.document, "No saved revision or empty annotation")
        XCTAssertTrue(editor.hasEditingContext)
        XCTAssertFalse(editor.controller.isReadOnly)
        XCTAssertTrue(editor.controller.allowsTitleEditing)
        XCTAssertTrue(editor.canSave)
        XCTAssertEqual(store.loadCount, 0)
        XCTAssertTrue(store.creates.isEmpty)
        try editor.select(NSRange(location: 0, length: (editor.source as NSString).length))
        editor.perform(.italic)
        XCTAssertEqual(editor.source, "_שלום_", "Use original formatting before first Save")
        editor.editor(editor.controller, commitTitle: "כותרת")
        XCTAssertEqual(editor.draftTitle, "כותרת")
        XCTAssertTrue(store.creates.isEmpty)
        XCTAssertNil(editor.controller.folder)

        store.suspendCreate = true
        let creating = Task { try await editor.save() }
        await waitFor { store.createGate != nil }
        let captured = try XCTUnwrap(editor.pendingCreateRequest)
        XCTAssertEqual(captured.operationID, draft.operationID)
        XCTAssertEqual(captured.reservedDocumentID, draft.documentID)
        XCTAssertEqual(captured.source, "_שלום_")
        XCTAssertEqual(captured.title, "כותרת")
        XCTAssertEqual(captured.opaqueContext, draft.opaqueContext)
        XCTAssertThrowsError(try editor.beginDraft(reserved("other"), discardingUnsavedChanges: true)) {
            XCTAssertEqual($0 as? NotebookEditorError, .busy)
        }
        XCTAssertThrowsError(try editor.markCommittedWithoutOwnership(operationID: draft.operationID,
            documentID: draft.documentID, projectionID: draft.projectionID, receipt: Data([1]))) {
            XCTAssertEqual($0 as? NotebookEditorError, .busy)
        }
        try append(" later", to: editor)
        editor.editor(editor.controller, commitTitle: "Later title")
        let selection = editor.selectedRange
        creating.cancel() // A real successful creation remains durable if the caller cancelled.
        store.createGate?.resume()
        store.createGate = nil
        let created = try await creating.value
        XCTAssertEqual(created.source, captured.source)
        XCTAssertEqual(created.projectionID, "native-created-block")
        XCTAssertEqual(editor.source, "_שלום_ later")
        XCTAssertEqual(editor.draftTitle, "Later title")
        XCTAssertEqual(editor.selectedRange, selection)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertNil(editor.draft)
        XCTAssertEqual(savedFurtherEdits, [true])
        XCTAssertEqual(store.nativeCreates, 1)
        XCTAssertTrue(store.saves.isEmpty)

        _ = try await editor.save()
        XCTAssertEqual(store.nativeCreates, 1)
        XCTAssertEqual(store.saves.count, 1)
        XCTAssertNotEqual(store.saves[0].operationID, draft.operationID)
        XCTAssertEqual(store.baselines[0].revision, created.revision)
        XCTAssertFalse(editor.hasUnsavedChanges)
    }

    func testUnknownCreationRestoresFrozenRequestSeparatelyFromLaterDraft() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        let draft = reserved("réservé", source: "Original")
        try editor.beginDraft(draft)
        store.loseNextCreate = true
        do { _ = try await editor.save(); XCTFail("Lost create ACK") } catch {}
        try append(" + later", to: editor)
        editor.editor(editor.controller, commitTitle: "Later title")
        try editor.select(NSRange(location: 2, length: 3))
        store.createErrorBeforeDispatch = NotebookEditorStorageError.unsupportedProjection
        do { _ = try await editor.save(); XCTFail("Retry refused before dispatch") }
        catch { XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection) }
        XCTAssertTrue(editor.hasUnacknowledgedCreation, "Retry refusal cannot erase an earlier possible commit")
        store.createErrorBeforeDispatch = nil
        let recovery = try editor.capturePendingCreationRecovery()
        XCTAssertEqual(recovery.request.source, "Original")
        XCTAssertEqual(recovery.latestDraft.source, "Original + later")
        XCTAssertEqual(recovery.latestDraft.title, "Later title")
        XCTAssertEqual(recovery.selection, NSRange(location: 2, length: 3))
        XCTAssertThrowsError(try editor.cancelEditing()) {
            XCTAssertEqual($0 as? NotebookEditorError, .unresolvedCreation)
        }
        XCTAssertThrowsError(try editor.beginDraft(reserved("another"), discardingUnsavedChanges: true))
        let changedRetry = NotebookEditorCreateRequest(operationID: draft.operationID, title: recovery.request.title,
            source: recovery.latestDraft.source, opaqueContext: draft.opaqueContext, reservedDocumentID: draft.documentID)
        do { try await editor.create(changedRetry); XCTFail("Changed retry must be refused") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .invalidCreationRetry) }
        XCTAssertEqual(store.creates.count, 2)
        let attemptsBeforeRestore = store.creates.count

        let reopened = makeSession(store)
        try reopened.beginDraft(reserved("other-visible", source: "Keep before validation"))
        let invalidRange = NotebookEditorPendingCreationRecovery(request: recovery.request,
            latestDraft: recovery.latestDraft, selection: NSRange(location: 0, length: Int.max))
        XCTAssertThrowsError(try reopened.restorePendingCreation(invalidRange, discardingUnsavedChanges: true))
        XCTAssertEqual(reopened.source, "Keep before validation")
        let normalizedIdentity = NotebookEditorDraft(documentID: draft.documentID.decomposedStringWithCanonicalMapping,
            projectionID: draft.projectionID, operationID: draft.operationID, title: "Later title",
            source: recovery.latestDraft.source, opaqueContext: draft.opaqueContext)
        XCTAssertThrowsError(try reopened.restorePendingCreation(.init(request: recovery.request,
            latestDraft: normalizedIdentity, selection: recovery.selection), discardingUnsavedChanges: true))
        XCTAssertEqual(reopened.source, "Keep before validation")

        try reopened.restorePendingCreation(recovery, discardingUnsavedChanges: true)
        XCTAssertEqual(store.creates.count, attemptsBeforeRestore, "Restore does no storage I/O")
        XCTAssertEqual(reopened.selectedRange, recovery.selection)
        XCTAssertNil(reopened.document)
        XCTAssertTrue(reopened.hasUnacknowledgedCreation)
        store.createErrorBeforeDispatch = NotebookEditorStorageError.permissionDenied
        do { _ = try await reopened.save(); XCTFail("Restored retry refused") } catch {}
        XCTAssertTrue(reopened.hasUnacknowledgedCreation, "Restoration is conservatively unknown")
        XCTAssertThrowsError(try reopened.cancelEditing())
        XCTAssertThrowsError(try reopened.beginDraft(reserved("another"), discardingUnsavedChanges: true))
        store.createErrorBeforeDispatch = nil
        _ = try await reopened.save()
        XCTAssertEqual(store.creates.count, attemptsBeforeRestore + 2)
        XCTAssertEqual(store.nativeCreates, 1)
        XCTAssertTrue(store.creates.allSatisfy { Array($0.source.utf8) == Array(recovery.request.source.utf8)
            && $0.opaqueContext == recovery.request.opaqueContext
            && $0.reservedDocumentID == recovery.request.reservedDocumentID
            && $0.operationID == recovery.request.operationID })
        XCTAssertEqual(reopened.source, recovery.latestDraft.source)
        XCTAssertEqual(reopened.draftTitle, recovery.latestDraft.title)
        XCTAssertEqual(reopened.selectedRange, recovery.selection)
        XCTAssertEqual(reopened.document?.source, "Original")
        XCTAssertTrue(reopened.hasUnsavedChanges)
    }

    func testCreationRefusalAndMalformedAcknowledgementPreserveReservationBoundaries() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        let first = reserved(source: "Before refusal")
        try editor.beginDraft(first)
        store.createErrorBeforeDispatch = NotebookEditorStorageError.permissionDenied
        do { _ = try await editor.save(); XCTFail("Definitive refusal") } catch {}
        XCTAssertFalse(editor.hasUnacknowledgedCreation)
        XCTAssertEqual(store.nativeCreates, 0)
        try append(" local correction", to: editor)
        do { _ = try await editor.save(); XCTFail("Still refused") } catch {}
        XCTAssertEqual(store.creates[0].source, store.creates[1].source, "Never change captured bytes under one UUID")
        try editor.cancelEditing()
        XCTAssertNil(editor.pendingCreateRequest)
        XCTAssertFalse(editor.hasUnsavedChanges)
        let next = reserved("fresh-reservation", source: "Corrected", operationID: UUID())
        try editor.beginDraft(next)
        store.createErrorBeforeDispatch = nil
        _ = try await editor.save()
        XCTAssertEqual(store.current.documentID, next.documentID)

        let legacyStore = DraftLifecycleStore()
        let legacy = makeSession(legacyStore)
        let legacyRequest = NotebookEditorCreateRequest(title: "Legacy", source: "Original legacy request")
        legacyStore.loseNextCreate = true
        do { try await legacy.create(legacyRequest); XCTFail("Legacy lost ACK") } catch {}
        legacyStore.createErrorBeforeDispatch = NotebookEditorStorageError.permissionDenied
        do { try await legacy.create(legacyRequest); XCTFail("Legacy retry refused") } catch {}
        XCTAssertTrue(legacy.hasUnacknowledgedCreation)
        XCTAssertThrowsError(try legacy.cancelEditing())
        XCTAssertEqual(legacy.pendingCreateRequest?.source, legacyRequest.source)
        legacyStore.createErrorBeforeDispatch = nil
        try await legacy.create(legacyRequest)
        XCTAssertEqual(legacyStore.nativeCreates, 1)

        for variant in 0..<3 {
            let badStore = DraftLifecycleStore()
            let bad = makeSession(badStore)
            let input = reserved("réservé", source: "Cafe\u{301}")
            try bad.beginDraft(input)
            badStore.overrideCreateReply = { original in
                NotebookEditorDocument(
                    documentID: variant == 0 ? original.documentID.decomposedStringWithCanonicalMapping : original.documentID,
                    projectionID: original.projectionID, revision: variant == 2 ? "" : original.revision,
                    title: original.title,
                    source: variant == 1 ? original.source.precomposedStringWithCanonicalMapping : original.source,
                    syntax: original.syntax, opaqueState: original.opaqueState)
            }
            do { _ = try await bad.save(); XCTFail("Invalid first-create ACK") }
            catch { XCTAssertEqual(error as? NotebookEditorError, .invalidStorageResponse) }
            XCTAssertNil(bad.document)
            XCTAssertEqual(bad.source, input.source)
            XCTAssertEqual(bad.pendingCreationOperationID, input.operationID)
            XCTAssertTrue(bad.hasUnacknowledgedCreation)
            XCTAssertThrowsError(try bad.cancelEditing())
        }
    }

    func testHistoricalCreationResolutionUsesActualCurrentProjectionAndExplicitDraftChoice() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        let draft = reserved()
        try editor.beginDraft(draft)
        store.loseNextCreate = true
        do { _ = try await editor.save(); XCTFail("Lost ACK") } catch {}
        try append(" later", to: editor)
        let selection = editor.selectedRange
        let current = NotebookEditorDocument(documentID: draft.documentID, projectionID: "native-current-block",
            revision: "actual-current-9", title: "Other current title", source: "Other writer",
            opaqueState: Data([9, 9, 9]))
        XCTAssertThrowsError(try editor.resolveCommittedCreation(operationID: UUID(), currentDocument: current))
        let foreign = NotebookEditorDocument(documentID: "foreign", projectionID: current.projectionID,
            revision: current.revision, title: current.title, source: current.source)
        XCTAssertThrowsError(try editor.resolveCommittedCreation(operationID: draft.operationID, currentDocument: foreign))
        var resolutions = 0
        editor.onEvent = { if case .committedCreationResolved = $0 { resolutions += 1 } }
        try editor.resolveCommittedCreation(operationID: draft.operationID, currentDocument: current)
        XCTAssertEqual(editor.source, "A later")
        XCTAssertEqual(editor.selectedRange, selection)
        XCTAssertEqual(editor.document?.projectionID, current.projectionID)
        XCTAssertEqual(editor.document?.opaqueState, current.opaqueState)
        XCTAssertNil(editor.pendingCreateRequest)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(store.nativeCreates, 1)
        XCTAssertEqual(resolutions, 1)
        store.current = current
        _ = try await editor.save()
        XCTAssertEqual(store.baselines.last?.revision, current.revision)
        XCTAssertNotEqual(store.saves.last?.operationID, draft.operationID)

        let adoptStore = DraftLifecycleStore()
        let adopt = makeSession(adoptStore)
        try adopt.beginDraft(draft)
        adoptStore.loseNextCreate = true
        do { _ = try await adopt.save(); XCTFail("Lost ACK") } catch {}
        try append(" retained until decision", to: adopt)
        try adopt.resolveCommittedCreation(operationID: draft.operationID, currentDocument: current, draftPolicy: .adoptCurrent)
        XCTAssertEqual(adopt.source, current.source)
        XCTAssertEqual(adopt.draftTitle, current.title)
        XCTAssertFalse(adopt.hasUnsavedChanges)
        XCTAssertEqual(adoptStore.nativeCreates, 1)
    }

    func testRetiredOwnerDurablyHandsOffOriginalSaveAndLatestDraftWithoutCurrentContent() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        try await editor.open(documentID: store.current.documentID)
        try append("B", to: editor)
        store.retireAfterSaveCommit = true
        do { _ = try await editor.save(); XCTFail("Committed without current ownership") }
        catch { XCTAssertTrue(error is RetiredDraftOwner) }
        // A refusal of a later attempt cannot retract the earlier possible/known commit.
        let originalOperation = editor.pendingSaveOperationID
        store.saveErrorBeforeDispatch = NotebookEditorStorageError.permissionDenied
        do { _ = try await editor.save(); XCTFail("Retry refused before dispatch") } catch {}
        XCTAssertTrue(editor.hasUnacknowledgedSave)
        XCTAssertEqual(editor.pendingSaveOperationID, originalOperation)
        store.saveErrorBeforeDispatch = nil
        try append("C", to: editor)
        editor.editor(editor.controller, commitTitle: "Latest local title")
        let operation = try XCTUnwrap(editor.pendingSaveOperationID)
        let baseline = try XCTUnwrap(editor.document)
        let selection = editor.selectedRange
        let proof = Data([77, 0, 255])
        var savedEvents = 0
        var documentEvents = 0
        var lookupCalls = 0
        var actionEvents = 0
        editor.onEvent = {
            switch $0 {
            case .saved: savedEvents += 1
            case .documentChanged: documentEvents += 1
            case .openLink, .quickLook, .showReminder: actionEvents += 1
            default: break
            }
        }
        editor.resolveLink = { _ in lookupCalls += 1; return URL(fileURLWithPath: "/tmp/retired") }
        editor.linkSuggestions = { _ in lookupCalls += 1; return [] }
        editor.linkToFile = { _ in lookupCalls += 1; return nil }
        XCTAssertThrowsError(try editor.markCommittedWithoutOwnership(operationID: UUID(),
            documentID: baseline.documentID, projectionID: baseline.projectionID, receipt: proof))
        try editor.markCommittedWithoutOwnership(operationID: operation,
            documentID: baseline.documentID, projectionID: baseline.projectionID, receipt: proof)
        XCTAssertNil(editor.document)
        XCTAssertNil(editor.controller.folder)
        XCTAssertTrue(editor.hasPendingRecovery)
        XCTAssertEqual(editor.source, "ABC")
        editor.configuration.isReadOnly = false
        XCTAssertTrue(editor.controller.isReadOnly)
        XCTAssertFalse(editor.controller.allowsTitleEditing)
        editor.perform(.bold)
        editor.editor(editor.controller, commitTitle: "Must not replace local title")
        XCTAssertEqual(editor.draftTitle, "Latest local title")
        XCTAssertNil(editor.editor(editor.controller, resolve: "old"))
        XCTAssertTrue(editor.editor(editor.controller, suggestionsFor: "old").isEmpty)
        XCTAssertNil(editor.editor(editor.controller, linkTo: URL(fileURLWithPath: "/tmp/old")))
        editor.editor(editor.controller, quickLook: URL(fileURLWithPath: "/tmp/old"))
        editor.editorShowReminder(editor.controller)
        XCTAssertEqual(lookupCalls, 0)
        XCTAssertEqual(actionEvents, 0)
        do { _ = try await editor.save(); XCTFail("Never redispatch proven mutation") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .recoveryRequired) }
        XCTAssertThrowsError(try editor.cancelEditing())

        let persistence = DraftRecoveryPersistence()
        persistence.suspend = true
        persistence.invalidAcknowledgement = true
        let handingOff = Task { try await editor.handoffCommittedRecovery(to: persistence) }
        await waitFor { persistence.gate != nil }
        let captured = try XCTUnwrap(editor.pendingRecoveryHandoff)
        XCTAssertEqual(captured.localSource, "ABC")
        XCTAssertEqual(captured.localTitle, "Latest local title")
        XCTAssertEqual(captured.selection, selection)
        XCTAssertEqual(captured.commit.receipt, proof)
        guard case let .save(basedOn, changes) = captured.operation else { return XCTFail("Original save expected") }
        XCTAssertEqual(basedOn.opaqueState, baseline.opaqueState)
        XCTAssertEqual(changes.source, "AB")
        XCTAssertEqual(changes.operationID, operation)
        do { _ = try await editor.handoffCommittedRecovery(to: persistence); XCTFail("Busy handoff") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .busy) }
        persistence.gate?.resume()
        persistence.gate = nil
        do { _ = try await handingOff.value; XCTFail("Invalid durable ACK") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .invalidRecoveryHandoff) }
        XCTAssertFalse(editor.isClosedForRecovery)
        XCTAssertEqual(editor.pendingRecoveryHandoff?.handoffID, captured.handoffID)
        persistence.suspend = false
        persistence.invalidAcknowledgement = false
        persistence.error = URLError(.networkConnectionLost)
        do { _ = try await editor.handoffCommittedRecovery(to: persistence); XCTFail("Lost persistence ACK") } catch {}
        XCTAssertEqual(editor.pendingRecoveryHandoff?.handoffID, captured.handoffID)
        persistence.error = nil
        _ = try await editor.handoffCommittedRecovery(to: persistence)
        XCTAssertEqual(Set(persistence.handoffs.map(\.handoffID)), [captured.handoffID])
        XCTAssertTrue(editor.isClosedForRecovery)
        XCTAssertFalse(editor.hasPendingRecovery)
        XCTAssertFalse(editor.hasUnsavedChanges, "Draft is durably transferred, not labelled saved")
        XCTAssertEqual(editor.source, "ABC")
        XCTAssertEqual(editor.pendingRecoveryHandoff?.commit.receipt, proof)
        XCTAssertNil(editor.document)
        XCTAssertEqual(savedEvents, 0)
        XCTAssertEqual(documentEvents, 0)
        XCTAssertEqual(store.nativeSaves, 1)
        XCTAssertEqual(store.loadCount, 1)
        do { try await editor.open(documentID: baseline.documentID); XCTFail("Use a fresh owned session") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .closedForRecovery) }
        XCTAssertEqual(store.loadCount, 1)
    }

    func testReservedImmediateCreationBlocksReentryAndHandoffRefusesProgrammaticDrift() async throws {
        let store = DraftLifecycleStore()
        let editor = makeSession(store)
        try await editor.open(documentID: store.current.documentID)
        let request = NotebookEditorCreateRequest(title: "B title", source: "B local body",
            opaqueContext: Data([3, 4]), reservedDocumentID: "reserved-B")
        var refusedReplacement = false
        editor.onEvent = { [weak editor] event in
            guard let editor else { return }
            if case .draftStarted = event {
                do {
                    try editor.beginDraft(self.reserved("C", source: "Wrong C"), discardingUnsavedChanges: true)
                    XCTFail("Reentrant draft replacement")
                } catch {
                    refusedReplacement = (error as? NotebookEditorError) == .busy
                }
            }
        }
        store.loseNextCreate = true
        do { try await editor.create(request); XCTFail("Lost B ACK") } catch {}
        XCTAssertTrue(refusedReplacement)
        XCTAssertEqual(store.creates.map(\.reservedDocumentID), ["reserved-B"])
        XCTAssertEqual(store.creates.first?.source, "B local body")
        XCTAssertEqual(editor.source, "B local body", "Never use old visible document A as creation B's draft")
        try editor.markCommittedWithoutOwnership(operationID: request.operationID,
            documentID: "reserved-B", projectionID: "draft", receipt: Data([5]))
        XCTAssertThrowsError(try editor.markCommittedWithoutOwnership(operationID: request.operationID,
            documentID: "reserved-B", projectionID: "draft", receipt: Data([6])))
        let persistence = DraftRecoveryPersistence()
        persistence.suspend = true
        let handingOff = Task { try await editor.handoffCommittedRecovery(to: persistence) }
        await waitFor { persistence.gate != nil }
        let handoff = try XCTUnwrap(editor.pendingRecoveryHandoff)
        guard case let .create(localDraft, originalRequest) = handoff.operation else { return XCTFail("Creation expected") }
        XCTAssertEqual(localDraft.documentID, "reserved-B")
        XCTAssertEqual(originalRequest.source, "B local body")
        XCTAssertEqual(handoff.localSource, "B local body")
        XCTAssertEqual(originalRequest.opaqueContext, request.opaqueContext)
        // A host can access the original controller. Detect bypasses even with a frozen text view.
        editor.controller.load(text: "New external draft", folder: nil, title: "External title", meta: "", syntax: .markdown)
        persistence.gate?.resume()
        persistence.gate = nil
        do { _ = try await handingOff.value; XCTFail("Do not discard programmatic later edits") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .recoveryDraftChanged) }
        XCTAssertEqual(editor.source, "New external draft")
        XCTAssertFalse(editor.isClosedForRecovery)
        XCTAssertEqual(editor.pendingRecoveryHandoff?.handoffID, handoff.handoffID)
        XCTAssertEqual(editor.pendingRecoveryHandoff?.localSource, "B local body")
        XCTAssertEqual(store.nativeCreates, 1)
        XCTAssertTrue(store.saves.isEmpty)
    }
}

private struct RetiredDraftOwner: Error {}

@MainActor
private final class DraftLifecycleStore: NotebookEditorStorage {
    var current = NotebookEditorDocument(documentID: "saved-A", projectionID: "saved-block", revision: "saved-v1",
        title: "Saved A", source: "A", assetBaseURL: URL(fileURLWithPath: "/tmp/original-draft-test-assets"),
        opaqueState: Data([1, 2, 255]))
    var creates: [NotebookEditorCreateRequest] = []
    var saves: [NotebookEditorChanges] = []
    var baselines: [NotebookEditorDocument] = []
    var loadCount = 0
    var nativeCreates = 0
    var nativeSaves = 0
    var suspendCreate = false
    var createGate: CheckedContinuation<Void, Never>?
    var loseNextCreate = false
    var createErrorBeforeDispatch: Error?
    var overrideCreateReply: ((NotebookEditorDocument) -> NotebookEditorDocument)?
    var retireAfterSaveCommit = false
    var saveErrorBeforeDispatch: Error?
    private var creationReceipts: [UUID: NotebookEditorDocument] = [:]

    func load(documentID: String) async throws -> NotebookEditorDocument {
        loadCount += 1
        return current
    }
    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        creates.append(request)
        if let createErrorBeforeDispatch { throw createErrorBeforeDispatch }
        if let receipt = creationReceipts[request.operationID] { return receipt }
        if suspendCreate { await withCheckedContinuation { createGate = $0 } }
        nativeCreates += 1
        current = NotebookEditorDocument(documentID: request.reservedDocumentID ?? request.operationID.uuidString,
            projectionID: "native-created-block", revision: "created-\(nativeCreates)",
            title: request.title, source: request.source, syntax: request.syntax, opaqueState: request.opaqueContext)
        creationReceipts[request.operationID] = current
        if let overrideCreateReply { return overrideCreateReply(current) }
        if loseNextCreate {
            loseNextCreate = false
            throw URLError(.networkConnectionLost)
        }
        return current
    }
    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        saves.append(changes)
        baselines.append(basedOn)
        if let saveErrorBeforeDispatch { throw saveErrorBeforeDispatch }
        guard current.revision.utf8.elementsEqual(basedOn.revision.utf8) else {
            throw NotebookEditorStorageError.conflict(currentRevision: current.revision)
        }
        nativeSaves += 1
        current = NotebookEditorDocument(documentID: basedOn.documentID, projectionID: basedOn.projectionID,
            revision: "saved-next-\(nativeSaves)", title: changes.title ?? basedOn.title,
            source: changes.source ?? basedOn.source, syntax: basedOn.syntax,
            assetBaseURL: basedOn.assetBaseURL, opaqueState: basedOn.opaqueState, capabilities: basedOn.capabilities)
        if retireAfterSaveCommit {
            retireAfterSaveCommit = false
            throw RetiredDraftOwner()
        }
        return current
    }
}

@MainActor
private final class DraftRecoveryPersistence: NotebookEditorRecoveryPersistence {
    var handoffs: [NotebookEditorRecoveryHandoff] = []
    var suspend = false
    var gate: CheckedContinuation<Void, Never>?
    var invalidAcknowledgement = false
    var error: Error?
    func persistEditorRecovery(_ handoff: NotebookEditorRecoveryHandoff) async throws -> NotebookEditorRecoveryAcknowledgement {
        handoffs.append(handoff)
        if suspend { await withCheckedContinuation { gate = $0 } }
        if let error { throw error }
        return NotebookEditorRecoveryAcknowledgement(handoffID: invalidAcknowledgement ? UUID() : handoff.handoffID,
            operationID: handoff.commit.operationID, durableReceipt: Data([91, 92]))
    }
}
