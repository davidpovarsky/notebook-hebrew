import Foundation
import XCTest
@testable import NotebookKit

final class LinkDeletionAuditTests: XCTestCase {
    @MainActor
    func testDeletingAcrossLinkMarkersTakesTheWholeInlineObject() async {
        let prefix = "[first](one) "
        let link = "[ab](two)"
        for object in ["[[Note]]", "![pic](a.png)", "![[Note]]"] {
            for forward in [false, true] {
                let editor = EditorController()
                let text = prefix + (forward ? link + object : object + link)
                editor.load(text: text, folder: nil, title: "", meta: "")
                let before = prefix + (forward ? "[ab" : object + "[")
                editor.setSelection(NSRange(location: before.utf16.count, length: 0))
                XCTAssertTrue(forward ? editor.deleteForward() : editor.deleteBackward())
                XCTAssertEqual(editor.text, prefix + link)
                XCTAssertEqual(editor.selection.location, prefix.utf16.count + (forward ? 3 : 0))
            }
        }
    }

    @MainActor
    func testDeletingEscapedPunctuationKeepsTheLinkParseable() async {
        for (text, before, forward, expected) in [
            (#"[x\]](one)"#, #"[x\]](one)"#, false, "[x](one)"),
            (#"[x\\](one)[ab](two)"#, #"[x\\](one)["#, false, "[x](one)[ab](two)"),
            (#"[ab](two)[\[y](one)"#, "[ab", true, "[ab](two)[y](one)")
        ] {
            let editor = EditorController()
            editor.load(text: text, folder: nil, title: "", meta: "")
            editor.setSelection(NSRange(location: before.utf16.count, length: 0))
            XCTAssertTrue(forward ? editor.deleteForward() : editor.deleteBackward())
            XCTAssertEqual(editor.text, expected)
        }
    }

    @MainActor
    func testDeleteBetweenAdjacentLinksLeavesBothAddressesAlone() async {
        for forward in [false, true] {
            let editor = EditorController()
            editor.load(text: "[a🐱](one)[שָׁb](two)", folder: nil, title: "", meta: "")
            let before = forward ? "[a🐱" : "[a🐱](one)["
            editor.setSelection(NSRange(location: before.utf16.count, length: 0))
            XCTAssertTrue(forward ? editor.deleteForward() : editor.deleteBackward())
            XCTAssertEqual(editor.text, forward ? "[a🐱](one)[b](two)" : "[a](one)[שָׁb](two)")
        }
    }

    @MainActor
    func testDeleteAtLinkBoundariesTakesOneWholeCharacter() async {
        for prefix in ["", "[first](one) א "] {
            for letter in ["שָׁ", "🐱", "👩🏽‍💻", "x"] {
                let link = "[ab](two)"
                let cases = [
                    ("[ab\(letter)](two)", "[ab\(letter)](two)", false, 3),
                    (letter + link, letter + "[", false, 0),
                    (link + letter, "[ab", true, 3)
                ]
                for (source, beforeCaret, forward, caret) in cases {
                    let editor = EditorController()
                    editor.load(text: prefix + source, folder: nil, title: "", meta: "")
                    editor.setSelection(NSRange(location: (prefix + beforeCaret).utf16.count, length: 0))
                    XCTAssertTrue(forward ? editor.deleteForward() : editor.deleteBackward())
                    XCTAssertEqual(editor.text, prefix + link)
                    XCTAssertEqual(editor.selection, NSRange(location: prefix.utf16.count + caret, length: 0))
                }
            }
        }
    }
}
