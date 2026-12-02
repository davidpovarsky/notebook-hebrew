import SwiftUI
import XCTest
@testable import NotebookKit

final class OutlineTextDirectionTests: XCTestCase {
    func testHeadingsUseTheFirstStrongCharacter() {
        XCTAssertEqual(OutlineTextDirection.direction(of: "123 — العربية English", fallback: .leftToRight), .rightToLeft)
        XCTAssertEqual(OutlineTextDirection.direction(of: "123 — English العربية", fallback: .rightToLeft), .leftToRight)
        XCTAssertEqual(OutlineTextDirection.direction(of: "123 — \u{05E9}\u{05DC}\u{05D5}\u{05DD}", fallback: .leftToRight), .rightToLeft)
        XCTAssertEqual(OutlineTextDirection.direction(of: "\u{10400} العربية", fallback: .rightToLeft), .leftToRight)
    }

    func testNeutralAndIsolatedContent() {
        XCTAssertEqual(OutlineTextDirection.direction(of: "123 — 👋", fallback: .rightToLeft), .rightToLeft)
        XCTAssertEqual(OutlineTextDirection.direction(of: "123 — 👋", fallback: .leftToRight), .leftToRight)
        XCTAssertEqual(OutlineTextDirection.direction(of: "\u{2067}العربية\u{2069} English", fallback: .rightToLeft), .leftToRight)
        XCTAssertEqual(OutlineTextDirection.direction(of: "\u{2066}English\u{2069} العربية", fallback: .leftToRight), .rightToLeft)
    }
}
