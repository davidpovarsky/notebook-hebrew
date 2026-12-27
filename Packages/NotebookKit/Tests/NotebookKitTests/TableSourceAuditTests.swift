import Foundation
import XCTest
@testable import NotebookKit

final class TableSourceAuditTests: XCTestCase {
    func testReturnCannotMistakeAnUnterminatedLastCellForAnEmptyRow() throws {
        let prefix = "שָׁלוֹם 👩🏽‍💻\nA | B\n--- | ---\n"
        for count in 1...4 {
            let value = "תּוֹכֶן 🐱" + String(repeating: "\\", count: count)
            let source = prefix + "|  | " + value + " \t"
            let row = try XCTUnwrap(MarkdownParser.parse(source).lines.last)
            XCTAssertEqual(row.kind, .tableRow)
            let cells = MarkdownParser.tableCells(Array(source.utf16), row.range)
            XCTAssertFalse(cells.allSatisfy { $0.length == 0 })
            XCTAssertEqual(cells.map { (source as NSString).substring(with: $0) }, ["", value])
        }
    }

    func testOnlyPairedCodeDelimitersProtectPipes() {
        for (row, expected) in [
            ("| ``a|b`` | ג |", ["``a|b``", "ג"]),
            ("| `unfinished | 🐱 |", ["`unfinished", "🐱"]),
            ("| ``a`|b`` | x\\|y |", ["``a`|b``", "x\\|y"]),
            ("| `x|y` | z |", ["`x|y`", "z"])
        ] {
            let units = Array(row.utf16)
            let ranges = MarkdownParser.tableCells(units, NSRange(location: 0, length: units.count))
            XCTAssertEqual(ranges.map { (row as NSString).substring(with: $0) }, expected)
        }
    }
}
