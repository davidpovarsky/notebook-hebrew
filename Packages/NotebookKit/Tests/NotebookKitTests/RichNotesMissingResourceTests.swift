import Foundation
import NotesRichImport
import NotesSyncKit
import XCTest
@testable import NotebookKit

@MainActor
final class RichNotesMissingResourceTests: XCTestCase {
    private struct Ledger: Decodable {
        struct Commit: Decodable {
            let items: [NotesSyncManifestItem]
            let envelope: NotesSyncBatchEnvelope
        }

        let status: SyncPhase
        let manifest: [NotesSyncManifestItem]
        let committed: Set<String>
        let receipts: [String: Commit]
    }

    private func archive(_ html: String) throws -> Data {
        let main: [String: Any] = [
            "WebResourceMIMEType": "text/html",
            "WebResourceURL": "file:///qa.html",
            "WebResourceData": Data(html.utf8)
        ]
        return try PropertyListSerialization.data(
            fromPropertyList: ["WebMainResource": main], format: .binary, options: 0
        )
    }

    func testMissingPictureCommitsBothNotesRetainsArchiveAndLimitationWithoutReexport() async throws {
        let complete = try archive("<p>Complete <strong>sibling</strong></p>")
        let incomplete = try archive("<p>Missing scan <img src='file:///missing.png'></p>")
        let converted = try NotesRichArchive.convert(incomplete)
        XCTAssertEqual(converted.limitations, ["missingEmbeddedResource"])
        XCTAssertTrue(converted.resources.contains { $0.data == incomplete })
        XCTAssertTrue(try NotesRichArchive.convert(complete).limitations.isEmpty)

        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes = root.appendingPathComponent("Notes")
        let state = root.appendingPathComponent("State")
        let suite = "missing-embedded-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer {
            defaults.removePersistentDomain(forName: suite)
            try? fm.removeItem(at: root)
        }
        try fm.createDirectory(at: notes, withIntermediateDirectories: true)
        @MainActor func openService() -> AppleNotesSyncService {
            AppleNotesSyncService(defaults: defaults, stateRoot: state,
                                  bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        }
        let service = openService()
        try service.chooseDestination(notes)
        service.batchSize = 2
        let sibling = NotesSyncManifestItem(sourceID: "complete", title: "Sibling", createdAt: "2026-12-01T07:00:00Z")
        // Separate asset folders so the sibling's archive cannot satisfy the missing note's checks.
        let missing = NotesSyncManifestItem(sourceID: "incomplete", title: "Missing", folder: "Scans",
                                            createdAt: "2026-12-01T07:01:00Z")
        let manifest = [sibling, missing]
        let request = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "captureFormat": "webarchive-v1",
            "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self)
        ])
        let requestJSON = String(decoding: request, as: UTF8.self)
        let payload = try await service.prepareBatchSync(payload: requestJSON)
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        let claim = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(payload.utf8))
        XCTAssertEqual(claim.checkpoint.cursor, 0)
        XCTAssertEqual(claim.selectedEntries.map(\.index).sorted(), [1, 2])
        let archives = [1: complete, 2: incomplete]
        let files = try claim.selectedEntries.map { entry in
            AppleNotesSyncEngine.ExportFile(name: entry.exportBasename + ".rich.webarchive",
                                            data: try XCTUnwrap(archives[entry.index]))
        }

        let batchID = try XCTUnwrap(claim.batchID)
        let response = try await service.commitBatchSync(payload: payload, files: files)
        let ack = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(response.utf8))
        XCTAssertEqual(ack.status, .completed)
        XCTAssertEqual(ack.nextAction, "finish")
        XCTAssertEqual(ack.receipt?.runID, batchID)
        XCTAssertEqual(ack.receipt?.created, 2)
        XCTAssertEqual(ack.progress.committedCount, 2)
        XCTAssertEqual(ack.checkpoint.cursor, 2)
        XCTAssertEqual(ack.checkpoint.receiptID, batchID)

        let reopened = openService()
        let checkpointJSON = try await reopened.batchCheckpointJSON()
        let checkpoint = try decoder.decode(NotesSyncCheckpoint.self, from: Data(checkpointJSON.utf8))
        XCTAssertEqual(checkpoint, ack.checkpoint)
        XCTAssertEqual(checkpoint.sessionID, claim.sessionID)
        XCTAssertEqual(checkpoint.manifestRevision, claim.manifestRevision)

        let folder = state.appendingPathComponent(reopened.destinationIdentifier)
        let disk = JSONDecoder()
        let ledger = try disk.decode(Ledger.self, from: Data(contentsOf: folder.appendingPathComponent("session-v2.json")))
        let identities = Set(manifest.map(\.identity))
        XCTAssertEqual(ledger.status, .completed)
        XCTAssertEqual(Set(ledger.manifest.map(\.identity)), identities)
        XCTAssertEqual(ledger.committed, identities)
        XCTAssertEqual(ledger.receipts.count, 1)
        let commit = try XCTUnwrap(ledger.receipts[batchID])
        XCTAssertEqual(commit.items.map(\.identity).sorted(), identities.sorted())
        XCTAssertEqual(commit.envelope.status, .completed)
        XCTAssertEqual(commit.envelope.checkpoint, checkpoint)
        XCTAssertEqual(commit.envelope.receipt?.runID, batchID)
        XCTAssertEqual(commit.envelope.receipt?.created, 2)

        let saved = try disk.decode(NotesSyncEngine.State.self, from: Data(contentsOf: folder.appendingPathComponent("state.json")))
        XCTAssertEqual(Set(saved.entries.keys), identities)
        let entry = try XCTUnwrap(saved.entries[missing.identity])
        let note = notes.appendingPathComponent(entry.path)
        XCTAssertEqual(note.deletingLastPathComponent().lastPathComponent, missing.folder)
        XCTAssertTrue(try String(contentsOf: note, encoding: .utf8).contains("Missing scan"))
        let assets = note.deletingLastPathComponent().appendingPathComponent(".assets/apple-notes")
        let stored = try fm.contentsOfDirectory(at: assets, includingPropertiesForKeys: nil)
        func companion(_ suffix: String) throws -> Data {
            let matches = stored.filter { $0.lastPathComponent.hasSuffix("-" + suffix) }
            XCTAssertEqual(matches.count, 1)
            return try Data(contentsOf: XCTUnwrap(matches.first))
        }
        XCTAssertEqual(try companion("source.webarchive"), incomplete)
        let limitations = try disk.decode([String].self, from: companion("import-limitations.json"))
        XCTAssertEqual(limitations, ["missingEmbeddedResource"])

        // Include hidden assets and the durable session, so a silent rewrite or extra receipt is visible.
        func snapshot() throws -> [String: Data] {
            var bytes = [String: Data]()
            for path in try fm.subpathsOfDirectory(atPath: root.path) {
                let url = root.appendingPathComponent(path)
                if try url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true {
                    bytes[path] = try Data(contentsOf: url)
                }
            }
            return bytes
        }
        let before = try snapshot()
        let repeated = try await reopened.prepareBatchSync(payload: requestJSON)
        let finish = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(repeated.utf8))
        XCTAssertEqual(finish.sessionID, claim.sessionID)
        XCTAssertEqual(finish.checkpoint, checkpoint)
        XCTAssertEqual(finish.status, .completed)
        XCTAssertEqual(finish.nextAction, "finish")
        XCTAssertTrue(finish.selectedEntries.isEmpty)
        XCTAssertTrue(finish.selectedIndices.isEmpty)
        XCTAssertNil(finish.batchID)
        XCTAssertNil(finish.receipt)
        XCTAssertEqual(try snapshot(), before)
    }
}
