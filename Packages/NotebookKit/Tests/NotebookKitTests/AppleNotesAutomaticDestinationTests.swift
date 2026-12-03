import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

@MainActor
final class AppleNotesAutomaticDestinationTests: XCTestCase {
    @MainActor private struct Fixture {
        let root: URL
        let managedRoot: URL
        let stateRoot: URL
        let suite: String
        let defaults: UserDefaults

        func service() -> AppleNotesSyncService {
            AppleNotesSyncService(defaults: defaults, stateRoot: stateRoot, managedRoot: managedRoot,
                                 bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        }
        func clean() {
            defaults.removePersistentDomain(forName: suite)
            try? FileManager.default.removeItem(at: root)
        }
    }

    private func fixture() throws -> Fixture {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-automatic-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        let suite = "notes-automatic-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        return Fixture(root: root, managedRoot: root.appendingPathComponent("Documents", isDirectory: true),
                       stateRoot: root.appendingPathComponent("State", isDirectory: true), suite: suite, defaults: defaults)
    }

    private func samePath(_ a: URL, _ b: URL) -> Bool {
        a.resolvingSymlinksInPath().standardizedFileURL.path == b.resolvingSymlinksInPath().standardizedFileURL.path
    }

    func testFreshSetupAndRepeatedSyncKeepOneFolderAndIdentity() async throws {
        let f = try fixture(); defer { f.clean() }
        let service = f.service()
        XCTAssertFalse(service.hasDestination)
        XCTAssertFalse(service.isSyncEnabled)
        XCTAssertEqual(service.syncDirection, "both")
        let checkpoint = try await service.batchCheckpointJSON()
        XCTAssertEqual(checkpoint, "")
        let pending = try await service.claimPending()
        XCTAssertTrue(pending.isEmpty)
        try await service.setSyncEnabled(true)
        let directory = try service.ensureDestination()
        XCTAssertTrue(samePath(directory, f.managedRoot.appendingPathComponent("Apple Notes")))
        XCTAssertTrue(service.isSyncEnabled)
        let identifier = service.destinationIdentifier
        _ = try await service.synchronize(.init(notes: [.init(id: "note-1", title: "בדיקה", folder: "עבודה/פרויקט", markdown: "First")]))
        let reopened = f.service()
        XCTAssertEqual(reopened.destinationIdentifier, identifier)
        XCTAssertTrue(reopened.isSyncEnabled)
        XCTAssertTrue(samePath(try reopened.ensureDestination(), directory))
        _ = try await reopened.synchronize(.init(notes: [.init(id: "note-1", title: "בדיקה", folder: "עבודה/פרויקט", markdown: "Second")]))
        let child = directory.appendingPathComponent("עבודה/פרויקט")
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: child.path).filter { $0.hasSuffix(".md") }, ["בדיקה.md"])
        XCTAssertEqual(try String(contentsOf: child.appendingPathComponent("בדיקה.md"), encoding: .utf8), "Second")
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: f.managedRoot.path), ["Apple Notes"])
    }

    func testLegacyConfigurationRetainsBookmarkLedgerAndOutbox() async throws {
        let f = try fixture(); defer { f.clean() }
        let old = f.root.appendingPathComponent("Existing")
        try FileManager.default.createDirectory(at: old, withIntermediateDirectories: true)
        let first = f.service()
        try first.chooseDestination(old)
        first.syncDirection = "importOnly"
        _ = try await first.synchronize(.init(notes: [.init(id: "legacy", title: "Legacy", markdown: "Original")]))
        let id = first.destinationIdentifier
        let queued = UUID().uuidString
        try await first.enqueue(kind: .create, id: nil, title: "Pending", markdown: "Retain", requestID: queued)
        let key = "AppleNotesSync.configuration.v1"
        var legacy = try XCTUnwrap(JSONSerialization.jsonObject(with: XCTUnwrap(f.defaults.data(forKey: key))) as? [String: Any])
        legacy.removeValue(forKey: "enabled")
        legacy.removeValue(forKey: "managedDestinationName")
        f.defaults.set(try JSONSerialization.data(withJSONObject: legacy), forKey: key)

        let reopened = f.service()
        XCTAssertTrue(reopened.isSyncEnabled)
        XCTAssertEqual(reopened.syncDirection, "importOnly")
        try await reopened.setSyncEnabled(true)
        XCTAssertEqual(reopened.destinationIdentifier, id)
        XCTAssertTrue(samePath(try reopened.ensureDestination(), old))
        XCTAssertFalse(FileManager.default.fileExists(atPath: f.managedRoot.path))
        let pending = try await reopened.pending()
        XCTAssertEqual(pending.map(\.id), [queued])
        _ = try await reopened.synchronize(.init(notes: [.init(id: "legacy", title: "Legacy", markdown: "Updated")]))
        XCTAssertEqual(try String(contentsOf: old.appendingPathComponent("Legacy.md"), encoding: .utf8), "Updated")
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: old.path).filter { $0.hasSuffix(".md") }, ["Legacy.md"])
    }

    func testExistingUnrelatedFolderAndMissingManagedFolderAreNotAdopted() async throws {
        let f = try fixture(); defer { f.clean() }
        let occupied = f.managedRoot.appendingPathComponent("Apple Notes")
        try FileManager.default.createDirectory(at: occupied, withIntermediateDirectories: true)
        let unrelated = occupied.appendingPathComponent("Unrelated.md")
        try Data("Keep".utf8).write(to: unrelated)
        let service = f.service()
        try await service.setSyncEnabled(true)
        let folder = try service.ensureDestination()
        XCTAssertEqual(folder.lastPathComponent, "Apple Notes (2)")
        XCTAssertEqual(try String(contentsOf: unrelated, encoding: .utf8), "Keep")
        let id = service.destinationIdentifier
        try FileManager.default.removeItem(at: folder)
        let reopened = f.service()
        XCTAssertThrowsError(try reopened.ensureDestination())
        XCTAssertEqual(reopened.destinationIdentifier, id)
        XCTAssertFalse(FileManager.default.fileExists(atPath: folder.path))
        try FileManager.default.createSymbolicLink(at: folder, withDestinationURL: occupied)
        XCTAssertThrowsError(try reopened.ensureDestination())
        XCTAssertEqual(try String(contentsOf: unrelated, encoding: .utf8), "Keep")
    }

    func testDisablePreservesPendingChangesAndBlocksNewWrites() async throws {
        let f = try fixture(); defer { f.clean() }
        let service = f.service()
        try await service.setSyncEnabled(true)
        let id = service.destinationIdentifier
        let folder = try service.ensureDestination()
        let operation = UUID().uuidString
        try await service.enqueue(kind: .create, id: nil, title: "Pending", markdown: "Retain", requestID: operation)
        try await service.setSyncEnabled(false)
        let reopened = f.service()
        XCTAssertFalse(reopened.isSyncEnabled)
        XCTAssertEqual(reopened.destinationIdentifier, id)
        XCTAssertTrue(samePath(try reopened.ensureDestination(), folder))
        let pending = try await reopened.pending()
        XCTAssertEqual(pending.map(\.id), [operation])
        let claimedWhileDisabled = try await reopened.claimPending()
        XCTAssertTrue(claimedWhileDisabled.isEmpty)
        do {
            _ = try await reopened.synchronize(.init(notes: [.init(id: "blocked", title: "Blocked", markdown: "No")]))
            XCTFail("Disabled sync accepted a new import")
        } catch {}
        try await reopened.setSyncEnabled(true)
        let claimed = try await reopened.claimPending()
        XCTAssertEqual(claimed.map(\.id), [operation])
        do {
            try await reopened.setSyncEnabled(false)
            XCTFail("An uncertain outgoing claim was disabled")
        } catch {}
        XCTAssertTrue(reopened.isSyncEnabled)
        XCTAssertEqual(reopened.destinationIdentifier, id)
    }

    func testShortcutFirstSetupAndActiveLeaseCannotBeDisabled() async throws {
        let f = try fixture(); defer { f.clean() }
        let service = f.service()
        let manifest = [NotesSyncManifestItem(sourceID: "test-1", title: "First", folder: "Folder/Subfolder", createdAt: "2026-12-01T04:00:00Z")]
        let request = try JSONSerialization.data(withJSONObject: [
            "schemaVersion": 2, "manifestJSON": String(decoding: try JSONEncoder().encode(manifest), as: UTF8.self),
            "checkpointJSON": ""
        ], options: [.sortedKeys])
        let preparedJSON = try await service.prepareBatchSync(payload: String(decoding: request, as: UTF8.self))
        XCTAssertTrue(service.hasDestination)
        XCTAssertTrue(service.isSyncEnabled)
        let id = service.destinationIdentifier
        do {
            try await service.setSyncEnabled(false)
            XCTFail("Disabling must not retire an active batch")
        } catch {}
        XCTAssertTrue(service.isSyncEnabled)
        let decoder = JSONDecoder(); decoder.dateDecodingStrategy = .iso8601
        let envelope = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(preparedJSON.utf8))
        let selected = try XCTUnwrap(envelope.selectedEntries.first)
        let files = [AppleNotesSyncEngine.ExportFile(name: selected.exportBasename + ".md", data: Data("First\n\nBody".utf8))]
        let ack = try await service.commitBatchSync(payload: preparedJSON, files: files)
        XCTAssertEqual(try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(ack.utf8)).checkpoint.cursor, 1)
        XCTAssertEqual(service.destinationIdentifier, id)
        XCTAssertTrue(FileManager.default.fileExists(atPath: try service.ensureDestination().appendingPathComponent("Folder/Subfolder/First.md").path))
    }

    func testCorruptConfigurationDoesNotCreateANewDestination() async throws {
        let f = try fixture(); defer { f.clean() }
        let key = "AppleNotesSync.configuration.v1"
        let corrupt = Data("corrupt".utf8)
        f.defaults.set(corrupt, forKey: key)
        let service = f.service()
        do {
            try await service.setSyncEnabled(true)
            XCTFail("Unreadable configuration must not be replaced")
        } catch {}
        XCTAssertEqual(f.defaults.data(forKey: key), corrupt)
        XCTAssertFalse(FileManager.default.fileExists(atPath: f.managedRoot.path))
    }
}
