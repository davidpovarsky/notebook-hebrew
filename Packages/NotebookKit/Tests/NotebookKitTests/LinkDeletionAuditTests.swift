import Foundation
import XCTest
@testable import NotebookKit

final class LinkDeletionAuditTests: XCTestCase {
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
