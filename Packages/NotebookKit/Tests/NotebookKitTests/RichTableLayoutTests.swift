import Foundation
import XCTest
#if os(macOS)
import AppKit
#else
import UIKit
#endif
import NotesRichImport
@testable import NotebookKit

@MainActor
final class RichTableLayoutTests: XCTestCase {
    private func model(_ html: String) throws -> TableModel {
        let converted = try NotesRichArchive.convertHTML(html)
        let document = MarkdownParser.parse(converted.markdown)
        let block = try XCTUnwrap(document.blocks.first)
        guard case .table(let alignments) = block.kind else {
            throw NSError(domain: "RichTableLayoutTests", code: 1)
        }
        return TableModel(text: converted.markdown as NSString,
                          lines: Array(document.lines[block.lines]), alignments: alignments)
    }

    func testImportedAsymmetricPaddingUsesTheMeasuredNativeTextFrame() throws {
        let model = try model("""
        <table><tr><td style="padding:4px 12px 6px 20px">hello</td><td>neighbour</td></tr></table>
        """)
        let layout = model.layout(maxWidth: 600)
        let rect = CGRect(origin: CGPoint(x: 30, y: 40), size: layout.size)
        let cell = try XCTUnwrap(model.cellFrame(row: 0, column: 0, in: rect))
        let text = try XCTUnwrap(model.textFrame(row: 0, column: 0, in: rect))
        XCTAssertEqual(text.minX - cell.minX, 20, accuracy: 0.01)
        XCTAssertEqual(cell.maxX - text.maxX, 12, accuracy: 0.01)
        XCTAssertEqual(text.minY - cell.minY, 4, accuracy: 0.01)
        XCTAssertEqual(cell.maxY - text.maxY, 6, accuracy: 0.01)
        let neighbour = try XCTUnwrap(model.cellFrame(row: 0, column: 1, in: rect))
        let neighbourText = try XCTUnwrap(model.textFrame(row: 0, column: 1, in: rect))
        XCTAssertEqual(neighbourText.minX - neighbour.minX, 12, accuracy: 0.01)
        XCTAssertEqual(neighbourText.minY - neighbour.minY, 7, accuracy: 0.01)
        XCTAssertEqual(model.rows[0].map(\.string), ["hello", "neighbour"])
    }

    func testVerticalAlignmentKeepsHebrewCaretsAndHitTestingInTheDrawnText() throws {
        let rows = ["top", "middle", "bottom"].map { alignment in
            """
            <tr><td style="padding:4px 6px;vertical-align:\(alignment)">שלום</td>
            <td>one<br>two<br>three<br>four</td></tr>
            """
        }.joined()
        let model = try model("<table>" + rows + "</table>")
        let rect = CGRect(origin: .zero, size: model.layout(maxWidth: 600).size)
        for row in 0..<3 {
            let cell = try XCTUnwrap(model.cellFrame(row: row, column: 0, in: rect))
            let text = try XCTUnwrap(model.textFrame(row: row, column: 0, in: rect))
            let measured = model.rows[row][0].boundingRect(
                with: CGSize(width: text.width, height: 10_000),
                options: [.usesLineFragmentOrigin, .usesFontLeading], context: nil)
            let contentHeight = max(18, ceil(measured.height))
            let extra = max(0, cell.height - 8 - contentHeight)
            let offset = row == 0 ? 0 : (row == 1 ? extra / 2 : extra)
            XCTAssertEqual(text.minY, cell.minY + 4 + offset, accuracy: 0.01)
            let first = try XCTUnwrap(model.caretRect(row: row, column: 0, at: 0, in: rect))
            let last = try XCTUnwrap(model.caretRect(row: row, column: 0, at: 4, in: rect))
            XCTAssertGreaterThan(first.minX, last.minX)
            XCTAssertTrue(cell.contains(CGPoint(x: first.midX, y: first.midY)))
            XCTAssertEqual(model.offset(row: row, column: 0,
                                        at: CGPoint(x: first.minX + 1, y: first.midY), in: rect), 0)
            XCTAssertEqual(model.offset(row: row, column: 0,
                                        at: CGPoint(x: last.minX - 1, y: last.midY), in: rect), 4)
        }
    }

    func testLargeInsetsCannotShrinkTheTextContainerOutsideItsCell() throws {
        let model = try model("""
        <table><tr><td style="padding:96px">longer text</td><td>other</td></tr></table>
        """)
        let layout = model.layout(maxWidth: 100)
        let rect = CGRect(origin: .zero, size: layout.size)
        let cell = try XCTUnwrap(model.cellFrame(row: 0, column: 0, in: rect))
        let text = try XCTUnwrap(model.textFrame(row: 0, column: 0, in: rect))
        XCTAssertGreaterThanOrEqual(cell.width, 202)
        XCTAssertGreaterThanOrEqual(text.width, 10)
        XCTAssertGreaterThanOrEqual(text.minX, cell.minX)
        XCTAssertLessThanOrEqual(text.maxX, cell.maxX)
        XCTAssertGreaterThanOrEqual(text.height, 18)
    }

    #if os(macOS)
    func testVerticalArrowUsesThePaddedTargetCell() throws {
        let converted = try NotesRichArchive.convertHTML("""
        <table>
        <tr><td>upper</td><td>one<br>two<br>three</td></tr>
        <tr><td style="padding:32px 8px;vertical-align:bottom">lower</td><td>other</td></tr>
        </table>
        """)
        let harness = EditorHarness(converted.markdown)
        harness.caret(harness.range(of: "upper").location + 2)
        harness.command(#selector(NSResponder.moveDown(_:)))
        let grid = try XCTUnwrap(harness.editor.activeGrid)
        XCTAssertEqual(grid.cell(at: harness.selection.location).map { [$0.row, $0.column] }, [1, 0])
        let drawn = try XCTUnwrap(harness.editor.gridDrawing(grid))
        let caret = try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: 2, in: drawn.rect))
        let cell = try XCTUnwrap(drawn.model.cellFrame(row: 1, column: 0, in: drawn.rect))
        XCTAssertTrue(cell.contains(CGPoint(x: caret.midX, y: caret.midY)))
        XCTAssertEqual(harness.text, converted.markdown)
    }
    #endif
}
