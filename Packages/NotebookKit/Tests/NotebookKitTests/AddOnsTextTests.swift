#if os(macOS)
import XCTest
@testable import NotebookKit

/// Add-Ons on selected text: what reaches the add-on is the words selected as they read, no more of the note.
@MainActor
final class AddOnsTextTests: XCTestCase {
    private func text(_ selected: String, in note: String) -> String? {
        let harness = EditorHarness(note)
        let range = (harness.editor.storage.string as NSString).range(of: selected)
        XCTAssertNotEqual(range.location, NSNotFound, selected)
        return harness.editor.readableText(in: range)
    }

    func testOnlyTheWordsSelectedAreGiven() {
        XCTAssertEqual(text("beta", in: "alpha beta gamma"), "beta")
        XCTAssertEqual(text("שלום", in: "אמר שלום לכולם"), "שלום")
    }

    func testMarkdownIsLeftOut() {
        XCTAssertEqual(text("a **bold** word", in: "Here is a **bold** word."), "a bold word")
        XCTAssertEqual(text("## Plan\n\n- one\n- two", in: "## Plan\n\n- one\n- two\n\nend"), "Plan\n\none\ntwo")
    }

    func testASelectionThatEndsInsideALineStopsThere() {
        XCTAssertEqual(text("one two\nthree", in: "zero one two\nthree four"), "one two\nthree")
    }

    func testCodeStaysAsWritten() {
        XCTAssertEqual(text("  let a  = 1", in: "```\n  let a  = 1\n```"), "let a  = 1")
        XCTAssertEqual(text("```\nlet a  = 1\n```", in: "```\nlet a  = 1\n```\nend"), "let a  = 1")
    }

    func testNothingSelectedGivesNoText() {
        let harness = EditorHarness("alpha")
        XCTAssertNil(harness.editor.readableText(in: NSRange(location: 2, length: 0)))
        XCTAssertNil(harness.editor.readableText(in: NSRange(location: 0, length: 99)))
        XCTAssertNil(EditorHarness("a  b").editor.readableText(in: NSRange(location: 1, length: 2)))
    }

    func testTheWindowsAddOnsGetTheText() {
        final class Asked { var texts: [String?] = [] }
        let asked = Asked()
        let workspace = Workspace.shared
        let scope = NotebookWorkspacePresentationScope()
        let plain = NotebookWorkspaceExtension(title: "Mini Apps", systemImage: "square.grid.2x2",
            onScopedInvoke: { _, _, _ in }) { content, _, _ in content }
        let opening = plain.openingText { text, _, _ in asked.texts.append(text) }
        // Not the action's alone, and not before the root is in the editor's window.
        XCTAssertFalse(plain.scoped(to: scope).opensText(in: workspace))
        XCTAssertFalse(opening.scoped(to: scope).opensText(in: workspace))
        opening.scoped(to: scope).openText("words", in: workspace)
        XCTAssertEqual(asked.texts.count, 0)
    }
}
#endif
