import XCTest
import Foundation
import Darwin
@testable import NotesSyncKit

/// Large iteration-state growth gate. Runs independently from the already accepted focused suite.
final class NotesSyncLargeInventoryTests: XCTestCase {
    func testTenThousandActualNotesCommitAndReplayAcrossOneHundredBatches() async throws {
        guard ProcessInfo.processInfo.environment["NOTES_SYNC_RUN_LARGE_STRESS"] == "1" else {
            throw XCTSkip("Opt in with NOTES_SYNC_RUN_LARGE_STRESS=1 for the bounded 10,000-write stress gate.")
        }
        let started = Date()
        let retainedParent = ProcessInfo.processInfo.environment["NOTES_SYNC_STRESS_FIXTURE_PARENT"]
        let parent = retainedParent.map { URL(fileURLWithPath: $0, isDirectory: true) } ?? FileManager.default.temporaryDirectory
        let root = parent.appendingPathComponent("notes-sdk-large-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        if retainedParent == nil { addTeardownBlock { try FileManager.default.removeItem(at: root) } }
        let engine = NotesSyncEngine(destination: destination, stateFolder: state, normalizer: { text, _, _ in text })
        let manifest = (0..<10_000).map {
            NotesSyncManifestItem(title: String(format: "Stress %05d", $0), folder: "QA",
                                  createdAt: "2026-11-29T12:00:00Z", modifiedAt: "2026-11-29T13:00:00Z")
        }
        var checkpoint: NotesSyncCheckpoint?
        var lastPrepared: NotesSyncBatchEnvelope?
        var lastContent: [NotesSyncEngine.Note] = []
        var lastAcknowledged: NotesSyncBatchEnvelope?
        var batchSeconds: [Double] = []
        var rounds = 0
        var total = 0
        while true {
            let batchStarted = Date()
            let prepared = try await engine.prepareBatch(.init(manifest: manifest, checkpoint: checkpoint))
            if prepared.nextAction == "finish" { break }
            XCTAssertEqual(prepared.nextAction, "export")
            XCTAssertEqual(prepared.selectedEntries.count, 100)
            let reserved = try await engine.claimedItems(for: prepared)
            let content = reserved.map {
                NotesSyncEngine.Note(id: $0.identity, title: $0.title, folder: $0.folder,
                                     markdown: "Synthetic content for " + $0.title, legacyCreatedAt: $0.createdAt)
            }
            let acknowledged = try await engine.commitBatch(prepared, notes: content)
            total += content.count
            rounds += 1
            XCTAssertEqual(acknowledged.checkpoint.cursor, total)
            XCTAssertEqual(acknowledged.progress.committedCount, total)
            XCTAssertEqual(acknowledged.progress.deferredCount, 0)
            checkpoint = acknowledged.checkpoint
            lastPrepared = prepared
            lastContent = content
            lastAcknowledged = acknowledged
            batchSeconds.append(Date().timeIntervalSince(batchStarted))
            if rounds % 10 == 0 {
                let message = "STRESS_PROGRESS batches=\(rounds) committed=\(total) elapsed=\(Date().timeIntervalSince(started))\n"
                fputs(message, stderr); fflush(stderr)
            }
            XCTAssertLessThanOrEqual(rounds, 100)
        }
        XCTAssertEqual(rounds, 100)
        XCTAssertEqual(total, 10_000)
        let progress = try await engine.batchProgress()
        XCTAssertEqual(progress?.status, .completed)
        XCTAssertEqual(progress?.committedCount, 10_000)
        XCTAssertEqual(progress?.totalCount, 10_000)
        let directory = destination.appendingPathComponent("QA")
        let before = try FileManager.default.contentsOfDirectory(atPath: directory.path).sorted()
        XCTAssertEqual(before.count, 10_000)
        XCTAssertEqual(Set(before).count, 10_000)
        XCTAssertEqual(try String(contentsOf: directory.appendingPathComponent("Stress 00000.md"), encoding: .utf8),
                       "Synthetic content for Stress 00000")
        XCTAssertEqual(try String(contentsOf: directory.appendingPathComponent("Stress 09999.md"), encoding: .utf8),
                       "Synthetic content for Stress 09999")
        let replay = try await engine.commitBatch(try XCTUnwrap(lastPrepared), notes: lastContent)
        XCTAssertEqual(replay.checkpoint, lastAcknowledged?.checkpoint)
        XCTAssertEqual(replay.receipt?.completedAt, lastAcknowledged?.receipt?.completedAt)
        XCTAssertEqual(replay.receipt?.created, lastAcknowledged?.receipt?.created)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: directory.path).sorted(), before)
        let ledgerBytes = try Data(contentsOf: state.appendingPathComponent("session-v2.json")).count
        let importStateBytes = try Data(contentsOf: state.appendingPathComponent("state.json")).count
        let checkpointBytes = try XCTUnwrap(checkpoint).canonicalJSON().utf8.count
        let sorted = batchSeconds.sorted()
        let receipt: [String: Any] = [
            "gate": "10000 actual synthetic note writes",
            "fixture": root.path,
            "notes": total,
            "batches": rounds,
            "finalFiles": before.count,
            "status": progress?.status.rawValue ?? "missing",
            "receiptReplayPreserved": replay.checkpoint == lastAcknowledged?.checkpoint,
            "elapsedSeconds": Date().timeIntervalSince(started),
            "batchSeconds": batchSeconds,
            "batchMedianSeconds": sorted[sorted.count / 2],
            "batchMaxSeconds": sorted.last ?? 0,
            "sessionLedgerBytes": ledgerBytes,
            "importStateBytes": importStateBytes,
            "shortcutCheckpointBytes": checkpointBytes
        ]
        let data = try JSONSerialization.data(withJSONObject: receipt, options: [.prettyPrinted, .sortedKeys])
        if let receiptPath = ProcessInfo.processInfo.environment["NOTES_SYNC_STRESS_RECEIPT"] {
            try data.write(to: URL(fileURLWithPath: receiptPath), options: .atomic)
        }
        fputs("STRESS_COMPLETE notes=\(total) batches=\(rounds) files=\(before.count) ledgerBytes=\(ledgerBytes) checkpointBytes=\(checkpointBytes)\n", stderr)
        fflush(stderr)
    }
}
