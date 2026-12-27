import Foundation
import XCTest
@testable import NotebookKit

final class EditorDifferenceAuditTests: XCTestCase {
    func testUndoableDifferenceRespectsBothCharacterBoundaries() {
        let words = ["שָׁ", "שָ", "👩🏽‍💻", "👨🏽‍💻", "👩", "a", "a\u{301}", ""]
        for from in words {
            for to in words {
                let old = "אב " + from + " end"
                let new = "אב " + to + " end"
                let edit = MarkdownEditing.difference(from: old, to: new)
                XCTAssertNotNil(Range(edit.range, in: old))
                let inserted = NSRange(location: edit.range.location, length: edit.replacement.utf16.count)
                XCTAssertNotNil(Range(inserted, in: new))
                let applied = (old as NSString).replacingCharacters(in: edit.range, with: edit.replacement)
                XCTAssertTrue(applied.utf8.elementsEqual(new.utf8))
            }
        }
    }

    func testChangingLineEndingsKeepsCRLFTogetherForUndo() {
        for (old, new) in [("a\r\nb", "a\nb"), ("a\nb", "a\r\nb"), ("a\r\nb", "a\rb"), ("a\rb", "a\r\nb")] {
            let edit = MarkdownEditing.difference(from: old, to: new)
            XCTAssertEqual(edit.range, NSRange(location: 1, length: old.utf16.count - 2))
            XCTAssertEqual(Array(edit.replacement.utf16), Array(new.utf16.dropFirst().dropLast()))
        }
    }

    @MainActor
    func testReplacingSourceCanRoundTripEmojiWithoutSplittingSurrogates() async throws {
        let prefix = "שָׁלוֹם abc "
        for (from, to) in [("🐱", "🐭"), ("🐱", "🀱"), ("👩🏽‍💻", "👨🏽‍💻")] {
            let old = prefix + from + " סוף"
            let new = prefix + to + " סוף"
            let editor = EditorController()
            editor.load(text: old, folder: nil, title: "", meta: "")
            editor.setSelection(NSRange(location: old.utf16.count, length: 0))
            let edit = try XCTUnwrap(editor.change(to: new))
            var units = Array(old.utf16)
            let removed = (old as NSString).substring(with: edit.range)
            units.replaceSubrange(edit.range.location..<edit.range.upperBound, with: edit.replacement.utf16)
            XCTAssertEqual(units, Array(new.utf16))
            XCTAssertEqual(edit.caret.location, new.utf16.count)
            units.replaceSubrange(edit.range.location..<(edit.range.location + edit.replacement.utf16.count), with: removed.utf16)
            XCTAssertEqual(units, Array(old.utf16))
        }
    }
}
