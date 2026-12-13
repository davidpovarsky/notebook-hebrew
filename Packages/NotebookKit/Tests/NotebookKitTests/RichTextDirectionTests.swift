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
final class RichTextDirectionTests: XCTestCase {
    private typealias AlignmentCase = (text: String, logical: String,
        writing: NSWritingDirection, alignment: NSTextAlignment)

    func testAutomaticCellAlignmentUsesVisibleTextInsteadOfRichMetadata() throws {
        let cases: [AlignmentCase] = [
            ("שלום", "start", .rightToLeft, .right),
            ("שלום", "end", .rightToLeft, .left),
            ("hello", "start", .leftToRight, .left),
            ("hello", "end", .leftToRight, .right),
        ]
        for item in cases {
            try assertCellAlignment(item, direction: "auto")
        }
    }

    func testExplicitCellDirectionOverridesTheFirstVisibleCharacter() throws {
        let cases: [AlignmentCase] = [
            ("hello", "start", .rightToLeft, .right),
            ("hello", "end", .rightToLeft, .left),
            ("שלום", "start", .leftToRight, .left),
            ("שלום", "end", .leftToRight, .right),
        ]
        for item in cases {
            try assertCellAlignment(item,
                direction: item.writing == .rightToLeft ? "rtl" : "ltr")
        }
    }

    func testImportedAutomaticParagraphKeepsNativeWritingDirection() throws {
        let cases: [AlignmentCase] = [
            ("123 — שלום", "start", .rightToLeft, .right),
            ("123 — שלום", "end", .rightToLeft, .left),
            ("123 — hello", "start", .leftToRight, .left),
            ("123 — hello", "end", .leftToRight, .right),
        ]
        let editor = EditorController()
        for item in cases {
            let converted = try NotesRichArchive.convertHTML("""
            <p dir="auto" style="text-align:\(item.logical)"><b>\(item.text)</b></p>
            """)
            editor.load(text: converted.markdown, folder: nil, title: "", meta: "")
            let visible = (editor.text as NSString).range(of: item.text)
            XCTAssertNotEqual(visible.location, NSNotFound)
            guard visible.location != NSNotFound else { continue }
            let paragraph = try XCTUnwrap(editor.storage.attribute(.paragraphStyle,
                at: visible.location, effectiveRange: nil) as? NSParagraphStyle)
            XCTAssertEqual(paragraph.baseWritingDirection, item.writing)
            XCTAssertEqual(paragraph.alignment, item.alignment)
            XCTAssertEqual(editor.text, converted.markdown)
        }
    }

    private func assertCellAlignment(_ item: AlignmentCase, direction: String,
                                     file: StaticString = #filePath, line: UInt = #line) throws {
        // A second, wider row makes the physical alignment observable rather
        // than allowing the selected text to fill the entire text container.
        let converted = try NotesRichArchive.convertHTML("""
        <table>
        <tr><td dir="\(direction)" style="text-align:\(item.logical)"><b>\(item.text)</b></td><td>other</td></tr>
        <tr><td>A wider reference cell</td><td>other</td></tr>
        </table>
        """)
        let document = MarkdownParser.parse(converted.markdown)
        let block = try XCTUnwrap(document.blocks.first, file: file, line: line)
        guard case .table(let alignments) = block.kind else {
            XCTFail("The original importer must produce a native table", file: file, line: line)
            return
        }
        let source = converted.markdown as NSString
        let model = TableModel(text: source, lines: Array(document.lines[block.lines]),
                               alignments: alignments)
        let shown = model.rows[0][0]
        XCTAssertEqual(shown.string, item.text, file: file, line: line)
        let paragraph = try XCTUnwrap(shown.attribute(.paragraphStyle, at: 0,
            effectiveRange: nil) as? NSParagraphStyle, file: file, line: line)
        XCTAssertEqual(paragraph.baseWritingDirection, item.writing, file: file, line: line)
        XCTAssertEqual(paragraph.alignment, item.alignment, file: file, line: line)

        // The noneditable cell renderer must resolve the same visible content.
        let rendered = InlineRenderer.render(source.substring(with: model.cellRanges[0][0]),
                                             font: TableModel.font, color: Theme.textBody)
        XCTAssertEqual(rendered.string, item.text, file: file, line: line)
        let renderedParagraph = try XCTUnwrap(rendered.attribute(.paragraphStyle, at: 0,
            effectiveRange: nil) as? NSParagraphStyle, file: file, line: line)
        XCTAssertEqual(renderedParagraph.baseWritingDirection, item.writing, file: file, line: line)
        XCTAssertEqual(renderedParagraph.alignment, item.alignment, file: file, line: line)

        let rect = CGRect(origin: .zero, size: model.layout(maxWidth: 600).size)
        let frame = try XCTUnwrap(model.textFrame(row: 0, column: 0, in: rect),
                                  file: file, line: line)
        let first = try XCTUnwrap(model.caretRect(row: 0, column: 0, at: 0, in: rect),
                                  file: file, line: line)
        let last = try XCTUnwrap(model.caretRect(row: 0, column: 0, at: shown.length, in: rect),
                                 file: file, line: line)
        let left = min(first.minX, last.minX)
        let right = max(first.minX, last.minX)
        XCTAssertGreaterThan(frame.width - (right - left), 5, file: file, line: line)
        if item.alignment == .right {
            XCTAssertEqual(right, frame.maxX, accuracy: 1.5, file: file, line: line)
        } else {
            XCTAssertEqual(left, frame.minX, accuracy: 1.5, file: file, line: line)
        }
    }
}
