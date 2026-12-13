import CoreGraphics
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
/// journals. Suspended fixture callbacks cover reference registration and exact
/// source-operation readback; neither callback substitutes native storage.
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
        let sourceReadGate = RegistryGate()
        let sourceJournal = SourceOperationFixtureJournal(
            url: directory.appendingPathComponent("original-source-operation.json"))
        var sourceImportTask: Task<AnyManagedSourceOutcome, Error>?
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
            let fullExport = try await original.readExportSnapshot(reference)
            XCTAssertEqual(fullExport.reference, reference)
            XCTAssertFalse(fullExport.responses.identity.isEmpty)
            XCTAssertFalse(fullExport.responses.object.isEmpty)
            XCTAssertFalse(fullExport.responses.blockQuery.isEmpty)
            XCTAssertFalse(fullExport.responses.markdown.isEmpty)
            // Real PNG and PDF fixtures exercise the original image/file API and
            // exporter bytes. They do not replace any native document fields.
            let png = try Self.tinyPNG()
            let pdf = Self.tinyPDF()
            let pdfProvider = try XCTUnwrap(CGDataProvider(data: pdf as CFData))
            XCTAssertEqual(try XCTUnwrap(CGPDFDocument(pdfProvider)).numberOfPages, 1)
            for item in [(name: "original-image.png", mime: "image/png", bytes: png),
                         (name: "original-file.pdf", mime: "application/pdf", bytes: pdf)] {
                let file = directory.appendingPathComponent(item.name)
                try item.bytes.write(to: file, options: .atomic)
                try FileManager.default.setAttributes([.posixPermissions: 0o600], ofItemAtPath: file.path)
                let beforeAsset = try await original.readExportSnapshot(reference)
                let asset = try await workspace.performEditorOperation { service, _ in
                    let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                    return try await adapter.attachAsset(to: beforeAsset, operationID: UUID(),
                        fileURL: file, name: item.name, mime: item.mime, serverReadableConsent: true)
                }
                let page = try await original.readExportAssetPage(in: reference)
                XCTAssertTrue(page.assets.contains(asset))
                let bytes = try await original.readExportAsset(asset, in: reference)
                XCTAssertEqual(bytes, item.bytes)
                XCTAssertEqual(asset.sha256, AnyContentDigest.sha256(bytes))
                XCTAssertEqual(asset.mime, item.mime)
            }
            original.revoke()
            XCTAssertNil(firstPresentation.child)
            XCTAssertTrue(original.storage.isRevoked)
            XCTAssertTrue(original.session.isEditingAuthorityRevoked)
            XCTAssertEqual(Data(original.session.source.utf8), Data(openedSource.utf8))
            try original.unregisterAfterCallerDrain()
            XCTAssertFalse(original.isRegistered)
            XCTAssertTrue(workspace.isCurrent, "Closing a child must preserve the original parent.")
            do {
                _ = try await original.readExportSnapshot(reference)
                XCTFail("A retired child exported through an otherwise live native parent.")
            } catch let error as NotebookUnifiedEditorError {
                XCTAssertEqual(error, .ownerRevoked)
            }
            let stillThere = try await workspace.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                return try await adapter.read(reference)
            }
            XCTAssertEqual(stillThere.reference, reference)

            // The importer journal is a disposable file-backed TEST fixture.
            // It exercises this consumer's retained-byte/lifetime boundary without
            // claiming acceptance of PRO-02's production batch journal or dispatch.
            let sourceInput = try AnyManagedSourceInput(
                source: AnyManagedSourceKey(providerID: "notebook-native-host-acceptance",
                    workspaceID: spaceID, sourceNamespace: "disposable-original-input",
                    sourceID: "retired-child-import"),
                operationID: UUID().uuidString,
                payloadHash: AnyContentDigest.sha256(Data("original whole fixture manifest".utf8)),
                sourceHash: AnyContentDigest.sha256(Data("מקור עברי — e\u{301} / é".utf8)),
                title: "מקור שמור לפני מסירה", paragraph: "מקור עברי — e\u{301} / é")
            let importer = try await NotebookNativeManagedEditor.attach(
                workspace: workspace, workspaceID: spaceID,
                resolveReference: { _ in throw FixtureFailure.unexpectedRead },
                registerReference: { _ in throw FixtureFailure.unexpectedRegistration },
                revokeOriginalPresentation: {})
            let sourceOperation = try await importer.prepareSourceImport(
                sourceInput, serverReadableConsent: true,
                retainOperation: { operation, bytes in
                    try await sourceJournal.retain(operation, bytes: bytes)
                })
            let originalSourceBytes = try sourceOperation.serialized()
            let retainedSourceBytes = try await sourceJournal.read()
            XCTAssertEqual(retainedSourceBytes, originalSourceBytes)
            let restoredSource = try AnyManagedSourceOperation(restoring: retainedSourceBytes)
            XCTAssertEqual(restoredSource.fingerprint, sourceOperation.fingerprint)
            XCTAssertEqual(restoredSource.input.operationID, sourceInput.operationID)
            sourceImportTask = Task {
                do {
                    return try await importer.commitSourceImport(
                        sourceOperation, serverReadableConsent: true,
                        loadRetainedOperation: { _ in
                            let bytes = try await sourceJournal.read()
                            await sourceReadGate.waitUntilReleased()
                            return bytes
                        },
                        retainOutcome: { _ in
                            throw FixtureFailure.unexpectedSourceDispatch
                        })
                } catch {
                    sourceReadGate.operationFailed(error)
                    throw error
                }
            }
            let sourceReadEntered = await XCTWaiter.fulfillment(
                of: [sourceReadGate.entered], timeout: 10)
            guard sourceReadEntered == .completed else { throw FixtureFailure.registryNotEntered }
            if let failure = sourceReadGate.failure { throw failure }
            importer.revoke()
            XCTAssertTrue(workspace.isCurrent,
                "Retiring the child cannot borrow continuing authority from its live parent.")
            XCTAssertThrowsError(try importer.unregisterAfterCallerDrain()) { error in
                XCTAssertEqual(error as? NotebookUnifiedEditorError, .busy)
            }
            sourceReadGate.release()
            do {
                _ = try await sourceImportTask?.value
                XCTFail("A retired importer admitted dispatch after the original journal await.")
            } catch let error as NotebookUnifiedEditorError {
                XCTAssertEqual(error, .ownerRevoked)
            }
            sourceImportTask = nil
            let sourceBytesAfterRetirement = try await sourceJournal.read()
            XCTAssertEqual(sourceBytesAfterRetirement, originalSourceBytes)
            try importer.unregisterAfterCallerDrain()
            XCTAssertFalse(importer.isRegistered)
            XCTAssertTrue(workspace.isCurrent)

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
            sourceReadGate.release()
            sourceImportTask?.cancel()
            _ = try? await sourceImportTask?.value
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
        case unexpectedSourceDispatch, sourceBytesChanged
    }

    /// Only an acceptance callback boundary: production uses the caller's
    /// original durable journal. No replacement document store or ACK is created.
    private actor SourceOperationFixtureJournal {
        private let url: URL

        init(url: URL) { self.url = url }

        func retain(_ operation: AnyManagedSourceOperation, bytes: Data) throws {
            guard try operation.serialized() == bytes else {
                throw FixtureFailure.sourceBytesChanged
            }
            try bytes.write(to: url, options: .atomic)
            try FileManager.default.setAttributes([.posixPermissions: 0o600],
                                                  ofItemAtPath: url.path)
        }

        func read() throws -> Data { try Data(contentsOf: url) }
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

    private static func tinyPNG() throws -> Data {
        let image = UIGraphicsImageRenderer(size: CGSize(width: 2, height: 2)).image { context in
            context.cgContext.setFillColor(UIColor.black.cgColor)
            context.cgContext.fill(CGRect(x: 0, y: 0, width: 2, height: 2))
        }
        let bytes = try XCTUnwrap(image.pngData())
        XCTAssertNotNil(UIImage(data: bytes))
        return bytes
    }

    // Exact valid one-page fixture construction from the original SDK native acceptance.
    private static func tinyPDF() -> Data {
        let stream = "BT /F1 8 Tf 8 36 Td (Unified SDK asset) Tj ET\n"
        let objects = [
            "<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 160 80] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
            "<< /Length \(Data(stream.utf8).count) >>\nstream\n\(stream)endstream",
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
        ]
        var bytes = Data("%PDF-1.4\n".utf8)
        var offsets: [Int] = [0]
        for (index, object) in objects.enumerated() {
            offsets.append(bytes.count)
            bytes.append(contentsOf: "\(index + 1) 0 obj\n\(object)\nendobj\n".utf8)
        }
        let xref = bytes.count
        bytes.append(contentsOf: "xref\n0 \(objects.count + 1)\n0000000000 65535 f \n".utf8)
        for offset in offsets.dropFirst() {
            bytes.append(contentsOf: String(format: "%010lld 00000 n \n", Int64(offset)).utf8)
        }
        bytes.append(contentsOf: "trailer\n<< /Size \(objects.count + 1) /Root 1 0 R >>\nstartxref\n\(xref)\n%%EOF\n".utf8)
        return bytes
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
