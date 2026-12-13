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

/// A separate real native acceptance candidate. The original runtime, account,
/// Space, signed source-v1 endpoint and workspace owner perform all document work.
/// Its private callback journal is TEST evidence, not PRO-02's production ledger.
@MainActor
final class NotebookNativeSourceInspectionHostedTests: XCTestCase {
    func testOriginalSourceInspectionRetainsCommittedIdentityAfterChildRevocation() async throws {
        guard AnyEmbeddedBuild.linked == .pinkhaUnifiedV1 else {
            throw FixtureFailure.wrongNativeArtifact
        }
        guard await AnyEmbeddedRuntime.shared.currentSession() == nil else {
            throw FixtureFailure.occupiedRuntime
        }
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(
            "notebook-native-source-inspection-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: false,
            attributes: [.posixPermissions: 0o700,
                         .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication])
        let application = try AnyNativeApplication(dataDirectory: directory,
            credentialService: "io.notebook.native.source-inspection." + UUID().uuidString)
        let lifetime = AnyUIPresentationLifetime()
        let journal = SourceInspectionJournal(directory: directory)
        do {
            try await application.start(network: .custom(nodeconfYAML: Self.offlineNodeConfiguration),
                                        managedReadPolicy: .accountACLv1)
            let account = try await application.createAccount()
            // Only this fresh disposable fixture account acknowledges its backup guard.
            try await application.acknowledgeRecoveryBackup(accountID: account.id)
            let spaceID = try await application.createSpace(name: "Notebook source inspection fixture")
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
            let paragraph = "מקור עברי — e\u{301} / é — 📝"
            let source = try AnyManagedSourceKey(providerID: "notebook-native-source-inspection",
                workspaceID: spaceID, sourceNamespace: "disposable-original-input",
                sourceID: "fixture/" + UUID().uuidString)
            let input = try AnyManagedSourceInput(source: source, operationID: UUID().uuidString,
                payloadHash: AnyContentDigest.sha256(Data(("one fixture item\n" + paragraph).utf8)),
                sourceHash: AnyContentDigest.sha256(Data(paragraph.utf8)),
                title: "זהות מקור שמורה", paragraph: paragraph)
            let operation = try await writer.prepareSourceImport(input, serverReadableConsent: true,
                retainOperation: { operation, bytes in
                    try await journal.retain(operation, bytes: bytes)
                })
            let originalBytes = try operation.serialized()
            let retainedBeforeCommit = try await journal.readOperation()
            XCTAssertEqual(retainedBeforeCommit, originalBytes)

            // Native commit finishes first. The real caller retains its verified
            // outcome, then retires ONLY this child before final delivery. A later
            // ownerRevoked error must not be interpreted as absence of a commit.
            do {
                _ = try await writer.commitSourceImport(operation, serverReadableConsent: true,
                    loadRetainedOperation: { _ in try await journal.readOperation() },
                    retainOutcome: { outcome in
                        try await journal.retainOutcome(outcome)
                        await MainActor.run { writer.revoke() }
                    })
                XCTFail("A retired child delivered the committed source operation.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            let retainedOutcome = try await journal.readOutcome()
            let retainedOutcomeBytes = try await journal.readOutcomeBytes()
            XCTAssertEqual(retainedOutcome.state, AnyManagedSourceOutcome.State.committed.rawValue)
            XCTAssertEqual(retainedOutcome.acknowledgement,
                           AnyManagedSourceOutcome.Acknowledgement.signedLocalCommit.rawValue)
            XCTAssertEqual(retainedOutcome.operationID, input.operationID)
            XCTAssertEqual(retainedOutcome.fingerprint, operation.fingerprint)
            XCTAssertNotNil(retainedOutcome.changeID)
            XCTAssertTrue(workspace.isCurrent)
            try writer.unregisterAfterCallerDrain()
            XCTAssertFalse(writer.isRegistered)

            // A new child on the same original owner can inspect the actual
            // committed source. It issues neither a replacement commit nor ACK.
            let reader = try await Self.attach(workspace: workspace, workspaceID: spaceID)
            let resolved = try await reader.resolveSourceImport(source)
            XCTAssertEqual(resolved.state, .resolved)
            XCTAssertNil(resolved.acknowledgement)
            XCTAssertNil(resolved.operationID)
            let reference = try await workspace.performEditorOperation { service, _ in
                let adapter = try ManagedDocumentsAdapter(service: service, workspaceID: spaceID)
                return try await adapter.resolve(nativeObjectID: resolved.reference.objectID)
            }
            let inspected = try await reader.inspectSourceImport(in: reference)
            XCTAssertEqual(inspected.state, .inspected)
            XCTAssertEqual(inspected.identity.source, source)
            XCTAssertEqual(inspected.reference.logicalID, reference.logicalID)
            XCTAssertEqual(inspected.reference.objectID, retainedOutcome.objectID)
            XCTAssertEqual(inspected.reference.logicalID, retainedOutcome.logicalID)
            XCTAssertEqual(inspected.reference, resolved.reference)
            XCTAssertEqual(inspected.currentReference, resolved.currentReference)
            XCTAssertEqual(inspected.currentState, "ready")
            XCTAssertNotNil(inspected.evidenceChangeID)
            XCTAssertNil(inspected.acknowledgement)
            XCTAssertNil(inspected.operationID)
            XCTAssertNil(inspected.fingerprint)
            XCTAssertNil(inspected.changeID)
            XCTAssertFalse(inspected.replayed)
            let snapshot = try await reader.readExportSnapshot(reference)
            XCTAssertEqual(Data((snapshot.singleParagraphSource ?? "").utf8), Data(paragraph.utf8))

            // Selection data cannot relabel the actual signed native identity.
            let mismatched = try UnifiedDocumentReference(scope: reference.scope,
                logicalID: UUID(), nativeObjectID: reference.nativeObjectID)
            do {
                _ = try await reader.inspectSourceImport(in: mismatched)
                XCTFail("Inspection accepted a different logical ID for the native object.")
            } catch UnifiedDocumentFailure.invalidReference { }

            reader.revoke()
            XCTAssertTrue(workspace.isCurrent)
            do {
                _ = try await reader.inspectSourceImport(in: reference)
                XCTFail("A retired child inspected through its still-live parent.")
            } catch NotebookUnifiedEditorError.ownerRevoked { }
            try reader.unregisterAfterCallerDrain()
            XCTAssertFalse(reader.isRegistered)
            let retainedAfterInspection = try await journal.readOperation()
            let outcomeAfterInspection = try await journal.readOutcomeBytes()
            XCTAssertEqual(retainedAfterInspection, originalBytes)
            XCTAssertEqual(outcomeAfterInspection, retainedOutcomeBytes)

            lifetime.revoke()
            await lifetime.drain()
            try await application.closeSpace()
            await application.stop()
            // Retain this fixture's original protected source/journal/account
            // for inspection. The test never touches another owner's artifacts.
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

    private enum FixtureFailure: Error {
        case wrongNativeArtifact, occupiedRuntime, unexpectedReferenceRead
        case unexpectedRegistration, changedSourceBytes
    }

    /// This typed record contains selected VERIFIED callback fields only. It is
    /// not a native wire response, import batch schema or replay authority.
    private struct StoredOutcome: Codable, Sendable {
        let state: String
        let acknowledgement: String?
        let operationID: String?
        let fingerprint: String?
        let changeID: String?
        let logicalID: UUID
        let objectID: String
    }

    private actor SourceInspectionJournal {
        private let operationURL: URL
        private let outcomeURL: URL

        init(directory: URL) {
            operationURL = directory.appendingPathComponent("original-source-operation.json")
            outcomeURL = directory.appendingPathComponent("verified-outcome-fixture-fields.json")
        }

        func retain(_ operation: AnyManagedSourceOperation, bytes: Data) throws {
            guard try operation.serialized() == bytes else { throw FixtureFailure.changedSourceBytes }
            try writePrivate(bytes, to: operationURL)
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
            try writePrivate(encoder.encode(record), to: outcomeURL)
        }

        func readOutcomeBytes() throws -> Data { try Data(contentsOf: outcomeURL) }
        func readOutcome() throws -> StoredOutcome {
            try JSONDecoder().decode(StoredOutcome.self, from: readOutcomeBytes())
        }

        private func writePrivate(_ data: Data, to url: URL) throws {
            try data.write(to: url, options: .atomic)
            try FileManager.default.setAttributes([.posixPermissions: 0o600,
                .protectionKey: FileProtectionType.completeUntilFirstUserAuthentication],
                ofItemAtPath: url.path)
            let handle = try FileHandle(forWritingTo: url)
            defer { try? handle.close() }
            try handle.synchronize()
        }
    }

    // Same placeholder network as the original native acceptance. No user
    // corpus, remote account or replacement HTTP transport enters this fixture.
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
