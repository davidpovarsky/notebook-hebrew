#if os(iOS)
import XCTest
@testable import NotebookKit

@MainActor
final class SelectionCaptureTests: XCTestCase {
    func testSingleCommitAndExactSource() async throws {
        let source = try XCTUnwrap(URL(string: "https://example.org/a%20b?q=x%2Fy#p2"))
        let selection = "  שלום\nText  "
        let draft = try XCTUnwrap(SelectionDraft(selection: selection, source: source))
        let result = URL(fileURLWithPath: "/test/created.md")
        var writes = 0
        let created = await draft.confirm { text in
            writes += 1
            XCTAssertEqual(text, selection + "\n\n<https://example.org/a%20b?q=x%2Fy#p2>")
            let duplicate = await draft.confirm { _ in writes += 1; return nil }
            XCTAssertNil(duplicate)
            return result
        }
        XCTAssertEqual(created, result)
        XCTAssertEqual(writes, 1)
        XCTAssertFalse(draft.cancel())
    }

    func testCancelDoesNotCreateOrReplace() async throws {
        let source = try XCTUnwrap(URL(string: "https://example.org"))
        let draft = try XCTUnwrap(SelectionDraft(selection: "original", source: source))
        XCTAssertTrue(draft.cancel())
        let result = await draft.confirm { _ in XCTFail("unexpected creation"); return nil }
        XCTAssertNil(result)
        XCTAssertEqual(draft.markdown, "original\n\n<https://example.org>")
        XCTAssertNil(SelectionDraft(selection: "  ", source: source))
        XCTAssertNil(SelectionDraft(selection: "text", source: URL(fileURLWithPath: "/private/test")))
    }
}
#endif
