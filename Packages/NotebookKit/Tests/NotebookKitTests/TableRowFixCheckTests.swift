#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Measurement only, never merged: the corrected order with the delay made on purpose.
@MainActor
final class TableRowFixCheckTests: XCTestCase {
    func testCaretFirstBeforeFocusIsNoticed() {
        for caretFirst in [false, true] {
            var right = 0
            for _ in 1...50 {
                let h = EditorHarness("| A | B |\n| --- | --- |\n| one | two |")
                defer { try? FileManager.default.removeItem(at: h.folder) }
                h.window.makeFirstResponder(nil)
                h.settle(0.1)
                h.window.makeFirstResponder(h.textView)
                // No turn of the run loop from here to the selection: the focus callback is still waiting.
                if caretFirst { h.textView.setSelectedRange(NSRange(location: h.range(of: "one").location, length: 0)) }
                h.textView.setSelectedRange(h.range(of: "| one | two |"))
                h.type("*")
                if h.text == "| A | B |\n| --- | --- |\n| * |  |" { right += 1 }
            }
            print("FIXCHECK caretFirst=\(caretFirst) right=\(right) of 50")
        }
    }
}
#endif
