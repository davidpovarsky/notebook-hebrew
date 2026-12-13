import Foundation
import XCTest
@testable import NotesRichImport

final class NotesRichArchiveTableTests: XCTestCase {
    private func archive(_ html: String, resources: [[String: Any]] = []) throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource": [
                "WebResourceURL": "file:///table-note.html",
                "WebResourceMIMEType": "text/html",
                "WebResourceData": Data(html.utf8)
            ],
            "WebSubresources": resources
        ], format: .binary, options: 0)
    }

    func testParagraphsInCellKeepBoundariesWithoutSplittingInlineRuns() throws {
        let input = try archive("""
        <table><tr><td><p>first <strong>bold</strong> tail</p><p>second<br>third</p></td><td>neighbour</td></tr></table>
        """)
        let result = try NotesRichArchive.convert(input)
        let plain = RichMarkdownStyle.plainMarkup(result.markdown)
        XCTAssertTrue(plain.contains("first bold tail\u{2028}second\u{2028}third"))
        XCTAssertFalse(plain.contains("tailsecond"))
        XCTAssertFalse(plain.contains("first \u{2028}bold"))
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, input)
    }

    func testRTLParagraphsAndCellAttachmentKeepTheirOriginalBytes() throws {
        let attachment = Data([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 4, 5, 6])
        let input = try archive("""
        <table dir="rtl"><tr><td><p>שלום <b>עולם</b></p><p><img src="file:///picture.png" alt="תמונה"></p><p>סיום</p></td><td>שכן</td></tr></table>
        """, resources: [[
            "WebResourceURL": "file:///picture.png",
            "WebResourceMIMEType": "image/png",
            "WebResourceData": attachment
        ]])
        let result = try NotesRichArchive.convert(input)
        let plain = RichMarkdownStyle.plainMarkup(result.markdown)
        let image = try XCTUnwrap(result.resources.first { $0.mime == "image/png" })
        XCTAssertTrue(plain.contains("שלום עולם\u{2028}![תמונה](\(image.path))\u{2028}סיום"))
        XCTAssertEqual(image.data, attachment)
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, input)
        XCTAssertFalse(result.limitations.contains("missingEmbeddedResource"))
    }

    func testOversizedTableFailsExplicitlyInsteadOfReturningAnEmptyProjection() throws {
        let cells = (0..<65).map { "<td>column-\($0)</td>" }.joined()
        let html = "<table><tr>\(cells)</tr></table>"
        XCTAssertThrowsError(try NotesRichArchive.convertHTML(html)) {
            XCTAssertEqual($0 as? NotesRichArchive.Failure, .tooComplex)
        }
        let input = try archive(html)
        XCTAssertThrowsError(try NotesRichArchive.convert(input)) {
            XCTAssertEqual($0 as? NotesRichArchive.Failure, .tooComplex)
        }
    }

    func testMaximumSupportedTableRetainsEveryCellAndSourceArchive() throws {
        let values = (0..<64).map { String(format: "value-%02d-end", $0) }
        let html = "<table><tr>" + values.map { "<td>\($0)</td>" }.joined() + "</tr></table>"
        let input = try archive(html)
        let result = try NotesRichArchive.convert(input)
        let plain = RichMarkdownStyle.plainMarkup(result.markdown)
        for value in values {
            XCTAssertEqual(plain.components(separatedBy: value).count - 1, 1, value)
        }
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, input)
        XCTAssertEqual(try NotesRichArchive.convert(input).markdown, result.markdown)
    }

    func testUnusedAndDefaultLayoutRulesDoNotProduceLimitations() throws {
        let result = try NotesRichArchive.convertHTML("""
        <style>
        p.unused {min-height:24px}
        td.unused {border:1px solid red;padding:5px;vertical-align:top}
        table.unused {border-collapse:collapse}
        </style>
        <p style="min-height:0px">text</p>
        <table style="border-collapse:separate"><tr>
        <td style="border:none;border-style:none;border-width:0px;padding:0px;vertical-align:baseline">one</td>
        <td style="border-style:solid;border-width:0px;padding:0px">two</td>
        </tr></table>
        """)
        XCTAssertTrue(result.limitations.isEmpty)
        XCTAssertTrue(RichMarkdownStyle.plainMarkup(result.markdown).contains("| one | two |"))
    }

    func testTableLayoutDiagnosticsUseMatchedLonghandsAndKeepEveryCell() throws {
        let result = try NotesRichArchive.convertHTML("""
        <table><tr>
        <td style="border-left-style:solid;border-left-width:1pt;padding-right:2px;vertical-align:bottom">first</td>
        <td style="padding:0px;border-style:none">second</td>
        </tr></table>
        """)
        XCTAssertEqual(result.limitations, [
            "unrepresentedTableBorder", "unrepresentedTablePadding", "unrepresentedTableVerticalAlignment"
        ])
        let plain = RichMarkdownStyle.plainMarkup(result.markdown)
        XCTAssertTrue(plain.contains("| first | second |"))
        XCTAssertFalse(result.limitations.contains("unrepresentedTableBorderCollapse"))
    }

}
