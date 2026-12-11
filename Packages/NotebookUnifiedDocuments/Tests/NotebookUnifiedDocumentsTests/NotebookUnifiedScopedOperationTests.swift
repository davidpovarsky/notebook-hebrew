import Foundation
import XCTest
import NotebookKit
import UnifiedDocumentsSDK
@testable import NotebookUnifiedDocuments

/// Consumer controls only. OriginalSDKFixtures supply public original SDK values
/// with explicit transport/registry probes. Native workspace/drain and persistence
/// acceptance require the real host composition; these do not simulate an engine.
@MainActor
final class NotebookUnifiedScopedOperationTests: XCTestCase {
    private func load(_ storage: NotebookUnifiedEditorStorage,
                      _ fixture: OriginalSDKFixtures) async throws -> NotebookEditorDocument {
        try await storage.load(documentID: NotebookUnifiedEditorStorage.documentID(for: fixture.reference.logicalID))
    }

    func testEverySDKAndRegistryEntryReentersTheOriginalOperationProvider() async throws {
        let fixture = try OriginalSDKFixtures()
        let provider = AdmissionProbe()
        let client = NotebookUnifiedClient(scope: fixture.scope, operations: provider, drainPolicy: .hostManaged)
        let snapshot = fixture.readable!
        let projection = UnifiedEditorProjection(document: fixture.reference, projectionID: "paragraph",
            revision: snapshot.nativeVersion, title: snapshot.title, source: "source", syntax: "markdown",
            opaqueState: fixture.opaqueState(snapshot, blockID: "paragraph"))
        let id = UUID()
        let edit = UnifiedTextEdit(operationID: id, original: snapshot, blockID: "paragraph", text: "next")
        typealias Attempt = @MainActor () async throws -> Void
        let attempts: [(String, Attempt)] = [
            ("capabilities", { _ = try await client.capabilities() }),
            ("read", { _ = try await client.read(fixture.reference) }),
            ("create", { _ = try await client.create(.init(logicalID: id, title: "title", initialParagraph: "source")) }),
            ("projection", { _ = try await client.project(snapshot, "paragraph") }),
            ("prepare", { _ = try await client.prepare(projection, "next", id) }),
            ("apply", { _ = try await client.apply(edit) }),
            ("reconcile", { _ = try await XCTUnwrap(client.reconcile)(edit) }),
            ("retained", { _ = try await client.retainedEdits(fixture.reference) }),
            ("recover", { _ = try await client.recoverQueued(id, fixture.reference) }),
            ("host registry", { _ = try await client.performHostOperation { id } }),
        ]
        for (name, attempt) in attempts {
            let previous = provider.admissions
            do { try await attempt(); XCTFail("Unadmitted operation returned: \(name)") }
            catch { XCTAssertEqual(error as? AdmissionProbe.Failure, .noNativeTransport, name) }
            XCTAssertEqual(provider.admissions, previous + 1, name)
        }
        provider.isCurrent = false
        do { _ = try await client.read(fixture.reference); XCTFail("Retired provider admitted a read") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .ownerRevoked) }
        XCTAssertEqual(provider.admissions, attempts.count)
    }

    func testCancelledCallerDoesNotEnterANewBorrow() async throws {
        let fixture = try OriginalSDKFixtures()
        let provider = AdmissionProbe()
        let client = NotebookUnifiedClient(scope: fixture.scope, operations: provider, drainPolicy: .hostManaged)
        let task = Task { try await client.capabilities() }
        task.cancel()
        do { _ = try await task.value; XCTFail("Cancelled caller entered a borrow") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertEqual(provider.admissions, 0)
    }

    func testAsyncPreparationRetainsAdmissionAndCancellationDoesNotDispatch() async throws {
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let baseline = try await load(storage, fixture)
        let gate = SuspensionGate()
        fixture.beforePrepare = { await gate.suspend() }
        let changes = NotebookEditorChanges(source: "new source")
        let first = Task { try await storage.save(changes: changes, basedOn: baseline) }
        await gate.waitUntilEntered()
        do {
            _ = try await storage.save(changes: .init(source: "competing source"), basedOn: baseline)
            XCTFail("Async preparation released admission")
        } catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .busy) }
        first.cancel()
        gate.release()
        do { _ = try await first.value; XCTFail("Cancelled preparation dispatched") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertTrue(fixture.applyCalls.isEmpty)
        XCTAssertFalse(storage.hasUnresolvedSave)
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, baseline.revision)
    }

    func testRevocationDuringReadCannotPublishALateCapture() async throws {
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let gate = SuspensionGate()
        fixture.beforeRead = { await gate.suspend() }
        let task = Task { try await self.load(storage, fixture) }
        await gate.waitUntilEntered()
        storage.revoke()
        gate.release()
        do { _ = try await task.value; XCTFail("Revoked read published a capture") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .ownerRevoked) }
        XCTAssertNil(storage.currentSnapshot)
        XCTAssertEqual(fixture.projectCalls, 0)
        XCTAssertTrue(storage.isRevoked)
    }

    func testCancellationKeepsInflightSaveOwnedUntilReturnAndReconcilesSameID() async throws {
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let baseline = try await load(storage, fixture)
        let gate = SuspensionGate()
        fixture.beforeApply = { await gate.suspend(); try Task.checkCancellation() }
        let id = UUID()
        let changes = NotebookEditorChanges(operationID: id, source: "נשמר e\u{0301}")
        let task = Task { try await storage.save(changes: changes, basedOn: baseline) }
        await gate.waitUntilEntered()
        task.cancel()
        do { _ = try await load(storage, fixture); XCTFail("Cancellation released in-flight work before return") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .busy) }
        XCTAssertTrue(storage.hasUnresolvedSave)
        gate.release()
        do { _ = try await task.value; XCTFail("Unknown cancelled write was accepted") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertTrue(storage.hasUnresolvedSave)
        XCTAssertEqual(fixture.applyCalls.map(\.operationID), [id])
        fixture.beforeApply = nil
        let next = try fixture.snapshot(version: "version-2", text: changes.source!, unknown: true)
        fixture.reconcileResult = fixture.result(next, operationID: id)
        let accepted = try await storage.save(changes: changes, basedOn: baseline)
        XCTAssertEqual(Array(accepted.source.utf8), Array(changes.source!.utf8))
        XCTAssertEqual(fixture.applyCalls.map(\.operationID), [id])
        XCTAssertEqual(fixture.reconcileCalls.map(\.operationID), [id])
        let applied = try XCTUnwrap(fixture.applyCalls.first)
        let reconciled = try XCTUnwrap(fixture.reconcileCalls.first)
        XCTAssertEqual(reconciled.original.responses.blockQuery, applied.original.responses.blockQuery)
        XCTAssertEqual(reconciled.original.nativeVersion, applied.original.nativeVersion)
        XCTAssertEqual(Array(reconciled.text.utf8), Array(applied.text.utf8))
        XCTAssertFalse(storage.hasUnresolvedSave)
    }

    func testRevocationAfterReturnedWriteReceiptRetainsPendingAndDoesNotPublishSave() async throws {
        let fixture = try OriginalSDKFixtures()
        let storage = fixture.storage()
        let baseline = try await load(storage, fixture)
        let id = UUID()
        let next = try fixture.snapshot(version: "version-2", text: "written", unknown: true)
        fixture.applyResult = fixture.result(next, operationID: id)
        let gate = SuspensionGate()
        fixture.beforeApply = { await gate.suspend() }
        let task = Task {
            try await storage.save(changes: .init(operationID: id, source: "written"), basedOn: baseline)
        }
        await gate.waitUntilEntered()
        storage.revoke()
        gate.release()
        do { _ = try await task.value; XCTFail("Revoked owner reported a completed save") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .ownerRevoked) }
        XCTAssertTrue(storage.hasUnresolvedSave)
        XCTAssertEqual(storage.lastAcknowledgement?.operationID, id)
        XCTAssertEqual(storage.currentSnapshot?.nativeVersion, baseline.revision)
        XCTAssertEqual(fixture.applyCalls.map(\.operationID), [id])
    }

    func testRevocationDuringRegistryAwaitKeepsOriginalCreationAndReceipt() async throws {
        let fixture = try OriginalSDKFixtures()
        let request = NotebookEditorCreateRequest(title: "שלום", source: "new")
        let reference = try UnifiedDocumentReference(scope: fixture.scope,
            logicalID: request.operationID, nativeObjectID: "created-original")
        let snapshot = try fixture.snapshot(version: "created-version", text: request.source,
                                            title: request.title, reference: reference)
        fixture.createResult = fixture.creation(snapshot, operationID: request.operationID)
        let storage = fixture.storage()
        let gate = SuspensionGate()
        fixture.beforeRegister = { await gate.suspend() }
        let task = Task { try await storage.create(request: request) }
        await gate.waitUntilEntered()
        storage.revoke()
        gate.release()
        do { _ = try await task.value; XCTFail("Late registry callback published creation") }
        catch { XCTAssertEqual(error as? NotebookUnifiedEditorError, .ownerRevoked) }
        XCTAssertTrue(storage.hasUnresolvedCreation)
        XCTAssertEqual(storage.lastAcknowledgement?.operationID, request.operationID)
        XCTAssertEqual(fixture.creationCalls.map(\.logicalID), [request.operationID])
        XCTAssertEqual(fixture.registrationCalls, [reference])
        XCTAssertNil(storage.currentSnapshot)
    }
}

@MainActor
private final class AdmissionProbe: NotebookUnifiedOperationProvider {
    enum Failure: Error, Equatable { case noNativeTransport }
    var isCurrent = true
    var admissions = 0

    // This probe deliberately refuses before the native body. It establishes
    // consumer routing, not execution of a substitute SDK/store or native owner.
    func withOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            ManagedDocumentsAdapter, ManagedDocumentsOfflineQueue
        ) async throws -> Value
    ) async throws -> Value {
        admissions += 1
        throw Failure.noNativeTransport
    }
}

@MainActor
private final class SuspensionGate {
    private var entered = false
    private var entryWaiters: [CheckedContinuation<Void, Never>] = []
    private var suspended: CheckedContinuation<Void, Never>?

    func suspend() async {
        precondition(!entered)
        entered = true
        let waiters = entryWaiters
        entryWaiters.removeAll()
        for waiter in waiters { waiter.resume() }
        await withCheckedContinuation { suspended = $0 }
    }

    func waitUntilEntered() async {
        if entered { return }
        await withCheckedContinuation { entryWaiters.append($0) }
    }

    func release() {
        precondition(suspended != nil)
        let continuation = suspended
        suspended = nil
        continuation?.resume()
    }
}
