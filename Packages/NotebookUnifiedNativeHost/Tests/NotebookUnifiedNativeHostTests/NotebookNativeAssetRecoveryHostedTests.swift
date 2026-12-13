import Foundation
import NotebookUnifiedDocuments
import NotebookUnifiedNativeHost
import PinkhaAnyEngine
import PinkhaAnyHost
import PinkhaAnyIntegration
import PinkhaAnyNative
import PinkhaAnyRuntime
import PinkhaAnyUI
import UnifiedDocumentsSDK
import XCTest

/// A separate native successor requiring original producer 3f00685. The older
/// PNG/PDF fixture remains frozen. This exercises the real uploader/status path
/// after consumer retention fails; it does not inject a lost network response.
@MainActor
final class NotebookNativeAssetRecoveryHostedTests: XCTestCase {
    func testAbsentStatusAndFailedRetentionRecoverWithoutFreshAttachment() async throws {
        guard AnyEmbeddedBuild.linked == .pinkhaUnifiedV1 else {
            throw FixtureFailure.wrongNativeArtifact
        }
        guard await AnyEmbeddedRuntime.shared.currentSession() == nil else {
            throw FixtureFailure.occupiedRuntime
        }
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(
            "notebook-native-asset-recovery-" + UUID().uuidString, isDirectory: true)
        try Self.createPrivateDirectory(directory)
        let application = try AnyNativeApplication(dataDirectory: directory,
            credentialService: "io.notebook.native.asset-recovery." + UUID().uuidString)
        let lifetime = AnyUIPresentationLifetime()
        do {
            try await application.start(network: .custom(nodeconfYAML: Self.offlineNodeConfiguration),
                                        managedReadPolicy: .accountACLv1)
            let account = try await application.createAccount()
            try await application.acknowledgeRecoveryBackup(accountID: account.id)
            let spaceID = try await application.createSpace(name: "Notebook asset recovery fixture")
            let owner = try await application.connectSpace(id: spaceID)
            let recovery = AnyNativeLibraryRecovery(workspace: owner.workspace)
            let networkID = try await application.selectedDestinationNetworkID(expectedSession: owner.session)
            let workspace = try await AnyNativeManagedWorkspace.attach(owner: owner, recovery: recovery,
                lifetime: lifetime, expectedNetworkID: networkID, closeWorkspace: {
                    guard let current = await application.currentWorkspace(),
                          current.session === owner.session else { return }
                    lifetime.revoke()
                    await lifetime.drain()
                    try? await application.closeSpace()
                })
            let editor = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            let seed = try await Self.createDocument(workspace: workspace, editor: editor,
                workspaceID: spaceID, directory: directory.appendingPathComponent("source"),
                title: "שחזור קבלה מקורית", paragraph: "מסמך מקורי — e\u{301} / é")
            let sourceEvidence = try await seed.journal.retainedBytes()
            let originalSnapshot = try await editor.readExportSnapshot(seed.reference)
            let originalBytes = try XCTUnwrap(Data(base64Encoded:
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgKD/zHwAEAQJDQpWkbwAAAABJRU5ErkJggg=="))
            let originalName = "תמונה e\u{301}.png"
            let originalMIME = "image/png"
            let originalFile = directory.appendingPathComponent(originalName)
            try Self.writePrivate(originalBytes, to: originalFile)
            let operationID = UUID()
            let journal = AssetOutcomeJournal(directory: directory)
            let initialPage = try await editor.readExportAssetPage(in: seed.reference)
            XCTAssertTrue(initialPage.assets.isEmpty)
            XCTAssertNil(initialPage.nextCursor)

            // Status for an unreserved operation must not call the caller's
            // receipt retention, create an attachment or move document content.
            let absent = try await editor.reconcileImportedAsset(to: originalSnapshot,
                operationID: operationID, fileURL: originalFile, name: originalName,
                mime: originalMIME, serverReadableConsent: true,
                retainOutcome: { _ in throw FixtureFailure.unexpectedRecoveryCallback })
            XCTAssertNil(absent)
            let afterAbsence = try await editor.readExportSnapshot(seed.reference)
            let absentPage = try await editor.readExportAssetPage(in: seed.reference)
            XCTAssertEqual(afterAbsence.nativeVersion, originalSnapshot.nativeVersion)
            XCTAssertEqual(Data(afterAbsence.markdown.utf8), Data(originalSnapshot.markdown.utf8))
            XCTAssertTrue(absentPage.assets.isEmpty)
            XCTAssertNil(absentPage.nextCursor)

            // The actual original upload finishes, but the consumer callback
            // fails BEFORE retaining its receipt. No receipt is fabricated or
            // saved from this callback, and no replacement UUID is introduced.
            do {
                _ = try await editor.attachImportedAsset(to: originalSnapshot,
                    operationID: operationID, fileURL: originalFile, name: originalName,
                    mime: originalMIME, serverReadableConsent: true,
                    retainOutcome: { _ in throw FixtureFailure.retainOutcomeFailed })
                XCTFail("The failed consumer retention was reported as accepted.")
            } catch FixtureFailure.retainOutcomeFailed { }
            XCTAssertTrue(editor.isCurrent)
            XCTAssertTrue(workspace.isCurrent)

            // Advance the real document through the original public SDK. Status
            // must still use the pre-upload snapshot and its exact old version.
            let beforeEdit = try await editor.readExportSnapshot(seed.reference)
            let blockID = try XCTUnwrap(beforeEdit.editableTextBlocks.first?.id)
            let editOperationID = UUID()
            let laterText = "תוכן חדש שנכתב אחרי ההעלאה — נשמר ללא שינוי"
            _ = try await workspace.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                let edit = try adapter.prepareTextEdit(in: beforeEdit, blockID: blockID,
                    text: laterText, operationID: editOperationID)
                return try await adapter.apply(edit)
            }
            let current = try await editor.readExportSnapshot(seed.reference)
            XCTAssertNotEqual(current.nativeVersion, originalSnapshot.nativeVersion)
            XCTAssertEqual(Data((current.blocks.first { $0.id == blockID }?.text ?? "").utf8),
                           Data(laterText.utf8))

            // Recovery retains the original verified outcome, then retires this
            // child. The method must refuse final delivery despite that retained
            // status, while the original workspace and upload stay intact.
            do {
                _ = try await editor.reconcileImportedAsset(to: originalSnapshot,
                    operationID: operationID, fileURL: originalFile, name: originalName,
                    mime: originalMIME, serverReadableConsent: true, retainOutcome: { original in
                        try await journal.retain(original, operationID: operationID)
                        await MainActor.run { editor.revoke() }
                    })
                XCTFail("A retired child delivered recovered status.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            let retained = try await journal.read(operationID)
            let receiptBytes = try await journal.readBytes(operationID)
            XCTAssertEqual(retained.objectID, seed.reference.nativeObjectID)
            XCTAssertEqual(Data(retained.name.utf8), Data(originalName.utf8))
            XCTAssertEqual(retained.mime, originalMIME)
            XCTAssertEqual(retained.size, Int64(originalBytes.count))
            XCTAssertEqual(retained.sha256, AnyContentDigest.sha256(originalBytes))
            XCTAssertFalse(editor.isCurrent)
            XCTAssertTrue(workspace.isCurrent)
            do {
                _ = try await editor.reconcileImportedAsset(to: originalSnapshot,
                    operationID: operationID, fileURL: originalFile, name: originalName,
                    mime: originalMIME, serverReadableConsent: true,
                    retainOutcome: { _ in throw FixtureFailure.unexpectedRecoveryCallback })
                XCTFail("Retired child entered recovery through a live parent.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            try editor.unregisterAfterCallerDrain()

            // A new child uses the SAME original owner/run, not a recreated
            // application. Status is repeatable and neither creates a second
            // attachment nor changes the later document or caller evidence.
            let successor = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            let recovered = try await successor.reconcileImportedAsset(to: originalSnapshot,
                operationID: operationID, fileURL: originalFile, name: originalName,
                mime: originalMIME, serverReadableConsent: true, retainOutcome: { original in
                    let existing = try await journal.read(operationID)
                    guard original == existing else { throw FixtureFailure.changedSourceBytes }
                })
            XCTAssertEqual(recovered, retained)
            let page = try await successor.readExportAssetPage(in: seed.reference)
            XCTAssertEqual(page.assets, [retained])
            XCTAssertNil(page.nextCursor)
            let exported = try await successor.readExportAsset(retained, in: seed.reference)
            XCTAssertEqual(exported, originalBytes)
            let after = try await successor.readExportSnapshot(seed.reference)
            XCTAssertEqual(after.reference, current.reference)
            XCTAssertEqual(after.nativeVersion, current.nativeVersion)
            XCTAssertEqual(Data(after.markdown.utf8), Data(current.markdown.utf8))
            let receiptAfter = try await journal.readBytes(operationID)
            let sourceAfter = try await seed.journal.retainedBytes()
            XCTAssertEqual(receiptAfter, receiptBytes)
            XCTAssertEqual(sourceAfter, sourceEvidence)
            XCTAssertEqual(try Data(contentsOf: originalFile), originalBytes)
            successor.revoke()
            try successor.unregisterAfterCallerDrain()
            XCTAssertFalse(successor.isRegistered)
            XCTAssertTrue(workspace.isCurrent)
            lifetime.revoke()
            await lifetime.drain()
            try await application.closeSpace()
            await application.stop()
        } catch {
            lifetime.revoke()
            await lifetime.drain()
            try? await application.closeSpace()
            await application.stop()
            throw error
        }
    }

    private static func attach(workspace: AnyNativeManagedWorkspace, workspaceID: String) async throws
        -> NotebookNativeManagedEditor {
        try await NotebookNativeManagedEditor.attach(workspace: workspace, workspaceID: workspaceID,
            resolveReference: { _ in throw FixtureFailure.unexpectedReferenceRead },
            registerReference: { _ in throw FixtureFailure.unexpectedRegistration },
            revokeOriginalPresentation: {})
    }

    private static func createDocument(
        workspace: AnyNativeManagedWorkspace, editor: NotebookNativeManagedEditor,
        workspaceID: String, directory: URL, title: String, paragraph: String
    ) async throws -> SourceSeed {
        try createPrivateDirectory(directory)
        let journal = SourceJournal(directory: directory)
        let source = try AnyManagedSourceKey(providerID: "notebook-native-managed-assets",
            workspaceID: workspaceID, sourceNamespace: "disposable-original-input",
            sourceID: "fixture/" + UUID().uuidString)
        let input = try AnyManagedSourceInput(source: source, operationID: UUID().uuidString,
            payloadHash: AnyContentDigest.sha256(Data((title + "\n" + paragraph).utf8)),
            sourceHash: AnyContentDigest.sha256(Data(paragraph.utf8)),
            title: title, paragraph: paragraph)
        let operation = try await editor.prepareSourceImport(input, serverReadableConsent: true,
            retainOperation: { operation, bytes in try await journal.retain(operation, bytes: bytes) })
        let outcome = try await editor.commitSourceImport(operation, serverReadableConsent: true,
            loadRetainedOperation: { _ in try await journal.readOperation() },
            retainOutcome: { outcome in try await journal.retainOutcome(outcome) })
        XCTAssertEqual(outcome.state, .committed)
        XCTAssertEqual(outcome.acknowledgement, .signedLocalCommit)
        XCTAssertEqual(outcome.operationID, input.operationID)
        XCTAssertEqual(outcome.fingerprint, operation.fingerprint)
        XCTAssertNotNil(outcome.changeID)
        let storedOperation = try await journal.readOperation()
        XCTAssertEqual(storedOperation, try operation.serialized())
        let reference = try await workspace.performEditorOperation { service, _ in
            let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: workspaceID)
            return try await adapter.resolve(nativeObjectID: outcome.reference.objectID)
        }
        XCTAssertEqual(reference.logicalID, outcome.reference.logicalID)
        return SourceSeed(reference: reference, journal: journal)
    }

    private struct SourceSeed: Sendable {
        let reference: UnifiedDocumentReference
        let journal: SourceJournal
    }

    private enum FixtureFailure: Error {
        case wrongNativeArtifact, occupiedRuntime, unexpectedReferenceRead
        case unexpectedRegistration, changedSourceBytes, unexpectedRetirement
        case unexpectedRecoveryCallback, retainOutcomeFailed
    }

    /// Selected verified callback fields for this test only; this is neither
    /// an original wire response nor a replay authority/production batch ledger.
    private struct StoredOutcome: Codable, Sendable {
        let state: String
        let acknowledgement: String?
        let operationID: String?
        let fingerprint: String?
        let changeID: String?
        let logicalID: UUID
        let objectID: String
    }

    private actor SourceJournal {
        private let operationURL: URL
        private let outcomeURL: URL

        init(directory: URL) {
            operationURL = directory.appendingPathComponent("original-source-operation.json")
            outcomeURL = directory.appendingPathComponent("verified-outcome-fixture-fields.json")
        }

        func retain(_ operation: AnyManagedSourceOperation, bytes: Data) throws {
            guard try operation.serialized() == bytes else { throw FixtureFailure.changedSourceBytes }
            try Self.writePrivate(bytes, to: operationURL)
        }

        func readOperation() throws -> Data { try Data(contentsOf: operationURL) }

        func retainOutcome(_ outcome: AnyManagedSourceOutcome) throws {
            let record = StoredOutcome(state: outcome.state.rawValue,
                acknowledgement: outcome.acknowledgement?.rawValue,
                operationID: outcome.operationID, fingerprint: outcome.fingerprint,
                changeID: outcome.changeID, logicalID: outcome.reference.logicalID,
                objectID: outcome.reference.objectID)
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.sortedKeys]
            try Self.writePrivate(encoder.encode(record), to: outcomeURL)
        }

        func retainedBytes() throws -> [Data] {
            [try Data(contentsOf: operationURL), try Data(contentsOf: outcomeURL)]
        }

        private static func writePrivate(_ bytes: Data, to url: URL) throws {
            try bytes.write(to: url, options: .atomic)
            try FileManager.default.setAttributes([.posixPermissions: 0o600,
                .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication],
                ofItemAtPath: url.path)
            let handle = try FileHandle(forWritingTo: url)
            defer { try? handle.close() }
            try handle.synchronize()
        }
    }

    /// The original Codable asset reference is retained without a replacement
    /// schema. This test journal is not PRO-02's durable item/batch ledger.
    private actor AssetOutcomeJournal {
        private let directory: URL

        init(directory: URL) { self.directory = directory }

        func retain(_ original: AnyManagedAssetReference, operationID: UUID) throws {
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.sortedKeys]
            let url = outcomeURL(operationID)
            try encoder.encode(original).write(to: url, options: .atomic)
            try FileManager.default.setAttributes([.posixPermissions: 0o600,
                .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication],
                ofItemAtPath: url.path)
            let handle = try FileHandle(forWritingTo: url)
            defer { try? handle.close() }
            try handle.synchronize()
        }

        func readBytes(_ operationID: UUID) throws -> Data {
            try Data(contentsOf: outcomeURL(operationID))
        }

        func read(_ operationID: UUID) throws -> AnyManagedAssetReference {
            try JSONDecoder().decode(AnyManagedAssetReference.self, from: readBytes(operationID))
        }

        private func outcomeURL(_ operationID: UUID) -> URL {
            directory.appendingPathComponent("original-asset-outcome-" + operationID.uuidString + ".json")
        }
    }

    private static func createPrivateDirectory(_ url: URL) throws {
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: false,
            attributes: [.posixPermissions: 0o700,
                         .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication])
    }

    private static func writePrivate(_ bytes: Data, to url: URL) throws {
        try bytes.write(to: url, options: .atomic)
        try FileManager.default.setAttributes([.posixPermissions: 0o600,
            .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication],
            ofItemAtPath: url.path)
        let handle = try FileHandle(forWritingTo: url)
        defer { try? handle.close() }
        try handle.synchronize()
    }

    // Same original disposable-network setup as the existing native fixtures.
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
