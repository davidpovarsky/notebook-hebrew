import CoreGraphics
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

/// Real ordinary managed attachments through the original application/workspace.
/// Source-v1 creates the documents; the public original adapter uploads the
/// assets. Export then crosses Notebook's actual owner/admission boundary.
/// This is neither a structural managed_asset fixture nor a batch-ACK ledger.
@MainActor
final class NotebookNativeManagedAssetsHostedTests: XCTestCase {
    func testOriginalPNGAndPDFExportPreservesBytesAndRefusesRetiredChild() async throws {
        guard AnyEmbeddedBuild.linked == .pinkhaUnifiedV1 else {
            throw FixtureFailure.wrongNativeArtifact
        }
        guard await AnyEmbeddedRuntime.shared.currentSession() == nil else {
            throw FixtureFailure.occupiedRuntime
        }
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(
            "notebook-native-managed-assets-" + UUID().uuidString, isDirectory: true)
        try Self.createPrivateDirectory(directory)
        let application = try AnyNativeApplication(dataDirectory: directory,
            credentialService: "io.notebook.native.managed-assets." + UUID().uuidString)
        let lifetime = AnyUIPresentationLifetime()
        do {
            try await application.start(network: .custom(nodeconfYAML: Self.offlineNodeConfiguration),
                                        managedReadPolicy: .accountACLv1)
            let account = try await application.createAccount()
            // Only this fresh disposable fixture account acknowledges its backup.
            try await application.acknowledgeRecoveryBackup(accountID: account.id)
            let spaceID = try await application.createSpace(name: "Notebook managed asset fixture")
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
            let writer = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            let paragraph = "תמונה וקובץ מקוריים — e\u{301} / é — 📝"
            let seed = try await Self.createDocument(workspace: workspace, editor: writer,
                workspaceID: spaceID, directory: directory.appendingPathComponent("source"),
                title: "ייצוא בינארי מקורי", paragraph: paragraph)
            let beforeUpload = try await writer.readExportSnapshot(seed.reference)
            let paragraphID = try XCTUnwrap(beforeUpload.blocks.first {
                $0.type == "paragraph" && $0.parentID.isEmpty
            }?.id)
            XCTAssertEqual(beforeUpload.reference.scope.accountID, account.id)
            XCTAssertEqual(beforeUpload.reference.scope.spaceID, spaceID)

            // The PNG is the original ManagedAssetsBindingTests fixture. The
            // PDF bytes use the original UnifiedDocumentsNativeHostedTests
            // tinyPDF producer below, and both are parsed by Apple before upload.
            let pngBytes = try XCTUnwrap(Data(base64Encoded:
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgKD/zHwAEAQJDQpWkbwAAAABJRU5ErkJggg=="))
            let pngProvider = try XCTUnwrap(CGDataProvider(data: pngBytes as CFData))
            let png = try XCTUnwrap(CGImage(pngDataProviderSource: pngProvider,
                decode: nil, shouldInterpolate: false, intent: .defaultIntent))
            XCTAssertEqual(png.width, 1)
            XCTAssertEqual(png.height, 1)
            let pdfBytes = Self.tinyPDF()
            let pdfProvider = try XCTUnwrap(CGDataProvider(data: pdfBytes as CFData))
            let pdf = try XCTUnwrap(CGPDFDocument(pdfProvider))
            XCTAssertEqual(pdf.numberOfPages, 1)
            let inputs = [
                AssetInput(name: "תמונה מקורית.png", mime: "image/png", bytes: pngBytes),
                AssetInput(name: "מסמך מצורף.pdf", mime: "application/pdf", bytes: pdfBytes),
            ]
            // A second real signed document in the same workspace distinguishes
            // document identity from account/Space/owner admission.
            let other = try await Self.createDocument(workspace: workspace, editor: writer,
                workspaceID: spaceID, directory: directory.appendingPathComponent("other-source"),
                title: "מסמך אחר", paragraph: "אין כאן קבצים")
            let assetJournal = AssetOutcomeJournal(directory: directory)
            var uploaded: [AnyManagedAssetReference] = []
            var assetOperationIDs: [UUID] = []
            for input in inputs {
                let url = directory.appendingPathComponent(input.name)
                try Self.writePrivate(input.bytes, to: url)
                // Each original upload reads the current snapshot and uses its
                // native CAS; no version or asset reference is synthesized.
                let selectedSnapshot = try await writer.readExportSnapshot(seed.reference)
                let operationID = UUID()
                let retireAfterVerifiedUpload = input.mime == "application/pdf"
                do {
                    let accepted = try await writer.attachImportedAsset(to: selectedSnapshot,
                        operationID: operationID, fileURL: url, name: input.name, mime: input.mime,
                        serverReadableConsent: true, retainOutcome: { original in
                            try await assetJournal.retain(original, operationID: operationID)
                            if retireAfterVerifiedUpload {
                                await MainActor.run { writer.revoke() }
                            }
                        })
                    if retireAfterVerifiedUpload {
                        XCTFail("A retired child delivered the completed PDF upload.")
                    }
                    let retained = try await assetJournal.read(operationID)
                    XCTAssertEqual(accepted, retained)
                } catch NotebookUnifiedEditorError.ownerRevoked {
                    guard retireAfterVerifiedUpload else { throw FixtureFailure.unexpectedRetirement }
                }
                // In the PDF case the method was refused AFTER original upload
                // and receipt retention. Read that actual receipt; never re-upload
                // or create a replacement operation to turn refusal into success.
                let asset = try await assetJournal.read(operationID)
                XCTAssertEqual(asset.objectID, seed.reference.nativeObjectID)
                XCTAssertEqual(asset.name, input.name)
                XCTAssertEqual(asset.mime, input.mime)
                XCTAssertEqual(asset.size, Int64(input.bytes.count))
                XCTAssertEqual(asset.sha256, AnyContentDigest.sha256(input.bytes))
                uploaded.append(asset)
                assetOperationIDs.append(operationID)
            }
            XCTAssertFalse(writer.isCurrent)
            XCTAssertTrue(workspace.isCurrent)
            try writer.unregisterAfterCallerDrain()
            XCTAssertFalse(writer.isRegistered)
            let reader = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            var assetEvidence: [Data] = []
            for operationID in assetOperationIDs {
                assetEvidence.append(try await assetJournal.readBytes(operationID))
            }
            let sourceEvidence = try await seed.journal.retainedBytes()
            let otherEvidence = try await other.journal.retainedBytes()
            let snapshot = try await reader.readExportSnapshot(seed.reference)
            XCTAssertEqual(snapshot.reference, seed.reference)
            XCTAssertEqual(snapshot.title, beforeUpload.title)
            XCTAssertEqual(Data((snapshot.blocks.first { $0.id == paragraphID }?.text ?? "").utf8),
                           Data(paragraph.utf8))
            let page = try await reader.readExportAssetPage(in: seed.reference)
            XCTAssertEqual(page.assets.count, 2)
            XCTAssertEqual(Set(page.assets.map(\.fileID)), Set(uploaded.map(\.fileID)))
            XCTAssertNil(page.nextCursor)
            for (asset, input) in zip(uploaded, inputs) {
                XCTAssertTrue(page.assets.contains(asset))
                let exported = try await reader.readExportAsset(asset, in: seed.reference)
                XCTAssertEqual(exported, input.bytes)
                XCTAssertEqual(AnyContentDigest.sha256(exported), asset.sha256)
            }
            do {
                _ = try await reader.readExportAsset(uploaded[0], in: other.reference)
                XCTFail("An asset crossed into another signed document in the same workspace.")
            } catch UnifiedDocumentFailure.invalidReference { }
            let relabelled = try UnifiedDocumentReference(scope: seed.reference.scope,
                logicalID: UUID(), nativeObjectID: seed.reference.nativeObjectID)
            do {
                _ = try await reader.readExportAssetPage(in: relabelled)
                XCTFail("Asset listing accepted a relabelled native document.")
            } catch UnifiedDocumentFailure.invalidReference { }

            reader.revoke()
            XCTAssertFalse(reader.isCurrent)
            XCTAssertTrue(workspace.isCurrent)
            do {
                _ = try await reader.readExportSnapshot(seed.reference)
                XCTFail("A retired child exported a snapshot through its live parent.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            do {
                _ = try await reader.readExportAssetPage(in: seed.reference)
                XCTFail("A retired child listed assets through its live parent.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            do {
                _ = try await reader.readExportAsset(uploaded[0], in: seed.reference)
                XCTFail("A retired child read an asset through its live parent.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            try reader.unregisterAfterCallerDrain()
            XCTAssertFalse(reader.isRegistered)

            // Retirement is a child fence, not asset deletion or source replay.
            let successor = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            let retainedPage = try await successor.readExportAssetPage(in: seed.reference)
            XCTAssertEqual(Set(retainedPage.assets.map(\.fileID)), Set(uploaded.map(\.fileID)))
            XCTAssertEqual(retainedPage.assets.count, uploaded.count)
            XCTAssertNil(retainedPage.nextCursor)
            for (asset, input) in zip(uploaded, inputs) {
                let retained = try await successor.readExportAsset(asset, in: seed.reference)
                XCTAssertEqual(retained, input.bytes)
            }
            let afterExport = try await successor.readExportSnapshot(seed.reference)
            XCTAssertEqual(afterExport.nativeVersion, snapshot.nativeVersion)
            XCTAssertEqual(afterExport.reference, snapshot.reference)
            XCTAssertEqual(Data(afterExport.markdown.utf8), Data(snapshot.markdown.utf8))
            let sourceEvidenceAfter = try await seed.journal.retainedBytes()
            let otherEvidenceAfter = try await other.journal.retainedBytes()
            XCTAssertEqual(sourceEvidenceAfter, sourceEvidence)
            XCTAssertEqual(otherEvidenceAfter, otherEvidence)
            for (operationID, retainedBytes) in zip(assetOperationIDs, assetEvidence) {
                let after = try await assetJournal.readBytes(operationID)
                XCTAssertEqual(after, retainedBytes)
            }
            successor.revoke()
            try successor.unregisterAfterCallerDrain()
            XCTAssertFalse(successor.isRegistered)
            XCTAssertTrue(workspace.isCurrent)

            lifetime.revoke()
            await lifetime.drain()
            try await application.closeSpace()
            await application.stop()
            // Preserve this fixture's protected account, files and journal for
            // inspection; no foreign source, simulator or artifact is removed.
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

    private struct AssetInput: Sendable {
        let name: String
        let mime: String
        let bytes: Data
    }

    private struct SourceSeed: Sendable {
        let reference: UnifiedDocumentReference
        let journal: SourceJournal
    }

    private enum FixtureFailure: Error {
        case wrongNativeArtifact, occupiedRuntime, unexpectedReferenceRead
        case unexpectedRegistration, changedSourceBytes, unexpectedRetirement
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

    // Byte-for-byte function body from original e16 UnifiedDocumentsNativeHostedTests.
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
