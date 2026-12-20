#if os(macOS)
import CryptoKit
import Darwin
import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// REC-04, synthetic F-PAIR. Exercises managed storage only, without Notes or security-scoped bookmarks.
@MainActor
final class AppleNotesDestinationPermissionTests: XCTestCase {
    private struct Ledger: Decodable {
        struct Commit: Decodable { let envelope: NotesSyncBatchEnvelope }
        let sessionID: String
        let committed: [String]
        let receipts: [String: Commit]
        let lastReceiptID: String?
        let status: SyncPhase
    }

    private func hashes(in root: URL) throws -> [String: String] {
        var result = [String: String]()
        for path in try FileManager.default.subpathsOfDirectory(atPath: root.path) {
            let url = root.appendingPathComponent(path)
            let info = try url.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey])
            XCTAssertNotEqual(info.isSymbolicLink, true)
            if info.isRegularFile == true {
                let bytes = try Data(contentsOf: url)
                result[path] = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
            }
        }
        return result
    }

    private func mode(of url: URL) throws -> Int {
        let attributes = try FileManager.default.attributesOfItem(atPath: url.path)
        return try XCTUnwrap(attributes[.posixPermissions] as? NSNumber).intValue
    }

    func testCompletedPairSurvivesManagedDestinationPermissionLossAndRestoration() async throws {
        guard geteuid() != 0, getuid() != 0 else { return XCTFail("Run as a non-root user") }
        let fm = FileManager.default
        let namespace = "REC04-" + UUID().uuidString
        let root = fm.temporaryDirectory.appendingPathComponent(namespace, isDirectory: true)
        let managed = root.appendingPathComponent("Managed", isDirectory: true)
        let state = root.appendingPathComponent("State", isDirectory: true)
        let defaults = try XCTUnwrap(UserDefaults(suiteName: namespace))
        try fm.createDirectory(at: root, withIntermediateDirectories: false, attributes: [.posixPermissions: 0o700])
        defer { defaults.removePersistentDomain(forName: namespace); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: state, managedRoot: managed)
        let destination = try service.ensureDestination()
        let identifier = service.destinationIdentifier
        service.batchSize = 1
        let manifest = [
            NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T04:00:00Z"),
            NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T04:01:00Z")
        ]
        let manifestJSON = String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self)
        func request(_ checkpoint: String) throws -> String {
            let data = try JSONSerialization.data(withJSONObject: [
                "schemaVersion": 2, "manifestJSON": manifestJSON, "checkpointJSON": checkpoint
            ])
            return String(decoding: data, as: UTF8.self)
        }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        func envelope(_ json: String) throws -> NotesSyncBatchEnvelope {
            try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(json.utf8))
        }

        var checkpoint = ""
        var acks = [NotesSyncBatchEnvelope]()
        var expectedFiles = [Data]()
        for (offset, item) in manifest.sorted(by: { $0.identity < $1.identity }).enumerated() {
            let prepared = try await service.prepareBatchSync(payload: request(checkpoint))
            let claim = try envelope(prepared)
            XCTAssertEqual(claim.selectedEntries.count, 1)
            let entry = try XCTUnwrap(claim.selectedEntries.first)
            XCTAssertEqual(entry.index, try XCTUnwrap(manifest.firstIndex(of: item)) + 1)
            let body = item.title + "\n\n" + namespace + ":" + item.title + ":v1"
            expectedFiles.append(Data(AppleNotesImport.convert(body, title: item.title) { _ in nil }.utf8))
            let result = try await service.commitBatchSync(payload: prepared, files: [
                .init(name: entry.exportBasename + ".md", data: Data(body.utf8))
            ])
            let ack = try envelope(result)
            let batch = try XCTUnwrap(claim.batchID)
            XCTAssertEqual(ack.receipt?.runID, batch)
            XCTAssertEqual(ack.receipt?.created, 1)
            XCTAssertEqual(ack.checkpoint.receiptID, batch)
            XCTAssertEqual(ack.checkpoint.cursor, offset + 1)
            XCTAssertEqual(ack.status, offset == 0 ? .waitingNext : .completed)
            XCTAssertEqual(ack.nextAction, offset == 0 ? "nextBatch" : "finish")
            checkpoint = try await service.batchCheckpointJSON()
            XCTAssertEqual(try decoder.decode(NotesSyncCheckpoint.self, from: Data(checkpoint.utf8)), ack.checkpoint)
            print("REC04 \(Date()) source=\(item.title) ACK=\(batch) checkpoint=\(checkpoint)")
            acks.append(ack)
        }

        let terminal = try XCTUnwrap(acks.last)
        let journal = state.appendingPathComponent(identifier).appendingPathComponent("session-v2.json")
        let ledger = try JSONDecoder().decode(Ledger.self, from: Data(contentsOf: journal))
        XCTAssertEqual(ledger.status, .completed)
        XCTAssertEqual(ledger.sessionID, terminal.sessionID)
        XCTAssertEqual(ledger.lastReceiptID, terminal.checkpoint.receiptID)
        XCTAssertEqual(ledger.committed.sorted(), manifest.map(\.identity).sorted())
        XCTAssertEqual(ledger.receipts.count, 2)
        for ack in acks {
            let key = try XCTUnwrap(ack.checkpoint.receiptID)
            XCTAssertEqual(ack.sessionID, ledger.sessionID)
            XCTAssertEqual(ledger.receipts[key]?.envelope.checkpoint, ack.checkpoint)
            XCTAssertEqual(ledger.receipts[key]?.envelope.receipt?.runID, key)
        }
        let durable = try hashes(in: state)
        let files = try hashes(in: managed)
        XCTAssertEqual(files.count, 2)
        let contents = try files.keys.map { try Data(contentsOf: managed.appendingPathComponent($0)) }
        for expected in expectedFiles { XCTAssertEqual(contents.filter { $0 == expected }.count, 1) }
        XCTAssertTrue(durable.keys.contains(identifier + "/session-v2.json"))
        let replay = try request(checkpoint)
        let original = try mode(of: managed)
        XCTAssertEqual(Darwin.access(destination.path, F_OK), 0)
        do {
            defer { XCTAssertNoThrow(try fm.setAttributes([.posixPermissions: original], ofItemAtPath: managed.path)) }
            try fm.setAttributes([.posixPermissions: original & ~0o111], ofItemAtPath: managed.path)
            let probe = Darwin.access(destination.path, F_OK)
            let code = errno
            guard probe == -1, code == EACCES else { return XCTFail("Expected EACCES, got \(probe), errno \(code)") }
            print("REC04 \(Date()) uid=\(geteuid()) EACCES=\(code) checkpoint=\(checkpoint) state=\(durable) files=\(files)")
            for operation in ["checkpoint", "prepare"] {
                do {
                    if operation == "checkpoint" {
                        _ = try await service.batchCheckpointJSON()
                    } else {
                        _ = try await service.prepareBatchSync(payload: replay)
                    }
                    XCTFail("\(operation) succeeded without traversal permission")
                } catch AppleNotesSyncEngine.Failure.invalid(let message) {
                    XCTAssertEqual(message, ANSyncText.text("The Apple Notes folder is unavailable."))
                    print("REC04 \(Date()) \(operation) rejected: \(message)")
                }
                XCTAssertEqual(service.destinationIdentifier, identifier)
                XCTAssertEqual(try hashes(in: state), durable)
            }
        }

        XCTAssertEqual(try mode(of: managed), original)
        XCTAssertEqual(Darwin.access(destination.path, F_OK), 0)
        XCTAssertEqual(try hashes(in: managed), files)
        let restored = try await service.batchCheckpointJSON()
        XCTAssertEqual(restored, checkpoint)
        XCTAssertEqual(try hashes(in: state), durable)
        let replayJSON = try await service.prepareBatchSync(payload: replay)
        let finish = try envelope(replayJSON)
        XCTAssertEqual(finish.sessionID, terminal.sessionID)
        XCTAssertEqual(finish.checkpoint, terminal.checkpoint)
        XCTAssertEqual(finish.status, .completed)
        XCTAssertEqual(finish.progress.committedCount, 2)
        XCTAssertEqual(finish.nextAction, "finish")
        XCTAssertTrue(finish.selectedEntries.isEmpty)
        XCTAssertTrue(finish.selectedIndices.isEmpty)
        XCTAssertNil(finish.batchID)
        XCTAssertNil(finish.receipt)
        let finalCheckpoint = try await service.batchCheckpointJSON()
        XCTAssertEqual(finalCheckpoint, checkpoint)
        XCTAssertEqual(try hashes(in: state), durable)
        XCTAssertEqual(try hashes(in: managed), files)
        print("REC04 \(Date()) restored mode=\(original) checkpoint=\(finalCheckpoint) finish without selection or ACK")
    }
}
#endif
