import Foundation
import XCTest
@testable import NotebookKit

final class AssetProtectionTests: XCTestCase {
    private func folder() throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: url.appendingPathComponent(".assets"), withIntermediateDirectories: true)
        addTeardownBlock { try FileManager.default.removeItem(at: url) }
        return url
    }

    func testCleanupCannotLeaveAssetsOrTrashAnEntireFolder() throws {
        let root = try folder()
        let outside = root.appendingPathComponent("other.md")
        let nested = root.appendingPathComponent(".assets/apple-notes")
        try FileManager.default.createDirectory(at: nested, withIntermediateDirectories: true)
        try Data("other".utf8).write(to: outside)
        try Data([1]).write(to: nested.appendingPathComponent("used.png"))
        let links = "[a](.assets/..%2Fother.md) [b](.assets/apple-notes) [c](.assets/%2e%2e) [d](.assets/x%00y)"
        let names = FileOperations.assetNames(in: links)
        XCTAssertEqual(names, ["apple-notes"])
        // Only pass candidates within the synthetic fixture, even before the guard is installed.
        FileOperations.cleanUpAssets(in: root, candidates: ["../other.md", "apple-notes"])
        XCTAssertEqual(try Data(contentsOf: outside), Data("other".utf8))
        XCTAssertEqual(try Data(contentsOf: nested.appendingPathComponent("used.png")), Data([1]))
    }

    func testCopyAndCleanupDoNotFollowLinkedAssetFolders() throws {
        let root = try folder()
        let other = try folder()
        let file = other.appendingPathComponent("private.pdf")
        try Data([2]).write(to: file)
        try FileManager.default.createSymbolicLink(at: root.appendingPathComponent(".assets/alias"), withDestinationURL: other)
        let text = "[a](.assets/alias/private.pdf)"
        let copied = FileOperations.copyingAssets(in: text, from: root) { _ in XCTFail("Followed link"); return "copy" }
        XCTAssertEqual(copied, text)
        FileOperations.cleanUpAssets(in: root, candidates: ["alias/private.pdf"])
        XCTAssertEqual(try Data(contentsOf: file), Data([2]))
    }

    func testQuotedHebrewAndNestedAssetsRemainCopyable() throws {
        let root = try folder()
        let name = "apple-notes/שָׁלוֹם \"א\".pdf"
        let file = root.appendingPathComponent(".assets/" + name)
        try FileManager.default.createDirectory(at: file.deletingLastPathComponent(), withIntermediateDirectories: true)
        try Data([3]).write(to: file)
        let text = "[a](.assets/" + LinkUpdate.encoded(name) + ")"
        XCTAssertEqual(FileOperations.assetNames(in: text), [name])
        XCTAssertEqual(FileOperations.copyingAssets(in: text, from: root) { url in
            XCTAssertEqual(url.path, file.path)
            return "copy"
        }, "[a](copy)")
    }

    func testUnreadableNoteKeepsAttachments() throws {
        let root = try folder()
        let image = root.appendingPathComponent(".assets/diagram.png")
        try Data([1]).write(to: image)
        let note = root.appendingPathComponent("Other.adoc")
        try FileManager.default.createSymbolicLink(at: note, withDestinationURL: root.appendingPathComponent("missing"))
        XCTAssertNil(NoteDocument.read(note))
        FileOperations.cleanUpAssets(in: root, candidates: ["diagram.png"])
        XCTAssertEqual(try Data(contentsOf: image), Data([1]))
    }

    func testFailedDirectoryListingKeepsAttachments() throws {
        let root = try folder()
        let image = root.appendingPathComponent(".assets/diagram.png")
        try Data([2]).write(to: image)
        let manager = FileManager.default
        try manager.setAttributes([.posixPermissions: 0o111], ofItemAtPath: root.path)
        defer { try? manager.setAttributes([.posixPermissions: 0o700], ofItemAtPath: root.path) }
        guard (try? manager.contentsOfDirectory(atPath: root.path)) == nil else {
            throw XCTSkip("This account can still list the folder")
        }
        FileOperations.cleanUpAssets(in: root, candidates: ["diagram.png"])
        XCTAssertEqual(try Data(contentsOf: image), Data([2]))
    }
}
