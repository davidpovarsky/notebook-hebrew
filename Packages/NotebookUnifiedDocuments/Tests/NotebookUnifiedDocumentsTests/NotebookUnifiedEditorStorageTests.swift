import Foundation
import AppKit
import XCTest
import NotebookKit
import UnifiedDocumentsSDK
@testable import NotebookUnifiedDocuments

@MainActor
final class NotebookUnifiedEditorStorageTests: XCTestCase {
    private func load(_ storage: NotebookUnifiedEditorStorage,
                      _ fixture: OriginalSDKFixtures) async throws -> NotebookEditorDocument {
        try await storage.load(documentID: NotebookUnifiedEditorStorage.documentID(for: fixture.reference.logicalID))
    }

    func testExplicitBlockUsesOriginalOpaqueArchiveAndNarrowNativeEdit() async throws {
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let original = try await load(storage, fixture)
        XCTAssertEqual(original.documentID, fixture.reference.logicalID.uuidString.lowercased())
        XCTAssertEqual(original.projectionID, "paragraph")
        XCTAssertEqual(original.opaqueState, fixture.opaqueState(fixture.readable, blockID: "paragraph"))
        XCTAssertEqual(original.capabilities, [.editSource])
        let text = "שָׁלוֹם 🌱 e\u{0301}"
        let operation = UUID()
        let next = try fixture.snapshot(version: "version-2", text: text, unknown: true)
        fixture.applyResult = fixture.result(next, operationID: operation)
        let saved = try await storage.save(changes: .init(operationID: operation, source: text), basedOn: original)
        XCTAssertEqual(Array(saved.source.utf8), Array(text.utf8))
        XCTAssertEqual(fixture.applyCalls.count, 1)
        let edit = try XCTUnwrap(fixture.applyCalls.first)
        XCTAssertEqual(edit.operationID, operation)
        XCTAssertEqual(edit.original.reference, fixture.reference)
        XCTAssertEqual(edit.original.responses.identity, fixture.readable.responses.identity)
        XCTAssertEqual(edit.original.responses.object, fixture.readable.responses.object)
        XCTAssertEqual(edit.original.responses.blockQuery, fixture.readable.responses.blockQuery)
        XCTAssertEqual(edit.blockID, "paragraph")
        XCTAssertEqual(Array(edit.text.utf8), Array(text.utf8))
        XCTAssertEqual(fixture.prepareProjections.first?.opaqueState, original.opaqueState)
        XCTAssertEqual(storage.currentSnapshot?.nativeObject, fixture.readable.nativeObject)
        XCTAssertEqual(storage.currentSnapshot?.blocks[1].native, fixture.readable.blocks[1].native)
        XCTAssertFalse(storage.hasUnresolvedSave)
        XCTAssertEqual(storage.lastAcknowledgement?.strength, .nativeReadbackVerified)
    }

    func testUnknownOrUnselectedDocumentIsViewableAndCannotBeFlattened() async throws {
        for unknownOnly in [false, true] {
            let fixture = try OriginalSDKFixtures()
            fixture.readable = try fixture.snapshot(version: "readonly", text: "native", unknown: true, unknownOnly: unknownOnly)
            let storage = fixture.storage(selection: .singleTextBlock)
            let document = try await load(storage, fixture)
            XCTAssertEqual(document.capabilities, .readOnly)
            XCTAssertEqual(document.source, fixture.readable.markdown)
            XCTAssertEqual(document.opaqueState, fixture.readable.responses.blockQuery)
            do {
                _ = try await storage.save(changes: .init(source: "flatten everything"), basedOn: document)
                XCTFail("A full read projection became writable")
            } catch {
                XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection)
            }
            XCTAssertEqual(fixture.projectCalls, 0)
            XCTAssertTrue(fixture.applyCalls.isEmpty)
        }
        let fixture = try OriginalSDKFixtures()
        let hiddenChild = fixture.storage(selection: .block("hidden-child"))
        let hidden = try await load(hiddenChild, fixture)
        XCTAssertEqual(hidden.capabilities, .readOnly)
    }

    func testLostAcknowledgementReconcilesExactOriginalOperationWithoutSecondApply() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let original = try await load(storage, fixture)
        let operation = UUID(), text = "authored once"
        let changes = NotebookEditorChanges(operationID: operation, source: text)
        fixture.applyFailure = UnifiedDocumentFailure.unresolvedWrite(operation)
        do { _ = try await storage.save(changes: changes, basedOn: original); XCTFail("lost ACK was success") } catch {}
        XCTAssertTrue(storage.hasUnresolvedSave)
        fixture.reconcileResult = fixture.result(try fixture.snapshot(version: "version-2", text: text, unknown: true),
                                                 operationID: operation, strength: .historicalMutation)
        let saved = try await storage.save(changes: changes, basedOn: original)
        XCTAssertEqual(saved.source, text)
        XCTAssertEqual(fixture.applyCalls.count, 1)
        XCTAssertEqual(fixture.reconcileCalls.count, 1)
        XCTAssertEqual(fixture.reconcileCalls.first?.operationID, operation)
        XCTAssertEqual(fixture.reconcileCalls.first?.original.nativeVersion, original.revision)
        XCTAssertEqual(fixture.reconcileCalls.first?.original.responses.blockQuery, fixture.readable.responses.blockQuery)
        XCTAssertEqual(storage.lastAcknowledgement?.strength, .historicalMutation)
        XCTAssertFalse(storage.hasUnresolvedSave)
    }

    func testMissingReconciliationNeverRedispatchesOrReplacesPendingDocument() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage(reconciliation: false)
        let original = try await load(storage, fixture)
        let operation = UUID(), changes = NotebookEditorChanges(operationID: operation, source: "once")
        fixture.applyFailure = OriginalSDKFixtures.FixtureError.transportUnavailable
        do { _ = try await storage.save(changes: changes, basedOn: original); XCTFail("transport error was success") } catch {}
        do { _ = try await storage.save(changes: changes, basedOn: original); XCTFail("retry dispatched") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .reconciliationUnavailable(operation)) }
        do { _ = try await load(storage, fixture); XCTFail("replaced unresolved document") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedWrite(operation)) }
        do { _ = try await storage.save(changes: .init(source: "different operation"), basedOn: original); XCTFail("changed ID") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedWrite(operation)) }
        XCTAssertEqual(fixture.applyCalls.count, 1)
        XCTAssertTrue(fixture.reconcileCalls.isEmpty)
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, original.revision)
    }

    func testDefinitiveCASConflictReleasesOperationWithoutChangingBaseline() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let original = try await load(storage, fixture)
        fixture.applyFailure = UnifiedDocumentFailure.conflict
        do { _ = try await storage.save(changes: .init(source: "mine"), basedOn: original); XCTFail("CAS conflict accepted") }
        catch { XCTAssertEqual(error as? NotebookEditorStorageError, .conflict(currentRevision: nil)) }
        XCTAssertFalse(storage.hasUnresolvedSave)
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, original.revision)
        XCTAssertEqual(fixture.applyCalls.count, 1)
    }

    func testMalformedWeakOrUnrelatedReceiptsNeverAdoptNewBaseline() async throws {
        for variant in 0..<8 {
            let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
            let original = try await load(storage, fixture), operation = UUID()
            let requested = "e\u{0301}"
            let next = try fixture.snapshot(version: variant == 6 ? original.revision : "version-2",
                text: variant == 7 ? "é" : requested, unknown: true)
            let other = try UnifiedDocumentReference(scope: fixture.scope, logicalID: UUID(), nativeObjectID: "other")
            switch variant {
            case 0: fixture.applyResult = fixture.result(next, operationID: UUID())
            case 1: fixture.applyResult = fixture.result(next, operationID: operation, document: other)
            case 2: fixture.applyResult = fixture.result(next, operationID: operation, strength: .nativeAccepted)
            case 3: fixture.applyResult = fixture.result(next, operationID: operation, includeSnapshot: false)
            case 4: fixture.applyResult = fixture.result(next, operationID: operation, observedVersion: "unrelated-version")
            case 5: fixture.applyResult = fixture.result(next, operationID: operation, strength: .historicalCreation)
            default: fixture.applyResult = fixture.result(next, operationID: operation)
            }
            do {
                _ = try await storage.save(changes: .init(operationID: operation, source: requested), basedOn: original)
                XCTFail("Accepted invalid receipt variant \(variant)")
            } catch {
                XCTAssertFalse(error is NotebookEditorStorageError, "An invalid reply is not proof of no native commit")
            }
            XCTAssertTrue(storage.hasUnresolvedSave)
            XCTAssertEqual(storage.currentSnapshot?.nativeVersion, original.revision)
            XCTAssertEqual(fixture.applyCalls.count, 1)
        }
    }

    func testReservedCreationIdentityIsRefusedBeforeDispatchAndRetainedOnRetry() async throws {
        _ = NSApplication.shared
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let operation = try XCTUnwrap(UUID(uuidString: "12345678-abcd-4def-8abc-1234567890ab"))
        let canonical = NotebookUnifiedEditorStorage.documentID(for: operation)
        for identity in ["independent-host-reservation", operation.uuidString] {
            let unsupported = NotebookEditorCreateRequest(operationID: operation, title: "Draft",
                source: "body", reservedDocumentID: identity)
            do { _ = try await storage.create(request: unsupported); XCTFail("Unsupported reservation dispatched") }
            catch { XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection) }
        }
        XCTAssertTrue(fixture.creationCalls.isEmpty)
        XCTAssertTrue(fixture.registrationCalls.isEmpty)
        XCTAssertFalse(storage.hasUnresolvedCreation)

        let request = NotebookEditorCreateRequest(operationID: operation, title: "Draft", source: "body",
            reservedDocumentID: canonical)
        let reference = try UnifiedDocumentReference(scope: fixture.scope, logicalID: operation, nativeObjectID: "created-reservation")
        fixture.createResult = fixture.creation(try fixture.snapshot(version: "created-version", text: request.source,
            title: request.title, reference: reference, blockID: "created-paragraph"), operationID: operation)
        fixture.registryFailures = 1
        fixture.registryError = NotebookEditorStorageError.permissionDenied
        let editor = NotebookEditorSession(storage: storage)
        try editor.beginDraft(.init(documentID: canonical, operationID: operation, title: request.title, source: request.source))
        do { _ = try await editor.save(); XCTFail("Post-native registration failure") }
        catch {
            XCTAssertFalse(error is NotebookEditorStorageError, "An authored commit cannot become a no-write refusal")
            XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedCreation(operation))
        }
        XCTAssertTrue(storage.hasUnresolvedCreation)
        XCTAssertEqual(storage.lastAcknowledgement?.operationID, operation)
        XCTAssertTrue(editor.hasUnacknowledgedCreation)
        XCTAssertThrowsError(try editor.cancelEditing())
        XCTAssertEqual(editor.pendingCreateRequest?.reservedDocumentID, canonical)

        let originalCapabilities = fixture.capabilities
        fixture.capabilities = .init(contractVersion: UnifiedDocumentsContract.version, operations: [.read],
            editableTextBlockKinds: [], maximumAssetBytes: 0, contentIsServerReadable: true,
            preservedFormats: [], limitations: ["creation authority revoked"])
        do { _ = try await editor.save(); XCTFail("Revoked capability retry") }
        catch {
            XCTAssertFalse(error is NotebookEditorStorageError)
            XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedCreation(operation))
        }
        XCTAssertTrue(editor.hasUnacknowledgedCreation)
        XCTAssertTrue(storage.hasUnresolvedCreation)
        XCTAssertEqual(fixture.creationCalls.count, 1, "Revocation must not redispatch or retract an earlier commit")
        fixture.capabilities = originalCapabilities

        let strippedReservation = NotebookEditorCreateRequest(operationID: operation, title: request.title, source: request.source)
        do { _ = try await storage.create(request: strippedReservation); XCTFail("Changed pending reservation") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedCreation(operation)) }
        XCTAssertEqual(fixture.creationCalls.count, 1)
        let created = try await editor.save()
        XCTAssertEqual(created.documentID, canonical)
        XCTAssertEqual(fixture.creationCalls.count, 2)
        XCTAssertTrue(fixture.creationCalls.allSatisfy { $0.logicalID == operation })
        XCTAssertFalse(storage.hasUnresolvedCreation)
        XCTAssertFalse(editor.hasUnacknowledgedCreation)
    }

    func testCreationKeepsRequestLogicalIDAndRegistersActualCreatedBlock() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage(selection: .block("paragraph"))
        _ = try await load(storage, fixture)
        let request = NotebookEditorCreateRequest(title: "חדש", source: "initial source")
        let createdReference = try UnifiedDocumentReference(scope: fixture.scope,
            logicalID: request.operationID, nativeObjectID: "native-created")
        let created = try fixture.snapshot(version: "creation-current", text: "later native edit",
            title: "later native title", reference: createdReference, blockID: "native-created-paragraph")
        fixture.createResult = fixture.creation(created, operationID: request.operationID)
        let result = try await storage.create(request: request)
        XCTAssertEqual(result.documentID, request.operationID.uuidString.lowercased())
        XCTAssertEqual(result.projectionID, "native-created-paragraph")
        XCTAssertEqual(result.source, "later native edit", "Historical creation must not overwrite later edits with its seed")
        XCTAssertEqual(fixture.creationCalls.first?.logicalID, request.operationID)
        XCTAssertEqual(fixture.creationCalls.first?.initialParagraph, request.source)
        XCTAssertEqual(fixture.registrationCalls, [createdReference])
        XCTAssertEqual(fixture.registry[request.operationID], createdReference)
        XCTAssertFalse(storage.hasUnresolvedCreation)
        XCTAssertTrue(fixture.applyCalls.isEmpty)
    }

    func testHostRegistrationFailureRetriesIdenticalNativeCreationIdentity() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let original = try await load(storage, fixture)
        let request = NotebookEditorCreateRequest(title: "one identity", source: "one source")
        let reference = try UnifiedDocumentReference(scope: fixture.scope, logicalID: request.operationID, nativeObjectID: "created")
        fixture.createResult = fixture.creation(try fixture.snapshot(version: "created-v1", text: request.source,
            title: request.title, reference: reference, blockID: "created-paragraph"), operationID: request.operationID)
        fixture.registryFailures = 1
        do { _ = try await storage.create(request: request); XCTFail("registration failure hidden") } catch {}
        XCTAssertTrue(storage.hasUnresolvedCreation)
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, original.revision)
        do { _ = try await storage.create(request: .init(title: "second identity")); XCTFail("replaced unknown creation") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .unresolvedCreation(request.operationID)) }
        do { _ = try await load(storage, fixture); XCTFail("discarded pending creation") } catch {}
        _ = try await storage.create(request: request)
        XCTAssertEqual(fixture.creationCalls.count, 2)
        XCTAssertTrue(fixture.creationCalls.allSatisfy { $0.logicalID == request.operationID && $0.initialParagraph == request.source })
        XCTAssertEqual(fixture.registrationCalls, [reference, reference])
        XCTAssertFalse(storage.hasUnresolvedCreation)
    }

    func testUnsupportedCreationMetadataAndTitleEditRefuseBeforeDispatch() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let original = try await load(storage, fixture)
        do {
            _ = try await storage.create(request: .init(title: "native metadata unsupported",
                opaqueContext: Data("must not be silently dropped".utf8)))
            XCTFail("Dropped opaque creation context")
        } catch { XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection) }
        do { _ = try await storage.save(changes: .init(source: "body", title: "title"), basedOn: original); XCTFail("Split atomic edit") }
        catch { XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection) }
        XCTAssertTrue(fixture.creationCalls.isEmpty)
        XCTAssertTrue(fixture.applyCalls.isEmpty)
    }

    func testLogicalScopeMismatchAndReadFailureKeepExistingCapture() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let original = try await load(storage, fixture)
        fixture.readFailure = OriginalSDKFixtures.FixtureError.transportUnavailable
        do { _ = try await load(storage, fixture); XCTFail("failed load replaced document") } catch {}
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, original.revision)
        fixture.readFailure = nil
        let foreign = try UnifiedDocumentScope(accountID: "other-account", workspaceID: "workspace", spaceID: "space")
        fixture.registry[fixture.reference.logicalID] = try .init(scope: foreign,
            logicalID: fixture.reference.logicalID, nativeObjectID: fixture.reference.nativeObjectID)
        let readCalls = fixture.readCalls
        do { _ = try await load(storage, fixture); XCTFail("accepted foreign owner") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .invalidReference) }
        XCTAssertEqual(fixture.readCalls, readCalls)
        XCTAssertEqual(storage.currentSnapshot?.reference, fixture.reference)
    }

    func testAsciiDocRemainsExactSourceAndReadOnlyPolicySurvivesCreation() async throws {
        let fixture = try OriginalSDKFixtures()
        fixture.readable = try fixture.snapshot(version: "ascii-v1", text: "= כותרת\n\n[cols=\"1,1\"]\n|===\n|א |e\u{0301}\n|===")
        let storage = fixture.storage(selection: .singleTextBlock, syntax: .asciidoc)
        let document = try await load(storage, fixture)
        XCTAssertEqual(document.syntax, .asciidoc)
        XCTAssertEqual(Array(document.source.utf8), Array(fixture.readable.blocks[0].text.utf8))
        let readonly = fixture.storage(selection: .readOnlyDocument)
        let request = NotebookEditorCreateRequest(title: "read only new", source: "source")
        let reference = try UnifiedDocumentReference(scope: fixture.scope, logicalID: request.operationID, nativeObjectID: "readonly-created")
        fixture.createResult = fixture.creation(try fixture.snapshot(version: "readonly-created-v1", text: "source",
            title: request.title, reference: reference), operationID: request.operationID)
        let created = try await readonly.create(request: request)
        XCTAssertEqual(created.capabilities, .readOnly)
        XCTAssertEqual(created.documentID, request.operationID.uuidString.lowercased())
    }
    func testHistoricalCommitAndAdvancedReadResolveBothAdapterAndOriginalEditorAtomically() async throws {
        _ = NSApplication.shared
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let editor = NotebookEditorSession(storage: storage)
        try await editor.open(documentID: NotebookUnifiedEditorStorage.documentID(for: fixture.reference.logicalID))
        try editor.select(NSRange(location: 0, length: (editor.source as NSString).length))
        try editor.replaceSelection(with: "local draft")
        let current = try fixture.snapshot(version: "native-after-other-writer", text: "other writer", unknown: true)
        fixture.resultForEdit = { fixture.result(current, operationID: $0.operationID, strength: .historicalMutation) }
        do { _ = try await editor.save(); XCTFail("Historical receipt was treated as current input") }
        catch {
            guard case .committedButAdvanced? = error as? NotebookUnifiedEditorError else {
                return XCTFail("Expected committed-but-advanced state, got \(error)")
            }
        }
        let oldOperation = try XCTUnwrap(editor.pendingSaveOperationID)
        XCTAssertEqual(storage.lastAcknowledgement?.operationID, oldOperation)
        XCTAssertEqual(storage.latestObservedSnapshot?.nativeVersion, current.nativeVersion)
        XCTAssertTrue(storage.hasUnresolvedSave)
        let unrelated = NotebookEditorSession(storage: fixture.storage())
        XCTAssertThrowsError(try storage.resolveCommittedSave(in: unrelated))
        XCTAssertTrue(storage.hasUnresolvedSave, "Rejected resolution must roll the adapter back")
        var sawConsistentResolution = false
        editor.onEvent = {
            if case .committedSaveResolved = $0 {
                sawConsistentResolution = !storage.hasUnresolvedSave && editor.pendingSaveOperationID == nil
            }
        }
        try storage.resolveCommittedSave(in: editor)
        XCTAssertTrue(sawConsistentResolution)
        XCTAssertFalse(storage.hasUnresolvedSave)
        XCTAssertEqual(editor.source, "local draft")
        XCTAssertEqual(editor.document?.revision, current.nativeVersion)
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(fixture.applyCalls.count, 1)
        let later = try fixture.snapshot(version: "next-explicit-save", text: "local draft", unknown: true)
        fixture.resultForEdit = { fixture.result(later, operationID: $0.operationID) }
        _ = try await editor.save()
        XCTAssertEqual(fixture.applyCalls.count, 2)
        XCTAssertNotEqual(fixture.applyCalls.last?.operationID, oldOperation)
        XCTAssertEqual(fixture.applyCalls.last?.original.nativeVersion, current.nativeVersion)
        XCTAssertFalse(editor.hasUnsavedChanges)
    }

    func testColdStartKeepsOriginalPendingDraftReadOnlyAndRecoversSameQueueIdentity() async throws {
        let fixture = try OriginalSDKFixtures(), storage = fixture.storage()
        let operation = UUID(), draft = "retained exact e\u{0301} שָׁלוֹם"
        let entry = fixture.queued(operationID: operation, state: .attempted, text: draft)
        fixture.retained = [entry]
        let baseline = try await load(storage, fixture)
        XCTAssertEqual(baseline.capabilities, .readOnly)
        XCTAssertEqual(storage.retainedNativeEdits.first?.operationID, operation)
        XCTAssertEqual(Array(try XCTUnwrap(storage.retainedNativeEdits.first?.text).utf8), Array(draft.utf8))
        do { _ = try await storage.save(changes: .init(source: "new competing operation"), basedOn: baseline); XCTFail("competing write") }
        catch { XCTAssertEqual(error as? NotebookEditorStorageError, .unsupportedProjection) }
        let current = try fixture.snapshot(version: "recovered-current", text: draft, unknown: true)
        fixture.reconcileResult = fixture.result(current, operationID: operation, strength: .historicalMutation)
        let acknowledgement = try await storage.recoverQueuedEdit(operationID: operation)
        XCTAssertEqual(acknowledgement.operationID, operation)
        XCTAssertEqual(fixture.recoveredCalls.count, 1)
        XCTAssertEqual(fixture.recoveredCalls.first?.0, operation)
        XCTAssertEqual(fixture.recoveredCalls.first?.1, fixture.reference)
        XCTAssertTrue(fixture.applyCalls.isEmpty, "Cold recovery must not regenerate an edit against a fresh snapshot")
        XCTAssertTrue(fixture.prepareProjections.isEmpty)
        XCTAssertEqual(storage.lastRecoveredNativeEdit?.originalNativeVersion, entry.originalNativeVersion)
        XCTAssertEqual(storage.lastRecoveredNativeEdit?.originalResponses.blockQuery, entry.originalResponses.blockQuery)
        fixture.retained = [fixture.queued(operationID: operation, state: .nativeAccepted, text: draft)]
        fixture.readable = current
        let reloaded = try await load(storage, fixture)
        XCTAssertEqual(reloaded.capabilities, [.editSource])
        XCTAssertEqual(reloaded.revision, current.nativeVersion)
        XCTAssertEqual(reloaded.source, draft)
    }

}
