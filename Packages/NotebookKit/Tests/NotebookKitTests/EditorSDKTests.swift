import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

@MainActor
final class EditorSDKTests: XCTestCase {
    private func fixture(source: String = "שלום\nHello", syntax: NoteSyntax = .markdown,
                         title: String = "מסמך",
                         capabilities: NotebookEditorCapabilities = .textEditing) -> NotebookEditorDocument {
        NotebookEditorDocument(documentID: "logical-document-7", projectionID: "block-42", revision: "v1",
            title: title, source: source, syntax: syntax,
            opaqueState: Data([0, 1, 255, 123, 9]), capabilities: capabilities)
    }
    private func session(_ store: EditorSDKStore) async throws -> NotebookEditorSession {
        _ = NSApplication.shared
        let session = NotebookEditorSession(storage: store)
        try await session.open(documentID: store.current.documentID)
        return session
    }
    private func append(_ string: String, to session: NotebookEditorSession) throws {
        try session.select(NSRange(location: (session.source as NSString).length, length: 0))
        try session.replaceSelection(with: string)
    }

    func testNativeProjectionPreservesOpaqueDataAndUnknownSource() async throws {
        let raw = "---\nunknown: {x: [1, 2]}\n---\n# שלום\n\n~~~vendor-widget\n{\"unsupported\":true}\n~~~\n"
        let store = EditorSDKStore(fixture(source: raw))
        let session = try await session(store)
        XCTAssertEqual(session.controller.text, raw)
        try append("עוד", to: session)
        let saved = try await session.save()
        XCTAssertEqual(saved.source, raw + "עוד")
        XCTAssertEqual(store.baselines.first?.opaqueState, Data([0, 1, 255, 123, 9]))
        XCTAssertEqual(store.baselines.first?.projectionID, "block-42")
        XCTAssertEqual(saved.documentID, "logical-document-7")
        XCTAssertFalse(session.hasUnsavedChanges)
    }

    func testAsciiDocDoesNotConvertOrNormalizeUnknownAttributes() async throws {
        let raw = "= Title\n:custom-extension: value\n\nשלום *מודגש*\n\nimage::file.png[]\n"
        let store = EditorSDKStore(fixture(source: raw, syntax: .asciidoc))
        let session = try await session(store)
        XCTAssertEqual(session.controller.syntax, .asciidoc)
        try append("\nEnglish", to: session)
        _ = try await session.save()
        XCTAssertEqual(store.current.source, raw + "\nEnglish")
        XCTAssertEqual(store.current.syntax, .asciidoc)
    }

    func testTypingDuringSaveKeepsNewerDraftAndUpdatesRevision() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let session = try await session(store)
        try append("B", to: session)
        store.suspendsSaves = true
        let saving = Task { try await session.save() }
        await waitForSave(store)
        try append("C", to: session)
        store.saveGate?.resume()
        store.saveGate = nil
        _ = try await saving.value
        XCTAssertEqual(session.source, "ABC")
        XCTAssertEqual(session.document?.source, "AB")
        XCTAssertEqual(session.document?.revision, "v2")
        XCTAssertTrue(session.hasUnsavedChanges)
        store.suspendsSaves = false
        _ = try await session.save()
        XCTAssertEqual(store.current.source, "ABC")
        XCTAssertEqual(store.baselines.last?.revision, "v2")
        XCTAssertNotEqual(store.requests.first?.operationID, store.requests.last?.operationID)
        XCTAssertFalse(session.hasUnsavedChanges)
    }

    func testLostAcknowledgementRetriesIdenticalOperationAndBlocksDiscard() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let session = try await session(store)
        try append("B", to: session)
        store.losesNextAcknowledgement = true
        do { _ = try await session.save(); XCTFail("Expected lost ACK") } catch {}
        XCTAssertTrue(session.hasUnacknowledgedSave)
        XCTAssertThrowsError(try session.cancelEditing()) { XCTAssertEqual($0 as? NotebookEditorError, .unresolvedSave) }
        do { try await session.open(documentID: "other", discardingUnsavedChanges: true); XCTFail("Must reconcile") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .unresolvedSave) }
        _ = try await session.save()
        XCTAssertEqual(store.requests.count, 2)
        XCTAssertEqual(store.requests[0].operationID, store.requests[1].operationID)
        XCTAssertEqual(store.baselines[0], store.baselines[1])
        XCTAssertEqual(store.writeCount, 1)
        XCTAssertEqual(session.source, "AB")
        XCTAssertFalse(session.hasUnacknowledgedSave)
    }

    func testFailedReplacementLoadRetainsUnsavedDraft() async throws {
        let store = EditorSDKStore(fixture())
        let session = try await session(store)
        try append(" draft", to: session)
        let before = session.source
        store.loadError = NotebookEditorStorageError.notFound
        do { try await session.open(documentID: "missing", discardingUnsavedChanges: true); XCTFail("Missing") } catch {}
        XCTAssertEqual(session.source, before)
        XCTAssertEqual(session.document?.documentID, "logical-document-7")
        XCTAssertTrue(session.hasUnsavedChanges)
        XCTAssertFalse(session.isBusy)
        XCTAssertFalse(session.controller.isReadOnly)
    }

    func testCancelledLoadRetainsCurrentDocument() async throws {
        let store = EditorSDKStore(fixture())
        let session = try await session(store)
        let before = session.source
        store.suspendsLoads = true
        let opening = Task { try await session.open(documentID: "other") }
        for _ in 0..<1000 {
            if store.loadGate != nil { break }
            await Task.yield()
        }
        XCTAssertNotNil(store.loadGate)
        opening.cancel()
        store.loadGate?.resume(returning: NotebookEditorDocument(documentID: "other", revision: "x",
            title: "Other", source: "Wrong"))
        store.loadGate = nil
        do { try await opening.value; XCTFail("Cancelled load") } catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertEqual(session.source, before)
        XCTAssertEqual(session.document?.documentID, "logical-document-7")
    }

    func testDirtySwitchAndBusyLifecycleAreRejected() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let session = try await session(store)
        try append("B", to: session)
        do { try await session.open(documentID: "other"); XCTFail("Unsaved") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .unsavedChanges) }
        XCTAssertEqual(store.loadCount, 1)
        store.suspendsSaves = true
        let saving = Task { try await session.save() }
        await waitForSave(store)
        XCTAssertThrowsError(try session.cancelEditing()) { XCTAssertEqual($0 as? NotebookEditorError, .busy) }
        do { _ = try await session.save(); XCTFail("Parallel save") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .busy) }
        store.saveGate?.resume()
        store.saveGate = nil
        _ = try await saving.value
        XCTAssertEqual(store.requests.count, 1)
    }

    func testConflictRefusalPreservesDraftAndPermitsExplicitReload() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let session = try await session(store)
        try append("B", to: session)
        store.saveError = NotebookEditorStorageError.conflict(currentRevision: "v9")
        do { _ = try await session.save(); XCTFail("Conflict") } catch {}
        XCTAssertEqual(session.source, "AB")
        XCTAssertTrue(session.hasUnsavedChanges)
        XCTAssertFalse(session.hasUnacknowledgedSave)
        try await session.open(documentID: "logical-document-7", discardingUnsavedChanges: true)
        XCTAssertEqual(session.source, "A")
    }

    func testReadOnlyAndRestrictedCommandsAreEnforcedByOriginalEditor() async throws {
        let readOnlyStore = EditorSDKStore(fixture(source: "text", capabilities: .readOnly))
        let readOnly = try await session(readOnlyStore)
        XCTAssertTrue(readOnly.controller.isReadOnly)
        XCTAssertFalse(readOnly.controller.textView.isEditable)
        XCTAssertFalse(readOnly.controller.textView.titleField.isEditable)
        XCTAssertThrowsError(try readOnly.replaceSelection(with: "bad"))
        readOnly.controller.perform(.bold)
        XCTAssertEqual(readOnly.source, "text")

        let store = EditorSDKStore(fixture(source: "text"))
        let editor = try await session(store)
        editor.configuration.supportedCommands = [.italic]
        try editor.select(NSRange(location: 0, length: 4))
        editor.controller.perform(.bold)
        XCTAssertEqual(editor.source, "text")
        editor.controller.perform(.italic)
        XCTAssertEqual(editor.source, "_text_")
    }

    func testSelectionEventsAndCancellationKeepSourceCoordinates() async throws {
        let store = EditorSDKStore(fixture(source: "שלום 😀 English"))
        let session = try await session(store)
        var selections: [NSRange] = []
        var cancelled = false
        session.onEvent = {
            if case .selectionChanged(let range) = $0 { selections.append(range) }
            if case .cancelled = $0 { cancelled = true }
        }
        let range = (session.source as NSString).range(of: "English")
        try session.select(range)
        XCTAssertEqual(selections.last, range)
        XCTAssertThrowsError(try session.select(NSRange(location: NSNotFound, length: 2)))
        XCTAssertThrowsError(try session.select(NSRange(location: 0, length: Int.max)))
        try session.replaceSelection(with: "עברית")
        try session.cancelEditing()
        XCTAssertEqual(session.source, store.current.source)
        XCTAssertTrue(cancelled)
        XCTAssertFalse(session.hasUnsavedChanges)
    }

    func testNativeSwiftUIHostAndEmbeddedContentIdentity() async throws {
        let store = EditorSDKStore(fixture())
        let session = try await session(store)
        let host = NSHostingView(rootView: NotebookEditorView(session: session))
        host.frame = NSRect(x: 0, y: 0, width: 700, height: 500)
        host.layoutSubtreeIfNeeded()
        XCTAssertEqual(session.controller.text, store.current.source)
        var activated: NotebookEditorEmbeddedContentReference?
        session.onEvent = { if case .embeddedContentRequested(let reference) = $0 { activated = reference } }
        let reference = NotebookEditorEmbeddedContentReference(documentID: "logical-document-7",
            projectionID: "block-42", instanceID: "hanlin-instance-1", title: "Counter")
        XCTAssertTrue(session.activateEmbeddedContent(reference))
        XCTAssertEqual(activated, reference)
        XCTAssertFalse(session.activateEmbeddedContent(.init(documentID: "other", projectionID: "block-42",
            instanceID: "hanlin-instance-1", title: "Other")))
        XCTAssertEqual(session.source, store.current.source)
        let mount = NSHostingView(rootView: NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { Text($0.instanceID) })
        mount.frame = NSRect(x: 0, y: 0, width: 300, height: 120)
        mount.layoutSubtreeIfNeeded()
    }

    func testCreateUsesProviderIdentityAndReadOnlyCreationIsRefused() async throws {
        _ = NSApplication.shared
        let store = EditorSDKStore(fixture())
        let editor = NotebookEditorSession(storage: store)
        let request = NotebookEditorCreateRequest(title: "חדש", source: "תוכן", syntax: .asciidoc,
            opaqueContext: Data([7, 8, 9]))
        try await editor.create(request)
        XCTAssertEqual(editor.document?.documentID, request.operationID.uuidString)
        XCTAssertEqual(editor.source, "תוכן")
        XCTAssertEqual(editor.document?.opaqueState, request.opaqueContext)
        XCTAssertEqual(editor.controller.syntax, .asciidoc)
        editor.configuration.isReadOnly = true
        do { try await editor.create(.init(title: "Forbidden")); XCTFail("Read-only create") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .readOnly) }
        XCTAssertEqual(editor.document?.documentID, request.operationID.uuidString)
    }

    func testInvalidAcknowledgementCannotReplaceDocumentIdentity() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let editor = try await session(store)
        try append("B", to: editor)
        store.corruptsNextReply = true
        do { _ = try await editor.save(); XCTFail("Invalid ACK") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .invalidStorageResponse) }
        XCTAssertEqual(editor.source, "AB")
        XCTAssertEqual(editor.document?.revision, "v1")
        XCTAssertEqual(editor.document?.projectionID, "block-42")
        XCTAssertTrue(editor.hasUnacknowledgedSave)
        _ = try await editor.save()
        XCTAssertEqual(editor.document?.revision, "v2")
        XCTAssertEqual(store.writeCount, 1)
        XCTAssertEqual(store.requests[0].operationID, store.requests[1].operationID)
    }

    func testRevokedAssetBaseClearsRelativeResolutionWithoutLosingEdits() async throws {
        let base = fixture(source: "A")
        let store = EditorSDKStore(NotebookEditorDocument(documentID: base.documentID,
            projectionID: base.projectionID, revision: base.revision, title: base.title,
            source: base.source, assetBaseURL: URL(fileURLWithPath: "/tmp/provider-assets"),
            opaqueState: base.opaqueState))
        let editor = try await session(store)
        XCTAssertNotNil(editor.controller.folder)
        store.revokesAssetBase = true
        try append("B", to: editor)
        _ = try await editor.save()
        XCTAssertNil(editor.document?.assetBaseURL)
        XCTAssertNil(editor.controller.folder)
        XCTAssertEqual(editor.source, "AB")
        XCTAssertFalse(editor.hasUnsavedChanges)
    }

    func testCanonicalUnicodeEditsAndAcknowledgementsRemainByteExact() async throws {
        let composed = "\u{00e9}", decomposed = "e\u{0301}"
        XCTAssertEqual(composed, decomposed, "This regression requires canonically equal Swift Strings")
        XCTAssertNotEqual(Array(composed.utf8), Array(decomposed.utf8))
        let store = EditorSDKStore(fixture(source: composed, title: composed))
        let editor = try await session(store)
        try editor.select(NSRange(location: 0, length: (editor.source as NSString).length))
        try editor.replaceSelection(with: decomposed)
        // Match the native title control's state when its commit callback is delivered.
        editor.controller.textView.titleField.stringValue = decomposed
        editor.editor(editor.controller, commitTitle: decomposed)
        XCTAssertEqual(Array(editor.source.utf8), Array(decomposed.utf8))
        XCTAssertEqual(Array(editor.draftTitle.utf8), Array(decomposed.utf8))
        XCTAssertTrue(editor.hasUnsavedChanges, "Equivalent Unicode is still a byte-changing source/title edit")

        store.suspendsSaves = true
        store.normalizesNextReply = true
        let saving = Task { try await editor.save() }
        await waitForSave(store)
        // A newer canonically equal draft must survive an older in-flight save.
        try editor.select(NSRange(location: 0, length: (editor.source as NSString).length))
        try editor.replaceSelection(with: composed)
        editor.controller.textView.titleField.stringValue = composed
        editor.editor(editor.controller, commitTitle: composed)
        store.saveGate?.resume()
        store.saveGate = nil
        do { _ = try await saving.value; XCTFail("Normalized ACK confirmed different source/title bytes") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .invalidStorageResponse) }
        XCTAssertTrue(editor.hasUnacknowledgedSave)
        XCTAssertEqual(editor.document?.revision, "v1")
        XCTAssertEqual(Array(try XCTUnwrap(store.requests.first?.source).utf8), Array(decomposed.utf8))
        XCTAssertEqual(Array(try XCTUnwrap(store.requests.first?.title).utf8), Array(decomposed.utf8))

        store.suspendsSaves = false
        let saved = try await editor.save() // Same operation recovers the original exact receipt.
        XCTAssertEqual(Array(saved.source.utf8), Array(decomposed.utf8))
        XCTAssertEqual(Array(saved.title.utf8), Array(decomposed.utf8))
        XCTAssertEqual(Array(editor.source.utf8), Array(composed.utf8))
        XCTAssertEqual(Array(editor.draftTitle.utf8), Array(composed.utf8))
        XCTAssertTrue(editor.hasUnsavedChanges, "The newer equivalent draft must still be saved")
        XCTAssertEqual(store.requests[0].operationID, store.requests[1].operationID)
        XCTAssertEqual(store.writeCount, 1)
        _ = try await editor.save()
        XCTAssertEqual(Array(store.current.source.utf8), Array(composed.utf8))
        XCTAssertEqual(Array(store.current.title.utf8), Array(composed.utf8))
        XCTAssertEqual(store.writeCount, 2)
        XCTAssertFalse(editor.hasUnsavedChanges)
    }

    func testOpaqueUnicodeIdentityAndEmbeddedActivationUseExactBytes() async throws {
        let composed = "\u{00e9}", decomposed = "e\u{0301}"
        let documentID = "doc-" + composed, projectionID = "block-" + composed
        let original = NotebookEditorDocument(documentID: documentID, projectionID: projectionID,
            revision: "revision-" + composed, title: "Title", source: "A")
        let store = EditorSDKStore(original), editor = try await session(store)
        do { try await editor.open(documentID: "doc-" + decomposed); XCTFail("Accepted normalized load identity") }
        catch { XCTAssertEqual(error as? NotebookEditorError, .invalidStorageResponse) }
        XCTAssertEqual(Array(try XCTUnwrap(editor.document?.documentID).utf8), Array(documentID.utf8))

        let reference = NotebookEditorEmbeddedContentReference(documentID: documentID,
            projectionID: projectionID, instanceID: "instance-" + composed, title: "Original")
        XCTAssertTrue(editor.activateEmbeddedContent(reference))
        XCTAssertFalse(editor.activateEmbeddedContent(.init(documentID: "doc-" + decomposed,
            projectionID: projectionID, instanceID: reference.instanceID, title: "Other identity")))
        XCTAssertFalse(editor.activateEmbeddedContent(.init(documentID: documentID,
            projectionID: "block-" + decomposed, instanceID: reference.instanceID, title: "Other projection")))
        let otherInstance = NotebookEditorEmbeddedContentReference(documentID: documentID,
            projectionID: projectionID, instanceID: "instance-" + decomposed, title: "Original")
        XCTAssertNotEqual(reference, otherInstance)
        XCTAssertEqual(Set([reference, otherInstance]).count, 2, "A different instance needs its own explicit activation")

        for normalizesDocument in [true, false] {
            try append("B", to: editor)
            store.nextReplyOverride = NotebookEditorDocument(
                documentID: normalizesDocument ? "doc-" + decomposed : documentID,
                projectionID: normalizesDocument ? projectionID : "block-" + decomposed,
                revision: "next-revision", title: "Title", source: editor.source)
            do { _ = try await editor.save(); XCTFail("Accepted a different byte identity") }
            catch { XCTAssertEqual(error as? NotebookEditorError, .invalidStorageResponse) }
            XCTAssertTrue(editor.hasUnacknowledgedSave)
            _ = try await editor.save() // The original operation returns its proper authored identity.
            XCTAssertFalse(editor.hasUnacknowledgedSave)
        }

        let revisionStore = EditorSDKStore(original), revisionEditor = try await session(revisionStore)
        revisionStore.nextRevision = "revision-" + decomposed
        try append("B", to: revisionEditor)
        let saved = try await revisionEditor.save()
        XCTAssertEqual(Array(saved.revision.utf8), Array(("revision-" + decomposed).utf8))
        XCTAssertFalse(revisionEditor.hasUnsavedChanges, "An opaque changed revision is compared by bytes")
    }

    func testCommittedAdvancedResolutionKeepsDraftUntilExplicitHostChoice() async throws {
        let store = EditorSDKStore(fixture(source: "A"))
        let editor = try await session(store)
        try append("B", to: editor)
        store.suspendsSaves = true
        store.losesNextAcknowledgement = true
        let saving = Task { try await editor.save() }
        await waitForSave(store)
        let operation = try XCTUnwrap(editor.pendingSaveOperationID)
        let baseline = try XCTUnwrap(editor.document)
        let current = NotebookEditorDocument(documentID: baseline.documentID, projectionID: baseline.projectionID,
            revision: "native-current-9", title: "Current native title", source: "Other writer",
            opaqueState: Data([9, 8, 7]), capabilities: baseline.capabilities)
        XCTAssertThrowsError(try editor.resolveCommittedSave(operationID: operation, currentDocument: current)) {
            XCTAssertEqual($0 as? NotebookEditorError, .busy)
        }
        store.saveGate?.resume()
        store.saveGate = nil
        do { _ = try await saving.value; XCTFail("Expected original lost ACK") } catch {}
        store.suspendsSaves = false
        try append("C", to: editor)
        let selection = editor.selectedRange
        XCTAssertThrowsError(try editor.resolveCommittedSave(operationID: UUID(), currentDocument: current)) {
            XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
        }
        let foreign = NotebookEditorDocument(documentID: baseline.documentID, projectionID: "another-block",
            revision: current.revision, title: current.title, source: current.source)
        XCTAssertThrowsError(try editor.resolveCommittedSave(operationID: operation, currentDocument: foreign)) {
            XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
        }
        XCTAssertEqual(editor.pendingSaveOperationID, operation)
        var resolutions: [(UUID, NotebookEditorCommittedDraftPolicy, Bool)] = []
        editor.onEvent = {
            if case let .committedSaveResolved(_, _, id, _, policy, dirty) = $0 {
                resolutions.append((id, policy, dirty))
            }
        }
        // Host proof: original authored receipt plus a separately read current snapshot.
        try editor.resolveCommittedSave(operationID: operation, currentDocument: current)
        XCTAssertNil(editor.pendingSaveOperationID)
        XCTAssertFalse(editor.hasUnacknowledgedSave)
        XCTAssertEqual(editor.document?.revision, current.revision)
        XCTAssertEqual(editor.document?.opaqueState, current.opaqueState)
        XCTAssertEqual(editor.source, "ABC")
        XCTAssertEqual(editor.selectedRange, selection)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(store.writeCount, 1, "Resolution must never write or auto-rebase")
        XCTAssertEqual(resolutions.first?.0, operation)
        XCTAssertEqual(resolutions.first?.1, .keepLocalDraft)
        XCTAssertEqual(resolutions.first?.2, true)
        store.current = current
        _ = try await editor.save() // Only this later action starts a new CAS/operation.
        XCTAssertEqual(store.baselines.last?.revision, current.revision)
        XCTAssertNotEqual(store.requests.last?.operationID, operation)
        XCTAssertEqual(store.writeCount, 2)
        XCTAssertFalse(editor.hasUnsavedChanges)

        try append("D", to: editor)
        store.losesNextAcknowledgement = true
        do { _ = try await editor.save(); XCTFail("Expected another lost ACK") } catch {}
        let secondOperation = try XCTUnwrap(editor.pendingSaveOperationID)
        try append("E", to: editor)
        let later = NotebookEditorDocument(documentID: baseline.documentID, projectionID: baseline.projectionID,
            revision: "native-current-20", title: "Adopted native title", source: "Adopted native body",
            opaqueState: Data([20]))
        try editor.resolveCommittedSave(operationID: secondOperation, currentDocument: later, draftPolicy: .adoptCurrent)
        XCTAssertEqual(editor.source, later.source)
        XCTAssertEqual(editor.draftTitle, later.title)
        XCTAssertFalse(editor.hasUnsavedChanges)
        XCTAssertNil(editor.pendingSaveOperationID)
        XCTAssertEqual(store.writeCount, 3)
        XCTAssertEqual(resolutions.last?.1, .adoptCurrent)
        XCTAssertEqual(resolutions.last?.2, false)
    }

    private func waitForSave(_ store: EditorSDKStore) async {
        for _ in 0..<1000 {
            if store.saveGate != nil { return }
            await Task.yield()
        }
        XCTFail("Save did not enter provider")
    }
}

@MainActor
private final class EditorSDKStore: NotebookEditorStorage {
    var current: NotebookEditorDocument
    var requests: [NotebookEditorChanges] = []
    var baselines: [NotebookEditorDocument] = []
    var loadCount = 0
    var writeCount = 0
    var loadError: Error?
    var saveError: Error?
    var suspendsSaves = false
    var suspendsLoads = false
    var losesNextAcknowledgement = false
    var corruptsNextReply = false
    var normalizesNextReply = false
    var nextReplyOverride: NotebookEditorDocument?
    var nextRevision: String?
    var revokesAssetBase = false
    var saveGate: CheckedContinuation<Void, Never>?
    var loadGate: CheckedContinuation<NotebookEditorDocument, Error>?
    private var receipts: [UUID: NotebookEditorDocument] = [:]

    init(_ document: NotebookEditorDocument) { current = document }

    func load(documentID: String) async throws -> NotebookEditorDocument {
        loadCount += 1
        if let loadError { throw loadError }
        if suspendsLoads { return try await withCheckedThrowingContinuation { loadGate = $0 } }
        return current
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        current = NotebookEditorDocument(documentID: request.operationID.uuidString, revision: "v1",
            title: request.title, source: request.source, syntax: request.syntax, opaqueState: request.opaqueContext)
        return current
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        requests.append(changes)
        baselines.append(basedOn)
        if let receipt = receipts[changes.operationID] { return receipt }
        if let saveError { throw saveError }
        if suspendsSaves { await withCheckedContinuation { saveGate = $0 } }
        guard current.revision == basedOn.revision else { throw NotebookEditorStorageError.conflict(currentRevision: current.revision) }
        writeCount += 1
        current = NotebookEditorDocument(documentID: basedOn.documentID, projectionID: basedOn.projectionID,
            revision: nextRevision ?? "v\(writeCount + 1)", title: changes.title ?? basedOn.title, source: changes.source ?? basedOn.source,
            syntax: basedOn.syntax, assetBaseURL: revokesAssetBase ? nil : basedOn.assetBaseURL, opaqueState: basedOn.opaqueState,
            capabilities: basedOn.capabilities)
        receipts[changes.operationID] = current
        if let override = nextReplyOverride {
            nextReplyOverride = nil
            return override
        }
        if corruptsNextReply {
            corruptsNextReply = false
            return NotebookEditorDocument(documentID: current.documentID, projectionID: "wrong-block", revision: current.revision, title: current.title, source: current.source)
        }
        if normalizesNextReply {
            normalizesNextReply = false
            return NotebookEditorDocument(documentID: current.documentID, projectionID: current.projectionID,
                revision: current.revision, title: current.title.precomposedStringWithCanonicalMapping,
                source: current.source.precomposedStringWithCanonicalMapping, syntax: current.syntax,
                assetBaseURL: current.assetBaseURL, opaqueState: current.opaqueState,
                capabilities: current.capabilities)
        }
        if losesNextAcknowledgement {
            losesNextAcknowledgement = false
            throw URLError(.networkConnectionLost)
        }
        return current
    }
}
