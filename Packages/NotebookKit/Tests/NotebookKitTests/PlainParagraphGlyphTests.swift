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
    private var decisions: [Bool] = []
    private var drained: [NSRange] = []
    private let table = "| Key | Does |\n|---|---|\n| Up | Moves |"

    private func at(_ index: Int) -> NSRange { NSRange(location: index, length: 0) }

    private func withEditor(_ text: String, syntax: NoteSyntax = .markdown, sourceTables: Bool = true,
                            _ body: @MainActor (EditorController) async throws -> Void) async throws {
        #if os(macOS)
        _ = NSApplication.shared
        #endif
        let settings = NotebookSettings.shared
        let previous = settings.editsTablesAsMarkdown
        settings.editsTablesAsMarkdown = sourceTables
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
        e.onEditRefresh = { self.decisions.append($0) }
        e.onGlyphDrain = { self.drained.append($0) }
        defer { e.onEditRefresh = nil; e.onGlyphDrain = nil }
        try await body(e)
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
        #if os(macOS)
        // AppKit gives an empty rectangle for a caret outside the visible part of the window.
        e.textView.scrollRangeToVisible(at(index))
        #endif
        e.updateReveal()
        settle(e)
        e.layoutManager.ensureLayout(for: e.container)
        XCTAssertEqual(e.selection, at(index))
        decisions.removeAll()
        drained.removeAll()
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
        var movingEnd: CGRect?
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
                         refresh: Bool, inspect: @MainActor () -> Void = {}) {
        settle(e)
        let live = layout(e)
        XCTAssertEqual(e.text, text, action)
        if let selection { XCTAssertEqual(live.selection, selection, action) }
        XCTAssertFalse(decisions.isEmpty, "No edit decision for " + action)
        XCTAssertTrue(decisions.allSatisfy { $0 == refresh }, "Refresh for \(action): \(decisions)")
        inspect()
        relayout(e)
        assertEqual(live, layout(e), action)
        decisions.removeAll()
        drained.removeAll()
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
        XCTAssertEqual(live.movingEnd, full.movingEnd, action)
    }

    private func separate(_ e: EditorController) {
        #if os(macOS)
        e.textView.breakUndoCoalescing()
        #else
        e.openStep = nil
        #endif
    }

    private func replay(_ e: EditorController, _ name: String, before: String, after: String,
                        refresh: Bool, undoCaret: Int? = nil, redoCaret: Int? = nil, inspectRedo: @MainActor () -> Void = {}) throws {
        separate(e)
        let manager = try XCTUnwrap(e.textView.undoManager)
        guard manager.canUndo, manager.groupingLevel <= 1 else { return XCTFail("Missing Undo for \(name)") }
        manager.undo()
        compare(e, name + " Undo", text: before, selection: undoCaret.map(at), refresh: refresh)
        guard manager.canRedo else { return XCTFail("Missing Redo for \(name)") }
        manager.redo()
        compare(e, name + " Redo", text: after, selection: redoCaret.map(at), refresh: refresh, inspect: inspectRedo)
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
            for _ in 0..<5 { self.backspace(e) }
            self.decisions.removeAll()
            self.backspace(e)
            self.compare(e, "Backspace", text: source, selection: self.at(source.utf16.count), refresh: true) {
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
            try self.replay(e, "Reopen", before: original, after: source, refresh: true, inspectRedo: visible)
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
                self.warm(e, marked.utf16.count)
                XCTAssertTrue(e.replace(NSRange(location: i, length: 1), with: "", select: self.at(i)))
                self.compare(e, "Break " + name, text: plain, selection: self.at(i), refresh: true, inspect: checkPlain)
                try self.replay(e, "Break " + name, before: marked, after: plain, refresh: true)
                self.expectPlainKeys(e, at: plain.utf16.count)
            }
        }
    }

    private func expectPlainKeys(_ e: EditorController, at index: Int? = nil) {
        if let index { warm(e, index) }
        for key in ["ט", "ק"] {
            let caret = e.selection.location
            let expected = e.nsText.replacingCharacters(in: at(caret), with: key)
            insert(key, in: e)
            compare(e, "Plain after transition", text: expected, selection: at(caret + 1), refresh: false)
        }
    }

    func testRecordedMacRanges() async throws {
        // H2, 200 lines. Each second key widens from the insertion point through the LF.
        let row = "היום נכתוב פתק על הטיול לעיר."
        var rows = Array(repeating: "אבגדהוזחטיכ", count: 200)
        rows[0] = row
        rows[1] += "אב"
        rows[100] = row
        rows[199] += "אבגדהו"
        let source = rows.joined(separator: "\n")
        XCTAssertEqual(source.utf16.count, 2443)
        for (start, wholeLine) in [(0, true), (1220, true), (0, false), (1220, false)] {
            try await withEditor(source) { e in
                XCTAssertEqual(e.document.lines.count, 200)
                self.warm(e, start)
                for key in 0...1 {
                    let location = start + key
                    let before = try XCTUnwrap(e.document.line(containing: location))
                    XCTAssertEqual(before.range, NSRange(location: start, length: 29 + key))
                    let expected = e.nsText.replacingCharacters(in: self.at(location), with: "ט")
                    let processed = wholeLine ? NSRange(location: start, length: 31 + key) : NSRange(location: location, length: 31)
                    self.replayInsertion(e, at: location, processed: processed)
                    self.compare(e, "Mac \(location)+1 to \(processed)", text: expected, refresh: false)
                }
            }
        }
        try await withEditor(source) { e in
            self.warm(e, 0)
            // On the first key 31 ends after LF and 32 includes the next line's first character.
            self.replayInsertion(e, at: 0, processed: NSRange(location: 0, length: 32))
            XCTAssertEqual(e.document.lines[0].fullRange.length, 31)
            self.compare(e, "Fixing reached the following line", text: "ט" + source, refresh: true)
        }
    }

    // Supply both delegate ranges explicitly. Adding attributes in a batch would widen will as well.
    private func replayInsertion(_ e: EditorController, at location: Int, processed: NSRange, willDeltas: [Int] = [1]) {
        let storage = e.storage
        storage.delegate = nil
        storage.replaceCharacters(in: at(location), with: "ט")
        storage.delegate = e
        for delta in willDeltas {
            e.textStorage(storage, willProcessEditing: .editedCharacters, range: NSRange(location: location, length: 1), changeInLength: delta)
        }
        e.textStorage(storage, didProcessEditing: [.editedCharacters, .editedAttributes], range: processed, changeInLength: 1)
        e.updateReveal()
    }

    func testMissingRepeatedOrInconsistentCaptureRefreshes() async throws {
        try await withEditor("אב") { e in
            for deltas in [[1], [], [1, 1], [1, 1, 1], [0], [0, 1], [1]] {
                self.warm(e, 1)
                let expected = e.nsText.replacingCharacters(in: self.at(1), with: "ט")
                self.replayInsertion(e, at: 1, processed: NSRange(location: 1, length: 1), willDeltas: deltas)
                self.compare(e, "Captured deltas \(deltas)", text: expected, refresh: deltas != [1])
            }
        }
    }

    func testEqualLineCountsAndBatchedEdits() async throws {
        try await withEditor("אב\nגד") { e in
            self.warm(e, 0)
            XCTAssertTrue(e.replace(NSRange(location: 2, length: 1), with: "\n"))
            self.compare(e, "Replace LF", text: "אב\nגד", refresh: true)
            XCTAssertTrue(e.replace(NSRange(location: 1, length: 2), with: "\nב"))
            self.compare(e, "Join and split", text: "א\nבגד", refresh: true)
            // No drawing occurs between these primitives. Their aggregate is one ordinary insertion.
            self.warm(e, 3)
            e.storage.beginEditing()
            e.storage.replaceCharacters(in: self.at(3), with: "\n")
            e.storage.replaceCharacters(in: NSRange(location: 3, length: 1), with: "ט")
            e.storage.endEditing()
            self.compare(e, "Temporary split", text: "א\nבטגד", refresh: false)
            self.expectPlainKeys(e, at: 3)
        }
    }

    func testFocusedRuleStillHasStoredControls() async throws {
        XCTAssertEqual(MarkdownParser.parse("****").lines.first?.kind, .thematicBreak)
        try await withEditor("****") { e in
            self.warm(e, 0)
            XCTAssertTrue(e.document.lines[0].isPlainParagraph)
            XCTAssertNotNil(e.storage.attribute(.notebookObject, at: 0, effectiveRange: nil))
            XCTAssertNotNil(e.storage.attribute(.notebookHidden, at: 1, effectiveRange: nil))
            e.reload(text: "***x")
            self.compare(e, "Stored rule", text: "***x", refresh: true) {
                for i in 0..<3 {
                    let lm = e.layoutManager
                    XCTAssertFalse(lm.propertyForGlyph(at: lm.glyphIndexForCharacter(at: i)).contains(.controlCharacter))
                }
            }
        }
    }

    func testCleanReplacementOfWholeFocusedRuleRefreshes() async throws {
        try await withEditor("****") { e in
            self.warm(e, 0)
            let line = e.document.lines[0]
            XCTAssertTrue(line.isPlainParagraph)
            XCTAssertNotNil(e.storage.attribute(.notebookObject, at: 0, effectiveRange: nil))
            XCTAssertNotNil(e.storage.attribute(.notebookHidden, at: 1, effectiveRange: nil))
            e.storage.replaceCharacters(in: line.range, with: NSAttributedString(string: "abcd"))
            self.compare(e, "No surviving stars", text: "abcd", refresh: true) {
                XCTAssertTrue(e.document.lines[0].isPlainParagraph)
                XCTAssertNil(e.storage.attribute(.notebookObject, at: 0, effectiveRange: nil))
                XCTAssertNil(e.storage.attribute(.notebookHidden, at: 1, effectiveRange: nil))
            }
        }
    }

    func testShiftedControlLineAndUnterminatedLastLine() async throws {
        try await withEditor("אב\nג\u{2028}ד\nסוף") { e in
            self.expectPlainKeys(e, at: 1)
            XCTAssertTrue(e.document.lines[1].hasInlineControl)
            let i = e.document.lines[1].range.location
            self.warm(e, i)
            self.insert("ט", in: e)
            self.compare(e, "Shifted control", text: "אטקב\nטג\u{2028}ד\nסוף", refresh: true)
            self.expectPlainKeys(e, at: e.storage.length)
        }
    }

    func testNestedCompositionAndMultiCallbackCommit() async throws {
        try await withEditor("אב") { e in
            self.warm(e, 1)
            EditorController.withInput(e) {
                EditorController.withInput(e) {}
                self.insert("ג", in: e)
                self.insert("ד", in: e)
            }
            XCTAssertEqual(self.decisions, [true, true])
            self.compare(e, "Two callbacks", text: "אגדב", refresh: true)
            self.expectPlainKeys(e, at: 3)
        }
    }

    #if os(iOS)
    func testAttributedMarkedTextWhenAvailable() async throws {
        try await withEditor("אב") { e in
            self.warm(e, 1)
            let input: any UITextInput = e.textView
            guard let mark = input.setAttributedMarkedText else { throw XCTSkip("No attributed input setter") }
            mark(NSAttributedString(string: "ג"), self.at(1))
            XCTAssertTrue(e.hasMarkedText)
            self.compare(e, "Attributed marked text", text: "אגב", refresh: true)
            e.textView.unmarkText()
            XCTAssertFalse(e.hasMarkedText)
            self.expectPlainKeys(e, at: 2)
        }
    }
    #endif

    func testPlainLetterUndoAndRedo() async throws {
        let source = "מילה שלום מילה"
        let typed = "מילה שלטום מילה"
        try await withEditor(source) { e in
            self.warm(e, 7)
            self.insert("ט", in: e)
            self.compare(e, "Letter", text: typed, selection: self.at(8), refresh: false)
            try self.replay(e, "Letter", before: source, after: typed, refresh: false, undoCaret: 7, redoCaret: 8)
        }
    }

    func testPlainHebrewLetterWithEmojiAndNiqqud() async throws {
        let prefix = "שָׁלוֹם 🌍 ע"
        try await withEditor(prefix + "לם") { e in
            self.warm(e, prefix.utf16.count)
            self.insert("ו", in: e)
            self.compare(e, "Emoji and niqqud", text: prefix + "ולם", selection: self.at(prefix.utf16.count + 1), refresh: false)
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
                e.container.widthTracksTextView = false
                e.container.size = CGSize(width: 160, height: CGFloat.greatestFiniteMagnitude)
                self.warm(e, 0)
                self.insert(letter, in: e)
                self.settle(e)
                XCTAssertEqual(e.text, letter + source)
                XCTAssertEqual(e.selection, self.at(1))
                XCTAssertEqual(self.decisions, [false])
                let style = try XCTUnwrap(e.storage.attribute(.paragraphStyle, at: 0, effectiveRange: nil) as? NSParagraphStyle)
                XCTAssertEqual(style.baseWritingDirection, letter == "A" ? .leftToRight : .rightToLeft)
                let moves = [anchor, 40, end, 12, anchor]
                @MainActor func select(_ focus: Int) -> Layout {
                    let range = NSRange(location: min(anchor, focus), length: abs(anchor - focus))
                    #if os(macOS)
                    e.textView.setSelectedRange(range, affinity: focus < anchor ? .upstream : .downstream, stillSelecting: false)
                    #else
                    e.setSelection(range)
                    #endif
                    self.settle(e)
                    XCTAssertEqual(e.selection, range)
                    var snapshot = self.layout(e)
                    XCTAssertGreaterThan(snapshot.fragments.count, 1)
                    let movingStart = focus < anchor
                    XCTAssertEqual(movingStart ? e.selection.location : e.selection.upperBound, focus)
                    #if os(macOS)
                    snapshot.movingEnd = movingStart ? snapshot.carets.first : snapshot.carets.last
                    #else
                    if let selected = e.textView.selectedTextRange {
                        let handle = movingStart ? selected.start : selected.end
                        XCTAssertEqual(e.textView.offset(from: e.textView.beginningOfDocument, to: handle), focus)
                        snapshot.movingEnd = e.textView.caretRect(for: handle)
                    }
                    #endif
                    XCTAssertGreaterThan(snapshot.movingEnd?.height ?? 0, 0)
                    return snapshot
                }
                let live = moves.map(select)
                e.setSelection(self.at(1))
                self.relayout(e)
                for (focus, snapshot) in zip(moves, live) {
                    self.assertEqual(snapshot, select(focus), "Anchor \(anchor), moving end \(focus)")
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
                tv.insertText(cancel ? "" : "ו", replacementRange: current)
                #else
                if cancel { mark("") }
                else {
                    tv.replace(try XCTUnwrap(tv.markedTextRange), withText: "ו")
                    XCTAssertFalse(self.decisions.isEmpty, "Replacement must refresh before any separate unmark")
                    XCTAssertTrue(self.decisions.allSatisfy { $0 })
                }
                #endif
                let result = cancel ? "" : "ו"
                if e.hasMarkedText { tv.unmarkText() }
                XCTAssertFalse(e.hasMarkedText)
                self.compare(e, cancel ? "Cancel" : "Commit", text: "אב" + result + " hello",
                             selection: self.at(2 + result.utf16.count), refresh: true)
                self.expectPlainKeys(e)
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

    func testGridAndEmbeddedLinesRefresh() async throws {
        try await withEditor(table, sourceTables: false) { e in
            let i = (self.table as NSString).range(of: "Moves").location + 1
            self.warm(e, i)
            XCTAssertNotNil(e.tableFocus)
            let expected = e.nsText.replacingCharacters(in: self.at(i), with: "ט")
            XCTAssertTrue(e.replace(self.at(i), with: "ט", select: self.at(i + 1)))
            self.compare(e, "Grid", text: expected, refresh: true)
        }

        let id = UUID()
        let content = try NotebookEmbeddedContent(documentID: id, appID: "notebook", title: "שם",
                                                  fallbackSummary: "פרטים", payload: Data("{}".utf8))
        let block = try NotebookEmbeddedContentFormat.source(content, syntax: .markdown)
        let metadata = NotebookEmbeddedContentFormat.documentMetadata(id, syntax: .markdown)
        for token in ["פרטים", metadata] {
            let source = "אב\n\n" + block + "\n\n" + metadata + "\n"
            try await withEditor(source) { e in
                self.warm(e, 0)
                XCTAssertEqual(e.embeddedContentScan.blocks.count, 1)
                XCTAssertFalse(e.embeddedContentScan.metadataLines.isEmpty)
                let target = (source as NSString).range(of: token)
                let expected = e.nsText.replacingCharacters(in: target, with: "גד")
                XCTAssertTrue(e.replace(target, with: "גד", select: self.at(0)))
                self.compare(e, "Embedded source", text: expected, refresh: true)
            }
        }
    }

    func testDocumentMetadataWithoutEmbeddedBlockRefreshes() async throws {
        let metadata = NotebookEmbeddedContentFormat.documentMetadata(UUID(), syntax: .markdown)
        let source = "אב\n\n" + metadata.replacingOccurrences(of: "document:", with: "documen:")
        try await withEditor(source) { e in
            self.warm(e, 0)
            XCTAssertTrue(e.document.lines[2].isPlainParagraph)
            XCTAssertTrue(e.embeddedContentScan.metadataLines.isEmpty)
            let colon = (source as NSString).range(of: ":").location
            XCTAssertTrue(e.replace(self.at(colon), with: "t", select: self.at(0)))
            self.compare(e, "Complete metadata", text: "אב\n\n" + metadata, refresh: true) {
                XCTAssertTrue(e.document.lines[2].isPlainParagraph)
                XCTAssertTrue(e.embeddedContentScan.blocks.isEmpty)
                XCTAssertEqual(e.embeddedContentScan.metadataLines, [2])
                XCTAssertNotNil(e.storage.attribute(.notebookHidden, at: colon, effectiveRange: nil))
            }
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
            self.decisions.removeAll()
            self.drained.removeAll()
            self.insert("ט", in: e)
            XCTAssertTrue(e.revealAnimator.isConcealing(6))
            XCTAssertTrue(e.isRevealed(6))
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
            self.compare(e, "Pending refresh", text: "שלטום\nעוד", refresh: true) {
                var actual = IndexSet()
                for range in self.drained { actual.insert(integersIn: range.location..<range.upperBound) }
                XCTAssertEqual(actual, IndexSet(integersIn: 0..<9))
            }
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
                self.expectPlainKeys(e, at: 2)
            }
        }
    }

    func testPlainHebrewLetterLeavesFollowingParagraphsAlone() async throws {
        let row = "מילה שלום מילה"
        let source = Array(repeating: row, count: 200).joined(separator: "\n")
        try await withEditor(source) { e in
            XCTAssertEqual(e.document.lines.count, 200)
            XCTAssertLessThan(e.storage.length, 20_000)
            #if os(iOS)
            // Let the initial keyboard frame transition finish before warming the viewport.
            try await Task.sleep(for: .milliseconds(400))
            #endif
            self.warm(e, 7)
            let lm = e.layoutManager
            XCTAssertFalse(lm.allowsNonContiguousLayout)
            var calls = 0, lastCharacter = -1, fragments = 0, glyphEnd = 0
            defer { lm.onGenerateGlyphs = nil; lm.onLayoutFragment = nil }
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
            // Count the main-queue flush and layout it may schedule on the following turn.
            for _ in 0..<2 {
                await withCheckedContinuation { continuation in
                    DispatchQueue.main.async { continuation.resume() }
                }
                e.flushGlyphs()
                self.viewport(e)
            }
            try await Task.sleep(for: .milliseconds(40))
            self.viewport(e)
            lm.onGenerateGlyphs = nil
            lm.onLayoutFragment = nil

            XCTAssertTrue(self.drained.isEmpty, "Unexpected glyph drain: \(self.drained)")
            // H4's mixed rows measured 12 calls and one fragment, vs 74,812 / 1,823 calls.
            // Allow 4x for shaping variation, but no work across the first paragraph boundary.
            XCTAssertTrue((1...48).contains(calls), "Glyph callbacks: \(calls)")
            XCTAssertTrue((1...4).contains(fragments), "Fragment callbacks: \(fragments)")
            let first = e.document.lines[0].fullRange
            XCTAssertLessThan(lastCharacter, first.upperBound)
            let firstGlyphs = lm.glyphRange(forCharacterRange: first, actualCharacterRange: nil)
            XCTAssertLessThanOrEqual(glyphEnd, firstGlyphs.upperBound)
            XCTAssertEqual(self.decisions, [false])
            XCTAssertEqual(e.selection, self.at(8))
            XCTAssertEqual(e.text, (source as NSString).replacingCharacters(in: self.at(7), with: "ט"))
        }
    }
}
#endif
