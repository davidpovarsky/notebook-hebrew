#if os(macOS)
import AppKit
#endif
import XCTest
@testable import NotebookKit

/// Hebrew must remain ordinary Markdown/AsciiDoc, including during editing, grid interaction and export layout.
@MainActor
final class HebrewEditorTests: XCTestCase {
    #if os(macOS)
    private func paragraph(_ h: EditorHarness, containing text: String) throws -> NSParagraphStyle {
        let range = h.range(of: text)
        XCTAssertNotEqual(range.location, NSNotFound)
        return try XCTUnwrap(h.editor.storage.attribute(.paragraphStyle, at: range.location, effectiveRange: nil) as? NSParagraphStyle)
    }
    #endif

    func testFirstStrongDirectionIgnoresNumbersPunctuationEmojiAndVowelMarks() {
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "123 — 👋 שָׁלוֹם"), .rightToLeft)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "2026 English ואז עברית"), .leftToRight)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "123 - ()"), .natural)
        XCTAssertEqual(NoteTextDirection.firstStrong(in: "العربية 123"), .rightToLeft)
    }

    #if os(macOS)
    func testParagraphsFollowVisibleProseAndLeaveMarkdownUnchanged() throws {
        let source = "# שלום עולם\n\n- [x] משימה שהושלמה\n  - [ ] משימה מקוננת\n1. רשימה ממוספרת\n\n> ציטוט בעברית\n\nEnglish text with עברית and [קישור](https://example.com/inline).\n\n[קישור בעברית](https://example.com/path) ועוד טקסט\n\n> [!note] הערה בעברית\n> תוכן ההערה\n"
        let h = EditorHarness(source)
        for text in ["שלום", "משימה שהושלמה", "משימה מקוננת", "רשימה ממוספרת", "ציטוט בעברית", "קישור בעברית", "הערה בעברית"] {
            XCTAssertEqual(try paragraph(h, containing: text).baseWritingDirection, .rightToLeft, text)
            XCTAssertEqual(try paragraph(h, containing: text).alignment, .natural, text)
        }
        XCTAssertEqual(try paragraph(h, containing: "English").baseWritingDirection, .leftToRight)
        let nested = try paragraph(h, containing: "משימה מקוננת")
        XCTAssertGreaterThan(nested.headIndent, nested.firstLineHeadIndent, "wrapped Hebrew lines retain the list's hanging indent")
        for marker in ["[x]", "[ ]", "> ציטוט", "](https://example.com/inline", "](https://example.com/path"] {
            let index = h.range(of: marker).location
            let glyph = h.editor.layoutManager.glyphIndexForCharacter(at: index)
            XCTAssertNotNil(h.editor.layoutManager.rect(forObjectAt: index, origin: h.editor.textOrigin),
                            "\(marker) retains its custom object after bidi mirroring; glyph properties \(h.editor.layoutManager.propertyForGlyph(at: glyph).rawValue)")
        }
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
        let previous = NotebookSettings.shared.headingMarks
        NotebookSettings.shared.headingMarks = .margin
        defer { NotebookSettings.shared.headingMarks = previous }
        let h = EditorHarness("# כותרת בעברית\n\n- [ ] משימה בעברית\n\nEnglish\n")
        let heading = h.range(of: "# כותרת").location
        h.caret(heading + 2)
        let mark = try XCTUnwrap(h.editor.layoutManager.headingMarkRect(at: heading, origin: h.editor.textOrigin))
        XCTAssertGreaterThan(mark.minX, h.point(of: heading + 2).x)
        XCTAssertEqual(h.editor.hitTest(CGPoint(x: mark.midX, y: mark.midY)), .headingLevel(line: 0), "the right-margin heading control remains clickable")
        let checkbox = h.range(of: "[ ]").location
        XCTAssertNotNil(h.editor.layoutManager.object(at: checkbox))
        let glyph = h.editor.layoutManager.glyphIndexForCharacter(at: checkbox)
        let properties = h.editor.layoutManager.propertyForGlyph(at: glyph)
        let box = try XCTUnwrap(h.editor.layoutManager.rect(forObjectAt: checkbox, origin: h.editor.textOrigin), "checkbox glyph \(glyph), properties \(properties.rawValue)")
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

    func testMixedTableCellCaretsAreAtTheLettersTheyComeBefore() throws {
        let h = EditorHarness("| שם |\n| --- |\n| שלום abc |")
        h.caret(h.range(of: "abc").location + 1)
        let drawn = try XCTUnwrap(h.editor.gridDrawing(try XCTUnwrap(h.editor.activeGrid)))
        let carets = try (0...8).map { try XCTUnwrap(drawn.model.caretRect(row: 1, column: 0, at: $0, in: drawn.rect)) }
        for place in 1...4 { XCTAssertLessThan(carets[place].minX, carets[place - 1].minX, "Hebrew goes left at \(place)") }
        for place in 6...8 { XCTAssertGreaterThan(carets[place].minX, carets[place - 1].minX, "English goes right at \(place)") }
        for place in [0, 1, 2, 3, 6, 7] {
            XCTAssertEqual(drawn.model.offset(row: 1, column: 0, at: CGPoint(x: carets[place].minX, y: carets[place].midY), in: drawn.rect), place, "a click goes where the caret is drawn")
        }
    }

    func testPastedMixedTextStaysInItsHebrewCell() throws {
        let source = "| שם | English |\n| --- | --- |\n| שלום | world |"
        let h = EditorHarness(source)
        h.caret(h.range(of: "שלום").upperBound)
        XCTAssertTrue(h.editor.pasteIntoGrid(" עולם | abc\nעוד\n", at: h.selection))
        XCTAssertEqual(h.text, "| שם | English |\n| --- | --- |\n| שלום עולם \\| abc עוד | world |")
        XCTAssertEqual(try XCTUnwrap(h.editor.activeGrid).columns, 2)
        h.textView.undoManager?.undo()
        XCTAssertEqual(h.text, source)
    }
    #endif
}
