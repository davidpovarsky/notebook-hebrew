#if DEBUG
#if os(macOS)
import AppKit
#else
import UIKit
#endif
import XCTest
@testable import NotebookKit

@MainActor
final class PlainParagraphGlyphTests: XCTestCase {
    private let table = "| Key | Does |\n|---|---|\n| Up | Moves |"

    private func at(_ index: Int) -> NSRange { NSRange(location: index, length: 0) }

    private func withEditor(_ text: String, syntax: NoteSyntax = .markdown,
                            _ body: @MainActor (EditorController) throws -> Void) async throws {
        #if os(macOS)
        _ = NSApplication.shared
        #endif
        let settings = NotebookSettings.shared
        let previous = settings.editsTablesAsMarkdown
        settings.editsTablesAsMarkdown = true
        defer { settings.editsTablesAsMarkdown = previous }
        #if os(macOS)
        let harness = EditorHarness(text, height: 650, syntax: syntax)
        let e = harness.editor
        defer { withExtendedLifetime(harness) {} }
        #else
        @MainActor func foreground() -> UIWindowScene? {
            UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
                .first { $0.activationState == .foregroundActive }
        }
        let sceneDeadline = ContinuousClock.now.advanced(by: .seconds(10))
        while foreground() == nil && ContinuousClock.now < sceneDeadline { try await Task.sleep(for: .milliseconds(20)) }
        let scene = try XCTUnwrap(foreground())
        let oldWindow = scene.keyWindow
        let window = UIWindow(windowScene: scene)
        let root = UIViewController()
        let e = EditorController()
        root.view = e.view
        window.rootViewController = root
        window.makeKeyAndVisible()
        defer {
            window.endEditing(true)
            window.isHidden = true
            window.rootViewController = nil
            oldWindow?.makeKeyAndVisible()
        }
        root.view.layoutIfNeeded()
        e.load(text: text, folder: nil, title: "Typing", meta: "", syntax: syntax)
        e.makeTextFirstResponder()
        #endif
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        var insets: [CGFloat] = []
        while true {
            try await Task.sleep(for: .milliseconds(20))
            viewport(e)
            let current = [e.topInset, e.bottomInset]
            if e.isFocused && e.isTypingIn && e.document.typing && !e.visibleRect.isEmpty && insets == current { break }
            guard ContinuousClock.now < deadline else { return XCTFail("Editor did not settle for typing") }
            insets = current
        }
        XCTAssertEqual(e.text, text)
        e.marksShowOverride = true
        e.skipQueuedGlyphRefresh = ProcessInfo.processInfo.environment["NOTEBOOK_SKIP_QUEUED_GLYPHS"] == "1"
        try body(e)
    }

    private func viewport(_ e: EditorController) {
        #if os(macOS)
        e.scrollView.layoutSubtreeIfNeeded()
        #else
        e.textView.layoutIfNeeded()
        #endif
        let rect = e.visibleRect.offsetBy(dx: -e.textOrigin.x, dy: -e.textOrigin.y)
        e.layoutManager.ensureLayout(forBoundingRect: rect, in: e.container)
    }

    private func settle(_ e: EditorController) {
        e.styleAnimator.complete()
        e.revealAnimator.complete()
        e.flushGlyphs()
        viewport(e)
    }

    private func warm(_ e: EditorController, _ index: Int) {
        e.setSelection(at(index))
        settle(e)
        e.layoutManager.ensureLayout(for: e.container)
        XCTAssertEqual(e.selection, at(index))
        e.lineRefreshRequests = 0
    }

    private func insert(_ text: String, in e: EditorController) {
        #if os(macOS)
        e.textView.insertText(text, replacementRange: e.selection)
        #else
        e.textView.insertText(text)
        #endif
    }

    private func backspace(_ e: EditorController) {
        #if os(macOS)
        e.textView.doCommand(by: #selector(NSResponder.deleteBackward(_:)))
        #else
        e.textView.deleteBackward()
        #endif
    }

    private struct Fragment: Equatable {
        let glyphs: NSRange
        let rect: CGRect
        let used: CGRect
    }

    private struct Layout {
        let glyphs: [CGGlyph]
        let properties: [NSLayoutManager.GlyphProperty]
        let characters: [Int]
        var fragments: [Fragment] = []
        var carets: [CGRect] = []
        var highlights: [CGRect] = []
        let selection: NSRange
    }

    private func layout(_ e: EditorController) -> Layout {
        let lm = e.layoutManager
        let count = lm.numberOfGlyphs
        let all = NSRange(location: 0, length: count)
        var ids = [CGGlyph](repeating: 0, count: count)
        var properties = [NSLayoutManager.GlyphProperty](repeating: [], count: count)
        var indices = [Int](repeating: -1, count: count)
        XCTAssertGreaterThan(count, 0)
        let read = lm.getGlyphs(in: all, glyphs: &ids, properties: &properties, characterIndexes: &indices, bidiLevels: nil)
        XCTAssertEqual(read, count)
        var result = Layout(glyphs: ids, properties: properties, characters: indices, selection: e.selection)
        lm.enumerateLineFragments(forGlyphRange: all) { rect, used, _, range, _ in
            result.fragments.append(Fragment(glyphs: range, rect: rect, used: used))
        }
        XCTAssertFalse(result.fragments.isEmpty)
        if e.selection.length > 0 {
            let selected = lm.glyphRange(forCharacterRange: e.selection, actualCharacterRange: nil)
            lm.enumerateEnclosingRects(forGlyphRange: selected, withinSelectedGlyphRange: selected, in: e.container) { rect, _ in
                result.highlights.append(rect)
            }
            XCTAssertFalse(result.highlights.isEmpty)
        }
        let view = e.textView
        for i in Set([e.selection.location, e.selection.upperBound]).sorted() {
            #if os(macOS)
            guard let window = view.window else { XCTFail("Detached editor"); break }
            let screen = view.firstRect(forCharacterRange: at(i), actualRange: nil)
            XCTAssertGreaterThan(screen.height, 0)
            let rect = view.convert(window.convertFromScreen(screen), from: nil)
            let proposed = CGRect(x: rect.minX, y: rect.minY, width: 1, height: rect.height)
            let caret = e.caretRect(proposed: proposed, at: i)
            #else
            guard let position = view.position(from: view.beginningOfDocument, offset: i) else { XCTFail("Missing caret"); break }
            let caret = view.caretRect(for: position)
            #endif
            XCTAssertGreaterThan(caret.height, 0)
            result.carets.append(caret)
        }
        return result
    }

    // Read the live glyphs first. A new editor would lose the current composition, folds and selection.
    private func compare(_ e: EditorController, _ action: String, text: String, selection: NSRange? = nil,
                         refresh: Bool? = nil, inspect: @MainActor () -> Void = {}) {
        settle(e)
        let live = layout(e)
        XCTAssertEqual(e.text, text, action)
        if let selection { XCTAssertEqual(live.selection, selection, action) }
        if let refresh { XCTAssertEqual(e.lineRefreshRequests > 0, refresh, action) }
        inspect()
        relayout(e)
        assertEqual(live, layout(e), action)
        e.lineRefreshRequests = 0
    }

    private func relayout(_ e: EditorController) {
        let all = NSRange(location: 0, length: e.storage.length)
        let lm = e.layoutManager
        lm.invalidateGlyphs(forCharacterRange: all, changeInLength: 0, actualCharacterRange: nil)
        lm.invalidateLayout(forCharacterRange: all, actualCharacterRange: nil)
        lm.ensureLayout(for: e.container)
        viewport(e)
    }

    private func assertEqual(_ live: Layout, _ full: Layout, _ action: String) {
        XCTAssertEqual(live.properties, full.properties, action)
        XCTAssertEqual(live.glyphs, full.glyphs, action)
        XCTAssertEqual(live.characters, full.characters, action)
        XCTAssertEqual(live.fragments, full.fragments, action)
        XCTAssertEqual(live.carets, full.carets, action)
        XCTAssertEqual(live.selection, full.selection, action)
        XCTAssertEqual(live.highlights, full.highlights, action)
    }

    private func separate(_ e: EditorController) {
        #if os(macOS)
        e.textView.breakUndoCoalescing()
        #else
        e.openStep = nil
        #endif
    }

    private func replay(_ e: EditorController, _ name: String, before: String, after: String,
                        refresh: Bool? = nil, inspectRedo: @MainActor () -> Void = {}) throws {
        separate(e)
        let manager = try XCTUnwrap(e.textView.undoManager)
        guard manager.canUndo, manager.groupingLevel <= 1 else { return XCTFail("Missing Undo for \(name)") }
        manager.undo()
        compare(e, name + " Undo", text: before, refresh: refresh)
        guard manager.canRedo else { return XCTFail("Missing Redo for \(name)") }
        manager.redo()
        compare(e, name + " Redo", text: after, refresh: refresh, inspect: inspectRedo)
        separate(e)
    }

    func testBackspaceReopensTableSource() async throws {
        let source = "Steps\n\n" + table
        try await withEditor(source + "\n\nmore") { e in
            self.warm(e, e.storage.length)
            let lm = e.layoutManager
            let start = ("Steps\n\n" as NSString).length
            @MainActor func control(_ i: Int) -> Bool {
                lm.propertyForGlyph(at: lm.glyphIndexForCharacter(at: i)).contains(.controlCharacter)
            }
            XCTAssertTrue(control(start + 2))
            for _ in 0..<6 { self.backspace(e) }
            self.compare(e, "Backspace", text: source, selection: self.at(source.utf16.count)) {
                XCTAssertNotNil(e.activeBlock)
                for i in start..<source.utf16.count where e.nsText.character(at: i) != 10 {
                    XCTAssertFalse(control(i), "Hidden table character at \(i)")
                }
            }
        }
    }

    func testReopenByDeletionAndRedo() async throws {
        let source = "Top\n\nאבג abc\n\nSee **bold** here\n\n- [ ] רשימה\n\nmarker\n\n" + table
        let original = source + "\n\nmore"
        try await withEditor(original) { e in
            let cell = (source as NSString).range(of: "Moves").location
            self.warm(e, cell + 1)
            XCTAssertNotNil(e.activeBlock)
            self.warm(e, e.storage.length)
            XCTAssertNil(e.activeBlock)
            let end = source.utf16.count
            let tail = NSRange(location: end, length: original.utf16.count - end)
            @MainActor func visible() {
                XCTAssertNotNil(e.activeBlock)
                let lm = e.layoutManager
                for token in ["Key", "Moves"] {
                    let i = (source as NSString).range(of: token).location
                    XCTAssertFalse(lm.propertyForGlyph(at: lm.glyphIndexForCharacter(at: i)).contains(.controlCharacter))
                }
            }
            XCTAssertTrue(e.replace(tail, with: "", select: self.at(end)))
            self.compare(e, "Reopen", text: source, selection: self.at(end), refresh: true, inspect: visible)
            try self.replay(e, "Reopen", before: original, after: source, inspectRedo: visible)
        }
    }

    func testCompleteAndBreakMarkupWithUndoAndRedo() async throws {
        let cases: [(String, String, String, String, InlineSpan.Kind?)] = [
            ("bold", "אב **", "ב", "** סוף", .strong),
            ("link", "אב [אתר", "]", "(יעד) סוף", .link(destination: "יעד")),
            ("code", "אב `", "ב", "` סוף", .code),
            ("list", "-", " ", "רשומה", nil)
        ]
        for (name, prefix, key, suffix, kind) in cases {
            let plain = prefix + suffix, marked = prefix + key + suffix
            try await withEditor(plain) { e in
                let i = prefix.utf16.count
                self.warm(e, i)
                @MainActor func checkPlain() {
                    XCTAssertEqual(e.document.lines.first?.kind, .paragraph, name)
                    XCTAssertEqual(e.document.lines.first?.spans, [], name)
                }
                checkPlain()
                // Replace exactly one character so pairing and list shortcuts cannot rewrite the example.
                let landing = self.at(name == "link" ? i : i + 1)
                XCTAssertTrue(e.replace(self.at(i), with: key, select: landing))
                self.compare(e, name, text: marked, selection: landing, refresh: true) {
                    if let kind {
                        XCTAssertTrue(e.document.lines[0].spans.contains { $0.kind == kind }, name)
                    } else {
                        XCTAssertTrue(e.document.lines[0].kind.isListItem)
                    }
                }
                try self.replay(e, name, before: plain, after: marked, refresh: true)
                XCTAssertTrue(e.replace(NSRange(location: i, length: 1), with: "", select: self.at(i)))
                self.compare(e, "Break " + name, text: plain, selection: self.at(i), refresh: true, inspect: checkPlain)
                try self.replay(e, "Break " + name, before: marked, after: plain, refresh: true)
            }
        }
    }

    func testPlainLetterUndoAndRedo() async throws {
        let source = "מילה שלום מילה"
        let typed = "מילה שלטום מילה"
        try await withEditor(source) { e in
            self.warm(e, 7)
            self.insert("ט", in: e)
            self.compare(e, "Letter", text: typed, selection: self.at(8), refresh: false)
            try self.replay(e, "Letter", before: source, after: typed)
        }
    }

    func testReturnAndBackspaceBesideListAndTable() async throws {
        let paragraph = "מילים בעברית"
        for neighbour in ["- רשומה", table] {
            for above in [true, false] {
                let text = above ? neighbour + "\n" + paragraph : paragraph + "\n" + neighbour
                let i = above ? neighbour.utf16.count + 1 : paragraph.utf16.count
                try await withEditor(text) { e in
                    self.warm(e, i)
                    #if os(macOS)
                    e.textView.doCommand(by: #selector(NSResponder.insertNewline(_:)))
                    #else
                    self.insert("\n", in: e)
                    #endif
                    let split = (text as NSString).replacingCharacters(in: self.at(i), with: "\n")
                    self.compare(e, "Return", text: split, selection: self.at(i + 1), refresh: true)
                    self.backspace(e)
                    self.compare(e, "Backspace", text: text, selection: self.at(i), refresh: true)
                }
            }
        }
    }

    func testPaste() async throws {
        for paste in ["מילה", "**מודגש**", "ראשון\n- שני\nשלישי"] {
            try await withEditor("אב סוף") { e in
                self.warm(e, 3)
                e.pasteText(paste, at: e.selection)
                self.compare(e, "Paste " + paste, text: "אב " + paste + "סוף",
                             selection: self.at(3 + paste.utf16.count), refresh: paste != "מילה")
            }
        }
    }

    func testMixedDirectionCaretAndSelection() async throws {
        let text = String(repeating: "אבג English 123 שלום ", count: 6)
        for (anchor, end, letter, source) in [(1, 94, "A", text), (94, 1, "א", "English " + text)] {
            try await withEditor(source) { e in
                self.warm(e, 0)
                self.insert(letter, in: e)
                self.settle(e)
                XCTAssertEqual(e.text, letter + source)
                XCTAssertEqual(e.selection, self.at(1))
                XCTAssertEqual(e.lineRefreshRequests, 0)
                let moves = [anchor, 12, 6, end, anchor].map(self.at) + [40, end, 12, anchor].map { focus in
                    NSRange(location: min(anchor, focus), length: abs(focus - anchor))
                }
                @MainActor func select(_ range: NSRange) -> Layout {
                    e.setSelection(range)
                    self.settle(e)
                    XCTAssertEqual(e.selection, range)
                    return self.layout(e)
                }
                let live = moves.map(select)
                e.setSelection(self.at(1))
                self.relayout(e)
                for (range, snapshot) in zip(moves, live) {
                    self.assertEqual(snapshot, select(range), "From \(anchor) to \(range)")
                }
            }
        }
    }

    func testMarkedTextCommitAndCancel() async throws {
        for cancel in [false, true] {
            try await withEditor("אב hello") { e in
                self.warm(e, 2)
                let tv = e.textView
                #if os(macOS)
                let current = self.at(NSNotFound)
                #endif
                @MainActor func mark(_ text: String) {
                    #if os(macOS)
                    tv.setMarkedText(text, selectedRange: self.at(text.utf16.count), replacementRange: current)
                    #else
                    tv.setMarkedText(text, selectedRange: self.at(text.utf16.count))
                    #endif
                }
                for part in ["ג", "דה"] {
                    mark(part)
                    XCTAssertTrue(e.hasMarkedText)
                    self.compare(e, "Compose " + part, text: "אב" + part + " hello",
                                 selection: self.at(2 + part.utf16.count), refresh: true)
                }
                #if os(macOS)
                let result = cancel ? "" : "ו"
                let changesText = true
                tv.insertText(result, replacementRange: current)
                #else
                let result = cancel ? "" : "דה"
                let changesText = cancel
                if cancel { mark("") }
                #endif
                if e.hasMarkedText { tv.unmarkText() }
                XCTAssertFalse(e.hasMarkedText)
                // UIKit's unmark alone need not change any characters.
                self.compare(e, cancel ? "Cancel" : "Commit", text: "אב" + result + " hello",
                             selection: self.at(2 + result.utf16.count), refresh: changesText ? true : nil)
            }
        }
    }

    func testTypingWithinStyledLinesStillRefreshes() async throws {
        for source in ["- משימה", "- [ ] משימה", "# משימה", "> משימה", "משימה **אב**",
                       "משימה [אב](יעד)", "משימה ![אב](a.png)", "```\nמשימה\n```", table] {
            try await withEditor(source) { e in
                let word = source == self.table ? "Moves" : "משימה"
                let i = (source as NSString).range(of: word).location + 1
                self.warm(e, i)
                self.insert("ט", in: e)
                let typed = (source as NSString).replacingCharacters(in: self.at(i), with: "ט")
                self.compare(e, source, text: typed, selection: self.at(i + 1), refresh: true)
            }
        }
        try await withEditor("שלום\nעולם", syntax: .asciidoc) { e in
            self.warm(e, 2)
            XCTAssertTrue(e.layoutManager.isSoftBreak(4))
            self.insert("ט", in: e)
            self.compare(e, "AsciiDoc", text: "שלטום\nעולם", selection: self.at(3), refresh: true)
        }
    }

    func testPlainEditWhileMarksFold() async throws {
        try await withEditor("שלום\n## Heading") { e in
            e.revealAnimator.isForced = true
            self.warm(e, 9)
            e.setSelection(self.at(4))
            e.updateReveal()
            e.revealAnimator.advance(to: 0.5)
            XCTAssertTrue(e.revealAnimator.isRunning)
            e.lineRefreshRequests = 0
            self.insert("ט", in: e)
            self.compare(e, "Folding", text: "שלוםט\n## Heading", selection: self.at(5), refresh: true)
        }
    }

    func testPlainEditWithPendingRefresh() async throws {
        try await withEditor("שלום\nעוד") { e in
            self.warm(e, 2)
            e.storage.beginEditing()
            e.storage.replaceCharacters(in: self.at(2), with: "ט")
            e.invalidateGlyphs(in: [NSRange(location: 6, length: 3)])
            e.storage.endEditing()
            self.compare(e, "Pending refresh", text: "שלטום\nעוד", refresh: true)
        }
    }

    func testInlineControlsRequireRefreshOnBothSides() async throws {
        for control in ["\r", "\u{2028}", "\u{2029}", "\u{fffc}"] {
            try await withEditor("אבגד") { e in
                self.warm(e, 2)
                XCTAssertTrue(e.replace(self.at(2), with: control, select: self.at(3)))
                self.compare(e, "Add control", text: "אב" + control + "גד", refresh: true)
                XCTAssertTrue(e.replace(NSRange(location: 2, length: 1), with: "", select: self.at(2)))
                self.compare(e, "Remove control", text: "אבגד", refresh: true)
            }
        }
    }

    func testPlainHebrewLetterLeavesFollowingParagraphsAlone() async throws {
        let row = "מילה שלום מילה"
        let source = Array(repeating: row, count: 200).joined(separator: "\n")
        try await withEditor(source) { e in
            XCTAssertEqual(e.document.lines.count, 200)
            XCTAssertLessThan(e.storage.length, 20_000)
            self.warm(e, 7)
            let lm = e.layoutManager
            XCTAssertFalse(lm.allowsNonContiguousLayout)
            var calls = 0, lastCharacter = -1, fragments = 0, glyphEnd = 0
            lm.onGenerateGlyphs = { indices in
                calls += 1
                lastCharacter = max(lastCharacter, indices.max() ?? -1)
            }
            lm.onLayoutFragment = { range in
                fragments += 1
                glyphEnd = max(glyphEnd, range.upperBound)
            }
            self.insert("ט", in: e)
            self.viewport(e)
            lm.onGenerateGlyphs = nil
            lm.onLayoutFragment = nil

            // H4 measured 12 calls and one fragment on both platforms, vs 74,812 / 1,823 calls.
            // Allow 4x for shaping variation, but no work across the first paragraph boundary.
            XCTAssertTrue((1...48).contains(calls), "Glyph callbacks: \(calls)")
            XCTAssertTrue((1...4).contains(fragments), "Fragment callbacks: \(fragments)")
            let first = e.document.lines[0].fullRange
            XCTAssertLessThan(lastCharacter, first.upperBound)
            let firstGlyphs = lm.glyphRange(forCharacterRange: first, actualCharacterRange: nil)
            XCTAssertLessThanOrEqual(glyphEnd, firstGlyphs.upperBound)
            XCTAssertEqual(e.lineRefreshRequests, 0)
            XCTAssertEqual(e.selection, self.at(8))
            XCTAssertEqual(e.text, (source as NSString).replacingCharacters(in: self.at(7), with: "ט"))
        }
    }
}
#endif
