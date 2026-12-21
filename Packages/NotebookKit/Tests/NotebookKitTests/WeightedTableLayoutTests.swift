import Foundation
import XCTest
@testable import NotebookKit

@MainActor
final class WeightedTableLayoutTests: XCTestCase {
    private func model(columns: String, cells: String) throws -> TableModel {
        let source = """
        [cols="\(columns)"]
        |===
        \(cells)
        |===
        """
        let document = MarkdownParser.parse(source, syntax: .asciidoc)
        let block = try XCTUnwrap(document.blocks.first {
            if case .table = $0.kind { return true }
            return false
        })
        guard case .table(let alignments) = block.kind else {
            throw NSError(domain: "WeightedTableLayoutTests", code: 1)
        }
        return TableModel(asciidoc: source as NSString,
                          lines: Array(document.lines[block.lines]), alignments: alignments)
    }

    func testNarrowViewportKeepsEveryWeightedColumnUsable() throws {
        let model = try model(columns: "1,1,1,1", cells: "| א | B | C | D")
        XCTAssertEqual(model.weights, [1, 1, 1, 1])
        let layout = model.layout(maxWidth: 100)
        XCTAssertEqual(layout.columnWidths.count, 4)
        for width in layout.columnWidths {
            XCTAssertGreaterThanOrEqual(width, 56, "narrow tables overflow instead of folding a column backwards")
        }
        XCTAssertGreaterThanOrEqual(layout.size.width, 224)
        let rect = CGRect(x: 30, y: 40, width: 100, height: layout.size.height)
        var edge = rect.minX
        for column in layout.columnWidths.indices {
            let cell = try XCTUnwrap(model.cellFrame(row: 0, column: column, in: rect))
            let text = try XCTUnwrap(model.textFrame(row: 0, column: column, in: rect))
            XCTAssertEqual(cell.minX, edge, accuracy: 0.01)
            XCTAssertGreaterThan(cell.maxX, edge)
            XCTAssertGreaterThanOrEqual(text.minX, cell.minX)
            XCTAssertLessThanOrEqual(text.maxX, cell.maxX)
            edge = cell.maxX
        }
        XCTAssertEqual(edge - rect.minX, layout.size.width, accuracy: 0.01)
    }

    func testUnequalWeightsShareTheAvailableWidthWithoutCrushingOneColumn() throws {
        let model = try model(columns: "100,100,1,1", cells: "| long first | long second | ג | D")
        let layout = model.layout(maxWidth: 320)
        XCTAssertEqual(layout.columnWidths.count, 4)
        for width in layout.columnWidths { XCTAssertGreaterThanOrEqual(width, 56) }
        XCTAssertLessThanOrEqual(layout.size.width, 320)
        XCTAssertEqual(layout.columnWidths[0], layout.columnWidths[1], accuracy: 0.01,
                       "columns with equal weights retain equal space when narrow neighbours reach their minimum")
        XCTAssertGreaterThan(layout.columnWidths[0], layout.columnWidths[2])
    }

    func testRoomyTablePreservesItsAsciiDocColumnProportions() throws {
        let model = try model(columns: "3,1", cells: "| first | שנייה")
        let layout = model.layout(maxWidth: 400)
        XCTAssertEqual(layout.columnWidths, [300, 100])
        XCTAssertEqual(layout.size.width, 400)
        XCTAssertTrue(layout.rowHeights.allSatisfy { $0 > 0 && $0.isFinite })
        XCTAssertEqual(model.layout(maxWidth: 400).columnWidths, layout.columnWidths)
    }
}
