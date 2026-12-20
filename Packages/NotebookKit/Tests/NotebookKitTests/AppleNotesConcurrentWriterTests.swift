#if os(macOS)
import Darwin
import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// Opt-in S04 native contention. Only the driver can release the first writer.
final class AppleNotesConcurrentWriterTests: XCTestCase {
    private struct Event: Codable {
        let nonce: String
        let pid, parent: Int32
        let stage: String
    }

    private enum GateError: Error { case timeout, invalidRelease }

    func testDuplicatePrepareDuringCommit() async throws {
        let env = ProcessInfo.processInfo.environment
        guard let role = env["NOTEBOOK_S04_ROLE"] else {
            throw XCTSkip("Run via Tools/QA/s04_concurrent_writer.py")
        }
        let nonce = try XCTUnwrap(UUID(uuidString: env["NOTEBOOK_S04_ID"] ?? "")).uuidString
        let root = URL(fileURLWithPath: try XCTUnwrap(env["TMPDIR"]), isDirectory: true)
            .appendingPathComponent("S04-" + nonce, isDirectory: true)
        let destination = root.appendingPathComponent("Notes", isDirectory: true)
        let state = root.appendingPathComponent("State", isDirectory: true)
        let parent = getppid()
        let pid = getpid()
        guard String(parent) == env["NOTEBOOK_S04_PARENT"] else { return XCTFail("Wrong driver") }

        @Sendable func mark(_ stage: String) throws {
            let event = Event(nonce: nonce, pid: pid, parent: parent, stage: stage)
            try JSONEncoder().encode(event).write(to: root.appendingPathComponent(stage + ".json"), options: .atomic)
        }

        let a = NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T07:00:00Z")
        let b = NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T07:01:00Z")
        let request = NotesSyncPrepareRequest(manifest: [a, b])
        let adapter = AppleNotesSyncEngine(destination: destination, stateFolder: state)
        if role == "duplicate" {
            let event = try JSONDecoder().decode(Event.self, from: Data(contentsOf: root.appendingPathComponent("held.json")))
            guard event.nonce == nonce, event.stage == "held", event.parent == parent,
                  event.pid != pid, String(event.pid) == env["NOTEBOOK_S04_WRITER"] else {
                return XCTFail("Wrong live writer")
            }
            do {
                _ = try await adapter.prepareBatch(request, batchSize: 1)
                XCTFail("Duplicate prepare returned an envelope")
            } catch NotesSyncEngine.Failure.busy {
                try mark("busy")
            }
            return
        }

        guard role == "writer" else { return XCTFail("Unknown role") }
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: false)
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: false)
        let prepared = try await adapter.prepareBatch(request, batchSize: 1)
        let batch = try XCTUnwrap(prepared.batchID)
        XCTAssertEqual(prepared.selectedIndices, [1])
        let selection = try XCTUnwrap(prepared.selectedEntries.first)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        try encoder.encode(prepared).write(to: root.appendingPathComponent("prepared.json"), options: .withoutOverwriting)

        // The host adapter does not expose a normalizer hook. Gate the production core
        // inside its synchronous converter, after the claim is persisted under flock.
        let writer = NotesSyncEngine(destination: destination, stateFolder: state) { text, title, targets in
            try mark("held")
            let release = root.appendingPathComponent("release")
            let deadline = DispatchTime.now() + 90
            while !FileManager.default.fileExists(atPath: release.path) {
                guard DispatchTime.now() < deadline else { throw GateError.timeout }
                Thread.sleep(forTimeInterval: 0.05)
            }
            guard try Data(contentsOf: release) == Data("\(nonce)/\(pid)/\(parent)".utf8),
                  getppid() == parent else { throw GateError.invalidRelease }
            return AppleNotesImport.convert(text, title: title) { address in
                guard let target = targets[address.removingPercentEncoding ?? address] else { return nil }
                return .asset(target.path, isPicture: target.isPicture)
            }
        }
        let items = try await writer.claimedItems(for: prepared)
        XCTAssertEqual(items, [a])
        let file = AppleNotesSyncEngine.ExportFile(name: selection.exportBasename + ".md",
            data: Data((a.title + "\n\n" + nonce + ":PAIR-A:v1").utf8))
        let notes = try AppleNotesSyncEngine.batchNotes(prepared, items: items, files: [file])
        let expected = AppleNotesImport.convert(try XCTUnwrap(notes.first).markdown, title: a.title) { _ in nil }
        let ack = try await writer.commitBatch(prepared, notes: notes)
        XCTAssertEqual(ack.sessionID, prepared.sessionID)
        XCTAssertEqual(ack.leaseEpoch, prepared.leaseEpoch)
        XCTAssertEqual(ack.batchID, batch)
        XCTAssertEqual(ack.status, .waitingNext)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        XCTAssertEqual(ack.checkpoint.receiptID, batch)
        XCTAssertEqual(ack.receipt?.runID, batch)
        XCTAssertEqual(ack.receipt?.created, 1)

        let ledgerURL = state.appendingPathComponent("session-v2.json")
        let stateURL = state.appendingPathComponent("state.json")
        let ledger = try Data(contentsOf: ledgerURL)
        let bytes = try Data(contentsOf: stateURL)
        let imported = try JSONDecoder().decode(NotesSyncEngine.State.self, from: bytes)
        XCTAssertEqual(Set(imported.entries.keys), [a.identity])
        let entry = try XCTUnwrap(imported.entries[a.identity])
        let noteURL = destination.appendingPathComponent(entry.path)
        XCTAssertTrue(expected.contains(nonce + ":PAIR-A:v1"))
        XCTAssertEqual(try Data(contentsOf: noteURL), Data(expected.utf8))
        XCTAssertEqual(entry.importedHash, NotesSyncEngine.hash(Data(expected.utf8)))
        let replay = try await adapter.commitBatch(prepared, files: [file])
        XCTAssertEqual(try encoder.encode(replay), try encoder.encode(ack))
        XCTAssertEqual(try Data(contentsOf: ledgerURL), ledger)
        XCTAssertEqual(try Data(contentsOf: stateURL), bytes)
        XCTAssertEqual(try Data(contentsOf: noteURL), Data(expected.utf8))
        try encoder.encode(ack).write(to: root.appendingPathComponent("ack.json"), options: .withoutOverwriting)
        try mark("complete")
    }
}
#endif
