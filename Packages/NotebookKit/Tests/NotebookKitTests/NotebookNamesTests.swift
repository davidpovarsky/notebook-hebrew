import XCTest
@testable import NotebookKit

/// The names in `Names.strings`, which every sentence takes its names from.
final class NotebookNamesTests: XCTestCase {
    func testEveryNameIsThereInBothLanguages() throws {
        for language in ["en", "he"] {
            let folder = try XCTUnwrap(NotebookNames.bundle.path(forResource: language, ofType: "lproj"))
            let table = try XCTUnwrap(Bundle(path: folder))
            for key in ["assistant", "library", "libraryApp"] {
                let name = table.localizedString(forKey: key, value: "missing", table: "Names")
                XCTAssertNotEqual(name, "missing", "\(language): \(key)")
                XCTAssertFalse(name.contains("Hanlin"), "\(language): \(key)")
            }
        }
    }

    /// A key shown as it is would mean that the table isn't in the bundle.
    func testANameIsNotItsKey() {
        XCTAssertNotEqual(NotebookNames.assistant, "assistant")
        XCTAssertNotEqual(NotebookNames.library, "library")
    }
}
