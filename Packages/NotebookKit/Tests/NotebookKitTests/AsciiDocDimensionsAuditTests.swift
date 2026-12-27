import XCTest
@testable import NotebookKit

final class AsciiDocDimensionsAuditTests: XCTestCase {
    func testInvalidColumnCountsFallBackToTheRows() {
        for value in ["-1", "0", "-2*^", "2*,0*>", String(Int.max), "\(Int.max)*^"] {
            let source = "[cols=\"\(value)\"]\n|===\n|א |ב\n|==="
            let parsed = MarkdownParser.parse(source, syntax: .asciidoc)
            XCTAssertEqual(parsed.blocks.first?.kind, .table(alignments: [.leading, .leading]), value)
        }
    }

    func testCellSpansCannotOverflowTheRow() {
        let source = "[cols=2]\n|===\n|A \(Int.max)+|B\n|==="
        let lines = MarkdownParser.parse(source, syntax: .asciidoc).lines
        let rows = AsciiDocTable.rows(Array(source.utf16), lines: lines, inner: 2..<3, separator: 124, columns: 2)
        XCTAssertEqual(rows.first?.cells.map(\.span), [1, 1])
    }
}
