import XCTest
import Foundation
@testable import NotesSyncKit

/// One-off acceptance verifier for a retained synthetic stress fixture, not a re-import or a fresh stress run.
final class NotesSyncStressVerificationTests: XCTestCase {
    func testVerifyExistingTenThousandNoteFixtureAfterWatcherTimeout() async throws {
        guard let fixturePath = ProcessInfo.processInfo.environment["NOTES_SYNC_EXISTING_STRESS_FIXTURE"] else {
            throw XCTSkip("Requires the retained synthetic 10,000-note fixture from the bounded stress run.")
        }
        let started = Date()
        let root = URL(fileURLWithPath: fixturePath, isDirectory: true)
        let destination = root.appendingPathComponent("Notes")
        let stateFolder = root.appendingPathComponent("State")
        let ledgerURL = stateFolder.appendingPathComponent("session-v2.json")
        let stateURL = stateFolder.appendingPathComponent("state.json")
        let originalLedgerData = try Data(contentsOf: ledgerURL)
        let originalStateData = try Data(contentsOf: stateURL)
        let ledger = try JSONDecoder().decode(NotesSyncEngine.SessionLedger.self, from: originalLedgerData)
        let state = try JSONDecoder().decode(NotesSyncEngine.State.self, from: originalStateData)
        XCTAssertEqual(ledger.status, .completed)
        XCTAssertNil(ledger.claim)
        XCTAssertEqual(ledger.batchNumber, 100)
        XCTAssertEqual(ledger.manifest.count, 10_000)
        XCTAssertEqual(ledger.committed.count, 10_000)
        XCTAssertEqual(ledger.committed, Set(ledger.manifest.map(\.identity)))
        XCTAssertEqual(ledger.receipts.count, 100)
        XCTAssertEqual(state.entries.count, 10_000)
        XCTAssertTrue(ledger.deferred.isEmpty)
        let directory = destination.appendingPathComponent("QA")
        let physicalNames = try FileManager.default.contentsOfDirectory(atPath: directory.path).sorted()
        let expectedNames = (0..<10_000).map { String(format: "Stress %05d.md", $0) }.sorted()
        XCTAssertEqual(physicalNames, expectedNames)
        var checked = 0
        for item in ledger.manifest {
            let entry = try XCTUnwrap(state.entries[item.identity])
            XCTAssertEqual(entry.path, "QA/" + item.title + ".md")
            let data = try Data(contentsOf: destination.appendingPathComponent(entry.path))
            XCTAssertEqual(String(decoding: data, as: UTF8.self), "Synthetic content for " + item.title)
            XCTAssertEqual(NotesSyncEngine.hash(data), entry.importedHash)
            checked += 1
        }
        XCTAssertEqual(checked, 10_000)
        let engine = NotesSyncEngine(destination: destination, stateFolder: stateFolder, normalizer: { text, _, _ in text })
        let record = try XCTUnwrap(ledger.receipts[try XCTUnwrap(ledger.lastReceiptID)])
        var prepared = record.envelope
        prepared.selectedEntries = record.selection
        prepared.selectedIndices = record.selection.map(\.index)
        let content = record.items.map {
            NotesSyncEngine.Note(id: $0.identity, title: $0.title, folder: $0.folder,
                                 markdown: "Synthetic content for " + $0.title, legacyCreatedAt: $0.createdAt)
        }
        let replay = try await engine.commitBatch(prepared, notes: content)
        XCTAssertEqual(replay.checkpoint, record.envelope.checkpoint)
        XCTAssertEqual(replay.receipt?.completedAt, record.envelope.receipt?.completedAt)
        XCTAssertEqual(replay.receipt?.created, record.envelope.receipt?.created)
        XCTAssertEqual(try Data(contentsOf: ledgerURL), originalLedgerData)
        XCTAssertEqual(try Data(contentsOf: stateURL), originalStateData)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: directory.path).sorted(), physicalNames)
        let progress = try await engine.batchProgress()
        XCTAssertEqual(progress?.status, .completed)
        XCTAssertEqual(progress?.committedCount, 10_000)
        let receipt: [String: Any] = [
            "gate": "verification of retained synthetic inventory after original watcher timeout",
            "originalWatcherExitCode": 124,
            "originalWatcherTimeoutSeconds": 900,
            "reimportedNotes": 0,
            "recoveryAPICalled": false,
            "notesChecked": checked,
            "physicalFiles": physicalNames.count,
            "committedNotes": ledger.committed.count,
            "durableBatches": ledger.receipts.count,
            "completed": progress?.status == .completed,
            "receiptReplayPreserved": replay.checkpoint == record.envelope.checkpoint,
            "stateBytesUnchangedAfterReplay": try Data(contentsOf: stateURL) == originalStateData,
            "ledgerBytesUnchangedAfterReplay": try Data(contentsOf: ledgerURL) == originalLedgerData,
            "verificationSeconds": Date().timeIntervalSince(started),
            "sessionLedgerBytes": originalLedgerData.count,
            "importStateBytes": originalStateData.count,
            "shortcutCheckpointBytes": try replay.checkpoint.canonicalJSON().utf8.count,
            "fixture": fixturePath
        ]
        if let path = ProcessInfo.processInfo.environment["NOTES_SYNC_STRESS_RECEIPT"] {
            try JSONSerialization.data(withJSONObject: receipt, options: [.prettyPrinted, .sortedKeys])
                .write(to: URL(fileURLWithPath: path), options: .atomic)
        }
    }
}
