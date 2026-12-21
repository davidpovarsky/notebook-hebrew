#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// A rendered AsciiDoc table opens its source at the cell the pointer selected.
/// The editor admits a one-point horizontal margin around its block glyph.
@MainActor
final class AsciiDocTableHitTestingTests: XCTestCase {
    private func table() throws -> (EditorHarness, Int, TableModel, CGRect) {
        let harness = EditorHarness("""
        Intro

        [cols="1,2,1"]
        |===
        | ראשונה | middle | last
        | body first | body middle | אחרונה
        |===

        After
        """, syntax: .asciidoc)
        harness.caret(0)
        let editor = harness.editor
        let block = try XCTUnwrap(editor.document.blocks.firstIndex {
            if case .table = $0.kind { return true }
            return false
        })
        let start = editor.document.blocks[block].range.location
        editor.layoutManager.ensureLayout(forCharacterRange: NSRange(location: start, length: 1))
        let object = try XCTUnwrap(editor.layoutManager.object(at: start))
        guard case .table(let model) = object.kind else {
            throw NSError(domain: "AsciiDocTableHitTestingTests", code: 1)
        }
        let drawn = try XCTUnwrap(editor.layoutManager.blockObjectRect(at: start, origin: editor.textOrigin))
        let rect = CGRect(x: drawn.minX, y: drawn.minY, width: drawn.width - 1, height: drawn.height)
        XCTAssertEqual(model.rows.count, 2)
        XCTAssertEqual(model.rows.map(\.count), [3, 3])
        XCTAssertNil(editor.gridTable(at: start), "AsciiDoc follows the rendered-table source selection route")
        return (harness, block, model, rect)
    }

    func testLeftMarginSelectsFirstAsciiDocCellInEachRow() throws {
        let (harness, block, model, rect) = try table()
        let before = harness.text
        for row in model.rows.indices {
            let first = try XCTUnwrap(model.cellFrame(row: row, column: 0, in: rect))
            let point = CGPoint(x: first.minX - 0.5, y: first.midY)
            guard case .block(let selectedBlock, let caret)? = harness.editor.hitTest(point) else {
                XCTFail("The original glyph margin should accept this table hit")
                continue
            }
            XCTAssertEqual(selectedBlock, block)
            XCTAssertEqual(caret, model.cellRanges[row][0].upperBound,
                           "a left-edge hit must not jump to the last cell")
        }
        XCTAssertEqual(harness.text, before)
    }

    func testRightMarginKeepsLastAsciiDocCellInEachRow() throws {
        let (harness, block, model, rect) = try table()
        let before = harness.text
        for row in model.rows.indices {
            let column = model.rows[row].count - 1
            let last = try XCTUnwrap(model.cellFrame(row: row, column: column, in: rect))
            let point = CGPoint(x: last.maxX + 0.5, y: last.midY)
            guard case .block(let selectedBlock, let caret)? = harness.editor.hitTest(point) else {
                XCTFail("The original glyph margin should accept this table hit")
                continue
            }
            XCTAssertEqual(selectedBlock, block)
            XCTAssertEqual(caret, model.cellRanges[row][column].upperBound)
        }
        XCTAssertEqual(harness.text, before)
    }

    func testSharedColumnEdgesAndVerticalBoundsKeepTheirExistingMeaning() throws {
        let (_, _, model, rect) = try table()
        for row in model.rows.indices {
            let first = try XCTUnwrap(model.cellFrame(row: row, column: 0, in: rect))
            let second = try XCTUnwrap(model.cellFrame(row: row, column: 1, in: rect))
            XCTAssertEqual(model.cell(at: CGPoint(x: first.maxX, y: first.midY), in: rect)
                .map { [$0.row, $0.column] }, [row, 1])
            XCTAssertEqual(model.cell(at: CGPoint(x: second.maxX, y: second.midY), in: rect)
                .map { [$0.row, $0.column] }, [row, 2])
        }
        XCTAssertNil(model.cell(at: CGPoint(x: rect.midX, y: rect.minY - 0.5), in: rect))
        XCTAssertNil(model.cell(at: CGPoint(x: rect.midX, y: rect.maxY + 0.5), in: rect))
    }
}
#endif
