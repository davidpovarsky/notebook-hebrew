import Foundation
import NotebookKit
import NotebookUnifiedDocuments
import NotebookUnifiedNativeHost
import PinkhaAnyEngine
import PinkhaAnyHost
import PinkhaAnyIntegration
import PinkhaAnyNative
import PinkhaAnyRuntime
import PinkhaAnyUI
import SwiftUI
import UIKit
import XCTest

/// Uses the original application, native binary, selected Space and protected
/// journals. The only suspended fixture boundary is the host's reference registry.
@MainActor
final class NotebookNativeManagedEditorHostedTests: XCTestCase {
    func testOriginalWorkspaceRevokesMountedEditorAndRetainsCommittedCreationAcrossReopen() async throws {
        guard AnyEmbeddedBuild.linked == .pinkhaUnifiedV1 else {
            XCTFail("This acceptance requires the original verified unified native artifact.")
            throw FixtureFailure.wrongNativeArtifact
        }
        let directory = FileManager.default.temporaryDirectory
            .appendingPathComponent("notebook-original-managed-" + UUID().uuidString, isDirectory: true)
        let credentialService = "io.notebook.native.editor.tests." + UUID().uuidString
        let application = try AnyNativeApplication(
            dataDirectory: directory, credentialService: credentialService)
        var lifetimes: [AnyUIPresentationLifetime] = []
        var diagnosticAccountID: String?
        var diagnosticSpaceID: String?
        let registry = RegistryGate()
        var creationTask: Task<Void, Error>?
        var drainTask: Task<Void, Never>?
        let firstPresentation = MountedPresentation()
        let pendingPresentation = MountedPresentation()
        do {
            try await application.start(network: .custom(nodeconfYAML: Self.offlineNodeConfiguration))
            let account = try await application.createAccount()
            diagnosticAccountID = account.id
            // Only this disposable account acknowledges its own original backup guard.
            try await application.acknowledgeRecoveryBackup(accountID: account.id)
            let spaceID = try await application.createSpace(name: "Disposable Notebook native host")
            diagnosticSpaceID = spaceID
            let owner = try await application.connectSpace(id: spaceID)
            let recovery = AnyNativeLibraryRecovery(workspace: owner.workspace)
            let lifetime = AnyUIPresentationLifetime()
            lifetimes.append(lifetime)
            let workspace = try await Self.attach(
                application: application, owner: owner, recovery: recovery, lifetime: lifetime)
            let seed = try await workspace.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                return try await adapter.create(.init(
                    logicalID: UUID(), title: "מסמך מקורי", initialParagraph: "בְּרֵאשִׁית — e\u{301} / é"))
            }
            let reference = seed.snapshot.reference
            let original = try await NotebookNativeManagedEditor.attach(
                workspace: workspace, workspaceID: spaceID,
                resolveReference: { id in
                    guard id == reference.logicalID else { throw FixtureFailure.wrongReference }
                    return reference
                },
                registerReference: { _ in throw FixtureFailure.unexpectedRegistration },
                revokeOriginalPresentation: { firstPresentation.revoke() })
            firstPresentation.mount(original.session)
            try await original.session.open(
                documentID: NotebookUnifiedEditorStorage.documentID(for: reference.logicalID))
            XCTAssertNotNil(firstPresentation.child)
            XCTAssertEqual(original.scope, reference.scope)
            let openedSource = original.session.source
            original.revoke()
            XCTAssertNil(firstPresentation.child)
            XCTAssertTrue(original.storage.isRevoked)
            XCTAssertTrue(original.session.isEditingAuthorityRevoked)
            XCTAssertEqual(Data(original.session.source.utf8), Data(openedSource.utf8))
            try original.unregisterAfterCallerDrain()
            XCTAssertFalse(original.isRegistered)
            XCTAssertTrue(workspace.isCurrent, "Closing a child must preserve the original parent.")
            let stillThere = try await workspace.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                return try await adapter.read(reference)
            }
            XCTAssertEqual(stillThere.reference, reference)

            let operationID = UUID()
            let request = NotebookEditorCreateRequest(
                operationID: operationID, title: "יצירה עם קבלה נשמרת",
                source: "טיוטה מקורית — e\u{301} / é — תמונה וקובץ נשארים בבעלות המקור",
                reservedDocumentID: NotebookUnifiedEditorStorage.documentID(for: operationID))
            var committedReference: UnifiedDocumentReference?
            let pending = try await NotebookNativeManagedEditor.attach(
                workspace: workspace, workspaceID: spaceID,
                resolveReference: { _ in throw FixtureFailure.unexpectedRead },
                registerReference: { reference in
                    committedReference = reference
                    // Native creation and its validated original ACK already finished.
                    // This real host callback deliberately has not completed registration.
                    await registry.waitUntilReleased()
                },
                revokeOriginalPresentation: { pendingPresentation.revoke() })
            pendingPresentation.mount(pending.session)
            creationTask = Task {
                do { try await pending.session.create(request) }
                catch { registry.operationFailed(error); throw error }
            }
            let entered = await XCTWaiter.fulfillment(of: [registry.entered], timeout: 30)
            guard entered == .completed else { throw FixtureFailure.registryNotEntered }
            if let failure = registry.failure { throw failure }
            let acknowledged = try XCTUnwrap(pending.storage.lastAcknowledgement)
            XCTAssertEqual(acknowledged.operationID, operationID)
            XCTAssertEqual(acknowledged.strength, .historicalCreation)
            XCTAssertFalse(acknowledged.nativeResponse.isEmpty)
            XCTAssertTrue(pending.session.isBusy)
            XCTAssertNotNil(pendingPresentation.child)

            lifetime.revoke()
            // All fences and removal are synchronous, before native drain is awaited.
            XCTAssertFalse(pending.isCurrent)
            XCTAssertTrue(pending.storage.isRevoked)
            XCTAssertTrue(pending.session.isEditingAuthorityRevoked)
            XCTAssertNil(pendingPresentation.child)
            XCTAssertEqual(pendingPresentation.revocations, 1)
            XCTAssertThrowsError(try pending.unregisterAfterCallerDrain()) { error in
                XCTAssertEqual(error as? NotebookUnifiedEditorError, .busy)
            }
            XCTAssertTrue(pending.isRegistered)
            let drained = XCTestExpectation(description: "Original workspace drained")
            drainTask = Task {
                await lifetime.drain()
                drained.fulfill()
            }
            let premature = await XCTWaiter.fulfillment(of: [drained], timeout: 0.05)
            XCTAssertEqual(premature, .timedOut,
                "The original native drain must retain the admitted registry await.")
            registry.release()
            do {
                try await creationTask?.value
                XCTFail("A retired owner published the late registered creation.")
            } catch {
                // A cancelled/retired return is not proof that the native creation rolled back.
            }
            creationTask = nil
            await drainTask?.value
            drainTask = nil
            XCTAssertFalse(pending.session.isBusy)
            XCTAssertNil(pending.session.document)
            XCTAssertTrue(pending.storage.hasUnresolvedCreation)
            XCTAssertTrue(pending.session.hasUnacknowledgedCreation)
            XCTAssertEqual(pending.session.pendingCreationOperationID, operationID)
            XCTAssertEqual(pending.storage.lastAcknowledgement?.operationID, operationID)
            let retained = try pending.session.capturePendingCreationRecovery()
            XCTAssertEqual(retained.request, request)
            XCTAssertEqual(Data(retained.latestDraft.source.utf8), Data(request.source.utf8))
            try pending.unregisterAfterCallerDrain()
            XCTAssertFalse(pending.isRegistered)
            XCTAssertEqual(pendingPresentation.revocations, 1)

            // Reopen the same original account/Space, with its original recovery owner.
            // Reconcile the exact creation ID/input; do not issue another create or edit.
            try await application.closeSpace()
            await application.stop()
            try await application.start(network: .custom(nodeconfYAML: Self.offlineNodeConfiguration))
            let reopenedAccount = try await application.openSavedAccount(id: account.id)
            XCTAssertEqual(reopenedAccount.id, account.id)
            let reopenedOwner = try await application.connectSpace(id: spaceID)
            let reopenedLifetime = AnyUIPresentationLifetime()
            lifetimes.append(reopenedLifetime)
            let reopened = try await Self.attach(application: application, owner: reopenedOwner,
                recovery: recovery, lifetime: reopenedLifetime)
            let receipt = try await reopened.reconcile(
                creationID: operationID, title: request.title, initialParagraph: request.source)
            let originalReceipt = try XCTUnwrap(receipt)
            let createdReference = try XCTUnwrap(committedReference)
            XCTAssertEqual(originalReceipt.creationID, operationID)
            XCTAssertEqual(originalReceipt.objectID, createdReference.nativeObjectID)
            let persisted = try await reopened.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                return try await adapter.read(createdReference)
            }
            XCTAssertEqual(persisted.reference, createdReference)
            let paragraph = try XCTUnwrap(persisted.editableTextBlocks.first)
            XCTAssertEqual(Data(paragraph.text.utf8), Data(request.source.utf8))
            XCTAssertTrue(pending.session.isEditingAuthorityRevoked)

            for lifetime in lifetimes { lifetime.revoke(); await lifetime.drain() }
            try await application.closeSpace()
            await application.stop()
            try AnyNativeCredentialVault(service: credentialService).remove(accountID: account.id)
            try await AnyProtectedCreationJournal.removeAccountData(accountID: account.id)
            try FileManager.default.removeItem(at: directory)
        } catch {
            registry.release()
            creationTask?.cancel()
            _ = try? await creationTask?.value
            await drainTask?.value
            firstPresentation.revoke()
            pendingPresentation.revoke()
            for lifetime in lifetimes { lifetime.revoke(); await lifetime.drain() }
            try? await application.closeSpace()
            await application.stop()
            // Preserve this disposable original native fixture and journal on failure.
            // Retain the same private fixture descriptor pattern used by original
            // UnifiedDocumentsNativeHostedTests; no key or recovery phrase is exported.
            let evidence = directory.appendingPathComponent("failure-evidence", isDirectory: true)
            do {
                try FileManager.default.createDirectory(at: evidence, withIntermediateDirectories: true,
                    attributes: [.posixPermissions: 0o700])
                let descriptor = ["credentialService": credentialService,
                    "accountID": diagnosticAccountID ?? "", "spaceID": diagnosticSpaceID ?? "",
                    "errorType": String(reflecting: type(of: error))]
                let path = evidence.appendingPathComponent("synthetic-owner.json")
                try JSONSerialization.data(withJSONObject: descriptor, options: [.sortedKeys])
                    .write(to: path, options: .atomic)
                try FileManager.default.setAttributes([.posixPermissions: 0o600], ofItemAtPath: path.path)
            } catch {
                XCTFail("Could not persist the private native fixture descriptor.")
            }
            // No credential or recovery material is printed.
            print("Retained Notebook native fixture: " + directory.path)
            throw error
        }
    }

    private static func attach(application: AnyNativeApplication,
                               owner: AnyNativeWorkspaceOwner,
                               recovery: AnyNativeLibraryRecovery,
                               lifetime: AnyUIPresentationLifetime) async throws -> AnyNativeManagedWorkspace {
        let networkID = try await application.selectedDestinationNetworkID(expectedSession: owner.session)
        return try await AnyNativeManagedWorkspace.attach(owner: owner, recovery: recovery,
            lifetime: lifetime, expectedNetworkID: networkID, closeWorkspace: {
                guard let current = await application.currentWorkspace(),
                      current.session === owner.session else { return }
                lifetime.revoke()
                await lifetime.drain()
                try? await application.closeSpace()
            })
    }

    private enum FixtureFailure: Error {
        case wrongNativeArtifact, wrongReference, unexpectedRegistration, unexpectedRead, registryNotEntered
    }

    @MainActor
    private final class RegistryGate {
        let entered = XCTestExpectation(description: "Original host registry await entered")
        private var released = false
        private var enteredOnce = false
        private(set) var failure: (any Error)?
        private var continuation: CheckedContinuation<Void, Never>?

        func waitUntilReleased() async {
            if !enteredOnce { enteredOnce = true; entered.fulfill() }
            guard !released else { return }
            await withCheckedContinuation { continuation = $0 }
        }

        func operationFailed(_ error: any Error) {
            failure = error
            if !enteredOnce { enteredOnce = true; entered.fulfill() }
        }

        func release() {
            released = true
            let pending = continuation
            continuation = nil
            pending?.resume()
        }
    }

    @MainActor
    private final class MountedPresentation {
        let parent = UIViewController()
        private(set) var child: UIHostingController<NotebookEditorView>?
        private(set) var revocations = 0

        func mount(_ session: NotebookEditorSession) {
            parent.loadViewIfNeeded()
            let host = UIHostingController(rootView: NotebookEditorView(session: session))
            parent.addChild(host)
            parent.view.addSubview(host.view)
            host.view.frame = CGRect(x: 0, y: 0, width: 768, height: 1024)
            host.didMove(toParent: parent)
            host.view.layoutIfNeeded()
            child = host
        }

        func revoke() {
            guard let child else { return }
            revocations += 1
            child.willMove(toParent: nil)
            child.view.removeFromSuperview()
            child.removeFromParent()
            self.child = nil
        }
    }

    // Exact placeholder network from the original Any managed owner acceptance.
    private static let offlineNodeConfiguration = """
    networkId: N9DU6hLkTAbvcpji3TCKPPd3UQWKGyzUxGmgJEyvhByqAjfD
    nodes:
      - peerId: FAKE_PEER_ID1
        addresses: [lol1-any-sync-node1.somefakesite.com:6666]
        types: [tree]
      - peerId: FAKE_PEER_ID2
        addresses: [lol1-file13.somefakesite.com:6666]
        types: [file]
      - peerId: FAKE_PEER_ID3
        addresses: [lol1-coord1.somefakesite.com:6666]
        types: [coordinator]
      - peerId: FAKE_PEER_ID4
        addresses: [lol1-cons1.somefakesite.com:6666]
        types: [consensus]
    """
}
