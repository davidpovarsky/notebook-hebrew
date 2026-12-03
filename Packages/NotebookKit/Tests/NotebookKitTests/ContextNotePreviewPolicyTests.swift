import XCTest
@testable import NotebookKit

final class ContextNotePreviewPolicyTests: XCTestCase {
    func testBoundedPrefixKeepsHebrewAndWholeGraphemes() {
        let sentence = "שלום 👩‍💻 Notebook\n"
        let long = String(repeating: sentence, count: 1000)
        let text = ContextNotePreviewPolicy.prefix(long)
        XCTAssertTrue(long.hasPrefix(text))
        XCTAssertTrue(text.hasSuffix("\n"))
        XCTAssertLessThanOrEqual(text.count, ContextNotePreviewPolicy.characterLimit)
        XCTAssertEqual(ContextNotePreviewPolicy.prefix(sentence), sentence)
    }

    func testHugeSingleLineIsBounded() {
        XCTAssertEqual(ContextNotePreviewPolicy.prefix(String(repeating: "א", count: 100_000)).count, ContextNotePreviewPolicy.characterLimit)
    }

    func testBoundedReadAcrossUTF8Boundary() throws {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let note = folder.appendingPathComponent("note.md")
        let text = String(repeating: "א", count: 32767) + "🙂" + " suffix"
        try Data(text.utf8).write(to: note)
        XCTAssertEqual(try ContextNotePreviewPolicy.read(note), String(repeating: "א", count: 6000))
    }

    func testOnlyLocalImagesInsideFolder() throws {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        let folder = root.appendingPathComponent("folder", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: root) }
        let picture = folder.appendingPathComponent("picture.png")
        let outside = root.appendingPathComponent("outside.png")
        let link = folder.appendingPathComponent("link.png")
        let note = folder.appendingPathComponent("another.md")
        for file in [picture, outside, note] { try Data([1, 2, 3]).write(to: file) }
        try FileManager.default.createSymbolicLink(at: link, withDestinationURL: outside)
        XCTAssertNotNil(ContextNotePreviewPolicy.localImage(picture, in: folder))
        XCTAssertNil(ContextNotePreviewPolicy.localImage(outside, in: folder))
        XCTAssertNil(ContextNotePreviewPolicy.localImage(link, in: folder))
        XCTAssertNil(ContextNotePreviewPolicy.localImage(note, in: folder))
        XCTAssertNil(ContextNotePreviewPolicy.localImage(picture, in: nil))
        XCTAssertNil(ContextNotePreviewPolicy.localImage(URL(string: "https://example.com/image.png")!, in: folder))
    }

    func testRejectsDirectoryAndSymbolicLinkAsNote() throws {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: root) }
        let note = root.appendingPathComponent("note.md")
        let link = root.appendingPathComponent("link.md")
        try Data("Hello".utf8).write(to: note)
        try FileManager.default.createSymbolicLink(at: link, withDestinationURL: note)
        XCTAssertThrowsError(try ContextNotePreviewPolicy.read(root))
        XCTAssertThrowsError(try ContextNotePreviewPolicy.read(link))
        XCTAssertEqual(try ContextNotePreviewPolicy.read(note), "Hello")
    }
}
