import Foundation
import XCTest
@testable import NotesSyncKit

final class NotesSyncExternalDestinationTests: XCTestCase {
    private enum TestFailure: Error { case unavailable, lostACK, revoked, conflict, crash }

    private static func binding(_ account: String = "account-a", level: NotesSyncAcknowledgement = .verifiedReadback) -> NotesSyncExternalBinding {
        .init(providerID: "native-provider", accountID: account, workspaceID: "workspace-a", spaceID: "space-a",
              sourceNamespace: "apple-library-a", requiredAcknowledgement: level)
    }

    private static func capabilities(atomic: Bool = true, assetBytes: Int = 4 * 1024 * 1024) -> NotesSyncExternalCapabilities {
        .init(atomicSourceBinding: atomic, durableIdempotentRecovery: true, compareAndSwap: true,
              preservesOpaqueContent: true, maximumAcknowledgement: .verifiedReadback,
              maximumAssetBytes: assetBytes, maximumBatchBytes: 128 * 1024 * 1024)
    }

    /// Test authority only. Production adapters must use Unified Documents' native identity/journal.
    private actor Authority {
        enum Behavior: Equatable { case normal, loseACK, failBeforeCommit, omitAsset, claimRemote, replaceIdentity, revokeAfterCommit, canonicalAlias, canonicalIdentity }
        var behavior: Behavior = .normal
        var receipts: [String: NotesSyncExternalReceipt] = [:]
        var documents: [String: (NotesSyncExternalDocumentReference, String, String)] = [:]
        var attempts: [NotesSyncExternalOperation] = []
        var recoveries = 0
        var revoked = Set<String>()
        var holding = false
        var gate: CheckedContinuation<Void, Never>?
        var started: CheckedContinuation<Void, Never>?
        var initialDocumentID: String?

        func configure(_ behavior: Behavior = .normal, hold: Bool = false) { self.behavior = behavior; holding = hold }
        func setInitialDocumentID(_ value: String) { initialDocumentID = value }
        func waitForCommit() async { if attempts.isEmpty { await withCheckedContinuation { started = $0 } } }
        func release() { holding = false; gate?.resume(); gate = nil }
        func counts() -> (Int, Int) { (attempts.count, recoveries) }
        func operations() -> [NotesSyncExternalOperation] { attempts }
        func body(_ sourceID: String) -> String? { documents[sourceID]?.2 }
        func validate(_ generation: String) throws { if revoked.contains(generation) { throw TestFailure.revoked } }

        func commit(_ mutation: NotesSyncExternalMutation, generation: String) async throws -> NotesSyncExternalReceipt {
            let operation = mutation.operation
            attempts.append(operation); started?.resume(); started = nil
            if holding { await withCheckedContinuation { gate = $0 } }
            try validate(generation)
            if behavior == .failBeforeCommit { throw TestFailure.unavailable }
            if let receipt = receipts[operation.operationID] {
                guard receipt.payloadHash == (try operation.payloadHash) else { throw TestFailure.conflict }
                return receipt
            }
            let notes = Dictionary(uniqueKeysWithValues: mutation.notes.map { ($0.id, $0) })
            var results: [NotesSyncExternalDocumentReceipt] = []
            for item in operation.items {
                let previous = documents[item.sourceID]
                if let expected = item.previous, previous?.0 != expected { throw TestFailure.conflict }
                if item.previous == nil, let previous, previous.1 != item.sourceHash { throw TestFailure.conflict }
                let reference = NotesSyncExternalDocumentReference(
                    documentID: previous?.0.documentID ?? initialDocumentID ?? UUID().uuidString,
                    nativeObjectID: previous?.0.nativeObjectID ?? "native-" + UUID().uuidString,
                    revision: "version-" + UUID().uuidString,
                    projectionID: previous?.0.projectionID ?? "block-" + UUID().uuidString)
                documents[item.sourceID] = (reference, item.sourceHash, notes[item.sourceID]!.markdown)
                results.append(.init(sourceID: item.sourceID, sourceHash: item.sourceHash, reference: reference,
                    outcome: previous == nil ? .created : .updated,
                    assets: item.assets.map { .init(sourceAlias: $0.sourceAlias, sha256: $0.sha256,
                        byteCount: $0.byteCount, nativeAssetID: "asset-" + $0.sha256) }))
            }
            let receipt = NotesSyncExternalReceipt(operationID: operation.operationID, payloadHash: try operation.payloadHash,
                binding: operation.binding, acknowledgement: .verifiedReadback, documents: results)
            receipts[operation.operationID] = receipt
            if behavior == .loseACK { throw TestFailure.lostACK }
            if behavior == .revokeAfterCommit { revoked.insert(generation) }
            if behavior == .claimRemote {
                return .init(operationID: receipt.operationID, payloadHash: receipt.payloadHash, binding: receipt.binding,
                    acknowledgement: .remoteReplicated, documents: results, completedAt: receipt.completedAt)
            }
            if behavior == .canonicalAlias || behavior == .canonicalIdentity {
                let changed = results.map { item in
                    NotesSyncExternalDocumentReceipt(sourceID: item.sourceID, sourceHash: item.sourceHash,
                        reference: .init(documentID: behavior == .canonicalIdentity ? item.reference.documentID.precomposedStringWithCanonicalMapping : item.reference.documentID,
                            nativeObjectID: item.reference.nativeObjectID, revision: item.reference.revision,
                            projectionID: item.reference.projectionID), outcome: item.outcome,
                        assets: item.assets.map { .init(sourceAlias: behavior == .canonicalAlias ? $0.sourceAlias.precomposedStringWithCanonicalMapping : $0.sourceAlias,
                            sha256: $0.sha256, byteCount: $0.byteCount, nativeAssetID: $0.nativeAssetID) })
                }
                return .init(operationID: receipt.operationID, payloadHash: receipt.payloadHash, binding: receipt.binding,
                    acknowledgement: receipt.acknowledgement, documents: changed, completedAt: receipt.completedAt)
            }
            if behavior == .omitAsset || behavior == .replaceIdentity {
                let changed = results.map { item -> NotesSyncExternalDocumentReceipt in
                    let reference = behavior == .replaceIdentity
                        ? NotesSyncExternalDocumentReference(documentID: UUID().uuidString, nativeObjectID: "wrong-object",
                            revision: item.reference.revision, projectionID: "wrong-block") : item.reference
                    return .init(sourceID: item.sourceID, sourceHash: item.sourceHash, reference: reference,
                        outcome: item.outcome, assets: behavior == .omitAsset ? [] : item.assets)
                }
                return .init(operationID: receipt.operationID, payloadHash: receipt.payloadHash, binding: receipt.binding,
                    acknowledgement: receipt.acknowledgement, documents: changed, completedAt: receipt.completedAt)
            }
            return receipt
        }

        func recover(_ operation: NotesSyncExternalOperation) throws -> NotesSyncExternalRecovery {
            recoveries += 1
            if let receipt = receipts[operation.operationID] {
                guard receipt.payloadHash == (try operation.payloadHash) else { throw TestFailure.conflict }
                return .committed(receipt)
            }
            return holding ? .unknown : .notCommitted
        }
    }

    private struct Destination: NotesSyncExternalDestination {
        let binding: NotesSyncExternalBinding
        let capabilities: NotesSyncExternalCapabilities
        let sessionGeneration: String
        let authority: Authority
        init(_ authority: Authority, binding: NotesSyncExternalBinding = NotesSyncExternalDestinationTests.binding(),
             capabilities: NotesSyncExternalCapabilities = NotesSyncExternalDestinationTests.capabilities(), generation: String = "session-1") {
            self.authority = authority; self.binding = binding; self.capabilities = capabilities; sessionGeneration = generation
        }
        func validateSession() async throws { try await authority.validate(sessionGeneration) }
        func commit(_ mutation: NotesSyncExternalMutation) async throws -> NotesSyncExternalReceipt {
            try await authority.commit(mutation, generation: sessionGeneration)
        }
        func recover(_ operation: NotesSyncExternalOperation) async throws -> NotesSyncExternalRecovery { try await authority.recover(operation) }
    }

    private func fixture() throws -> (URL, NotesSyncEngine, Authority, Destination) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-external-" + UUID().uuidString)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        let authority = Authority()
        return (root, try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root), authority, Destination(authority))
    }

    private func inventory(_ count: Int = 1, revision: Int = 0) -> [NotesSyncManifestItem] {
        (0..<count).map { .init(sourceID: "apple-\($0)", title: "הערה \($0)", folder: "תורה",
                               createdAt: "2026-12-01T06:00:\(String(format: "%02d", $0))Z",
                               modifiedAt: "2026-12-01T07:00:\(String(format: "%02d", revision))Z") }
    }

    private func content(_ engine: NotesSyncEngine, _ prepared: NotesSyncBatchEnvelope, assets: Bool = false) async throws -> [NotesSyncEngine.Note] {
        try await engine.claimedItems(for: prepared).map {
            .init(id: $0.identity, title: $0.title, folder: $0.folder,
                  markdown: "# שָׁלוֹם\nEnglish **bold**\n[PDF](sync-asset/paper.pdf)",
                  assets: assets ? [.init(path: "sync-asset/paper.pdf", data: Data("%PDF synthetic".utf8))] : [],
                  legacyCreatedAt: $0.createdAt)
        }
    }

    private func bytes<T: Encodable>(_ value: T) throws -> Data {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]; return try encoder.encode(value)
    }

    private func ledger(_ root: URL) throws -> NotesSyncEngine.SessionLedger {
        try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: Data(contentsOf: root.appendingPathComponent("session-v2.json")))
    }

    private func expect(_ expected: NotesSyncExternalError, _ operation: () async throws -> Void) async throws {
        do { try await operation(); XCTFail("Expected \(expected)") }
        catch let failure as NotesSyncExternalError { XCTAssertEqual(failure, expected) }
    }

    func testVerifiedNativeMappingAssetsColdReplayAndExistingOutbox() async throws {
        let (root, engine, authority, destination) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory(2)))
        let notes = try await content(engine, prepared, assets: true)
        let ack = try await engine.commitExternalBatch(prepared, notes: notes, using: destination)
        XCTAssertEqual(ack.status, .completed); XCTAssertEqual(ack.checkpoint.cursor, 2)
        let external = try XCTUnwrap(ack.externalReceipt)
        XCTAssertEqual(external.acknowledgement, .verifiedReadback)
        XCTAssertEqual(external.documents.first?.assets.first?.sha256, NotesSyncEngine.hash(Data("%PDF synthetic".utf8)))
        let body = await authority.body(notes[0].id); XCTAssertEqual(body, notes[0].markdown)
        let local = await engine.destination; XCTAssertNil(local)
        let before = try Data(contentsOf: root.appendingPathComponent("session-v2.json"))
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        let replay = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination)
        XCTAssertEqual(try bytes(ack), try bytes(replay)); XCTAssertEqual(try Data(contentsOf: root.appendingPathComponent("session-v2.json")), before)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1); XCTAssertEqual(counts.1, 0)
        let state = try JSONDecoder().decode(NotesSyncEngine.State.self, from: Data(contentsOf: root.appendingPathComponent("state.json")))
        XCTAssertEqual(state.version, 3); XCTAssertTrue(state.entries.isEmpty); XCTAssertEqual(state.externalLinks?.count, 2)
        let sourceID = try await reopened.sourceID(forDocumentID: external.documents[0].reference.documentID)
        XCTAssertTrue(try XCTUnwrap(sourceID).hasPrefix("created:"))
        let outgoing = try await reopened.enqueue(kind: .append, sourceNoteID: sourceID, title: "Append", markdown: "עוד", requestID: UUID().uuidString)
        let first = try await reopened.claimPendingChanges(); XCTAssertEqual(first.map(\.id), [outgoing.id])
        let later = try await reopened.claimPendingChanges(now: Date().addingTimeInterval(86_400)); XCTAssertTrue(later.isEmpty)
        try await reopened.acknowledge([outgoing.id])
        let remaining = try await reopened.pendingChanges(); XCTAssertTrue(remaining.isEmpty)
    }

    func testNativeCommitLostACKRecoversWithoutReexportOrAnotherWrite() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(.loseACK)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch TestFailure.lostACK { }
        XCTAssertNil(try ledger(root).externalCommit?.receipt); XCTAssertEqual(try ledger(root).committed.count, 0)
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        let ack = try await reopened.recoverExternalBatch(prepared, using: destination)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1); XCTAssertEqual(counts.1, 1)
    }

    func testDurableCommittedReceiptSurvivesFailureBeforeLocalACK() async throws {
        let (root, engine, authority, destination) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        await engine.setExternalCommittedReceiptFault { throw TestFailure.crash }
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch TestFailure.crash { }
        let stopped = try ledger(root)
        XCTAssertNotNil(stopped.externalCommit?.receipt); XCTAssertTrue(stopped.receipts.isEmpty); XCTAssertNotNil(stopped.claim)
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        let ack = try await reopened.recoverExternalBatch(prepared, using: destination)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1); XCTAssertEqual(counts.1, 0)
    }

    func testSuspendedNativeCommitDoesNotHoldFlockAndCannotRetireUncertainLease() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(hold: true)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        let writer = Task { try await engine.commitExternalBatch(prepared, notes: notes, using: destination) }
        await authority.waitForCommit()
        let second = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        let wait = try await second.prepareBatch(.init(manifest: inventory()))
        XCTAssertEqual(wait.nextAction, "wait"); XCTAssertTrue(wait.selectedEntries.isEmpty)
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch NotesSyncEngine.Failure.busy { }
        try await expect(.unresolvedOperation) { _ = try await second.commitExternalBatch(prepared, notes: notes, using: destination) }
        _ = try await second.requestCancellation(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch)
        try await expect(.unresolvedOperation) {
            _ = try await second.confirmCancellationAfterRunEnded(sessionID: prepared.sessionID, leaseEpoch: prepared.leaseEpoch,
                                                                 confirmedPreviousRunEnded: true)
        }
        XCTAssertNotNil(try ledger(root).claim)
        await authority.release()
        let ack = try await writer.value
        XCTAssertEqual(ack.status, .cancelled); XCTAssertEqual(ack.checkpoint.cursor, 1)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1)
    }

    func testAbsentOperationRequiresConfirmationAndRetriesIdenticalIDHashAndCASBase() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(.failBeforeCommit)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch TestFailure.unavailable { }
        let operation = try XCTUnwrap(try ledger(root).externalCommit?.operation)
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        try await expect(.confirmationRequired) { _ = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination) }
        var changed = notes; changed[0].markdown += "changed"
        do { _ = try await reopened.commitExternalBatch(prepared, notes: changed, using: destination, confirmedPreviousRunEnded: true); XCTFail() }
        catch NotesSyncBatchError.changedReplay { }
        await authority.configure()
        let ack = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination, confirmedPreviousRunEnded: true)
        XCTAssertEqual(ack.externalReceipt?.operationID, operation.operationID)
        let attempted = await authority.operations()
        XCTAssertEqual(attempted.count, 2); XCTAssertEqual(attempted[0], attempted[1])
        XCTAssertEqual(try attempted[0].payloadHash, try attempted[1].payloadHash)
    }

    func testCapabilitiesAssetsAndAcknowledgementClaimsFailClosed() async throws {
        let (root, engine, authority, destination) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared, assets: true)
        let unsupported = Destination(authority, capabilities: Self.capabilities(atomic: false))
        try await expect(.unsupportedCapabilities) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: unsupported) }
        let tooSmall = Destination(authority, capabilities: Self.capabilities(assetBytes: 4))
        try await expect(.unsupportedCapabilities) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: tooSmall) }
        let initial = await authority.counts(); XCTAssertEqual(initial.0, 0)
        XCTAssertNil(try ledger(root).externalCommit)
        await authority.configure(.claimRemote)
        try await expect(.invalidReceipt) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination) }
        XCTAssertTrue(try ledger(root).receipts.isEmpty)
        let ack = try await engine.recoverExternalBatch(prepared, using: destination)
        XCTAssertEqual(ack.externalReceipt?.acknowledgement, .verifiedReadback)
    }

    func testMissingAssetReceiptCannotAdvanceCursor() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(.omitAsset)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared, assets: true)
        try await expect(.invalidReceipt) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination) }
        XCTAssertTrue(try ledger(root).committed.isEmpty); XCTAssertNotNil(try ledger(root).claim)
        let ack = try await engine.recoverExternalBatch(prepared, using: destination)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
    }

    func testPersistentBindingRejectsLocalFallbackAndDifferentScope() async throws {
        let (root, engine, authority, _) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let local = NotesSyncEngine(destination: root.appendingPathComponent("must-not-exist"), stateFolder: root, normalizer: { text, _, _ in text })
        try await expect(.wrongDestination) { _ = try await local.prepareBatch(.init(manifest: self.inventory())) }
        try await expect(.wrongDestination) { _ = try await local.apply(.init(notes: [])) }
        let foreign = try NotesSyncEngine(externalDestination: Self.binding("account-b"), stateFolder: root)
        try await expect(.wrongDestination) { _ = try await foreign.batchProgress() }
        let notes = try await content(engine, prepared)
        try await expect(.wrongDestination) { _ = try await engine.commitExternalBatch(prepared, notes: notes,
            using: Destination(authority, binding: Self.binding("account-b"))) }
        try await expect(.localOperationUnavailable) { _ = try await engine.commitBatch(prepared, notes: notes) }
        XCTAssertFalse(FileManager.default.fileExists(atPath: root.appendingPathComponent("must-not-exist").path))
        XCTAssertEqual(try ledger(root).schemaVersion, 3)
    }

    func testSessionRevocationAfterNativeCommitKeepsPreparedUntilAuthorizedRecovery() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(.revokeAfterCommit)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch TestFailure.revoked { }
        XCTAssertNil(try ledger(root).externalCommit?.receipt); XCTAssertTrue(try ledger(root).committed.isEmpty)
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        let ack = try await reopened.recoverExternalBatch(prepared, using: Destination(authority, generation: "session-2"))
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1)
    }

    func testUpdateCarriesNativeCASAndRejectsReplacingLogicalIdentity() async throws {
        let (root, engine, authority, destination) = try fixture()
        let first = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, first)
        let ack = try await engine.commitExternalBatch(first, notes: notes, using: destination)
        let original = try XCTUnwrap(ack.externalReceipt?.documents.first?.reference)
        let next = try await engine.prepareBatch(.init(manifest: inventory(revision: 1), checkpoint: ack.checkpoint))
        var updated = try await content(engine, next); updated[0].markdown += "\nשינוי"
        await authority.configure(.replaceIdentity)
        try await expect(.invalidReceipt) { _ = try await engine.commitExternalBatch(next, notes: updated, using: destination) }
        let prepared = try XCTUnwrap(try ledger(root).externalCommit)
        XCTAssertEqual(prepared.operation.items.first?.previous, original)
        let recovered = try await engine.recoverExternalBatch(next, using: destination)
        XCTAssertEqual(recovered.externalReceipt?.documents.first?.reference.documentID, original.documentID)
        XCTAssertEqual(recovered.externalReceipt?.documents.first?.reference.projectionID, original.projectionID)
    }

    func testCorruptedPreparedHashRejectsRecoveryWithoutAnotherNativeCall() async throws {
        let (root, engine, authority, destination) = try fixture()
        await authority.configure(.failBeforeCommit)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        do { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination); XCTFail() }
        catch TestFailure.unavailable { }
        var saved = try ledger(root)
        saved.externalCommit?.payloadHash = String(repeating: "0", count: 64)
        try NotesSyncDurableFile.write(bytes(saved), to: root.appendingPathComponent("session-v2.json"))
        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        do { _ = try await reopened.recoverExternalBatch(prepared, using: destination); XCTFail() }
        catch NotesSyncBatchError.invalidCheckpoint { }
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 1); XCTAssertEqual(counts.1, 0)
        XCTAssertTrue(try ledger(root).receipts.isEmpty)
    }

    func testObservedTimestampCollisionBlocksAppendBeforeNextImportCommits() async throws {
        let (_, engine, _, destination) = try fixture()
        let firstInventory = inventory()
        let first = try await engine.prepareBatch(.init(manifest: firstInventory))
        let notes = try await content(engine, first)
        let ack = try await engine.commitExternalBatch(first, notes: notes, using: destination)
        let documentID = try XCTUnwrap(ack.externalReceipt?.documents.first?.reference.documentID)
        let source = try await engine.sourceID(forDocumentID: documentID)
        let appendable = try XCTUnwrap(source)
        XCTAssertTrue(appendable.hasPrefix("created:"))
        var changed = inventory(2, revision: 1)
        changed[1].createdAt = changed[0].createdAt
        _ = try await engine.prepareBatch(.init(manifest: changed, checkpoint: ack.checkpoint))
        let ambiguous = try await engine.sourceID(forDocumentID: documentID)
        XCTAssertFalse(ambiguous?.hasPrefix("created:") == true)
        do {
            _ = try await engine.enqueue(kind: .append, sourceNoteID: appendable, title: "No unsafe append",
                                         markdown: "retain", requestID: UUID().uuidString)
            XCTFail()
        } catch NotesSyncEngine.Failure.invalid { }
    }

    func testOversizedIntentMetadataNeverPublishesAnUnreadableCheckpointOrDispatches() async throws {
        let (root, engine, authority, destination) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        var notes = try await content(engine, prepared)
        let prefix = String(repeating: "a", count: 7_200)
        // Metadata is independently bounded even when the attachment bodies occupy zero bytes.
        notes[0].assets = (0..<5_000).map { .init(path: prefix + String($0), data: Data()) }
        let before = try Data(contentsOf: root.appendingPathComponent("session-v2.json"))
        try await expect(.checkpointCapacity) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination) }
        XCTAssertEqual(try Data(contentsOf: root.appendingPathComponent("session-v2.json")), before)
        XCTAssertNil(try ledger(root).externalCommit)
        let counts = await authority.counts(); XCTAssertEqual(counts.0, 0)
    }

    func testOriginalSourceIDsRemainExactAcrossColdRetry() async throws {
        let (root, engine, authority, destination) = try fixture()
        let decomposed = "notes:\u{e9}:\u{0}:e\u{301}"
        let composed = decomposed.precomposedStringWithCanonicalMapping
        XCTAssertEqual(decomposed, composed)
        XCTAssertNotEqual(Data(decomposed.utf8), Data(composed.utf8))
        var manifest = inventory(3)
        manifest[0].sourceID = decomposed
        manifest[1].sourceID = composed
        manifest[2].sourceID = nil
        let prepared = try await engine.prepareBatch(.init(manifest: manifest))
        let notes = Array(try await content(engine, prepared).reversed())

        await authority.configure(.failBeforeCommit)
        do {
            _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination)
            XCTFail("Expected a retained prepared operation")
        } catch TestFailure.unavailable { }

        let pending = try XCTUnwrap(try ledger(root).externalCommit)
        XCTAssertEqual(pending.operation.contractVersion, 2)
        let items = Dictionary(uniqueKeysWithValues: pending.operation.items.map { ($0.sourceID, $0) })
        for source in manifest {
            let item = try XCTUnwrap(items[source.identity])
            XCTAssertEqual(item.originalSourceID.map { Data($0.utf8) }, source.sourceID.map { Data($0.utf8) })
        }

        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        await authority.configure()
        let ack = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination,
                                                         confirmedPreviousRunEnded: true)
        XCTAssertEqual(ack.checkpoint.cursor, 3)
        XCTAssertEqual(ack.externalReceipt?.payloadHash, pending.payloadHash)
        let operations = await authority.operations()
        XCTAssertEqual(operations.count, 2)
        let initial = try XCTUnwrap(operations.first)
        let retried = try XCTUnwrap(operations.last)
        XCTAssertEqual(try bytes(initial), try bytes(retried))
    }

    func testAlteredOrMissingOriginalSourceIDRejectsRehashedPendingOperation() async throws {
        let (root, engine, authority, destination) = try fixture()
        var manifest = inventory()
        manifest[0].sourceID = "notes:e\u{301}"
        let prepared = try await engine.prepareBatch(.init(manifest: manifest))
        let notes = try await content(engine, prepared)
        await authority.configure(.failBeforeCommit)
        do {
            _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination)
            XCTFail("Expected a retained prepared operation")
        } catch TestFailure.unavailable { }

        var saved = try ledger(root)
        let original = try XCTUnwrap(saved.externalCommit?.operation)
        let item = try XCTUnwrap(original.items.first)
        let normalized = try XCTUnwrap(item.originalSourceID).precomposedStringWithCanonicalMapping
        let replacements: [(Int, String?)] = [
            (2, normalized), (2, nil), (2, ""), (1, item.originalSourceID), (3, item.originalSourceID)
        ]
        for (version, replacement) in replacements {
            let changedItem = NotesSyncExternalItem(sourceID: item.sourceID, originalSourceID: replacement,
                sourceHash: item.sourceHash, previous: item.previous, assets: item.assets)
            let changed = NotesSyncExternalOperation(contractVersion: version,
                operationID: original.operationID, binding: original.binding, sessionID: original.sessionID,
                leaseEpoch: original.leaseEpoch, manifestRevision: original.manifestRevision,
                contentHash: original.contentHash, items: [changedItem], byteCount: original.byteCount)
            XCTAssertNotEqual(changed, original)
            saved.externalCommit = .init(operation: changed, payloadHash: try changed.payloadHash, receipt: nil)
            try NotesSyncDurableFile.write(bytes(saved), to: root.appendingPathComponent("session-v2.json"))

            let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
            do {
                _ = try await reopened.recoverExternalBatch(prepared, using: destination)
                XCTFail("Expected source association mismatch")
            } catch NotesSyncBatchError.invalidCheckpoint { }
        }
        let counts = await authority.counts()
        XCTAssertEqual(counts.0, 1)
        XCTAssertEqual(counts.1, 0)
    }

    func testVersionOnePendingSourceOperationKeepsOriginalEncodingAndReceipt() async throws {
        let (root, engine, authority, destination) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let notes = try await content(engine, prepared)
        await authority.configure(.failBeforeCommit)
        do {
            _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination)
            XCTFail("Expected a retained prepared operation")
        } catch TestFailure.unavailable { }

        var saved = try ledger(root)
        let current = try XCTUnwrap(saved.externalCommit?.operation)
        var oldRecord = try XCTUnwrap(try JSONSerialization.jsonObject(with: bytes(current)) as? [String: Any])
        oldRecord["contractVersion"] = 1
        var oldItems = try XCTUnwrap(oldRecord["items"] as? [[String: Any]])
        for index in oldItems.indices { oldItems[index].removeValue(forKey: "originalSourceID") }
        oldRecord["items"] = oldItems
        let oldBytes = try JSONSerialization.data(withJSONObject: oldRecord, options: [.sortedKeys])
        let oldHash = NotesSyncEngine.hash(oldBytes)
        let oldOperation = try JSONDecoder().decode(NotesSyncExternalOperation.self, from: oldBytes)
        XCTAssertNil(oldOperation.items.first?.originalSourceID)
        XCTAssertEqual(try bytes(oldOperation), oldBytes)
        XCTAssertEqual(try oldOperation.payloadHash, oldHash)
        saved.externalCommit = .init(operation: oldOperation, payloadHash: oldHash, receipt: nil)
        try NotesSyncDurableFile.write(bytes(saved), to: root.appendingPathComponent("session-v2.json"))

        let reopened = try NotesSyncEngine(externalDestination: Self.binding(), stateFolder: root)
        await authority.configure()
        let ack = try await reopened.commitExternalBatch(prepared, notes: notes, using: destination,
                                                         confirmedPreviousRunEnded: true)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.externalReceipt?.payloadHash, oldHash)
        let operations = await authority.operations()
        XCTAssertEqual(operations.count, 2)
        let retried = try XCTUnwrap(operations.last)
        XCTAssertEqual(try bytes(retried), oldBytes)
        let recovered = try await reopened.recoverExternalBatch(prepared, using: destination)
        XCTAssertEqual(recovered.externalReceipt, ack.externalReceipt)
    }

    func testUnicodeBindingsReferencesAndAssetAliasesRemainByteExact() async throws {
        let (root, _, authority, _) = try fixture()
        let decomposed = "e\u{301}", composed = "\u{e9}"
        XCTAssertEqual(decomposed, composed, "Swift's text equality alone is not an identity fence")
        func binding(_ suffix: String) -> NotesSyncExternalBinding {
            .init(providerID: "native-provider", accountID: "account-a", workspaceID: "workspace-a",
                  spaceID: "space-a", sourceNamespace: "apple-library-" + suffix)
        }
        let originalBinding = binding(decomposed), foreignBinding = binding(composed)
        let engine = try NotesSyncEngine(externalDestination: originalBinding, stateFolder: root)
        let destination = Destination(authority, binding: originalBinding)
        let prepared = try await engine.prepareBatch(.init(manifest: inventory()))
        let foreign = try NotesSyncEngine(externalDestination: foreignBinding, stateFolder: root)
        try await expect(.wrongDestination) { _ = try await foreign.batchProgress() }
        var notes = try await content(engine, prepared, assets: true)
        let alias = "sync-asset/" + decomposed + ".pdf"
        notes[0].assets[0].path = alias
        notes[0].markdown = "[PDF](" + alias + ")"
        await authority.setInitialDocumentID("document-" + decomposed)
        await authority.configure(.canonicalAlias)
        try await expect(.invalidReceipt) { _ = try await engine.commitExternalBatch(prepared, notes: notes, using: destination) }
        let ack = try await engine.recoverExternalBatch(prepared, using: destination)
        let wrongLookup = try await engine.sourceID(forDocumentID: "document-" + composed)
        XCTAssertNil(wrongLookup)
        let next = try await engine.prepareBatch(.init(manifest: inventory(revision: 1), checkpoint: ack.checkpoint))
        var changed = try await content(engine, next); changed[0].markdown += "edit"
        await authority.configure(.canonicalIdentity)
        try await expect(.invalidReceipt) { _ = try await engine.commitExternalBatch(next, notes: changed, using: destination) }
        XCTAssertNotNil(try ledger(root).externalCommit)
    }
}
