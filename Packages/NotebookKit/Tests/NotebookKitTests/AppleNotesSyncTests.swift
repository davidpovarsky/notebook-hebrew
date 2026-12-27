import XCTest
import Foundation
import Darwin
@testable import NotebookKit

final class AppleNotesSyncTests: XCTestCase {
    private func fixture() throws -> (URL, URL, AppleNotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-sync-test-" + UUID().uuidString)
        let notes = root.appendingPathComponent("Notes"), state = root.appendingPathComponent("State")
        try FileManager.default.createDirectory(at: notes, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (notes, state, AppleNotesSyncEngine(destination: notes, stateFolder: state))
    }

    private func snapshot(_ text: String, title: String = "Note", id: String = "n", run: String = UUID().uuidString) -> AppleNotesSyncEngine.Snapshot {
        .init(runID: run, notes: [.init(id: id, title: title, markdown: text)])
    }

    private func text(_ folder: URL, _ name: String) throws -> String { try String(contentsOf: folder.appendingPathComponent(name), encoding: .utf8) }
    private func names(_ folder: URL) throws -> [String] { try FileManager.default.contentsOfDirectory(atPath: folder.path).sorted() }

    func testIncrementalImportAndExactReplay() async throws {
        let (notes, _, engine) = try fixture()
        let first = snapshot("one", run: "finished")
        let made = try await engine.apply(first)
        XCTAssertEqual(made.created, 1)
        let replayed = try await engine.apply(first)
        XCTAssertTrue(replayed.replayed)
        XCTAssertEqual(try text(notes, "Note.md"), "one")
        do { _ = try await engine.apply(snapshot("different", run: "finished")); XCTFail("Reused completed ID accepted") }
        catch {}
        let changed = try await engine.apply(snapshot("two"))
        XCTAssertEqual(changed.updated, 1)
        XCTAssertEqual(try text(notes, "Note.md"), "two")
    }

    func testSourceRenamePreservesIdentityAndHistory() async throws {
        let (notes, state, engine) = try fixture()
        _ = try await engine.apply(snapshot("one"))
        let renamed = try await engine.apply(snapshot("two", title: "Renamed"))
        XCTAssertEqual(renamed.renamed, 1)
        XCTAssertFalse(FileManager.default.fileExists(atPath: notes.appendingPathComponent("Note.md").path))
        XCTAssertEqual(try text(notes, "Renamed.md"), "two")
        // The old note is retired only if its baseline is still unchanged.
        let identity = try await engine.sourceID(for: notes.appendingPathComponent("Renamed.md"))
        XCTAssertEqual(identity, "n")
        XCTAssertTrue(FileManager.default.fileExists(atPath: state.appendingPathComponent("state.json").path))
        let history = state.appendingPathComponent("History/" + AppleNotesSyncEngine.hash(Data("one".utf8)) + ".md")
        XCTAssertEqual(try String(contentsOf: history, encoding: .utf8), "one")
    }

    func testLocalEditAndRemoteChangeKeepOneConflictAcrossRetries() async throws {
        let (notes, _, engine) = try fixture()
        _ = try await engine.apply(snapshot("original"))
        try Data("local edit".utf8).write(to: notes.appendingPathComponent("Note.md"), options: .atomic)
        let conflict = try await engine.apply(snapshot("source edit"))
        XCTAssertEqual(conflict.conflicts, 1)
        let before = try names(notes)
        _ = try await engine.apply(snapshot("source edit"))
        XCTAssertEqual(try names(notes), before)
        XCTAssertEqual(before.filter { $0.hasSuffix(".md") }.count, 2)
        XCTAssertEqual(try text(notes, "Note.md"), "local edit")
        let incoming = try XCTUnwrap(before.first { $0 != "Note.md" })
        XCTAssertEqual(try text(notes, incoming), "source edit")
    }

    func testMissingFilesAreReportedWithoutDeletionOrRecreation() async throws {
        let (notes, _, engine) = try fixture()
        _ = try await engine.apply(snapshot("original"))
        let absent = try await engine.apply(.init(completeInventory: true, notes: []))
        XCTAssertEqual(absent.missingFromSource, 1)
        XCTAssertEqual(try text(notes, "Note.md"), "original")
        try FileManager.default.removeItem(at: notes.appendingPathComponent("Note.md"))
        let removed = try await engine.apply(snapshot("changed"))
        XCTAssertEqual(removed.missingLocally, 1)
        XCTAssertTrue(try names(notes).isEmpty)
    }

    func testIncompleteAndDuplicateIdentityBatchesHaveNoWrites() async throws {
        let (notes, _, engine) = try fixture()
        let note = AppleNotesSyncEngine.Note(id: "n", title: "Note", markdown: "text")
        for invalid in [AppleNotesSyncEngine.Snapshot(complete: false, notes: [note]), .init(notes: [note, note])] {
            do { _ = try await engine.apply(invalid); XCTFail("Invalid batch accepted") } catch {}
        }
        XCTAssertTrue(try names(notes).isEmpty)
    }

    func testExistingUnrelatedFileAndDuplicateTitlesArePreserved() async throws {
        let (notes, _, engine) = try fixture()
        try Data("mine".utf8).write(to: notes.appendingPathComponent("Note.md"))
        let result = try await engine.apply(.init(notes: [.init(id: "a", title: "Note", markdown: "A"), .init(id: "b", title: "Note", markdown: "B")]))
        XCTAssertEqual(result.created, 2)
        XCTAssertEqual(try names(notes).count, 3)
        XCTAssertEqual(try text(notes, "Note.md"), "mine")
    }

    func testAttachmentRevisionsKeepOldDataAndRewriteLinks() async throws {
        let (notes, _, engine) = try fixture()
        func batch(_ data: String) -> AppleNotesSyncEngine.Snapshot {
            .init(notes: [.init(id: "n", title: "Note", markdown: "![pic](Attachments/image.png)", assets: [.init(path: "Attachments/image.png", data: Data(data.utf8))])])
        }
        _ = try await engine.apply(batch("first"))
        let initial = try text(notes, "Note.md")
        XCTAssertTrue(initial.contains(".assets/apple-notes/"))
        _ = try await engine.apply(batch("second"))
        XCTAssertNotEqual(try text(notes, "Note.md"), initial)
        let saved = try FileManager.default.contentsOfDirectory(at: notes.appendingPathComponent(".assets/apple-notes"), includingPropertiesForKeys: nil)
        XCTAssertEqual(Set(try saved.map { try Data(contentsOf: $0) }), Set([Data("first".utf8), Data("second".utf8)]))
    }

    func testHTMLAttachmentsAreKeptWhileDuplicateHTMLNotesAreIgnored() throws {
        let snapshot = try AppleNotesSyncEngine.snapshot(files: [
            .init(name: "Note.md", data: Data("[Page](Attachments/page.html)".utf8)),
            .init(name: "Note.html", data: Data("<p>Duplicate note representation</p>".utf8)),
            .init(name: "Attachments/page.html", data: Data("<p>Real attachment</p>".utf8))
        ])
        XCTAssertEqual(snapshot.notes.count, 1)
        XCTAssertEqual(snapshot.notes[0].assets.map(\.data), [Data("<p>Real attachment</p>".utf8)])
        XCTAssertTrue(snapshot.notes[0].markdown.contains("sync-asset/"))
    }

    func testShortcutIdentityCollisionsAndUnlinkedImages() throws {
        let date = "2026-11-29T10:00:00Z"
        let batch = try AppleNotesSyncEngine.snapshot(files: [
            .init(name: date + "^Folder^Title.md", data: Data("# Title\nbody".utf8)),
            .init(name: date + "^Folder^Title^image.png", data: Data("image".utf8))
        ])
        XCTAssertTrue(batch.notes[0].id.hasPrefix("legacy:"))
        XCTAssertEqual(batch.notes[0].legacyCreatedAt, date)
        XCTAssertEqual(batch.notes[0].assets.count, 1)
        XCTAssertFalse(batch.notes[0].markdown.hasPrefix("# Title"))
        let duplicate = try AppleNotesSyncEngine.snapshot(files: [
            .init(name: date + "^Folder^A.md", data: Data("a".utf8)),
            .init(name: date + "^Folder^B.md", data: Data("b".utf8))
        ])
        XCTAssertEqual(Set(duplicate.notes.map(\.id)).count, 2)
        XCTAssertThrowsError(try AppleNotesSyncEngine.snapshot(files: [.init(name: "../escape.md", data: Data())]))
    }

    func testInterruptedWriteWithANewerLocalEditRecoversToConflict() async throws {
        let (notes, stateFolder, engine) = try fixture()
        _ = try await engine.apply(snapshot("original"))
        let state = try JSONDecoder().decode(AppleNotesSyncEngine.State.self, from: Data(contentsOf: stateFolder.appendingPathComponent("state.json")))
        let original = try XCTUnwrap(state.entries["n"])
        let next = Data("incoming".utf8)
        var proposed = original
        proposed.importedHash = AppleNotesSyncEngine.hash(next)
        proposed.remoteHash = "new-source-revision"
        let encodedEntry = try JSONSerialization.jsonObject(with: JSONEncoder().encode(proposed))
        let journal: [String: Any] = ["id": "n", "entry": encodedEntry, "data": next.base64EncodedString(), "expectedHash": original.importedHash]
        try JSONSerialization.data(withJSONObject: journal).write(to: stateFolder.appendingPathComponent("pending.json"))
        try Data("local during crash".utf8).write(to: notes.appendingPathComponent("Note.md"))
        _ = try await engine.apply(.init(notes: []))
        XCTAssertEqual(try text(notes, "Note.md"), "local during crash")
        XCTAssertEqual(try names(notes).count, 2)
        XCTAssertFalse(FileManager.default.fileExists(atPath: stateFolder.appendingPathComponent("pending.json").path))
        _ = try await engine.apply(.init(notes: []))
        XCTAssertEqual(try names(notes).count, 2)
    }

    func testCrossProcessLockAndCorruptCheckpointFailClosed() async throws {
        let (notes, state, engine) = try fixture()
        try FileManager.default.createDirectory(at: state, withIntermediateDirectories: true)
        let fd = Darwin.open(state.appendingPathComponent("sync.lock").path, O_CREAT | O_RDWR, S_IRUSR | S_IWUSR)
        XCTAssertGreaterThanOrEqual(fd, 0)
        defer { flock(fd, LOCK_UN); Darwin.close(fd) }
        XCTAssertEqual(flock(fd, LOCK_EX | LOCK_NB), 0)
        do { _ = try await engine.apply(snapshot("blocked")); XCTFail("Concurrent writer entered") }
        catch AppleNotesSyncEngine.Failure.busy {}
        flock(fd, LOCK_UN)
        try Data("broken checkpoint".utf8).write(to: state.appendingPathComponent("state.json"))
        do { _ = try await engine.apply(snapshot("blocked")); XCTFail("Corrupt state reset silently") } catch {}
        XCTAssertTrue(try names(notes).isEmpty)
    }

    func testSymlinkCannotWriteOutsideDestination() async throws {
        let (notes, _, engine) = try fixture()
        let outside = notes.deletingLastPathComponent().appendingPathComponent("Outside")
        try FileManager.default.createDirectory(at: outside, withIntermediateDirectories: true)
        try FileManager.default.createSymbolicLink(at: notes.appendingPathComponent("Linked"), withDestinationURL: outside)
        do { _ = try await engine.apply(.init(notes: [.init(id: "n", title: "Note", folder: "Linked", markdown: "escape")])); XCTFail("Escaped destination") }
        catch {}
        XCTAssertTrue(try names(outside).isEmpty)
    }

    func testLegacyTimestampCollisionAcrossBatchesNeverReplacesAnotherNote() async throws {
        let (notes, _, engine) = try fixture()
        let date = "2026-11-29T10:00:00Z"
        func file(_ title: String, _ text: String) -> AppleNotesSyncEngine.ExportFile {
            .init(name: date + "^Folder^" + title + ".md", data: Data(text.utf8))
        }
        let a = try AppleNotesSyncEngine.snapshot(files: [file("A", "first")])
        _ = try await engine.apply(a)
        let firstIdentity = try await engine.sourceID(for: notes.appendingPathComponent("Folder/A.md"))
        XCTAssertEqual(firstIdentity, "created:" + date)
        _ = try await engine.apply(AppleNotesSyncEngine.snapshot(files: [file("B", "second")]))
        XCTAssertEqual(try text(notes, "Folder/A.md"), "first")
        XCTAssertEqual(try text(notes, "Folder/B.md"), "second")
        _ = try await engine.apply(AppleNotesSyncEngine.snapshot(files: [file("A", "first"), file("B", "second")]))
        _ = try await engine.apply(AppleNotesSyncEngine.snapshot(files: [file("A", "first revised")]))
        XCTAssertEqual(try text(notes, "Folder/A.md"), "first revised")
        XCTAssertEqual(try text(notes, "Folder/B.md"), "second")
        XCTAssertEqual(try names(notes.appendingPathComponent("Folder")).filter { $0.hasSuffix(".md") }.count, 2)
        let ambiguous = try await engine.sourceID(for: notes.appendingPathComponent("Folder/A.md"))
        XCTAssertFalse(ambiguous?.hasPrefix("created:") == true)
        do {
            _ = try await engine.enqueue(kind: .append, sourceNoteID: firstIdentity, title: "A", markdown: "append", requestID: UUID().uuidString)
            XCTFail("Historically ambiguous source accepted an append")
        } catch {}
    }

    func testLegacyFractionalPrecisionAndRenameAreConservative() async throws {
        XCTAssertEqual(AppleNotesSyncEngine.canonicalCreationDate("2026-11-29T12:00:00.1234+02:00"), "2026-11-29T10:00:00.1234Z")
        XCTAssertEqual(AppleNotesSyncEngine.canonicalCreationDate("2026-11-29T10:00:00.1235Z"), "2026-11-29T10:00:00.1235Z")
        let (notes, _, engine) = try fixture()
        func batch(_ date: String, _ title: String, _ body: String) throws -> AppleNotesSyncEngine.Snapshot {
            try AppleNotesSyncEngine.snapshot(files: [.init(name: date + "^Folder^" + title + ".md", data: Data(body.utf8))])
        }
        let a = try batch("2026-11-29T10:00:00.1234Z", "Original", "A")
        let b = try batch("2026-11-29T10:00:00.1235Z", "Original", "B")
        XCTAssertNotEqual(a.notes[0].id, b.notes[0].id)
        _ = try await engine.apply(a)
        _ = try await engine.apply(b)
        _ = try await engine.apply(batch("2026-11-29T10:00:00.1234Z", "Renamed", "A"))
        XCTAssertEqual(try text(notes, "Folder/Original.md"), "A")
        XCTAssertEqual(try text(notes, "Folder/Renamed.md"), "A")
        XCTAssertEqual(try names(notes.appendingPathComponent("Folder")).filter { $0.hasSuffix(".md") }.count, 3)
    }

    func testOutboxClaimsNeverExpireAndRecoveryPreservesRequests() async throws {
        let (_, _, engine) = try fixture()
        let firstID = UUID().uuidString, secondID = UUID().uuidString, laterID = UUID().uuidString
        for id in [firstID, secondID] {
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Note", markdown: "body", requestID: id)
        }
        let now = Date()
        let claimed = try await engine.claimPendingChanges(now: now)
        let overlapping = try await engine.claimPendingChanges(now: now.addingTimeInterval(601))
        XCTAssertEqual(claimed.count, 2)
        XCTAssertTrue(overlapping.isEmpty)
        try await engine.acknowledge([firstID])
        _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Later", markdown: "later", requestID: laterID)
        let hoursLater = try await engine.claimPendingChanges(now: now.addingTimeInterval(3600))
        XCTAssertTrue(hoursLater.isEmpty)
        try await engine.resumeInterruptedSend()
        let recovered = try await engine.claimPendingChanges()
        XCTAssertEqual(Set(recovered.map(\.id)), Set([secondID, laterID]))
        XCTAssertEqual(recovered.first { $0.id == secondID }?.marker, claimed.first { $0.id == secondID }?.marker)
        try await engine.acknowledge([secondID, laterID])
        let complete = try await engine.claimPendingChanges()
        XCTAssertTrue(complete.isEmpty)
    }

    func testOutboxRequestsAndAcknowledgementsAreIdempotent() async throws {
        let (_, _, engine) = try fixture()
        let id = UUID().uuidString
        let one = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Note", markdown: "body", requestID: id)
        let again = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Note", markdown: "body", requestID: id)
        XCTAssertEqual(one.id, again.id)
        do { _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Note", markdown: "other", requestID: id); XCTFail("Different replay accepted") } catch {}
        let pending = try await engine.pendingChanges()
        XCTAssertEqual(pending.count, 1)
        let claimed = try await engine.claimPendingChanges()
        XCTAssertEqual(claimed.map(\.id), [id])
        try await engine.acknowledge([id])
        try await engine.acknowledge([id])
        let empty = try await engine.pendingChanges()
        XCTAssertTrue(empty.isEmpty)
        do { try await engine.acknowledge([UUID().uuidString]); XCTFail("Unknown acknowledgement accepted") } catch {}
    }
}
