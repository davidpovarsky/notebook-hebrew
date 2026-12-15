import Foundation
import XCTest
@testable import NotesRichImport

final class RichTableLayoutImportTests: XCTestCase {
    private func styles(_ markdown: String) -> [RichMarkdownStyle] {
        markdown.components(separatedBy: RichMarkdownStyle.prefix).dropFirst().compactMap { value in
            guard let end = value.range(of: "\">") else { return nil }
            return RichMarkdownStyle.decode(String(value[..<end.lowerBound]))
        }
    }

    func testCellGeometryRoundTripsAndRejectsInvalidValues() throws {
        var style = RichMarkdownStyle()
        style.cellPaddingTop = 0
        style.cellPaddingRight = 12
        style.cellPaddingBottom = 96
        style.cellPaddingLeft = 3.5
        style.cellVerticalAlignment = "bottom"
        XCTAssertEqual(styles(style.wrap("")), [style])
        XCTAssertEqual(RichMarkdownStyle.plainMarkup(style.wrap("שלום")), "שלום")
        for invalid in [-1.0, 96.1, Double.infinity, Double.nan] {
            var bad = style
            bad.cellPaddingLeft = invalid
            XCTAssertNil(bad.validated())
            XCTAssertEqual(bad.wrap("source"), "source")
        }
        var invalid = style
        invalid.cellVerticalAlignment = "arbitrary"
        XCTAssertNil(invalid.validated())
        var old = RichMarkdownStyle()
        old.fontSize = 19
        XCTAssertEqual(styles(old.wrap("old")), [old], "Existing markers keep their original representation")
    }

    func testMatchedShorthandLonghandAndValignBecomeOneCellMarker() throws {
        let converted = try NotesRichArchive.convertHTML("""
        <style>
        td.padded {padding:2px 4px 6px;vertical-align:middle}
        td.unused {padding:20em;vertical-align:super}
        </style>
        <table><tr>
        <td class="padded" style="padding-left:3pt">first</td>
        <td style="padding:0" valign="bottom">second</td>
        <td>third</td>
        </tr></table>
        """)
        let geometry = styles(converted.markdown).filter { $0.cellVerticalAlignment != nil }
        XCTAssertEqual(geometry.count, 2)
        let first = try XCTUnwrap(geometry.first)
        XCTAssertEqual(first.cellPaddingTop, 2)
        XCTAssertEqual(first.cellPaddingRight, 4)
        XCTAssertEqual(first.cellPaddingBottom, 6)
        XCTAssertEqual(first.cellPaddingLeft, 4)
        XCTAssertEqual(first.cellVerticalAlignment, "middle")
        XCTAssertEqual(geometry[1].cellPaddingTop, 0)
        XCTAssertEqual(geometry[1].cellPaddingRight, 0)
        XCTAssertEqual(geometry[1].cellPaddingBottom, 0)
        XCTAssertEqual(geometry[1].cellPaddingLeft, 0)
        XCTAssertEqual(geometry[1].cellVerticalAlignment, "bottom")
        XCTAssertTrue(converted.limitations.isEmpty)
        XCTAssertTrue(RichMarkdownStyle.plainMarkup(converted.markdown).contains("| first | second | third |"))
    }

    func testUnsupportedGeometryRemainsExplicitAndKeepsTheOriginalArchive() throws {
        let html = """
        <p style="min-height:24px"><br></p>
        <table style="padding:4px;border-collapse:collapse"><tr>
        <td style="padding:97px;vertical-align:super;border:1px solid red">first</td>
        <td style="padding:2em;vertical-align:12px">second</td>
        </tr></table>
        """
        let original = try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource": [
                "WebResourceURL": "file:///geometry.html",
                "WebResourceMIMEType": "text/html",
                "WebResourceData": Data(html.utf8)
            ]
        ], format: .binary, options: 0)
        let converted = try NotesRichArchive.convert(original)
        XCTAssertEqual(Set(converted.limitations), [
            "unrepresentedMinimumHeight", "unrepresentedTableBorder", "unrepresentedTableBorderCollapse",
            "unrepresentedTablePadding", "unrepresentedTableVerticalAlignment"
        ])
        XCTAssertFalse(styles(converted.markdown).contains { $0.cellPaddingTop != nil || $0.cellVerticalAlignment != nil })
        XCTAssertEqual(converted.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
        XCTAssertTrue(RichMarkdownStyle.plainMarkup(converted.markdown).contains("| first | second |"))
    }
}
