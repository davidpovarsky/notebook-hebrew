import XCTest
@testable import NotebookKit

@MainActor
final class NotebookEmbeddedContentDuplicateTests: XCTestCase {
    func testCopyRemapsEveryInstanceAndKeepsSurroundingSourceInBothSyntaxes() throws {
        for syntax in [NoteSyntax.markdown, .asciidoc] {
            let oldID = UUID(), newID = UUID()
            let first = try NotebookEmbeddedContent(documentID: oldID, appID: "notebook",
                title: "טופס", fallbackSummary: "ערך שמור", payload: Data("one".utf8))
            let second = try NotebookEmbeddedContent(documentID: oldID, appID: "notebook",
                title: "Graph", fallbackSummary: "two", payload: Data("two".utf8))
            let prefix = "פתיחה e\u{301} 🧑🏽‍💻\n\n"
            let middle = "\n\nפסקה שאינה משתנה\n\n"
            let suffix = "\n\nסיום\n"
            let source = prefix + NotebookEmbeddedContentFormat.documentMetadata(oldID, syntax: syntax)
                + "\n\n" + (try NotebookEmbeddedContentFormat.source(first, syntax: syntax))
                + middle + (try NotebookEmbeddedContentFormat.source(second, syntax: syntax)) + suffix
            var calls: [UUID: UUID] = [:]
            let copied = try NotebookEmbeddedContentFormat.duplicating(source, syntax: syntax, documentID: newID) {
                content, document, instance in
                XCTAssertEqual(document, newID)
                calls[content.reference.instanceID] = instance
                return content.payload
            }
            let scan = NotebookEmbeddedContentFormat.scan(copied, syntax: syntax)
            XCTAssertEqual(scan.documentID, newID)
            XCTAssertEqual(scan.blocks.count, 2)
            XCTAssertEqual(calls.count, 2)
            XCTAssertEqual(Set(scan.blocks.map { $0.content.reference.instanceID }), Set(calls.values))
            XCTAssertTrue(Set(calls.keys).isDisjoint(with: Set(calls.values)))
            XCTAssertEqual(scan.blocks.map { $0.content.payload }, [first.payload, second.payload])
            XCTAssertTrue(scan.blocks.allSatisfy { $0.content.reference.revision == 0 && $0.content.operationID == nil })
            XCTAssertTrue(copied.hasPrefix(prefix))
            XCTAssertTrue(copied.contains(middle))
            XCTAssertTrue(copied.hasSuffix(suffix))
            XCTAssertEqual(NotebookEmbeddedContentFormat.scan(source, syntax: syntax).documentID, oldID)
        }
    }

    func testMetadataOnlyCopyGetsNewIdentityAndOrdinaryTextDoesNotInvokeRemapper() throws {
        let old = UUID(), next = UUID()
        let source = "Text\n\n" + NotebookEmbeddedContentFormat.documentMetadata(old, syntax: .markdown) + "\n"
        let copied = try NotebookEmbeddedContentFormat.duplicating(source, documentID: next) { _, _, _ in
            XCTFail("No instance is present"); return Data()
        }
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(copied).documentID, next)
        let fence = String(repeating: "\u{0060}", count: 3)
        let ordinary = "\(fence)\n<!-- notebook-document:v1 \(old.uuidString.lowercased()) -->\n\(fence)\nשלום\n"
        XCTAssertEqual(try NotebookEmbeddedContentFormat.duplicating(ordinary) { _, _, _ in
            XCTFail("A literal example is not executable content"); return Data()
        }, ordinary)
    }

    func testRejectedPayloadOrAmbiguousIdentityNeverReturnsPartialCopy() throws {
        enum Rejection: Error { case unsupportedOriginalFields }
        let old = UUID()
        let block = try NotebookEmbeddedContent(documentID: old, appID: "notebook",
            title: "Original", fallbackSummary: "Keep all fields", payload: Data("opaque".utf8))
        let source = NotebookEmbeddedContentFormat.documentMetadata(old, syntax: .markdown)
            + "\n\n" + (try NotebookEmbeddedContentFormat.source(block, syntax: .markdown))
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.duplicating(source) { _, _, _ in
            throw Rejection.unsupportedOriginalFields
        })
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(source).blocks.first?.content, block)
        let ambiguous = source + "\n" + NotebookEmbeddedContentFormat.documentMetadata(UUID(), syntax: .markdown)
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.duplicating(ambiguous) { _, _, _ in
            XCTFail("Invalid identity must be rejected before host code"); return Data()
        })
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.duplicating(source, documentID: old) { _, _, _ in
            XCTFail("A duplicate must have a new document identity"); return Data()
        })
    }
}
