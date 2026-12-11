import AppKit
import XCTest
@testable import NotebookKit

/// Original EditorController/session with explicit provider and durable-recovery boundaries.
/// These controls do not substitute for the original native workspace's cancellation/drain.
@MainActor
final class EditorSDKAuthorityRetirementTests: XCTestCase {
    private func makeEditor(_ store: AuthorityRetirementStore) async throws -> NotebookEditorSession {
        _ = NSApplication.shared
        let editor = NotebookEditorSession(storage: store)
        try await editor.open(documentID: store.current.documentID)
        return editor
    }

    private func append(_ value: String, to editor: NotebookEditorSession) throws {
        try editor.select(NSRange(location: (editor.source as NSString).length, length: 0))
        try editor.replaceSelection(with: value)
    }

    private func waitFor(_ condition: () -> Bool) async {
        for _ in 0..<1000 {
            if condition() { return }
            await Task.yield()
        }
        XCTAssertTrue(condition(), "Original storage fixture must have reached its owned await")
    }

    func testRevocationFreezesOriginalEditorAndFencesHostEntrypoints() async throws {
        let store = AuthorityRetirementStore()
        let editor = try await makeEditor(store)
        try append("B", to: editor)
        let source = editor.source
        let baseline = editor.document
        let selection = editor.selectedRange
        var eventCount = 0
        var lookupCount = 0
        editor.onEvent = { _ in eventCount += 1 }
        editor.resolveLink = { _ in lookupCount += 1; return URL(fileURLWithPath: "/tmp/retired") }
        editor.linkSuggestions = { _ in lookupCount += 1; return [] }
        editor.linkToFile = { _ in lookupCount += 1; return nil }
        editor.mayWriteAssets = { _ in lookupCount += 1; return true }

        editor.revokeEditingAuthority()
        editor.revokeEditingAuthority()
        editor.configuration.isReadOnly = false
        XCTAssertTrue(editor.isEditingAuthorityRevoked)
        XCTAssertTrue(editor.controller.isReadOnly)
        XCTAssertFalse(editor.controller.textView.isEditable)
        XCTAssertFalse(editor.controller.allowsTitleEditing)
        XCTAssertNil(editor.controller.folder)
        XCTAssertFalse(editor.canSave)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(editor.source, source)
        XCTAssertEqual(editor.selectedRange, selection)

        editor.perform(.bold)
        editor.editorTextDidChange(editor.controller)
        editor.editorTitleDidChange(editor.controller)
        editor.editorSelectionDidChange(editor.controller)
        editor.editorEditingDidChange(editor.controller)
        editor.editor(editor.controller, commitTitle: "Retired callback")
        editor.editor(editor.controller, quickLook: URL(fileURLWithPath: "/tmp/retired"))
        editor.editorShowReminder(editor.controller)
        XCTAssertNil(editor.editor(editor.controller, resolve: "retired"))
        XCTAssertTrue(editor.editor(editor.controller, suggestionsFor: "retired").isEmpty)
        XCTAssertNil(editor.editor(editor.controller, linkTo: URL(fileURLWithPath: "/tmp/retired")))
        XCTAssertFalse(editor.editor(editor.controller, mayWriteIn: store.assets))
        XCTAssertFalse(editor.activateEmbeddedContent(.init(documentID: store.current.documentID,
            projectionID: store.current.projectionID, instanceID: "retired-instance", title: "Retired")))

        XCTAssertThrowsError(try editor.select(NSRange(location: 0, length: 0))) {
            XCTAssertEqual($0 as? NotebookEditorError, .editingAuthorityRevoked)
        }
        XCTAssertThrowsError(try editor.replaceSelection(with: "Wrong")) {
            XCTAssertEqual($0 as? NotebookEditorError, .editingAuthorityRevoked)
        }
        XCTAssertThrowsError(try editor.cancelEditing()) {
            XCTAssertEqual($0 as? NotebookEditorError, .editingAuthorityRevoked)
        }
        XCTAssertThrowsError(try editor.beginDraft(.init(documentID: "new", title: "New"))) {
            XCTAssertEqual($0 as? NotebookEditorError, .editingAuthorityRevoked)
        }
        do { try await editor.open(documentID: store.current.documentID); XCTFail("Retired load") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        do { _ = try await editor.save(); XCTFail("Retired save") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        do { try await editor.create(.init(title: "New")); XCTFail("Retired create") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertEqual(store.loadCount, 1)
        XCTAssertTrue(store.saves.isEmpty)
        XCTAssertTrue(store.creates.isEmpty)
        XCTAssertEqual(eventCount, 0)
        XCTAssertEqual(lookupCount, 0)
        XCTAssertEqual(editor.source, source)
        XCTAssertEqual(editor.draftTitle, baseline?.title)
    }

    func testLateLoadDoesNotReplaceOriginalDraftAfterRevocation() async throws {
        let store = AuthorityRetirementStore()
        let editor = try await makeEditor(store)
        try append(" local", to: editor)
        let baseline = editor.document
        let source = editor.source
        var events = 0
        editor.onEvent = { _ in events += 1 }
        store.suspendLoad = true
        let opening = Task { try await editor.open(documentID: "other", discardingUnsavedChanges: true) }
        await waitFor { store.loadGate != nil }
        editor.revokeEditingAuthority()
        let gate = try XCTUnwrap(store.loadGate)
        store.loadGate = nil
        gate.resume(returning: NotebookEditorDocument(documentID: "other", revision: "other-v1",
            title: "Other", source: "Must not install"))
        do { try await opening.value; XCTFail("Late load must not publish") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(editor.source, source)
        XCTAssertFalse(editor.isBusy)
        XCTAssertTrue(editor.controller.isReadOnly)
        XCTAssertNil(editor.acknowledgedAfterRevocation, "A load is not a durable mutation receipt")
        XCTAssertEqual(events, 0)
    }

    func testLateSaveRetainsOriginalOperationAndDurableRecovery() async throws {
        let store = AuthorityRetirementStore()
        let editor = try await makeEditor(store)
        try append("B", to: editor)
        let baseline = try XCTUnwrap(editor.document)
        store.suspendSave = true
        let saving = Task { try await editor.save() }
        await waitFor { store.saveGate != nil }
        let operationID = try XCTUnwrap(editor.pendingSaveOperationID)
        try append("C", to: editor)
        var events = 0
        editor.onEvent = { _ in events += 1 }
        editor.revokeEditingAuthority()
        let gate = try XCTUnwrap(store.saveGate)
        store.saveGate = nil
        gate.resume()
        do { _ = try await saving.value; XCTFail("Late saved content must not publish") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }

        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(editor.source, "ABC")
        XCTAssertTrue(editor.hasUnacknowledgedSave)
        XCTAssertEqual(editor.pendingSaveOperationID, operationID)
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.source, "AB")
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.revision, "saved-v2")
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.opaqueState, baseline.opaqueState)
        XCTAssertEqual(store.saves.map(\.operationID), [operationID])
        XCTAssertEqual(events, 0)

        // The host verifies its real receipt separately and uses the existing recovery API.
        try editor.markCommittedWithoutOwnership(operationID: operationID,
            documentID: baseline.documentID, projectionID: baseline.projectionID, receipt: Data([8, 9]))
        let persistence = AuthorityRetirementPersistence()
        let receipt = try await editor.handoffCommittedRecovery(to: persistence)
        XCTAssertEqual(receipt.operationID, operationID)
        let handoff = try XCTUnwrap(persistence.handoff)
        guard case let .save(original, changes) = handoff.operation else { return XCTFail("Expected original save") }
        XCTAssertEqual(original, baseline)
        XCTAssertEqual(changes.operationID, operationID)
        XCTAssertEqual(changes.source, "AB")
        XCTAssertEqual(handoff.localSource, "ABC")
        XCTAssertEqual(handoff.commit.receipt, Data([8, 9]))
        XCTAssertTrue(editor.isClosedForRecovery)
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.revision, "saved-v2")
        XCTAssertEqual(store.saves.count, 1)
        XCTAssertEqual(events, 0, "Retired UI callbacks remain fenced during explicit durable recovery")
    }

    func testLateDraftCreationPreservesNewerDraftAndRecoveryCapture() async throws {
        _ = NSApplication.shared
        let store = AuthorityRetirementStore()
        let editor = NotebookEditorSession(storage: store)
        let operationID = UUID()
        try editor.beginDraft(.init(documentID: "reserved", operationID: operationID,
            title: "Draft", source: "A", opaqueContext: Data([4, 5])))
        store.suspendCreate = true
        let saving = Task { try await editor.save() }
        await waitFor { store.createGate != nil }
        try append("B", to: editor)
        let selected = editor.selectedRange
        var events = 0
        editor.onEvent = { _ in events += 1 }
        editor.revokeEditingAuthority()

        let captured = try editor.capturePendingCreationRecovery()
        XCTAssertEqual(captured.request.operationID, operationID)
        XCTAssertEqual(captured.request.source, "A")
        XCTAssertEqual(captured.latestDraft.source, "AB")
        XCTAssertEqual(captured.selection, selected)
        let gate = try XCTUnwrap(store.createGate)
        store.createGate = nil
        gate.resume()
        do { _ = try await saving.value; XCTFail("Late creation must not become current") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertNil(editor.document)
        XCTAssertEqual(editor.draft?.documentID, "reserved")
        XCTAssertEqual(editor.source, "AB")
        XCTAssertTrue(editor.hasUnacknowledgedCreation)
        XCTAssertEqual(editor.pendingCreateRequest?.operationID, operationID)
        XCTAssertEqual(editor.pendingCreateRequest?.source, "A")
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.documentID, "reserved")
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.source, "A")
        XCTAssertEqual(try editor.capturePendingCreationRecovery().latestDraft.source, "AB")
        XCTAssertEqual(events, 0)
        XCTAssertEqual(store.creates.count, 1)
    }

    func testLateLegacyCreationRetainsItsRequestWithoutInstallingContent() async throws {
        _ = NSApplication.shared
        let store = AuthorityRetirementStore()
        let editor = NotebookEditorSession(storage: store)
        let request = NotebookEditorCreateRequest(title: "Legacy", source: "Original")
        store.suspendCreate = true
        var events = 0
        editor.onEvent = { _ in events += 1 }
        let creating = Task { try await editor.create(request) }
        await waitFor { store.createGate != nil }
        editor.revokeEditingAuthority()
        let gate = try XCTUnwrap(store.createGate)
        store.createGate = nil
        gate.resume()
        do { try await creating.value; XCTFail("Late legacy create") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertNil(editor.document)
        XCTAssertEqual(editor.source, "")
        XCTAssertEqual(editor.pendingCreateRequest, request)
        XCTAssertTrue(editor.hasUnacknowledgedCreation)
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.source, request.source)
        XCTAssertEqual(events, 0)
    }

    func testRetirementDuringTypedRefusalDoesNotDiscardPendingInput() async throws {
        let store = AuthorityRetirementStore()
        let editor = try await makeEditor(store)
        try append("B", to: editor)
        store.suspendSave = true
        store.saveFailure = NotebookEditorStorageError.permissionDenied
        let saving = Task { try await editor.save() }
        await waitFor { store.saveGate != nil }
        let operationID = try XCTUnwrap(editor.pendingSaveOperationID)
        editor.revokeEditingAuthority()
        let gate = try XCTUnwrap(store.saveGate)
        store.saveGate = nil
        gate.resume()
        do { _ = try await saving.value; XCTFail("Expected original refusal") }
        catch { XCTAssertEqual(error as? NotebookEditorStorageError, .permissionDenied) }
        XCTAssertEqual(editor.pendingSaveOperationID, operationID)
        XCTAssertTrue(editor.hasUnacknowledgedSave)
        XCTAssertEqual(editor.source, "AB")
        XCTAssertNil(editor.acknowledgedAfterRevocation)
        XCTAssertEqual(store.saves.count, 1)
    }

    func testSynchronousDraftCallbackCanRevokeBeforeProviderDispatch() async throws {
        _ = NSApplication.shared
        let store = AuthorityRetirementStore()
        let editor = NotebookEditorSession(storage: store)
        let request = NotebookEditorCreateRequest(title: "Draft", source: "Original",
            reservedDocumentID: "reserved")
        var events = 0
        editor.onEvent = { [weak editor] event in
            events += 1
            if case .draftStarted = event { editor?.revokeEditingAuthority() }
        }
        do { try await editor.create(request); XCTFail("Callback retired the authority") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertTrue(store.creates.isEmpty)
        XCTAssertNil(editor.document)
        XCTAssertEqual(editor.source, request.source)
        XCTAssertEqual(editor.pendingCreateRequest, request)
        XCTAssertNil(editor.acknowledgedAfterRevocation)
        XCTAssertEqual(events, 1)
    }

    func testDocumentChangedRevocationSuppressesFollowingSavedEvent() async throws {
        _ = NSApplication.shared
        let store = AuthorityRetirementStore()
        let editor = NotebookEditorSession(storage: store)
        try editor.beginDraft(.init(documentID: "reserved", title: "Draft", source: "A"))
        var documentEvents = 0
        var savedEvents = 0
        editor.onEvent = { [weak editor] event in
            if case .documentChanged = event {
                documentEvents += 1
                editor?.revokeEditingAuthority()
            }
            if case .saved = event { savedEvents += 1 }
        }
        do { _ = try await editor.save(); XCTFail("No publication after synchronous revoke") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertEqual(documentEvents, 1, "This event preceded revocation")
        XCTAssertEqual(savedEvents, 0)
        XCTAssertTrue(editor.isEditingAuthorityRevoked)
        XCTAssertEqual(editor.acknowledgedAfterRevocation?.source, "A")
        XCTAssertEqual(store.creates.count, 1)
    }
}

@MainActor
private final class AuthorityRetirementStore: NotebookEditorStorage {
    let assets: URL
    var current: NotebookEditorDocument
    var loadCount = 0
    var saves: [NotebookEditorChanges] = []
    var creates: [NotebookEditorCreateRequest] = []
    var suspendLoad = false
    var suspendSave = false
    var suspendCreate = false
    var loadGate: CheckedContinuation<NotebookEditorDocument, Never>?
    var saveGate: CheckedContinuation<Void, Never>?
    var createGate: CheckedContinuation<Void, Never>?
    var saveFailure: Error?

    init() {
        let assets = URL(fileURLWithPath: "/tmp/notebook-original-authority-assets")
        self.assets = assets
        current = NotebookEditorDocument(documentID: "document", projectionID: "block", revision: "saved-v1",
            title: "Original title", source: "A", assetBaseURL: assets, opaqueState: Data([0, 255, 7]),
            capabilities: [.editSource, .editTitle, .importAttachments])
    }

    func load(documentID: String) async throws -> NotebookEditorDocument {
        loadCount += 1
        if suspendLoad { return await withCheckedContinuation { loadGate = $0 } }
        return current
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        creates.append(request)
        if suspendCreate { await withCheckedContinuation { createGate = $0 } }
        current = NotebookEditorDocument(documentID: request.reservedDocumentID ?? request.operationID.uuidString,
            projectionID: "created-block", revision: "created-v1", title: request.title, source: request.source,
            syntax: request.syntax, opaqueState: request.opaqueContext)
        return current
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        saves.append(changes)
        if suspendSave { await withCheckedContinuation { saveGate = $0 } }
        if let saveFailure { throw saveFailure }
        current = NotebookEditorDocument(documentID: basedOn.documentID, projectionID: basedOn.projectionID,
            revision: "saved-v2", title: changes.title ?? basedOn.title, source: changes.source ?? basedOn.source,
            syntax: basedOn.syntax, assetBaseURL: basedOn.assetBaseURL, opaqueState: basedOn.opaqueState,
            capabilities: basedOn.capabilities)
        return current
    }
}

@MainActor
private final class AuthorityRetirementPersistence: NotebookEditorRecoveryPersistence {
    var handoff: NotebookEditorRecoveryHandoff?
    func persistEditorRecovery(_ handoff: NotebookEditorRecoveryHandoff) async throws -> NotebookEditorRecoveryAcknowledgement {
        self.handoff = handoff
        return .init(handoffID: handoff.handoffID, operationID: handoff.commit.operationID,
            durableReceipt: Data([1, 2, 3]))
    }
}
