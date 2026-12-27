import Foundation
import XCTest
@testable import NotebookKit

final class EditorSearchAuditTests: XCTestCase {
    func testSnippetStaysOnTheMatchingLine() throws {
        let query = try XCTUnwrap(SearchCorpus.Query("target"))
        for separator in ["\r\n", "\r", "\n", "\u{2028}", "\u{2029}", "\u{c}"] {
            let note = ["before", "# שָׁלוֹם 👩🏽‍💻 **Target**", "after"].joined(separator: separator)
            let hit = SearchCorpus.snippet(of: note, query)
            XCTAssertEqual(hit.text, "שָׁלוֹם 👩🏽‍💻 Target")
            XCTAssertEqual(hit.matches.map { String(hit.text[$0]) }, ["Target"])
            XCTAssertEqual(hit.page, separator == "\u{c}" ? 2 : 1)
        }
    }
}
