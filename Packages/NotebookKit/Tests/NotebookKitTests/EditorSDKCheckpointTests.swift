import AppKit
import XCTest
@testable import NotebookKit

/// Original AppKit editor/session. Storage is an explicit boundary fixture; these controls do not
/// claim AnyNativeManagedWorkspace, installed three-app, native Hanlin runtime or physical acceptance.
@MainActor
final class EditorSDKCheckpointTests: XCTestCase {
    private var windows: [NSWindow] = []

    override func tearDown() async throws {
        for window in windows {
            window.contentView = nil
            window.orderOut(nil)
            window.close()
        }
        windows.removeAll()
    }

    private func session(_ store: CheckpointStore) async throws -> NotebookEditorSession {
        _ = NSApplication.shared
        let value = NotebookEditorSession(storage: store)
        try await value.open(documentID: store.current.documentID)
        return value
    }

    private func append(_ text: String, to value: NotebookEditorSession) throws {
        try value.select(NSRange(location: (value.source as NSString).length, length: 0))
        try value.replaceSelection(with: text)
    }

    private func waitForLoad(_ store: CheckpointStore) async throws {
        for _ in 0..<1000 {
            if store.loadGate != nil { return }
            await Task.yield()
        }
        XCTFail("The owned original provider load did not reach its boundary")
        throw CheckpointBoundaryError.timeout
    }

    private func releaseLoad(_ store: CheckpointStore) throws {
        let gate = try XCTUnwrap(store.loadGate)
        store.loadGate = nil
        gate.resume(returning: store.current)
    }

    func testCompleteRichCheckpointRetainsExactOriginalContentBeforeRetirement() async throws {
        for syntax in [NoteSyntax.markdown, .asciidoc] {
            let embeddedID = UUID()
            let content = try NotebookEmbeddedContent(documentID: embeddedID, appID: "notebook",
                title: "טופס", fallbackSummary: "e\u{301}", payload: Data([0, 255, 3, 9, 10]))
            let raw = (syntax == .markdown
                ? "---\nunknown: [one, two]\n---\n| א | B |\n|---|---|\n| שָׁלוֹם | e\u{301} |\n![x](.assets/image.png)\n[PDF](.assets/document.pdf)\n"
                : "= כותרת\n:unknown-extension: e\u{301}\n\n|===\n|א|B\n|שָׁלוֹם|e\u{301}\n|===\nimage::.assets/image.png[]\nlink:.assets/document.pdf[PDF]\n")
                + NotebookEmbeddedContentFormat.documentMetadata(embeddedID, syntax: syntax) + "\n\n"
                + (try NotebookEmbeddedContentFormat.source(content, syntax: syntax)) + "\n"
            let store = CheckpointStore(source: raw, syntax: syntax)
            let outgoing = try await session(store)
            try append("תוספת 🧑🏽‍💻 e\u{301}", to: outgoing)
            outgoing.editor(outgoing.controller, commitTitle: "טיוטה e\u{301}")
            let wanted = outgoing.source
            let selected = NSRange(location: (wanted as NSString).length - 2, length: 2)
            try outgoing.select(selected)
            let checkpoint = try outgoing.prepareDraftCheckpoint()
            XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
            XCTAssertTrue(outgoing.controller.isReadOnly)
            XCTAssertEqual(Data(checkpoint.source.utf8), Data(wanted.utf8))
            XCTAssertEqual(checkpoint.selection, selected)
            let target = NotebookEditorSession(storage: store)
            var callbacks = 0
            target.onEvent = { _ in callbacks += 1 }
            let receipt = try await target.retainDraftCheckpoint(checkpoint, from: outgoing)
            XCTAssertEqual(Data(target.source.utf8), Data(wanted.utf8))
            XCTAssertEqual(Data(target.draftTitle.utf8), Data("טיוטה e\u{301}".utf8))
            XCTAssertEqual(target.controller.syntax, syntax)
            XCTAssertEqual(target.selectedRange, selected)
            XCTAssertEqual(target.document?.revision, "revision-e\u{301}")
            XCTAssertEqual(target.document?.opaqueState, store.current.opaqueState)
            XCTAssertEqual(target.document?.assetBaseURL, store.current.assetBaseURL)
            let scan = NotebookEmbeddedContentFormat.scan(target.source, syntax: syntax)
            XCTAssertEqual(scan.documentID, embeddedID)
            XCTAssertEqual(scan.blocks.first?.content, content)
            XCTAssertEqual(store.saves.count, 0)
            XCTAssertEqual(store.creates.count, 0)
            XCTAssertEqual(callbacks, 0, "Retention does not publish an edit or drive host autosave")
            XCTAssertTrue(target.controller.isReadOnly)
            XCTAssertFalse(outgoing.isEditingAuthorityRevoked)

            try outgoing.completeDraftCheckpointTransfer(checkpoint, retainedBy: target, receipt: receipt)
            XCTAssertTrue(outgoing.isEditingAuthorityRevoked)
            XCTAssertFalse(target.isDraftCheckpointFrozen)
            XCTAssertFalse(target.controller.isReadOnly)
            XCTAssertTrue(target.hasUnsavedChanges)
            XCTAssertFalse(target.editor(target.controller, mayWriteIn: store.assets),
                           "Asset authority is independently supplied by the target host")
            XCTAssertEqual(store.saves.count, 0)
            let saved = try await target.save()
            XCTAssertEqual(Data(saved.source.utf8), Data(wanted.utf8))
            XCTAssertEqual(saved.opaqueState, checkpoint.savedContext?.opaqueState)
            XCTAssertEqual(store.saves.count, 1, "Only explicit Save dispatches")
            let reopened = try await session(store)
            XCTAssertEqual(Data(reopened.source.utf8), Data(wanted.utf8))
            XCTAssertEqual(reopened.document?.documentID, outgoing.document?.documentID)
        }
    }

    func testCancelledTransferPreservesOriginalNativeUndoRedoAndSelection() async throws {
        let store = CheckpointStore(source: "A")
        let outgoing = try await session(store)
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 620, height: 360),
            styleMask: [.titled], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = outgoing.controller.scrollView
        windows.append(window)
        window.makeKeyAndOrderFront(nil)
        window.makeFirstResponder(outgoing.controller.textView)
        let manager = try XCTUnwrap(outgoing.controller.textView.undoManager)
        manager.groupsByEvent = false
        manager.beginUndoGrouping()
        try append("B", to: outgoing)
        manager.endUndoGrouping()
        XCTAssertTrue(manager.canUndo)
        let selected = outgoing.selectedRange
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let target = NotebookEditorSession(storage: store)
        let receipt = try await target.retainDraftCheckpoint(checkpoint, from: outgoing)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        try target.discardRetainedDraftCheckpoint(receipt)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertFalse(outgoing.controller.isReadOnly)
        XCTAssertEqual(outgoing.source, "AB")
        XCTAssertEqual(outgoing.selectedRange, selected)
        XCTAssertTrue(outgoing.controller.textView.undoManager === manager)
        manager.undo()
        XCTAssertEqual(outgoing.source, "A")
        manager.redo()
        XCTAssertEqual(outgoing.source, "AB")
        XCTAssertNil(target.document)
        XCTAssertNil(target.draft)
        XCTAssertEqual(store.saves.count, 0)
        XCTAssertEqual(store.creates.count, 0)
    }

    func testChangedProviderContextRefusesBeforeRetainingOrRetiring() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        try append(" local", to: outgoing)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let original = store.current
        let variants = [
            store.copy(revision: "advanced"),
            store.copy(documentID: "foreign-scope"),
            store.copy(projectionID: "another-block"),
            store.copy(title: "Title-é"),
            store.copy(source: "normalized é"),
            store.copy(opaqueState: Data([3, 2, 1])),
            store.copy(assetBaseURL: URL(fileURLWithPath: "/tmp/foreign-assets")),
            store.copy(capabilities: .readOnly),
            store.copy(syntax: .asciidoc),
        ]
        for changed in variants {
            store.current = changed
            let target = NotebookEditorSession(storage: store)
            do { _ = try await target.retainDraftCheckpoint(checkpoint, from: outgoing); XCTFail("Changed authority must refuse") }
            catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .incompatibleContext) }
            XCTAssertNil(target.document)
            XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
            XCTAssertEqual(Data(outgoing.source.utf8), Data(checkpoint.source.utf8))
            try outgoing.validateDraftCheckpoint(checkpoint)
        }
        store.current = original
        let target = NotebookEditorSession(storage: store)
        _ = try await target.retainDraftCheckpoint(checkpoint, from: outgoing)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testCanonicalUnicodeProviderIdentityIsComparedByteExactly() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let original = store.current
        store.current = store.copy(documentID: original.documentID.precomposedStringWithCanonicalMapping)
        XCTAssertEqual(store.current.documentID, original.documentID, "Swift equality folds canonical Unicode")
        XCTAssertNotEqual(Data(store.current.documentID.utf8), Data(original.documentID.utf8))
        let target = NotebookEditorSession(storage: store)
        do { _ = try await target.retainDraftCheckpoint(checkpoint, from: outgoing); XCTFail("Different identity bytes") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .incompatibleContext) }
        XCTAssertNil(target.document)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
    }

    func testNativeReloadSelectionAndConfigurationInvalidateCheckpointEvenAfterReturn() async throws {
        let store = CheckpointStore(source: "AB")
        let outgoing = try await session(store)
        var checkpoint = try outgoing.prepareDraftCheckpoint()
        _ = outgoing.controller.selectSourceRange(NSRange(location: 1, length: 0))
        _ = outgoing.controller.selectSourceRange(checkpoint.selection)
        XCTAssertThrowsError(try outgoing.validateDraftCheckpoint(checkpoint)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .staleCheckpoint)
        }
        try outgoing.cancelDraftCheckpoint(checkpoint)
        checkpoint = try outgoing.prepareDraftCheckpoint()
        outgoing.controller.load(text: checkpoint.source, folder: store.assets,
                                 title: checkpoint.title, meta: "", syntax: checkpoint.syntax)
        _ = outgoing.controller.selectSourceRange(checkpoint.selection)
        XCTAssertThrowsError(try outgoing.validateDraftCheckpoint(checkpoint)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .staleCheckpoint)
        }
        try outgoing.cancelDraftCheckpoint(checkpoint)
        checkpoint = try outgoing.prepareDraftCheckpoint()
        outgoing.configuration.isReadOnly = true
        outgoing.configuration.isReadOnly = false
        XCTAssertTrue(outgoing.controller.isReadOnly)
        XCTAssertThrowsError(try outgoing.validateDraftCheckpoint(checkpoint)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .staleCheckpoint)
        }
        XCTAssertEqual(store.saves.count, 0)
    }

    func testPreparedCheckpointFencesOriginalCommandsWritesAndCallbacks() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        try append(" dirty", to: outgoing)
        var callbacks = 0
        outgoing.onEvent = { _ in callbacks += 1 }
        outgoing.mayWriteAssets = { _ in XCTFail("No asset callback while frozen"); return true }
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        XCTAssertThrowsError(try outgoing.replaceSelection(with: "wrong")) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .inProgress)
        }
        XCTAssertThrowsError(try outgoing.select(NSRange(location: 0, length: 0)))
        XCTAssertThrowsError(try outgoing.cancelEditing())
        XCTAssertThrowsError(try outgoing.beginDraft(.init(documentID: "new", title: "new")))
        do { _ = try await outgoing.save(); XCTFail("No Save") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .inProgress) }
        do { try await outgoing.open(documentID: "other", discardingUnsavedChanges: true); XCTFail("No replacement") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .inProgress) }
        outgoing.perform(.bold)
        outgoing.editorShowReminder(outgoing.controller)
        XCTAssertFalse(outgoing.editor(outgoing.controller, mayWriteIn: store.assets))
        XCTAssertFalse(outgoing.activateEmbeddedContent(.init(documentID: store.current.documentID,
            projectionID: store.current.projectionID, instanceID: "instance", title: "Open")))
        XCTAssertFalse(outgoing.canSave)
        XCTAssertEqual(outgoing.source, checkpoint.source)
        XCTAssertEqual(callbacks, 0)
        XCTAssertEqual(store.loads, 1)
        XCTAssertEqual(store.saves.count, 0)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        XCTAssertTrue(outgoing.canSave)
    }

    func testUnknownSaveAndCreationRetainTheirOriginalOperationsAndRefuseTransfer() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        try append(" dirty", to: outgoing)
        store.failMutation = true
        do { _ = try await outgoing.save(); XCTFail("Expected unknown") } catch {}
        let operation = try XCTUnwrap(outgoing.pendingSaveOperationID)
        XCTAssertThrowsError(try outgoing.prepareDraftCheckpoint()) {
            XCTAssertEqual($0 as? NotebookEditorError, .unresolvedSave)
        }
        XCTAssertEqual(outgoing.pendingSaveOperationID, operation)
        XCTAssertEqual(store.saves.count, 1)
        let unsaved = NotebookEditorSession(storage: store)
        let reservation = UUID()
        try unsaved.beginDraft(.init(documentID: "reserved", operationID: reservation, title: "Draft", source: "Text"))
        do { _ = try await unsaved.save(); XCTFail("Expected unknown") } catch {}
        XCTAssertThrowsError(try unsaved.prepareDraftCheckpoint()) {
            XCTAssertEqual($0 as? NotebookEditorError, .unresolvedCreation)
        }
        XCTAssertEqual(unsaved.pendingCreateRequest?.operationID, reservation)
        XCTAssertTrue(unsaved.hasUnacknowledgedCreation)
        XCTAssertEqual(store.creates.count, 1)
    }

    func testOriginalMarkedInputAndExternalRendererCannotBeAssumedDrained() async throws {
        let store = CheckpointStore(source: "text")
        let outgoing = try await session(store)
        outgoing.controller.textView.setMarkedText("draft", selectedRange: NSRange(location: 5, length: 0),
            replacementRange: NSRange(location: 0, length: 0))
        XCTAssertTrue(outgoing.controller.hasMarkedText)
        XCTAssertThrowsError(try outgoing.prepareDraftCheckpoint()) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .unavailable)
        }
        outgoing.controller.textView.unmarkText()
        XCTAssertFalse(outgoing.controller.hasMarkedText)
        let reference = NotebookEditorEmbeddedContentReference(documentID: store.current.documentID,
            projectionID: store.current.projectionID, instanceID: "original-instance", title: "Open")
        XCTAssertTrue(outgoing.activateEmbeddedContent(reference))
        XCTAssertThrowsError(try outgoing.prepareDraftCheckpoint()) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .unavailable)
        }
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertNil(outgoing.preparedDraftCheckpoint)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testSourceRevocationDuringTargetLoadRetainsOutgoingDraftAndEmptyTarget() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        try append(" local", to: outgoing)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        store.suspendLoad = true
        let target = NotebookEditorSession(storage: store)
        let retaining = Task { try await target.retainDraftCheckpoint(checkpoint, from: outgoing) }
        try await waitForLoad(store)
        outgoing.revokeEditingAuthority()
        try releaseLoad(store)
        do { _ = try await retaining.value; XCTFail("Revoked source") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertNil(target.document)
        XCTAssertEqual(outgoing.source, checkpoint.source)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        XCTAssertTrue(outgoing.controller.isReadOnly)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testTargetRevocationDuringLoadCannotPublishTheCheckpoint() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        store.suspendLoad = true
        let target = NotebookEditorSession(storage: store)
        let retaining = Task { try await target.retainDraftCheckpoint(checkpoint, from: outgoing) }
        try await waitForLoad(store)
        target.revokeEditingAuthority()
        try releaseLoad(store)
        do { _ = try await retaining.value; XCTFail("Revoked target") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .editingAuthorityRevoked) }
        XCTAssertNil(target.document)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        try outgoing.validateDraftCheckpoint(checkpoint)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testCancelledTargetLoadReleasesOnlyItsReservationAndKeepsOriginalCapture() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        store.suspendLoad = true
        let target = NotebookEditorSession(storage: store)
        let retaining = Task { try await target.retainDraftCheckpoint(checkpoint, from: outgoing) }
        try await waitForLoad(store)
        retaining.cancel()
        try releaseLoad(store)
        do { _ = try await retaining.value; XCTFail("Cancelled target") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertNil(target.document)
        try outgoing.validateDraftCheckpoint(checkpoint)
        store.suspendLoad = false
        let retry = NotebookEditorSession(storage: store)
        _ = try await retry.retainDraftCheckpoint(checkpoint, from: outgoing)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testSourceCancellationDuringLoadDoesNotReplaceItsLaterEdit() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        store.suspendLoad = true
        let target = NotebookEditorSession(storage: store)
        let retaining = Task { try await target.retainDraftCheckpoint(checkpoint, from: outgoing) }
        try await waitForLoad(store)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        try append(" newer", to: outgoing)
        let latest = outgoing.source
        try releaseLoad(store)
        do { _ = try await retaining.value; XCTFail("Cancelled source") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .invalidCheckpoint) }
        XCTAssertEqual(outgoing.source, latest)
        XCTAssertFalse(outgoing.controller.isReadOnly)
        XCTAssertNil(target.document)
    }

    func testOnlyOneOriginalTargetMayRetainEachCapture() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        store.suspendLoad = true
        let first = NotebookEditorSession(storage: store)
        let retaining = Task { try await first.retainDraftCheckpoint(checkpoint, from: outgoing) }
        try await waitForLoad(store)
        let competing = NotebookEditorSession(storage: store)
        do { _ = try await competing.retainDraftCheckpoint(checkpoint, from: outgoing); XCTFail("Second target") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .inProgress) }
        XCTAssertEqual(store.loads, 2)
        try releaseLoad(store)
        let receipt = try await retaining.value
        XCTAssertThrowsError(try outgoing.completeDraftCheckpointTransfer(checkpoint,
            retainedBy: competing, receipt: receipt)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .invalidRetention)
        }
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        try first.discardRetainedDraftCheckpoint(receipt)
        store.suspendLoad = false
        _ = try await competing.retainDraftCheckpoint(checkpoint, from: outgoing)
        XCTAssertEqual(store.saves.count, 0)
    }

    func testChangedRetainedTargetInvalidatesReceiptWithoutRetiringSource() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        try append("local", to: outgoing)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let target = NotebookEditorSession(storage: store)
        let receipt = try await target.retainDraftCheckpoint(checkpoint, from: outgoing)
        target.controller.load(text: checkpoint.source, folder: store.assets,
            title: checkpoint.title, meta: "", syntax: checkpoint.syntax)
        _ = target.controller.selectSourceRange(checkpoint.selection)
        XCTAssertThrowsError(try outgoing.completeDraftCheckpointTransfer(checkpoint,
            retainedBy: target, receipt: receipt)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .invalidRetention)
        }
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertEqual(outgoing.source, checkpoint.source)
        XCTAssertThrowsError(try target.discardRetainedDraftCheckpoint(receipt),
                             "A stale receipt cannot discard a possibly newer target draft")
    }

    func testUnsavedReservationMovesWithoutCreatingUntilExplicitFirstSave() async throws {
        _ = NSApplication.shared
        let store = CheckpointStore()
        let outgoing = NotebookEditorSession(storage: store)
        let operation = UUID()
        let original = NotebookEditorDraft(documentID: "reserved", projectionID: "presentation",
            operationID: operation, title: "ראשון", source: "A", syntax: .asciidoc,
            opaqueContext: Data([2, 255, 3]))
        try outgoing.beginDraft(original)
        try append("B", to: outgoing)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let foreign = NotebookEditorSession(storage: CheckpointStore())
        do { _ = try await foreign.retainDraftCheckpoint(checkpoint, from: outgoing); XCTFail("Foreign reservation") }
        catch { XCTAssertEqual(error as? NotebookEditorCheckpointError, .incompatibleContext) }
        let target = NotebookEditorSession(storage: store)
        let receipt = try await target.retainDraftCheckpoint(checkpoint, from: outgoing)
        XCTAssertEqual(store.loads, 0)
        XCTAssertEqual(store.creates.count, 0)
        XCTAssertNil(target.document)
        XCTAssertEqual(target.draft?.operationID, operation)
        XCTAssertEqual(target.draft?.opaqueContext, original.opaqueContext)
        try outgoing.completeDraftCheckpointTransfer(checkpoint, retainedBy: target, receipt: receipt)
        _ = try await target.save()
        XCTAssertEqual(store.creates.map(\.operationID), [operation])
        XCTAssertEqual(store.creates.first?.source, "AB")
        XCTAssertEqual(store.creates.first?.reservedDocumentID, "reserved")
        XCTAssertEqual(store.creates.first?.opaqueContext, original.opaqueContext)
    }

    func testForeignSessionAndReadOnlyTargetCannotConsumeCheckpoint() async throws {
        let store = CheckpointStore()
        let outgoing = try await session(store)
        let identical = try await session(store)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        XCTAssertThrowsError(try identical.validateDraftCheckpoint(checkpoint)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .invalidCheckpoint)
        }
        let readOnly = NotebookEditorSession(storage: store, configuration: .init(isReadOnly: true))
        let loads = store.loads
        do { _ = try await readOnly.retainDraftCheckpoint(checkpoint, from: outgoing); XCTFail("Read-only target") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .readOnly) }
        XCTAssertEqual(store.loads, loads)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
    }
}

private extension NotebookEditorDraftCheckpoint {
    var savedContext: NotebookEditorDocument? {
        if case let .saved(document) = context { return document }
        return nil
    }
}

private enum CheckpointBoundaryError: Error { case unavailable, timeout }

@MainActor
private final class CheckpointStore: NotebookEditorStorage {
    let assets = URL(fileURLWithPath: "/tmp/notebook-checkpoint-original-assets")
    var current: NotebookEditorDocument
    var loads = 0
    var saves: [NotebookEditorChanges] = []
    var creates: [NotebookEditorCreateRequest] = []
    var suspendLoad = false
    var loadGate: CheckedContinuation<NotebookEditorDocument, Never>?
    var failMutation = false

    init(source: String = "Original e\u{301}", syntax: NoteSyntax = .markdown) {
        current = .init(documentID: "account/space/logical-e\u{301}", projectionID: "block-e\u{301}",
            revision: "revision-e\u{301}", title: "Title-e\u{301}", source: source, syntax: syntax,
            assetBaseURL: URL(fileURLWithPath: "/tmp/notebook-checkpoint-original-assets"),
            opaqueState: Data([0, 255, 4, 3, 128, 17]),
            capabilities: [.editSource, .editTitle, .importAttachments])
    }

    func copy(documentID: String? = nil, projectionID: String? = nil, revision: String? = nil,
              title: String? = nil, source: String? = nil, opaqueState: Data? = nil,
              assetBaseURL: URL? = nil, capabilities: NotebookEditorCapabilities? = nil,
              syntax: NoteSyntax? = nil) -> NotebookEditorDocument {
        .init(documentID: documentID ?? current.documentID, projectionID: projectionID ?? current.projectionID,
            revision: revision ?? current.revision, title: title ?? current.title, source: source ?? current.source,
            syntax: syntax ?? current.syntax, assetBaseURL: assetBaseURL ?? current.assetBaseURL,
            opaqueState: opaqueState ?? current.opaqueState, capabilities: capabilities ?? current.capabilities)
    }

    func load(documentID: String) async throws -> NotebookEditorDocument {
        loads += 1
        if suspendLoad { return await withCheckedContinuation { loadGate = $0 } }
        return current
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        creates.append(request)
        if failMutation { throw CheckpointBoundaryError.unavailable }
        current = .init(documentID: request.reservedDocumentID ?? "created", projectionID: "created-block",
            revision: "created-v1", title: request.title, source: request.source,
            syntax: request.syntax, opaqueState: request.opaqueContext)
        return current
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        saves.append(changes)
        if failMutation { throw CheckpointBoundaryError.unavailable }
        current = copy(revision: "saved-v2", title: changes.title ?? basedOn.title,
                       source: changes.source ?? basedOn.source)
        return current
    }
}
