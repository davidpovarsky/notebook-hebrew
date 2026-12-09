import Foundation
import AppKit
import XCTest
import NotebookKit
import UnifiedDocumentsSDK
@testable import NotebookUnifiedDocuments

/// Original editor + original consumer + public SDK values. These controlled
/// transport fixtures do not establish native durability or host authority.
@MainActor
final class NotebookUnifiedReservedCreationBoundaryTests: XCTestCase {
    func testAdvancedReservedSourceKeepsBothOriginalOwnersPending() async throws {
        try await assertAdvancedCreation(seed: "local source", current: "later native source",
                                         title: "Title", currentTitle: "Title")
    }

    func testAdvancedReservedTitleKeepsExactDraftAndOriginalRequest() async throws {
        try await assertAdvancedCreation(seed: "local source", current: "local source",
                                         title: "Local title", currentTitle: "Later native title")
    }

    func testCanonicalUnicodeEquivalenceCannotAcknowledgeDifferentCreationBytes() async throws {
        try await assertAdvancedCreation(seed: "e\u{0301}", current: "é",
                                         title: "Title", currentTitle: "Title")
    }

    private func assertAdvancedCreation(seed: String, current: String,
                                        title: String, currentTitle: String) async throws {
        _ = NSApplication.shared
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let operation = UUID()
        let documentID = NotebookUnifiedEditorStorage.documentID(for: operation)
        let reference = try UnifiedDocumentReference(scope: fixture.scope, logicalID: operation,
                                                     nativeObjectID: "created-native-object")
        let snapshot = try fixture.snapshot(version: "native-current-after-creation",
            text: current, title: currentTitle, reference: reference, blockID: "created-native-paragraph")
        fixture.createResult = fixture.creation(snapshot, operationID: operation)
        let editor = NotebookEditorSession(storage: storage)
        try editor.beginDraft(.init(documentID: documentID, operationID: operation,
                                    title: title, source: seed))
        let continuation = "\nlocal typing during registration 🌱"
        fixture.beforeRegister = {
            try editor.select(NSRange(location: (editor.source as NSString).length, length: 0))
            try editor.replaceSelection(with: continuation)
        }
        var actualError: (any Error)?
        do {
            _ = try await editor.save()
            XCTFail("Advanced content must require the original explicit reconciliation choice")
        } catch {
            actualError = error
        }
        XCTAssertEqual(actualError as? NotebookUnifiedEditorError,
            .committedButAdvanced(operationID: operation, currentRevision: snapshot.nativeVersion))
        XCTAssertTrue(storage.hasUnresolvedCreation,
                      "The consumer must retain the same creation while the original editor retains it")
        XCTAssertTrue(editor.hasUnacknowledgedCreation)
        XCTAssertEqual(editor.pendingCreationOperationID, operation)
        XCTAssertEqual(editor.pendingCreateRequest?.operationID, operation)
        XCTAssertEqual(Array(try XCTUnwrap(editor.pendingCreateRequest).source.utf8), Array(seed.utf8))
        XCTAssertEqual(editor.pendingCreateRequest?.reservedDocumentID, documentID)
        XCTAssertNil(editor.document)
        XCTAssertNil(storage.currentSnapshot, "An unresolved creation must not replace its old capture")
        XCTAssertEqual(storage.latestObservedSnapshot?.reference, reference)
        XCTAssertEqual(storage.latestObservedSnapshot?.nativeVersion, snapshot.nativeVersion)
        XCTAssertEqual(storage.lastAcknowledgement?.operationID, operation)
        XCTAssertEqual(storage.lastAcknowledgement?.strength, .historicalCreation)
        XCTAssertEqual(Array(editor.source.utf8), Array((seed + continuation).utf8))
        XCTAssertTrue(editor.hasUnsavedChanges)
        let recovery = try editor.capturePendingCreationRecovery()
        XCTAssertEqual(recovery.request.operationID, operation)
        XCTAssertEqual(Array(recovery.request.source.utf8), Array(seed.utf8))
        XCTAssertEqual(Array(recovery.latestDraft.source.utf8), Array(editor.source.utf8))
        XCTAssertEqual(recovery.selection, editor.selectedRange)
        XCTAssertThrowsError(try editor.cancelEditing())
        fixture.readable = snapshot
        let readsBefore = fixture.readCalls
        do {
            _ = try await storage.load(documentID: documentID)
            XCTFail("A known unresolved creation must not be replaced by another load")
        } catch {
            XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedCreation(operation))
        }
        XCTAssertEqual(fixture.readCalls, readsBefore)
        XCTAssertEqual(fixture.creationCalls.count, 1)
        XCTAssertEqual(fixture.registrationCalls, [reference])
        XCTAssertTrue(fixture.applyCalls.isEmpty)
        XCTAssertTrue(fixture.reconcileCalls.isEmpty)
    }
}
