import Foundation
import AppKit
import XCTest
import NotebookKit
import UnifiedDocumentsSDK
@testable import NotebookUnifiedDocuments

/// The actual original editor and consumer use original public SDK values here.
/// Transport/registry fixtures do not prove native storage, authority or convergence.
@MainActor
final class NotebookUnifiedCreationResolutionTests: XCTestCase {
    private struct Context {
        let fixture: OriginalSDKFixtures
        let storage: NotebookUnifiedEditorStorage
        let editor: NotebookEditorSession
        let operation: UUID
        let snapshot: UnifiedDocumentSnapshot
        let seed: String
        let title: String
    }

    private func prepare(seed: String = "local seed", title: String = "Title",
                         current: String = "later native body", currentTitle: String = "Title",
                         syntax: NoteSyntax = .markdown,
                         selection: NotebookUnifiedProjectionSelection = .singleTextBlock,
                         unknownOnly: Bool = false) throws -> Context {
        _ = NSApplication.shared
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage(selection: selection, syntax: syntax)
        let operation = UUID()
        let reference = try UnifiedDocumentReference(scope: fixture.scope, logicalID: operation,
                                                     nativeObjectID: "created-original-object")
        let snapshot = try fixture.snapshot(version: "current-after-authored-creation", text: current,
            title: currentTitle, reference: reference, blockID: "created-original-paragraph",
            unknownOnly: unknownOnly)
        fixture.createResult = fixture.creation(snapshot, operationID: operation)
        let editor = NotebookEditorSession(storage: storage)
        try editor.beginDraft(.init(documentID: NotebookUnifiedEditorStorage.documentID(for: operation),
            operationID: operation, title: title, source: seed, syntax: syntax))
        return Context(fixture: fixture, storage: storage, editor: editor, operation: operation,
                       snapshot: snapshot, seed: seed, title: title)
    }

    private func attemptAdvanced(_ value: Context) async throws {
        var observed: (any Error)?
        do { _ = try await value.editor.save() } catch { observed = error }
        XCTAssertEqual(observed as? NotebookUnifiedEditorError,
            .committedButAdvanced(operationID: value.operation, currentRevision: value.snapshot.nativeVersion))
        XCTAssertTrue(value.storage.hasUnresolvedCreation)
        XCTAssertTrue(value.editor.hasUnacknowledgedCreation)
    }

    private func assertPending(_ value: Context, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(value.storage.hasUnresolvedCreation, file: file, line: line)
        XCTAssertTrue(value.editor.hasUnacknowledgedCreation, file: file, line: line)
        XCTAssertEqual(value.editor.pendingCreationOperationID, value.operation, file: file, line: line)
        XCTAssertNil(value.storage.currentSnapshot, file: file, line: line)
        XCTAssertNil(value.editor.document, file: file, line: line)
        XCTAssertTrue(value.fixture.applyCalls.isEmpty, file: file, line: line)
        XCTAssertTrue(value.fixture.reconcileCalls.isEmpty, file: file, line: line)
    }

    func testKeepLocalDraftPublishesBothOwnersBeforeEventThenSavesNewCASOperation() async throws {
        let value = try prepare()
        let editor = value.editor, storage = value.storage, fixture = value.fixture
        let controller = editor.controller
        fixture.beforeRegister = {
            try editor.select(NSRange(location: (editor.source as NSString).length, length: 0))
            try editor.replaceSelection(with: "\nnew typing during original registration 🌱")
        }
        try await attemptAdvanced(value)
        let latest = editor.source, selection = editor.selectedRange
        var consistentEvents = 0
        editor.onEvent = { event in
            guard case .committedCreationResolved(let documentID, let projectionID,
                let operationID, let revision, let policy, let hasFurtherEdits) = event else { return }
            consistentEvents += 1
            XCTAssertFalse(storage.hasUnresolvedCreation)
            XCTAssertFalse(editor.hasUnacknowledgedCreation)
            XCTAssertNil(editor.pendingCreateRequest)
            XCTAssertEqual(documentID, NotebookUnifiedEditorStorage.documentID(for: value.operation))
            XCTAssertEqual(projectionID, "created-original-paragraph")
            XCTAssertEqual(operationID, value.operation)
            XCTAssertEqual(revision, value.snapshot.nativeVersion)
            XCTAssertEqual(storage.currentSnapshot?.nativeVersion, revision)
            XCTAssertEqual(policy, .keepLocalDraft)
            XCTAssertTrue(hasFurtherEdits)
        }
        try storage.resolveCommittedCreation(in: editor)
        XCTAssertEqual(consistentEvents, 1)
        XCTAssertTrue(editor.controller === controller)
        XCTAssertEqual(Array(editor.source.utf8), Array(latest.utf8))
        XCTAssertEqual(editor.selectedRange, selection)
        XCTAssertEqual(editor.document?.source, "later native body")
        XCTAssertEqual(editor.document?.revision, value.snapshot.nativeVersion)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(fixture.creationCalls.count, 1)
        XCTAssertTrue(fixture.applyCalls.isEmpty)
        let next = try fixture.snapshot(version: "explicit-following-save", text: latest,
            title: value.title, reference: value.snapshot.reference, blockID: "created-original-paragraph")
        fixture.resultForEdit = { fixture.result(next, operationID: $0.operationID) }
        _ = try await editor.save()
        let edit = try XCTUnwrap(fixture.applyCalls.first)
        XCTAssertEqual(fixture.applyCalls.count, 1)
        XCTAssertNotEqual(edit.operationID, value.operation)
        XCTAssertEqual(edit.original.reference, value.snapshot.reference)
        XCTAssertEqual(edit.original.nativeVersion, value.snapshot.nativeVersion)
        XCTAssertEqual(edit.blockID, "created-original-paragraph")
        XCTAssertEqual(Array(edit.text.utf8), Array(latest.utf8))
        XCTAssertEqual(fixture.prepareProjections.first?.opaqueState,
                       fixture.opaqueState(value.snapshot, blockID: "created-original-paragraph"))
        XCTAssertEqual(fixture.creationCalls.count, 1)
        XCTAssertFalse(editor.hasUnsavedChanges)
        XCTAssertFalse(storage.hasUnresolvedSave)
    }

    func testExplicitAdoptCurrentUsesOriginalPolicyWithoutNativeWrite() async throws {
        let value = try prepare(title: "local title", currentTitle: "new native title")
        try await attemptAdvanced(value)
        try value.storage.resolveCommittedCreation(in: value.editor, draftPolicy: .adoptCurrent)
        XCTAssertEqual(value.editor.source, value.snapshot.editableTextBlocks.first?.text)
        XCTAssertEqual(value.editor.document?.title, "new native title")
        XCTAssertEqual(value.editor.document?.revision, value.snapshot.nativeVersion)
        XCTAssertFalse(value.editor.hasUnsavedChanges)
        XCTAssertFalse(value.editor.hasUnacknowledgedCreation)
        XCTAssertFalse(value.storage.hasUnresolvedCreation)
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
        XCTAssertTrue(value.fixture.applyCalls.isEmpty)
        XCTAssertTrue(value.fixture.reconcileCalls.isEmpty)
        XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
            XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
        }
    }

    func testUnrelatedSessionAndSameUUIDWithDifferentExactSeedCannotConsumeResolution() async throws {
        for otherSeed in ["different source", "e\u{0301}"] {
            let value = try prepare(seed: "é")
            try await attemptAdvanced(value)
            let unrelated = NotebookEditorSession(storage: value.fixture.storage())
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: unrelated)) {
                XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
            }
            try unrelated.beginDraft(.init(documentID: NotebookUnifiedEditorStorage.documentID(for: value.operation),
                operationID: value.operation, title: value.title, source: otherSeed))
            var observed: (any Error)?
            do { _ = try await unrelated.save() } catch { observed = error }
            XCTAssertEqual(observed as? NotebookUnifiedEditorError,
                .committedButAdvanced(operationID: value.operation, currentRevision: value.snapshot.nativeVersion))
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: unrelated)) {
                XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
            }
            assertPending(value)
            XCTAssertTrue(unrelated.hasUnacknowledgedCreation)
            XCTAssertEqual(Array(unrelated.source.utf8), Array(otherSeed.utf8))
            try value.storage.resolveCommittedCreation(in: value.editor)
            XCTAssertEqual(Array(value.editor.source.utf8), Array("é".utf8))
        }
    }

    func testOriginalRevocationRetainsPendingDraftAndReceiptWithoutPublishing() async throws {
        let value = try prepare()
        try await attemptAdvanced(value)
        value.storage.revoke()
        XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
            XCTAssertEqual($0 as? NotebookUnifiedEditorError, .ownerRevoked)
        }
        assertPending(value)
        XCTAssertEqual(value.storage.lastAcknowledgement?.operationID, value.operation)
        XCTAssertEqual(value.storage.lastAcknowledgement?.strength, .historicalCreation)
        XCTAssertEqual(try value.editor.capturePendingCreationRecovery().request.operationID, value.operation)
        XCTAssertEqual(value.editor.source, value.seed)
    }

    func testCallerCancellationRefusesResolutionAndAllowsLaterExplicitChoice() async throws {
        let value = try prepare()
        try await attemptAdvanced(value)
        await Task { @MainActor in
            withUnsafeCurrentTask { $0?.cancel() }
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
                XCTAssertTrue($0 is CancellationError)
            }
            self.assertPending(value)
        }.value
        try value.storage.resolveCommittedCreation(in: value.editor)
        XCTAssertFalse(value.storage.hasUnresolvedCreation)
        XCTAssertEqual(value.editor.source, value.seed)
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
    }

    func testOriginalRetiredSessionRefusalRestoresAdapterAndKeepsRecoveryOwnership() async throws {
        let value = try prepare()
        try await attemptAdvanced(value)
        let reserved = try XCTUnwrap(value.editor.draft)
        let acknowledgement = try XCTUnwrap(value.storage.lastAcknowledgement)
        try value.editor.markCommittedWithoutOwnership(operationID: value.operation,
            documentID: reserved.documentID, projectionID: reserved.projectionID,
            receipt: acknowledgement.nativeResponse)
        XCTAssertTrue(value.editor.hasPendingRecovery)
        XCTAssertFalse(value.editor.hasUnacknowledgedCreation,
                       "The original retirement API records authored commitment without current ownership")
        XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
            XCTAssertEqual($0 as? NotebookEditorError, .recoveryRequired)
        }
        XCTAssertTrue(value.storage.hasUnresolvedCreation)
        XCTAssertNil(value.storage.currentSnapshot)
        XCTAssertNil(value.editor.document)
        XCTAssertTrue(value.editor.hasPendingRecovery)
        XCTAssertEqual(value.editor.pendingCreateRequest?.operationID, value.operation)
        XCTAssertEqual(value.editor.committedWithoutOwnership?.receipt, acknowledgement.nativeResponse)
        XCTAssertEqual(value.editor.source, value.seed)
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
        XCTAssertTrue(value.fixture.applyCalls.isEmpty)
    }

    func testRegistrationReentrancyCannotResolveWhileOriginalCreateIsInFlight() async throws {
        let value = try prepare()
        try await attemptAdvanced(value)
        var refusals = 0
        value.fixture.beforeRegister = {
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
                XCTAssertEqual($0 as? NotebookUnifiedEditorError, .busy)
                refusals += 1
            }
            self.assertPending(value)
        }
        try await attemptAdvanced(value)
        XCTAssertEqual(refusals, 1)
        XCTAssertEqual(value.fixture.creationCalls.count, 2)
        XCTAssertTrue(value.fixture.creationCalls.allSatisfy { $0.logicalID == value.operation })
        try value.storage.resolveCommittedCreation(in: value.editor)
        XCTAssertFalse(value.storage.hasUnresolvedCreation)
    }

    func testAuthoredReceiptAloneDoesNotResolveFailedOriginalRegistration() async throws {
        let value = try prepare()
        value.fixture.registryFailures = 1
        value.fixture.registryError = NotebookEditorStorageError.permissionDenied
        var observed: (any Error)?
        do { _ = try await value.editor.save() } catch { observed = error }
        XCTAssertEqual(observed as? NotebookUnifiedEditorError, .unresolvedCreation(value.operation))
        XCTAssertEqual(value.storage.lastAcknowledgement?.strength, .historicalCreation)
        XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
            XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
        }
        assertPending(value)
        try await attemptAdvanced(value)
        try value.storage.resolveCommittedCreation(in: value.editor)
        XCTAssertEqual(value.fixture.creationCalls.count, 2)
        XCTAssertEqual(value.fixture.registrationCalls, [value.snapshot.reference, value.snapshot.reference])
    }

    func testWeakChangedOrEmptyOriginalAcknowledgementsCannotCreateResolution() async throws {
        for variant in 0..<3 {
            let value = try prepare()
            value.fixture.createResult = .init(acknowledgement: .init(operationID: value.operation,
                document: value.snapshot.reference,
                strength: variant == 0 ? .nativeAccepted : .historicalCreation,
                nativeVersionID: nil,
                observedEditorVersion: variant == 1 ? "unrelated-current-version" : value.snapshot.nativeVersion,
                nativeResponse: variant == 2 ? Data() : value.snapshot.responses.identity),
                snapshot: value.snapshot)
            var observed: (any Error)?
            do { _ = try await value.editor.save() } catch { observed = error }
            XCTAssertEqual(observed as? NotebookUnifiedEditorError, .invalidAcknowledgement(value.operation))
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
                XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
            }
            assertPending(value)
            XCTAssertNil(value.storage.lastAcknowledgement)
            XCTAssertTrue(value.fixture.registrationCalls.isEmpty)
        }
    }

    func testOriginalSessionSyntaxRefusalRollsAdapterBackWithoutDiscardingDraft() async throws {
        let value = try prepare(syntax: .asciidoc, unknownOnly: true)
        try await attemptAdvanced(value)
        for policy in [NotebookEditorCommittedDraftPolicy.keepLocalDraft, .adoptCurrent] {
            XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor, draftPolicy: policy)) {
                XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
            }
            assertPending(value)
            XCTAssertEqual(value.editor.source, value.seed)
            XCTAssertEqual(value.editor.draft?.syntax, .asciidoc)
            XCTAssertEqual(value.storage.latestObservedSnapshot?.nativeVersion, value.snapshot.nativeVersion)
        }
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
    }

    func testResolutionPreservesReadOnlyAndTitleCapabilitiesWithoutClaimingSave() async throws {
        for titleChanged in [false, true] {
            let value = try prepare(title: "local title", currentTitle: titleChanged ? "remote title" : "local title",
                selection: titleChanged ? .singleTextBlock : .readOnlyDocument)
            try await attemptAdvanced(value)
            try value.storage.resolveCommittedCreation(in: value.editor)
            XCTAssertEqual(value.editor.source, value.seed)
            XCTAssertTrue(value.editor.hasUnsavedChanges)
            var observed: (any Error)?
            do { _ = try await value.editor.save() } catch { observed = error }
            XCTAssertEqual(observed as? NotebookEditorError, .readOnly)
            let expectedCapabilities: NotebookEditorCapabilities = titleChanged ? [.editSource] : .readOnly
            XCTAssertEqual(value.editor.document?.capabilities, expectedCapabilities)
            XCTAssertFalse(value.editor.hasUnacknowledgedSave)
            XCTAssertTrue(value.fixture.applyCalls.isEmpty)
            XCTAssertEqual(value.fixture.creationCalls.count, 1)
        }
    }

    func testExactReservedCreationStillUsesOriginalSuccessPath() async throws {
        let value = try prepare(current: "local seed")
        let created = try await value.editor.save()
        XCTAssertEqual(created.source, value.seed)
        XCTAssertEqual(created.revision, value.snapshot.nativeVersion)
        XCTAssertFalse(value.storage.hasUnresolvedCreation)
        XCTAssertFalse(value.editor.hasUnacknowledgedCreation)
        XCTAssertFalse(value.editor.hasUnsavedChanges)
        XCTAssertEqual(value.storage.currentSnapshot?.nativeVersion, value.snapshot.nativeVersion)
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
        XCTAssertTrue(value.fixture.applyCalls.isEmpty)
        XCTAssertThrowsError(try value.storage.resolveCommittedCreation(in: value.editor)) {
            XCTAssertEqual($0 as? NotebookEditorError, .invalidCommittedResolution)
        }
    }

    func testKeepLocalDraftPreservesTheOriginalNativeUndoAndRedoHistory() async throws {
        let value = try prepare()
        let window = CreationUndoWindow(contentRect: NSRect(x: 0, y: 0, width: 640, height: 480),
            styleMask: [.borderless], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        defer { window.close() }
        let scroll = try XCTUnwrap(value.editor.controller.view as? NSScrollView)
        window.contentView = scroll
        let nativeText = try XCTUnwrap(scroll.documentView as? NSTextView)
        _ = window.makeFirstResponder(nativeText)
        let originalUndo = try XCTUnwrap(nativeText.undoManager)
        XCTAssertTrue(originalUndo === window.originalUndo)
        originalUndo.groupsByEvent = false
        let addition = "\nretained original undo step"
        value.fixture.beforeRegister = {
            originalUndo.beginUndoGrouping()
            defer { originalUndo.endUndoGrouping() }
            try value.editor.select(NSRange(location: (value.editor.source as NSString).length, length: 0))
            try value.editor.replaceSelection(with: addition)
        }
        try await attemptAdvanced(value)
        XCTAssertTrue(originalUndo.canUndo)
        let selection = value.editor.selectedRange
        try value.storage.resolveCommittedCreation(in: value.editor)
        XCTAssertTrue(nativeText.undoManager === originalUndo)
        XCTAssertTrue(originalUndo.canUndo)
        XCTAssertEqual(value.editor.selectedRange, selection)
        XCTAssertEqual(value.editor.source, value.seed + addition)
        originalUndo.undo()
        XCTAssertEqual(value.editor.source, value.seed)
        XCTAssertTrue(originalUndo.canRedo)
        originalUndo.redo()
        XCTAssertEqual(value.editor.source, value.seed + addition)
        XCTAssertEqual(value.editor.document?.revision, value.snapshot.nativeVersion)
        XCTAssertEqual(value.fixture.creationCalls.count, 1)
        XCTAssertTrue(value.fixture.applyCalls.isEmpty)
    }
}

@MainActor
private final class CreationUndoWindow: NSWindow {
    let originalUndo = UndoManager()
    override var undoManager: UndoManager? { originalUndo }
}
