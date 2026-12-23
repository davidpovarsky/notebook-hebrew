import XCTest
@testable import NotebookKit

/// What localization once changed in the original without meaning to.
@MainActor
final class OriginalDesignTests: XCTestCase {
    #if os(macOS)
    /// Closed sections are kept by this key: translated, Recent opened again after a change of language.
    func testRecentSectionKeyIsTheSameInEveryLanguage() {
        XCTAssertEqual(SidebarEntry(.header("Recent", location: nil)).sectionKey, "Recent")
        XCTAssertEqual(SidebarEntry(.header("אחרונים", location: nil)).sectionKey, "Recent")
        let id = UUID()
        XCTAssertEqual(SidebarEntry(.header("Notes", location: id)).sectionKey, id.uuidString)
    }
    #endif

    /// A locale made from a language and a region alone loses the user's 24-hour time.
    func testLocaleKeepsTheUsersHourCycleAndRegion() {
        XCTAssertEqual(NotebookLocalization.locale.hourCycle, Locale.current.hourCycle)
        if let region = Locale.current.region { XCTAssertEqual(NotebookLocalization.locale.region, region) }
    }

    /// In English a callout without a title shows the word typed, as in the original.
    func testCalloutTitlesInEnglishAreTheOriginals() throws {
        try XCTSkipUnless(NotebookLocalization.language.hasPrefix("en"))
        for type in ["check", "done", "tldr", "fail", "faq", "cite", "note", "summary", "failure", "quote"] {
            XCTAssertEqual(CalloutStyle.title(type), type.prefix(1).uppercased() + type.dropFirst())
        }
    }
}
