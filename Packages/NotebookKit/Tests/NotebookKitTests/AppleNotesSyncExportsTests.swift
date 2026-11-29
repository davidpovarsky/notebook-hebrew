import XCTest
import Foundation
@testable import NotebookKit

final class AppleNotesSyncExportsTests: XCTestCase {
    func testConfiguredFolderExportKeepsStableRelativeIdentitiesAcrossStagingRuns() throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-export-test-" + UUID().uuidString)
        let source = root.appendingPathComponent("Source")
        let attachments = source.appendingPathComponent("Attachments")
        try fm.createDirectory(at: attachments, withIntermediateDirectories: true)
        defer { try? fm.removeItem(at: root) }
        try Data("# First\n\n![Image](Attachments/image.png)".utf8).write(to: source.appendingPathComponent("First.md"))
        try Data("# Second\n\nAnother note".utf8).write(to: source.appendingPathComponent("Second.md"))
        try Data([0x89, 0x50, 0x4e, 0x47, 1, 2, 3, 4]).write(to: attachments.appendingPathComponent("image.png"))

        let first = try AppleNotesSyncExports.read(source)
        let second = try AppleNotesSyncExports.read(source.resolvingSymlinksInPath())
        let expected = Set(["file:Source/First.md", "file:Source/Second.md"])
        XCTAssertEqual(Set(first.notes.map(\.id)), expected)
        XCTAssertEqual(Set(second.notes.map(\.id)), expected)
        XCTAssertEqual(first.notes.count, 2)
        XCTAssertEqual(first.notes.reduce(0) { $0 + $1.assets.count }, 1)
        XCTAssertFalse(first.completeInventory)
        for note in first.notes + second.notes {
            XCTAssertFalse(note.id.contains("notebook-notes-sync-"))
            XCTAssertFalse(note.markdown.contains(root.path))
            XCTAssertFalse(note.folder.hasPrefix("/"))
        }
    }
}
