import Foundation
import XCTest
@testable import NotebookKit

final class ManagedNotebookTextTransferTests: XCTestCase {
    func testUnmodifiedMarkdownAndAsciiDocRoundTripByteForByte() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: false)
        defer { try? FileManager.default.removeItem(at: dir) }
        for (name, markup) in [("עברית.adoc", "= עברית\r\n\r\n|===\r\n|טור\r\n|===\r\n"),
                               ("עברית.md", "# שָׁלוֹם\n\n![תרשים](relative.png)\n**e\u{301}**\n")] {
            let original = dir.appendingPathComponent(name)
            let bytes = Data(markup.utf8)
            try bytes.write(to: original)
            let imported = try ManagedNotebookTextTransfer.readSelection(original)
            XCTAssertEqual(imported.name, name)
            let blockData = try JSONSerialization.data(withJSONObject: [
                "id": "b1", "type": "paragraph", "text": imported.text, "nav": ["parentId": "", "pos": "a"]
            ])
            let block = try JSONDecoder().decode(ManagedNotebookDocumentClient.Block.self, from: blockData)
            let snapshot = ManagedNotebookDocumentClient.Snapshot(
                scope: .init(accountID: "a", spaceID: "s", engineStartedAt: "run", generation: UUID()),
                objectID: "doc", title: imported.name, markdown: "rendered projection", nativeVersion: "v1", blocks: [block])
            let export = try ManagedNotebookTextTransfer(snapshot: snapshot)
            XCTAssertEqual(ManagedNotebookTextFile(export).bytes, bytes)
            XCTAssertEqual(try Data(contentsOf: original), bytes)
        }
    }

    func testRejectsUnrepresentableSourcesAndUnsafeExportNames() throws {
        for (name, bytes) in [("../file.md", Data()), ("image.png", Data()),
                              ("file.md", Data([0xff])), ("file.md", Data([0])),
                              ("file.adoc", Data(repeating: 65, count: 65_537))] {
            XCTAssertThrowsError(try ManagedNotebookTextTransfer(name: name, bytes: bytes))
        }
        XCTAssertNoThrow(try ManagedNotebookTextTransfer(name: "limit.MD", bytes: Data(repeating: 65, count: 65_536)))
        let snapshot = ManagedNotebookDocumentClient.Snapshot(
            scope: .init(accountID: "a", spaceID: "s", engineStartedAt: "run", generation: UUID()),
            objectID: "doc", title: "source.md", markdown: "projection", nativeVersion: "v1", blocks: [])
        XCTAssertThrowsError(try ManagedNotebookTextTransfer(snapshot: snapshot))
    }
}
