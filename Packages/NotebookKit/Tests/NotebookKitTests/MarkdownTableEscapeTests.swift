#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Backslash pairs leave the following pipe available as the table boundary.
/// These tests enter through the original parser and the editor's public load.
@MainActor
final class MarkdownTableEscapeTests: XCTestCase {
    private func cells(in row: String, file: StaticString = #filePath, line: UInt = #line) -> [String] {
        let prefix = "Intro 😀\n"
        let whole = prefix + row + "\nAfter"
        let range = NSRange(location: (prefix as NSString).length, length: (row as NSString).length)
        let ranges = MarkdownParser.tableCells(Array(whole.utf16), range)
        for cell in ranges {
            XCTAssertGreaterThanOrEqual(cell.location, range.location, file: file, line: line)
            XCTAssertLessThanOrEqual(cell.upperBound, range.upperBound, file: file, line: line)
        }
        return ranges.map { (whole as NSString).substring(with: $0) }
    }

    func testEvenBackslashRunsCloseLastCellWithoutAnExtraColumn() {
        for count in [2, 4] {
            let value = "מסלול" + String(repeating: "\\", count: count)
            for trailingWhitespace in ["", " \t"] {
                XCTAssertEqual(cells(in: "| label | " + value + "|" + trailingWhitespace),
                               ["label", value], "paired backslashes must not create a phantom last cell")
            }
        }
    }

    func testHeaderEndingInPairedBackslashesStillParsesAsATable() throws {
        for count in [2, 4] {
            let value = "folder" + String(repeating: "\\", count: count)
            let source = "| שם | " + value + "|\n| --- | --- |\n| row | value |"
            let document = MarkdownParser.parse(source)
            let block = try XCTUnwrap(document.blocks.first {
                if case .table = $0.kind { return true }
                return false
            }, "a two-column header must still match its delimiter row")
            guard case .table(let alignments) = block.kind else {
                return XCTFail("expected the original table block")
            }
            XCTAssertEqual(alignments.count, 2)
            XCTAssertEqual(document.lines[block.lines.lowerBound].kind, .tableHeader)
            XCTAssertEqual(cells(in: "| שם | " + value + "|"), ["שם", value])
        }
    }

    func testPairedBackslashBodyRemainsEditableThroughUndoRedo() throws {
        let settings = NotebookSettings.shared
        let before = settings.editsTablesAsMarkdown
        settings.editsTablesAsMarkdown = false
        defer { settings.editsTablesAsMarkdown = before }

        let value = "folder" + String(repeating: "\\", count: 2)
        let source = "| Name | Path |\n| --- | --- |\n| שלום | " + value + "|"
        let harness = EditorHarness(source)
        harness.caret(harness.range(of: value).upperBound)
        let grid = try XCTUnwrap(harness.editor.activeGrid,
                                "the closing pipe after a backslash pair must keep the native grid editable")
        XCTAssertEqual(grid.columns, 2)
        XCTAssertEqual(grid.rows.count, 2)
        XCTAssertEqual(grid.cell(at: harness.selection.location).map { [$0.row, $0.column] }, [1, 1])
        XCTAssertEqual(harness.text, source)

        harness.textView.breakUndoCoalescing()
        harness.type("!")
        harness.textView.breakUndoCoalescing()
        let edited = source.replacingOccurrences(of: value, with: value + "!")
        XCTAssertEqual(harness.text, edited)
        XCTAssertEqual(harness.editor.activeGrid?.columns, 2)

        let undo = try XCTUnwrap(harness.textView.undoManager)
        XCTAssertTrue(undo.canUndo)
        undo.undo()
        harness.settle(0)
        XCTAssertEqual(harness.text, source, "undo must preserve every original slash and pipe")
        XCTAssertEqual(harness.editor.activeGrid?.columns, 2)
        XCTAssertTrue(undo.canRedo)
        undo.redo()
        harness.settle(0)
        XCTAssertEqual(harness.text, edited)
        XCTAssertEqual(harness.editor.activeGrid?.columns, 2)
    }

    func testOddBackslashRunsKeepTheFinalPipeAsCellContent() {
        for count in [1, 3] {
            let value = "value" + String(repeating: "\\", count: count) + "|"
            XCTAssertEqual(cells(in: "| label | " + value), ["label", value])
            XCTAssertEqual(cells(in: "| label | " + value + " |"), ["label", value])
        }
    }

    func testPlainAndEmptyCellsRetainTheirOriginalBoundaries() {
        XCTAssertEqual(cells(in: "| alpha | beta |"), ["alpha", "beta"])
        XCTAssertEqual(cells(in: "| alpha |  |"), ["alpha", ""])
        XCTAssertEqual(cells(in: "| alpha | beta"), ["alpha", "beta"])
        XCTAssertEqual(cells(in: "alpha | beta"), ["alpha", "beta"])
        XCTAssertEqual(cells(in: "| | |"), ["", ""])
    }
}
#endif
