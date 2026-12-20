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
        }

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

    func testMissingEmbeddedResourceCannotAcknowledgeIncompleteNote() async throws {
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
        let missing = NotesSyncManifestItem(sourceID: "incomplete", title: "Missing", createdAt: "2026-12-01T07:01:00Z")
        let manifest = [sibling, missing]
        let request = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "captureFormat": "webarchive-v1",
            "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self)
        ])
        let payload = try await service.prepareBatchSync(payload: String(decoding: request, as: UTF8.self))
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

        let response: String?
        do {
            response = try await service.commitBatchSync(payload: payload, files: files)
        } catch {
            // Refusing the incomplete export is valid. Surface unexpected infrastructure failures.
            switch error {
            case NotesSyncBatchError.missingExport, NotesSyncBatchError.blocked,
                 AppleNotesSyncEngine.Failure.incomplete, NotesRichArchive.Failure.invalidResource:
                break
            default:
                throw error
            }
            print("RICH-03 refusal: \(error)")
            response = nil
        }
        if let response {
            let result = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(response.utf8))
            print("RICH-03 status=\(result.status) action=\(result.nextAction) created=\(result.receipt?.created ?? 0)")
            XCTAssertLessThan(result.receipt?.created ?? 0, manifest.count)
            XCTAssertNotEqual(result.status, .completed)
            XCTAssertNotEqual(result.nextAction, "finish")
            XCTAssertLessThan(result.checkpoint.cursor, manifest.count)
            XCTAssertLessThan(result.progress.committedCount, manifest.count)
        }

        let reopened = openService()
        let checkpointJSON = try await reopened.batchCheckpointJSON()
        let checkpoint = try decoder.decode(NotesSyncCheckpoint.self, from: Data(checkpointJSON.utf8))
        let enumerator = try XCTUnwrap(fm.enumerator(at: state, includingPropertiesForKeys: nil))
        let sessions = enumerator.compactMap { $0 as? URL }.filter { $0.lastPathComponent == "session-v2.json" }
        XCTAssertEqual(sessions.count, 1)
        let sessionURL = try XCTUnwrap(sessions.first)
        let ledger = try decoder.decode(Ledger.self, from: Data(contentsOf: sessionURL))
        let acknowledged = ledger.receipts.values.flatMap(\.items).map(\.identity)
        print("RICH-03 limitations=\(converted.limitations) cursor=\(checkpoint.cursor) " +
              "inventory=\(ledger.manifest.count) missingACK=\(acknowledged.contains(missing.identity))")
        XCTAssertEqual(checkpoint.sessionID, claim.sessionID)
        XCTAssertEqual(checkpoint.manifestRevision, claim.manifestRevision)
        XCTAssertEqual(Set(ledger.manifest.map(\.identity)), Set(manifest.map(\.identity)))
        XCTAssertEqual(checkpoint.cursor, ledger.committed.count)
        XCTAssertFalse(ledger.committed.contains(missing.identity))
        XCTAssertFalse(acknowledged.contains(missing.identity))
    }
}
