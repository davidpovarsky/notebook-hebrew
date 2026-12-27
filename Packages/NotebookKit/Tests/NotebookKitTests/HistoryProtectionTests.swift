import Foundation
import XCTest
@testable import NotebookKit

@MainActor
final class HistoryProtectionTests: XCTestCase {
    private func folder() throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
        addTeardownBlock { try FileManager.default.removeItem(at: url) }
        return url
    }

    func testNotesNamedLikeVersionsKeepTheirOwnHistory() async throws {
        let local = try folder()
        let history = NoteHistory(local: local, cloud: .none, iCloudDrive: local.path)
        let now = Date()
        let version = NoteHistory.name(for: now, device: "Mac")
        for age in [400, 1] {
            let note = NoteHistory.name(for: now - Double(age) * 86400, device: "Mac")
            let directory = local.appendingPathComponent("Notes/" + note)
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
            try Data([1]).write(to: directory.appendingPathComponent(version))
        }

        history.tidyUp(defaults: TestRun.settings(), device: "Mac", now: now)
        await history.written()
        let older = NoteHistory.name(for: now - 400 * 86400, device: "Mac")
        XCTAssertEqual(try Data(contentsOf: local.appendingPathComponent("Notes/" + older + "/" + version)), Data([1]))
    }

    func testPlaceholderCannotNominateAHistoryFolderForThinning() async throws {
        let local = try folder()
        let history = NoteHistory(local: local, cloud: .none, iCloudDrive: local.path)
        let now = Date()
        let old = NoteHistory.name(for: now - 400 * 86400, device: "Mac")
        let recent = NoteHistory.name(for: now, device: "Mac")
        let directory = local.appendingPathComponent(old)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        let backup = directory.appendingPathComponent(recent)
        try Data([1]).write(to: backup)
        try Data([2]).write(to: local.appendingPathComponent(recent))
        try Data().write(to: local.appendingPathComponent("." + old + ".icloud"))

        history.tidyUp(defaults: TestRun.settings(), device: "Mac", now: now)
        await history.written()
        XCTAssertEqual(try Data(contentsOf: backup), Data([1]))
    }

    func testFailedTrashMoveDoesNotEraseTheBackup() async throws {
        let root = try folder()
        let local = root.appendingPathComponent("History")
        let history = NoteHistory(local: local, cloud: .none, iCloudDrive: root.path)
        let notes = root.appendingPathComponent("Notes")
        let gone = notes.appendingPathComponent("Gone.md")
        let path = NoteHistory.place(of: gone, iCloudDrive: root.path).path
        let versions = local.appendingPathComponent(path)
        let now = Date()
        let backup = versions.appendingPathComponent(NoteHistory.name(for: now, device: "Mac"))
        let trash = local.appendingPathComponent(".Trash")
        let manager = FileManager.default
        for folder in [notes, versions, trash] {
            try manager.createDirectory(at: folder, withIntermediateDirectories: true)
        }
        try Data([9]).write(to: backup)
        // Keep the Trash nonempty and deny moves into it on the second daily scan.
        try Data([0]).write(to: trash.appendingPathComponent("other"))
        let settings = TestRun.settings()
        history.tidyUp(defaults: settings, device: "Mac", now: now, notesIn: [notes])
        await history.written()
        try manager.setAttributes([.posixPermissions: 0o555], ofItemAtPath: trash.path)
        defer { try? manager.setAttributes([.posixPermissions: 0o700], ofItemAtPath: trash.path) }
        guard !manager.isWritableFile(atPath: trash.path) else { throw XCTSkip("Trash is still writable") }

        history.tidyUp(defaults: settings, device: "Mac", now: now + 86500, notesIn: [notes])
        await history.written()
        XCTAssertEqual(try Data(contentsOf: backup), Data([9]))
    }
}
