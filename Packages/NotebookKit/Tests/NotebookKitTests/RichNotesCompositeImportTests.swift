import CryptoKit
import Foundation
import XCTest
#if os(macOS)
import AppKit
#else
import UIKit
#endif
@testable import NotebookKit

final class RichNotesCompositeImportTests: XCTestCase {
    @MainActor
    func testCompositeArchiveReopensWithRichTextListsLinkTableAndRTL() throws {
        let html = """
        <h2>Field notes</h2>
        <p><b>Strong</b> <i>Slanted</i> <u>Underlined</u></p>
        <ol><li>Spring</li><li>Summer</li></ol>
        <ul><li>Autumn</li><li>Winter</li></ul>
        <p><a href="https://example.org/notes/42">Read more</a></p>
        <table>
        <tr><th>City</th><th>Month</th><th>Count</th></tr>
        <tr><td>Paris</td><td>May</td><td>12</td></tr>
        <tr><td>Tokyo</td><td>June</td><td>34</td></tr>
        </table>
        <p dir="rtl">פרק Notebook 42 בעברית</p>
        """
        let archive = try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource": [
                "WebResourceMIMEType": "text/html",
                "WebResourceURL": "file:///composite.html",
                "WebResourceTextEncodingName": "UTF-8",
                "WebResourceData": Data(html.utf8)
            ]
        ], format: .binary, options: 0)
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes = root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at: notes, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: root) }
        let input = root.appendingPathComponent("Composite.webarchive")
        try archive.write(to: input)
        let inputDigest = SHA256.hash(data: try Data(contentsOf: input))
        let result = AppleNotesImport.run([input], into: notes)
        XCTAssertEqual(result.notes, 1)
        XCTAssertTrue(result.problems.isEmpty)
        let stored = try Data(contentsOf: notes.appendingPathComponent(".assets/source.webarchive"))
        let storedDigest = SHA256.hash(data: stored)
        print("RICH-01 input \(inputDigest), stored \(storedDigest)")
        XCTAssertEqual(storedDigest, inputDigest)
        XCTAssertEqual(stored, archive)

        let url = try XCTUnwrap(result.made.compactMap { $0 }.first)
        let note = NoteDocument(url: url, history: nil)
        defer { note.close() }
        XCTAssertTrue(note.isLoaded)
        let text = note.text as NSString
        let document = MarkdownParser.parse(text)
        let headings = document.lines.compactMap { line -> String? in
            guard case .heading(level: 2, marker: _) = line.kind else { return nil }
            return text.substring(with: line.content)
        }
        XCTAssertEqual(headings, ["Field notes"])
        let items = document.lines.compactMap { line -> (ListItem.Marker, String)? in
            guard case .listItem(let item) = line.kind else { return nil }
            return (item.marker, text.substring(with: line.content))
        }
        XCTAssertEqual(items.map { $0.1 }, ["Spring", "Summer", "Autumn", "Winter"])
        XCTAssertEqual(items.map { $0.0 }, [.ordered(1, "."), .ordered(2, "."), .bullet("-"), .bullet("-")])
        let links = document.lines.flatMap(\.spans).compactMap { span -> String? in
            guard case .link(let destination) = span.kind else { return nil }
            XCTAssertEqual(text.substring(with: span.content), "Read more")
            return destination
        }
        XCTAssertEqual(links, ["https://example.org/notes/42"])

        let tables = document.blocks.compactMap { block -> TableModel? in
            guard case .table(let alignments) = block.kind else { return nil }
            return TableModel(text: text, lines: Array(document.lines[block.lines]), alignments: alignments)
        }
        XCTAssertEqual(tables.count, 1)
        let table = try XCTUnwrap(tables.first)
        XCTAssertTrue(table.hasHeader)
        XCTAssertEqual(table.rows.map { $0.map(\.string) }, [
            ["City", "Month", "Count"], ["Paris", "May", "12"], ["Tokyo", "June", "34"]
        ])

        @MainActor func renderLine(containing token: String) throws -> NSAttributedString {
            let line = try XCTUnwrap(document.lines.first { text.substring(with: $0.range).contains(token) })
            let raw = text.substring(with: line.range)
            #if os(macOS)
            return InlineRenderer.render(raw, font: .systemFont(ofSize: 17), color: .labelColor)
            #else
            return InlineRenderer.render(raw, font: .systemFont(ofSize: 17), color: .label)
            #endif
        }
        let styled = try renderLine(containing: "Strong")
        guard styled.string == "Strong Slanted Underlined" else {
            return XCTFail("Unexpected rendered text: \(styled.string)")
        }
        let boldFont = try XCTUnwrap(styled.attribute(.font, at: 0, effectiveRange: nil) as? NSFont)
        let italicIndex = (styled.string as NSString).range(of: "Slanted").location
        let italicFont = try XCTUnwrap(styled.attribute(.font, at: italicIndex, effectiveRange: nil) as? NSFont)
        #if os(macOS)
        XCTAssertTrue(boldFont.fontDescriptor.symbolicTraits.contains(.bold))
        XCTAssertTrue(italicFont.fontDescriptor.symbolicTraits.contains(.italic))
        #else
        XCTAssertTrue(boldFont.fontDescriptor.symbolicTraits.contains(.traitBold))
        XCTAssertTrue(italicFont.fontDescriptor.symbolicTraits.contains(.traitItalic))
        #endif
        let underlineIndex = (styled.string as NSString).range(of: "Underlined").location
        XCTAssertEqual(styled.attribute(.underlineStyle, at: underlineIndex, effectiveRange: nil) as? Int,
                       NSUnderlineStyle.single.rawValue)
        let mixed = try renderLine(containing: "פרק")
        XCTAssertEqual(mixed.string, "פרק Notebook 42 בעברית")
        XCTAssertGreaterThan(mixed.length, 0)
        if mixed.length > 0 {
            let paragraph = mixed.attribute(.paragraphStyle, at: 0, effectiveRange: nil) as? NSParagraphStyle
            XCTAssertEqual(paragraph?.baseWritingDirection, .rightToLeft)
        }
    }
}
