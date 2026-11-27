import AppKit
import XCTest
@testable import NotebookKit

/// Hebrew must remain ordinary Markdown/AsciiDoc, including during editing, grid interaction and export layout.
@MainActor
final class HebrewEditorTests: XCTestCase {
    private func paragraph(_ h: EditorHarness, containing text: String) throws -> NSParagraphStyle {
        let range = h.range(of: text)
        XCTAssertNotEqual(range.location, NSNotFound)
        return try XCTUnwrap(h.editor.storage.attribute(.paragraphStyle, at: range.location, effectiveRange: nil) as? NSParagraphStyle)
    }

    func testFirstStrongDirectionIgnoresNumbersPunctuationEmojiAndVowelMarks() {
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "123 — 👋 שָׁלוֹם"), .rightToLeft)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "2026 English ואז עברית"), .leftToRight)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "123 - ()"), .natural)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "العربية 123"), .rightToLeft)
    }

    func testParagraphsFollowVisibleProseAndLeaveMarkdownUnchanged() throws {
        let source = "# שלום עולם\n\n- [x] משימה שהושלמה\n  - [ ] משימה מקוננת\n1. רשימה ממוספרת\n\n> ציטוט בעברית\n\nEnglish text with עברית.\n\n[קישור בעברית](https://example.com/path) ועוד טקסט\n\n> [!note] הערה בעברית\n> תוכן ההערה\n"
        let h = EditorHarness(source)
        for text in ["שלום", "משימה שהושלמה", "משימה מקוננת", "רשימה ממוספרת", "ציטוט בעברית", "קישור בעברית", "הערה בעברית"] {
            XCTAssertEqual(try paragraph(h, containing: text).baseWritingDirection, .rightToLeft, text)
            XCTAssertEqual(try paragraph(h, containing: text).alignment, .natural, text)
        }
        XCTAssertEqual(try paragraph(h, containing: "English").baseWritingDirection, .leftToRight)
        let nested = try paragraph(h, containing: "משימה מקוננת")
        XCTAssertGreaterThan(nested.headIndent, nested.firstLineHeadIndent, "wrapped Hebrew lines retain the list's hanging indent")
        XCTAssertEqual(h.text, source, "styling adds no direction marks and never reverses stored text")
        h.snapshot("hebrew-editor-prose")
    }

    func testCodeAndAddressesRetainLeftToRightEmbeddingInsideHebrew() throws {
        let source = "טקסט עם `let value = 12` וכתובת https://example.com/a?b=12\n\n```swift\n// הערה בעברית\nlet value = 12\n```\n"
        let h = EditorHarness(source)
        XCTAssertEqual(try paragraph(h, containing: "טקסט עם").baseWritingDirection, .rightToLeft)
        for text in ["// הערה", "let value = 12\n"] {
            XCTAssertEqual(try paragraph(h, containing: text).baseWritingDirection, .leftToRight)
            XCTAssertEqual(try paragraph(h, containing: text).alignment, .left)
        }
        for text in ["`let value = 12`", "https://example.com"] {
            let direction = h.editor.storage.attribute(.writingDirection, at: h.range(of: text).location, effectiveRange: nil) as? [Int]
            XCTAssertEqual(direction, NoteTextDirection.leftToRightEmbedding)
        }
        XCTAssertEqual(h.text, source)
    }

    func testHebrewHeadingMarginAndCheckboxAreOnTheRight() throws {
        let h = EditorHarness("# כותרת בעברית\n\n- [ ] משימה בעברית\n\nEnglish\n")
        let heading = h.range(of: "# כותרת").location
        h.caret(heading + 2)
        let mark = try XCTUnwrap(h.editor.layoutManager.headingMarkRect(at: heading, origin: h.editor.textOrigin))
        XCTAssertGreaterThan(mark.minX, h.point(of: heading + 2).x)
        let checkbox = h.range(of: "[ ]").location
        let box = try XCTUnwrap(h.editor.layoutManager.rect(forObjectAt: checkbox, origin: h.editor.textOrigin))
        XCTAssertGreaterThan(box.midX, h.point(of: h.range(of: "משימה").location).x)
    }

    func testAsciiDocListAndAdmonitionUseHebrewContentDirection() throws {
        let source = "= כותרת\n\n* [x] משימה\n\nNOTE: הערה בעברית\n\n[source,swift]\n----\nlet count = 42\n----\n"
        let h = EditorHarness(source, syntax: .asciidoc)
        XCTAssertEqual(try paragraph(h, containing: "כותרת").baseWritingDirection, .rightToLeft)
        XCTAssertEqual(try paragraph(h, containing: "משימה").baseWritingDirection, .rightToLeft)
        XCTAssertEqual(try paragraph(h, containing: "הערה בעברית").baseWritingDirection, .rightToLeft)
        XCTAssertEqual(try paragraph(h, containing: "let count").baseWritingDirection, .leftToRight)
        XCTAssertEqual(h.text, source)
    }

    func testHebrewTableCaretsHitTestingAndArrowsFollowVisualOrder() throws {
        let source = "| כותרת | English |\n| --- | --- |\n| שלום | world |\n\nסיום"
        let h = EditorHarness(source)
        let word = h.range(of: "שלום")
        h.caret(word.location + 1)
        let grid = try XCTUnwrap(h.editor.activeGrid)
        let drawn = try XCTUnwrap(h.editor.gridDrawing(grid))
        let first = try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: 0, in: drawn.rect))
        let last = try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: 4, in: drawn.rect))
        h.snapshot("hebrew-editor-table")
        XCTAssertGreaterThan(first.minX, last.minX, "logical start is at the Hebrew word's right edge")
        XCTAssertEqual(drawn.model.offset(row: 1, column: 0, at: CGPoint(x: first.minX + 1, y: first.midY), in: drawn.rect), 0)
        XCTAssertEqual(drawn.model.offset(row: 1, column: 0, at: CGPoint(x: last.minX - 1, y: last.midY), in: drawn.rect), 4)
        h.command(#selector(NSResponder.moveRight(_:)))
        XCTAssertEqual(h.selection.location, word.location, "right goes visually toward the beginning of Hebrew")
        h.command(#selector(NSResponder.moveLeft(_:)))
        XCTAssertEqual(h.selection.location, word.location + 1)
        h.type("א")
        XCTAssertTrue(h.text.contains("| שאלום | world |"))
        h.textView.undoManager?.undo()
        XCTAssertEqual(h.text, source)
    }

    func testMixedTableTextKeepsEnglishRunLeftToRight() throws {
        let h = EditorHarness("| שם |\n| --- |\n| שלום abc עולם |")
        h.caret(h.range(of: "abc").location + 1)
        let drawn = try XCTUnwrap(h.editor.gridDrawing(try XCTUnwrap(h.editor.activeGrid)))
        let a = try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: 5, in: drawn.rect))
        let b = try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: 6, in: drawn.rect))
        XCTAssertLessThan(a.minX, b.minX)
        let content = try XCTUnwrap(drawn.model.contents[safe: 1]?[safe: 0])
        XCTAssertEqual((h.text as NSString).substring(with: content), "שלום abc עולם")
    }
}
