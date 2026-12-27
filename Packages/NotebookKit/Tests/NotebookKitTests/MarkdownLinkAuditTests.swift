import XCTest
@testable import NotebookKit

final class MarkdownLinkAuditTests: XCTestCase {
    func testAtSignInAWebLinkDoesNotTurnItIntoMail() {
        for address in ["https://example.invalid/@name", "http://example.invalid/?q=a@b", "mailto:a@b.invalid", "a@b.invalid"] {
            let document = MarkdownParser.parse("אֶ 👋 <\(address)>")
            let target = address == "a@b.invalid" ? "mailto:" + address : address
            XCTAssertEqual(document.lines.first?.spans.first?.kind, .autolink(url: target))
        }
    }
}
