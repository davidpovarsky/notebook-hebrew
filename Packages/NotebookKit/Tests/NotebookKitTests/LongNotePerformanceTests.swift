#if os(macOS)
import AppKit
#else
import UIKit
#endif
import Darwin
import XCTest
@testable import NotebookKit

/// NOTEBOOK_BENCH_EDITOR=1 swift test --filter LongNotePerformanceTests
/// Warm, synchronous input and viewport layout times. These do not measure when the eye sees the update.
@MainActor
final class LongNotePerformanceTests: XCTestCase {
    func testTypingAndScrolling() async throws {
        let environment = ProcessInfo.processInfo.environment
        let requested = environment["NOTEBOOK_BENCH_EDITOR"]
        guard let requested, ["1", "en", "he"].contains(requested) else {
            throw XCTSkip("Set NOTEBOOK_BENCH_EDITOR to 1, en or he")
        }
        guard let passes = Int(environment["NOTEBOOK_BENCH_PASSES"] ?? "3"), passes > 0 else {
            return XCTFail("NOTEBOOK_BENCH_PASSES must be a positive integer")
        }
        var sizes = [200, 2_000, 10_000]
        if let value = environment["NOTEBOOK_BENCH_LINES"] {
            guard let lines = Int(value), sizes.contains(lines) else {
                return XCTFail("NOTEBOOK_BENCH_LINES must be 200, 2000 or 10000")
            }
            sizes = [lines]
        }
        for language in ["en", "he"] where requested == "1" || requested == language {
            for lines in sizes {
                try await measureNote(language: language, lines: lines, passes: passes)
            }
        }
    }

    // Each section starts and ends in plain prose so the three carets use the same typing rules.
    private func note(hebrew: Bool, lines: Int) -> String {
        let prose = hebrew ? "היום נכתוב פתק על הטיול לעיר." : "Today we plan a trip to town."
        let title = hebrew ? "טיול" : "Trip"
        let item = hebrew ? "מפה" : "Map"
        let task = hebrew ? "ארזו" : "Pack"
        return (1...(lines / 20)).map { index in
            [
                prose, "", "## \(title) \(index)", "",
                "**\(title)** [\(item)](https://example.org/\(index)) `map`", "",
                "- \(item)", "- [ ] \(task)", "- [x] \(item)", "",
                "```swift", "let trip = \(index)", "```", "",
                "| \(title) | \(item) |", "| --- | --- |", "| \(index) | \(item) |", "",
                prose, prose
            ].joined(separator: "\n")
        }.joined(separator: "\n")
    }

    #if DEBUG
    private var h4Modes: [String] { ["base", "none", "prose", "same"] }

    func testH4Performance() async throws {
        let settings = NotebookSettings.shared
        let saved = settings.editsTablesAsMarkdown
        defer { settings.editsTablesAsMarkdown = saved }
        settings.editsTablesAsMarkdown = true
        for mode in h4Modes + ["one"] {
            for lang in ["he", "en"] {
                try await measureNote(language: lang, lines: 200, passes: 1, h2: mode, h4: true)
            }
            // Keep all Hebrew out of the ordinary English suffix.
            try await measureNote(language: "en", lines: 200, passes: 1, h2: mode, h4: true, rtlOnly: true)
        }
    }

    func testH4Correctness() async throws {
        try await correctness(h4Modes, h4: true)
    }

    // The vertical stroke is an insertion point, removed before loading. The forced RTL
    // checkbox has a Hebrew first strong letter even in the English control.
    private func samples(_ he: Bool, rtlOnly: Bool) -> [(String, String)] {
        let w = he ? "של¦ום" : "te¦xt", v = he ? "מילה" : "word"
        let lead = he || rtlOnly ? "א" : "a"
        return [
            ("plain", "\(v) \(w) \(v)"), ("", ""),
            ("list", "- \(v) \(w) \(v)"), ("check", "- [ ] \(v) \(w) \(v)"),
            ("rtlCheck", "- [ ] \(lead) \(w) \(v)"), ("", ""),
            ("boldIn", "\(v) **\(w)** \(v)"), ("", ""),
            ("boldOut", "\(w) **\(v)** \(v)"), ("", ""),
            ("linkIn", "\(v) [\(w)](https://a.b) \(v)"), ("", ""),
            ("linkOut", "\(w) [\(v)](https://a.b) \(v)"), ("", ""),
            ("heading", "## \(v) \(w) \(v)"), ("", ""), ("", ""),
            ("", "| \(v) | \(v) |"), ("", "| --- | --- |"), ("source", "| \(v) | \(w) |")
        ]
    }

    private func h4Keys(_ e: EditorController, _ p: H2Probe, he: Bool, rtlOnly: Bool, label: String) {
        e.marksShowOverride = true
        let original = e.text
        func settle() {
            e.styleAnimator.complete()
            e.revealAnimator.complete()
            e.flushGlyphs()
            e.layoutManager.ensureLayout(for: e.container)
            e.scrollCaretIntoView()
            layoutViewport(e)
        }
        for (position, first) in [("start", 0), ("middle", 100)] {
            for (i, row) in samples(he, rtlOnly: rtlOnly).enumerated() where !row.0.isEmpty {
                if !he, (row.0 == "rtlCheck") != rtlOnly { continue }
                let line = e.document.lines[first + i]
                let offset = line.range.location + (row.1 as NSString).range(of: "¦").location
                let caret = NSRange(location: offset, length: 0)
                let tag = "\(label) variant=\(p.variant) pos=\(position) case=\(row.0) row=\(first + i)"
                e.setSelection(caret)
                settle()
                XCTAssertEqual(e.selection, caret, tag)
                let style = e.storage.attribute(.paragraphStyle, at: offset, effectiveRange: nil) as? NSParagraphStyle
                if row.0 == "rtlCheck" || (row.0 == "check" && he) {
                    XCTAssertEqual(style?.baseWritingDirection, .rightToLeft, tag)
                }
                switch row.0 {
                case "source":
                    XCTAssertNotNil(line.block, tag)
                    XCTAssertEqual(e.activeBlock, line.block, tag)
                    XCTAssertNil(e.tableCaretRect(at: offset), tag)
                    XCTAssertFalse(e.layoutManager.isHidden(offset), tag)
                case "boldIn", "boldOut", "linkIn", "linkOut":
                    XCTAssertFalse(line.spans.isEmpty, tag)
                    XCTAssertEqual(line.spans.contains { NSLocationInRange(offset, $0.content) }, row.0.hasSuffix("In"), tag)
                case "list", "check", "rtlCheck":
                    if case .listItem(let item) = line.kind { XCTAssertEqual(item.isTask, row.0 != "list", tag) }
                    else { XCTFail(tag) }
                case "heading":
                    if case .heading = line.kind {} else { XCTFail(tag) }
                default: XCTAssertEqual(line.kind, .paragraph, tag)
                }
                p.h4Insertion = offset
                h2Key(p, editor: e, key: he ? "ט" : "t", tag: tag, h4: true)
                p.h4Insertion = nil
                guard e.storage.length == original.utf16.count + 1 else { return XCTFail(tag) }
                XCTAssertTrue(e.replace(NSRange(location: offset, length: 1), with: "", select: caret))
                settle()
                guard e.text == original else { return XCTFail(tag) }
            }
        }
    }

    private var transitions: String {
        [
            "lead", "## Fold", "trail", "",
            "אב **מודגש* סוף", "", "אב [אתר(https://a.b) סוף", "", "אב [יעד](https://b.c סוף", "",
            "אב `קוד סוף", "", "-רשומה", "", "- [ ] משימה", "",
            "אב **אמצע** סוף", "", "אב [מילה](https://a.b) סוף"
        ].joined(separator: "\n")
    }

    private var variants: [String] {
        ["base", "none", "glyph", "layout", "display", "pair", "glyphDisplay", "layoutDisplay",
         "runs", "ensureFirst", "ensureAfter", "skipPlain", "noBreak", "prose"]
    }

    func testH2Performance() async throws { try await performance(variants) }
    func testH2Correctness() async throws { try await correctness(variants) }

    // Keep the in-edit experiment in separate processes from the normal deferred flush matrix.
    func testH2InsidePerformance() async throws { try await performance(["inside"]) }
    func testH2InsideCorrectness() async throws { try await correctness(["inside"]) }

    private func performance(_ modes: [String]) async throws {
        for variant in modes {
            for language in ["he", "en"] {
                try await measureNote(language: language, lines: 200, passes: 1, h2: variant)
            }
        }
    }

    private var example: String {
        "Top\n\nאבג abc\n\nSee **bold** here\n\n- [ ] רשימה\n\n- marker\n\n| Key | Does |\n|---|---|\n| Up | Moves |\n\nmore"
    }

    private func correctness(_ modes: [String], h4: Bool = false) async throws {
        let settings = NotebookSettings.shared
        let saved = settings.editsTablesAsMarkdown
        defer { settings.editsTablesAsMarkdown = saved }
        for variant in modes {
            settings.editsTablesAsMarkdown = true
            let n = example.components(separatedBy: "\n").count
            try await measureNote(language: "check", lines: n, passes: 1, h2: variant, h4: h4)
            if h4 {
                settings.editsTablesAsMarkdown = true
                try await measureNote(language: "transitions", lines: transitions.components(separatedBy: "\n").count,
                                      passes: 1, h2: variant, h4: true)
            }
        }
    }

    private struct Fragment: Equatable {
        let range: NSRange
        let rect: CGRect
        let used: CGRect
    }

    private struct State {
        var glyphs = [CGGlyph]()
        var properties = [NSLayoutManager.GlyphProperty]()
        var chars = [Int]()
        var fragments = [Fragment]()
        var holes = 0
        var caret = CGRect.null
        var selection = NSRange()
    }

    private func snapshot(_ e: EditorController) -> State {
        var s = State()
        let lm = e.layoutManager
        s.selection = e.selection
        let n = lm.numberOfGlyphs
        var i = 0
        while i < n {
            var r = NSRange()
            let rect = lm.lineFragmentRect(forGlyphAt: i, effectiveRange: &r, withoutAdditionalLayout: true)
            if rect.isEmpty || r.length == 0 || r.location == NSNotFound || r.upperBound <= i {
                s.holes += 1
                i += 1
                continue
            }
            let used = lm.lineFragmentUsedRect(forGlyphAt: i, effectiveRange: nil, withoutAdditionalLayout: true)
            s.fragments.append(Fragment(range: r, rect: rect, used: used))
            i = r.upperBound
        }
        if n > 0 {
            var ids = [CGGlyph](repeating: 0, count: n)
            var props = [NSLayoutManager.GlyphProperty](repeating: [], count: n)
            var chars = [Int](repeating: -1, count: n)
            let read = lm.getGlyphs(in: NSRange(location: 0, length: n), glyphs: &ids, properties: &props,
                                    characterIndexes: &chars, bidiLevels: nil)
            XCTAssertEqual(read, n)
            s.glyphs = ids
            s.properties = props
            s.chars = chars
        }
        // Query the native caret last, since the native view can request additional layout.
        #if os(macOS)
        if let window = e.textView.window {
            let screen = e.textView.firstRect(forCharacterRange: s.selection, actualRange: nil)
            let view = e.textView.convert(window.convertFromScreen(screen), from: nil)
            if view.height > 0 {
                s.caret = e.caretRect(proposed: CGRect(x: view.minX, y: view.minY, width: 1, height: view.height))
            }
        }
        #else
        if let pos = e.textView.position(from: e.textView.beginningOfDocument, offset: s.selection.location) {
            s.caret = e.textView.caretRect(for: pos)
        }
        #endif
        return s
    }

    private func differences<T: Equatable>(_ a: [T], _ b: [T]) -> Int {
        abs(a.count - b.count) + zip(a, b).filter { $0.0 != $0.1 }.count
    }

    private func checkActions(_ e: EditorController, _ p: H2Probe, platform: String, h4: Bool, extra: Bool) {
        let lm = e.layoutManager
        e.marksShowOverride = true
        func find(_ text: String) -> NSRange { e.storage.mutableString.range(of: text) }
        func at(_ i: Int) -> NSRange { NSRange(location: i, length: 0) }
        func settle() {
            e.styleAnimator.complete()
            e.revealAnimator.complete()
            e.flushGlyphs()
            layoutViewport(e)
        }
        func warm(_ i: Int) {
            e.setSelection(at(i))
            settle()
            lm.ensureLayout(for: e.container)
            XCTAssertEqual(e.selection, at(i))
        }
        func control(_ i: Int) -> Bool {
            lm.propertyForGlyph(at: lm.glyphIndexForCharacter(at: i)).contains(.controlCharacter)
        }
        func rtl(_ i: Int) -> Bool {
            (e.storage.attribute(.paragraphStyle, at: i, effectiveRange: nil) as? NSParagraphStyle)?.baseWritingDirection == .rightToLeft
        }
        var failures = 0
        let suite = h4 ? "H4" : "H2"
        func begin(_ capacity: Int) {
            p.reset(capacity + 1)
            p.active = true
        }
        func inspect(_ name: String, text: String, target: NSRange, expected: () -> Bool) {
            settle()
            p.active = false
            // Freeze the incremental result before any semantic queries or reference invalidation.
            let a = snapshot(e)
            let semantic = expected() && e.text == text && a.selection == target
            let all = NSRange(location: 0, length: e.storage.length)
            lm.invalidateGlyphs(forCharacterRange: all, changeInLength: 0, actualCharacterRange: nil)
            lm.invalidateLayout(forCharacterRange: all, actualCharacterRange: nil)
            lm.ensureLayout(for: e.container)
            layoutViewport(e)
            let b = snapshot(e)
            let props = differences(a.properties, b.properties)
            let ids = differences(a.glyphs, b.glyphs)
            let mapping = differences(a.chars, b.chars)
            let lines = differences(a.fragments, b.fragments)
            let valid = !a.caret.isNull && !b.caret.isNull && a.caret.height > 0 && b.caret.height > 0
            let caret = valid && a.caret == b.caret ? 0 : 1
            let selection = a.selection == b.selection && b.selection == target ? 0 : 1
            let behavior = semantic && expected() ? 0 : 1
            let count = props + ids + mapping + lines + caret + selection + behavior
            failures += count
            print("\(suite)CHECK platform=\(platform) variant=\(p.variant) action=\(name) mismatch=\(count) " +
                  "props=\(props) ids=\(ids) map=\(mapping) fragments=\(lines) holes=\(a.holes)/\(b.holes) " +
                  "caret=\(caret) selection=\(selection) semantic=\(behavior) calls=\(p.generated.calls) " +
                  "before=\(a.caret) full=\(b.caret) \(p.summary())")
        }

        func separate() {
            #if os(macOS)
            e.textView.breakUndoCoalescing()
            #else
            e.openStep = nil
            #endif
        }

        // The host owns this window and its undo stack. Replay actual registered changes,
        // including the table transition. A selection move has no separate undo step.
        func replay(_ name: String, before: String, after: String) {
            guard h4, before != after else { return }
            separate()
            guard let manager = e.textView.undoManager, manager.canUndo, manager.groupingLevel <= 1 else {
                failures += 1
                print("H4CHECK platform=\(platform) variant=\(p.variant) action=\(name).undo mismatch=1 missingUndo=1")
                return
            }
            let size = max(before.utf16.count, after.utf16.count)
            begin(size)
            manager.undo()
            inspect(name + ".undo", text: before, target: e.selection) { true }
            guard manager.canRedo else {
                failures += 1
                print("H4CHECK platform=\(platform) variant=\(p.variant) action=\(name).redo mismatch=1 missingRedo=1")
                return
            }
            begin(size)
            manager.redo()
            inspect(name + ".redo", text: after, target: e.selection) { true }
            separate()
        }

        func check(_ name: String, _ r: NSRange, _ replacement: String? = nil, landing: Int? = nil, expected: () -> Bool) {
            let before = e.text
            let target = at(landing ?? (r.location + (replacement?.utf16.count ?? 0)))
            let text = replacement.map { e.storage.mutableString.replacingCharacters(in: r, with: $0) } ?? before
            if h4, replacement != nil { separate() }
            p.prepare(e.storage, replacing: r, by: replacement?.utf16.count ?? 0)
            begin(max(text.utf16.count, e.storage.length))
            if let replacement {
                XCTAssertTrue(e.replace(r, with: replacement, select: target))
            } else {
                e.setSelection(target)
            }
            inspect(name, text: text, target: target, expected: expected)
            replay(name, before: before, after: text)
        }

        if extra {
            let tv = e.textView
            func insert(_ text: String) {
                #if os(macOS)
                tv.insertText(text, replacementRange: e.selection)
                #else
                tv.insertText(text)
                #endif
            }
            func step(_ direction: Int) {
                #if os(macOS)
                if direction > 0 { tv.moveForward(nil) } else { tv.moveBackward(nil) }
                #else
                // One logical keyboard step via UITextInput, with the editor's selection delegate.
                guard let from = tv.selectedTextRange?.start,
                      let to = tv.position(from: from, offset: direction),
                      let range = tv.textRange(from: to, to: to) else { return XCTFail("No adjacent position") }
                tv.selectedTextRange = range
                #endif
                e.updateReveal()
            }

            let start = find("## Fold").location
            warm(start - 1)
            begin(e.storage.length)
            step(1)
            inspect("keyboardEnter", text: transitions, target: at(start)) { !control(start) }
            begin(e.storage.length)
            step(-1)
            inspect("keyboardLeave", text: transitions, target: at(start - 1)) { control(start) }

            e.revealAnimator.isForced = true
            warm(start + 4)
            separate()
            begin(e.storage.length + 1)
            e.setSelection(at(start - 1))
            e.updateReveal()
            e.revealAnimator.advance(to: 0.5)
            let folding = e.revealAnimator.isConcealing(start)
            insert("t")
            let folded = transitions.replacingOccurrences(of: "lead", with: "leadt")
            inspect("typeFolding", text: folded, target: at(start)) { folding && control(start + 1) }
            replay("typeFolding", before: transitions, after: folded)

            warm(0)
            separate()
            begin(e.storage.length + 1)
            let body = start + 1 + 3
            e.setSelection(at(body))
            e.updateReveal()
            e.revealAnimator.advance(to: 0.5)
            let unfolding = e.revealAnimator.isRunning && !e.revealAnimator.isConcealing(start + 1)
            insert("t")
            let opened = folded.replacingOccurrences(of: "## Fold", with: "## tFold")
            inspect("typeUnfolding", text: opened, target: at(body + 1)) { unfolding && !control(start + 1) }
            replay("typeUnfolding", before: folded, after: opened)
            e.revealAnimator.isForced = nil

            // Insert exactly the last delimiter and take it out again, without auto-pairing.
            func pair(_ name: String, _ token: String, _ mark: String, kind: InlineSpan.Kind?) {
                let found = find(token)
                guard found.location != NSNotFound else { return XCTFail(name) }
                let i = found.upperBound
                func present() -> Bool {
                    guard let line = e.document.line(containing: i) else { return false }
                    if let kind { return line.spans.contains { $0.kind == kind } }
                    if case .listItem = line.kind { return true }
                    return false
                }
                warm(i)
                XCTAssertFalse(present(), name)
                check(name + ".complete", at(i), mark, landing: name == "link" ? i : i + 1) { present() }
                guard i < e.storage.length, e.storage.mutableString.substring(with: NSRange(location: i, length: 1)) == mark
                else { return XCTFail("Replay lost delimiter " + name) }
                check(name + ".break", NSRange(location: i, length: 1), "") { !present() }
            }
            pair("bold", "**מודגש*", "*", kind: .strong)
            pair("link", "[אתר", "]", kind: .link(destination: "https://a.b"))
            pair("destination", "[יעד](https://b.c", ")", kind: .link(destination: "https://b.c"))
            pair("code", "אב `קוד", "`", kind: .code)
            pair("list", "\n-", " ", kind: nil)

            // Exercise unchanged controls too. A fallback-only candidate could pass every transition.
            for (name, word) in [("boldBody", "אמצע"), ("linkBody", "מילה"), ("checkBody", "משימה"),
                                 ("headingBody", "Fold"), ("outside", "סוף")] {
                let found = find(word)
                guard found.location != NSNotFound else { return XCTFail(name) }
                let i = found.location + 2
                warm(i)
                check(name, at(i), "ט") { true }
            }
            let box = find("[ ]")
            guard box.location != NSNotFound else { return XCTFail("No checkbox") }
            let tick = NSRange(location: box.location + 1, length: 1)
            let unchecked = e.text, checked = e.storage.mutableString.replacingCharacters(in: tick, with: "x")
            warm(box.upperBound + 1)
            separate()
            #if os(iOS)
            e.setSelection(tick)
            XCTAssertEqual(e.selection, tick)
            #endif
            begin(e.storage.length)
            #if os(macOS)
            tv.insertText("x", replacementRange: tick)
            #else
            insert("x")
            #endif
            inspect("tick", text: checked, target: e.selection) {
                guard let line = e.document.line(containing: tick.location), case .listItem(let item) = line.kind else { return false }
                return item.checked && control(box.location)
            }
            replay("tick", before: unchecked, after: checked)

            func marked() -> Bool {
                #if os(macOS)
                return tv.hasMarkedText()
                #else
                return tv.markedTextRange != nil
                #endif
            }
            func mark(_ s: String) {
                #if os(macOS)
                tv.setMarkedText(s, selectedRange: at(s.utf16.count), replacementRange: NSRange(location: NSNotFound, length: 0))
                #else
                tv.setMarkedText(s, selectedRange: at(s.utf16.count))
                #endif
            }
            for cancel in [false, true] {
                let name = cancel ? "imeCancel" : "imeCommit"
                let span = find("**אמ")
                guard span.location != NSNotFound else { return XCTFail(name) }
                let i = span.upperBound
                warm(i)
                separate()
                let original = e.text
                func composed(_ s: String) -> String { (original as NSString).replacingCharacters(in: at(i), with: s) }
                for (n, s) in ["א", "אב", "גדל"].enumerated() {
                    begin(e.storage.length + 4)
                    mark(s)
                    inspect(name + ".mark\(n)", text: composed(s), target: at(i + s.utf16.count)) { marked() }
                }
                let result = cancel ? "" : "גדל"
                begin(e.storage.length + 4)
                #if os(macOS)
                tv.insertText(result, replacementRange: NSRange(location: NSNotFound, length: 0))
                #else
                if cancel { mark("") }
                #endif
                if marked() { tv.unmarkText() }
                inspect(name, text: composed(result), target: at(i + result.utf16.count)) { !marked() }
                if !cancel { replay(name, before: original, after: composed(result)) }
            }
            print("H4TOTAL platform=\(platform) variant=\(p.variant) group=transitions mismatch=\(failures)")
            return
        }

        let bold = find("**bold**").location
        warm(0)
        check("reveal", at(bold + 3)) { !control(bold) && !control(bold + 7) }
        check("hide", at(0)) { control(bold) && control(bold + 7) }
        let box = find("[ ]").location
        let word = find("רשימה").location
        warm(word + 1)
        check("rtlChecklist", at(word + 1), "ט") {
            rtl(word) && control(box) && lm.rect(forObjectAt: box, origin: e.textOrigin) != nil
        }
        let bullet = find("- marker").location
        warm(bullet + 2)
        XCTAssertTrue(control(bullet))
        check("deleteLastMarker", NSRange(location: bullet, length: 2), "") {
            !control(bullet) && lm.object(at: bullet) == nil
        }
        let first = find("אבג").location
        warm(first)
        XCTAssertTrue(rtl(first))
        check("firstStrongLTR", NSRange(location: first, length: 1), "A") {
            (e.storage.attribute(.paragraphStyle, at: first, effectiveRange: nil) as? NSParagraphStyle)?.baseWritingDirection == .leftToRight
        }
        check("firstStrongRTL", NSRange(location: first, length: 1), "א") { rtl(first) }
        let cell = find("Moves").location
        let header = find("Key").location
        warm(0)
        check("openSource", at(cell + 1)) { e.activeBlock != nil && !control(header) && !control(cell) }
        check("closeSource", at(e.storage.length)) { e.activeBlock == nil && control(header) && control(cell) }
        let tail = find("\n\nmore")
        check("reopenByDeletion", tail, "") { e.activeBlock != nil && !control(header) && !control(cell) }

        warm(0)
        NotebookSettings.shared.editsTablesAsMarkdown = false
        warm(0)
        check("grid", at(cell + 1)) {
            control(header) && e.tableCaretRect(at: cell + 1) != nil &&
                e.storage.attribute(.notebookSoftBreak, at: find("|\n|---").location + 1, effectiveRange: nil) != nil
        }
        check("gridEdit", at(cell + 1), "ט") { control(header) && e.tableCaretRect(at: cell + 2) != nil }
        print("\(suite)TOTAL platform=\(platform) variant=\(p.variant) mismatch=\(failures)")
    }

    #if os(macOS)
    private typealias Face = NSFont
    #else
    private typealias Face = UIFont
    #endif

    private typealias Attr = [NSAttributedString.Key: Any]
    private func suffix(_ storage: NSTextStorage, from start: Int) -> [Attr] {
        var rows = [Attr]()
        storage.enumerateAttributes(in: NSRange(location: start, length: storage.length - start)) { row, r, _ in
            rows.append(contentsOf: repeatElement(row, count: r.length))
        }
        return rows
    }

    private func attrDiff(_ before: [Attr], _ after: [Attr], start: Int, next: Int) -> String {
        XCTAssertEqual(before.count, after.count)
        return [NSAttributedString.Key.paragraphStyle, .writingDirection, .font].map { key in
            var different = 0, distant = 0, replaced = 0, base = 0
            for (i, pair) in zip(before, after).enumerated() {
                let a = pair.0[key] as? NSObject, b = pair.1[key] as? NSObject
                if a !== b {
                    if a == b { replaced += 1 }
                    else {
                        different += 1
                        if start + i >= next { distant += 1 }
                    }
                }
                if (a as? NSParagraphStyle)?.baseWritingDirection != (b as? NSParagraphStyle)?.baseWritingDirection { base += 1 }
            }
            return "\(key.rawValue)=\(different)/\(distant)/\(replaced)/\(base)"
        }.joined(separator: " ")
    }

    private func h2Key(_ p: H2Probe, editor: EditorController, key: String, tag: String, h4: Bool = false) {
        let lm = editor.layoutManager, storage = editor.storage
        let offset = editor.selection.location
        XCTAssertEqual(lm.allowsNonContiguousLayout, storage.length > 20_000)
        let before = suffix(storage, from: offset)
        let viewport = H2Probe(p.variant)
        viewport.origin = "view"
        p.prepare(storage, replacing: editor.selection, by: 1)
        viewport.oldSpecial = p.oldSpecial
        p.reset(storage.length + 1)
        viewport.reset(storage.length + 1)
        lm.h2 = p
        p.active = true
        let inputMS = milliseconds {
            #if os(macOS)
            editor.textView.insertText(key, replacementRange: editor.selection)
            #else
            editor.textView.insertText(key)
            #endif
        }
        p.active = false
        lm.h2 = viewport
        viewport.active = true
        let layoutMS = milliseconds { self.layoutViewport(editor) }
        viewport.active = false
        lm.h2 = p
        XCTAssertEqual(lm.allowsNonContiguousLayout, storage.length > 20_000)
        let start = offset + 1
        guard storage.length >= start, editor.selection == NSRange(location: start, length: 0),
              storage.mutableString.substring(with: NSRange(location: offset, length: 1)) == key else {
            return XCTFail("Wrong insertion or selection \(tag)")
        }
        let end = storage.mutableString.lineRange(for: NSRange(location: offset, length: 1)).upperBound
        let after = suffix(storage, from: start)
        let diff = attrDiff(before, after, start: start, next: end)
        let style = storage.attribute(.paragraphStyle, at: offset, effectiveRange: nil) as! NSParagraphStyle
        let face = storage.attribute(.font, at: offset, effectiveRange: nil) as? Face
        let calls = p.generated.calls + viewport.generated.calls
        let total = p.generated.sum + viewport.generated.sum
        let unique = p.generated.union.union(viewport.generated.union).count
        let visits = zip(p.hits, viewport.hits).map { $0.0 + $0.1 }
        let tail = visits.dropFirst(end)
        let coverage = tail.filter { $0 > 0 }.count
        let sets = p.fragments.calls + viewport.fragments.calls
        let suite = h4 ? "H4" : "H2"
        if h4 {
            func hit(_ event: String) -> Bool {
                [p, viewport].contains { phase in phase.events.keys.contains { $0 == event || $0.hasSuffix("." + event) } }
            }
            print("H4PATH \(tag) skipSame=\(hit("skipSame")) keepSame=\(hit("keepSame")) " +
                  "prose=\(hit("skipProse")) stableReveal=\(hit("stableReveal")) " +
                  "one=\(hit("oneUnit")) flush=\(hit("pending")) direct=\(hit("reveal.glyphReqC"))")
            if tag.contains("case=plain ") {
                if p.variant == "one" {
                    XCTAssertTrue(hit("oneUnit") && hit("pending"), tag)
                    XCTAssertEqual(p.events["flush.glyphReqC"]?.union, IndexSet(integer: offset), tag)
                    XCTAssertEqual(p.events["flush.layoutReqC"]?.union, IndexSet(integer: offset), tag)
                }
                if p.variant == "same" { XCTAssertTrue(hit("skipSame"), tag) }
            }
        }
        print("\(suite) \(tag) calls=\(calls) glyphs=\(total) uniqueG=\(unique) fragments=\(sets) " +
              "tailVisits=\(tail.reduce(0, +)) tailAnchors=\(coverage) peak=\(visits.max() ?? 0) edit=\(offset)+1 lineEnd=\(end) partial=\(lm.allowsNonContiguousLayout) " +
              "base=\(style.baseWritingDirection.rawValue) align=\(style.alignment.rawValue) face=\(face?.fontName ?? "-") \(diff)")
        print("\(suite) \(tag) input_ms=\(format(inputMS)) \(p.summary())")
        print("\(suite) \(tag) viewport_ms=\(format(layoutMS)) \(viewport.summary())")
        if !h4, p.variant == "base", key == "ט" {
            viewport.boundary(-1)
            print("H2CUTS \(tag) \(viewport.cuts.joined(separator: " "))")
        }
        if !h4, p.variant == "prose" {
            XCTAssertGreaterThan(calls, 0, tag)
            XCTAssertTrue(p.events.keys.contains { $0.hasSuffix(".skipProse") })
            XCTAssertLessThan(calls, 256, tag)
        }
        assertCaretVisible(editor, at: tag)
    }
    #endif

    private func measureNote(language: String, lines: Int, passes: Int, h2: String? = nil, h4: Bool = false, rtlOnly: Bool = false) async throws {
        var source = note(hebrew: language == "he", lines: max(lines, 20))
        #if DEBUG
        if language == "check" { source = example }
        else if language == "transitions" { source = transitions }
        else if h4 {
            let rows = samples(language == "he", rtlOnly: rtlOnly).map { $0.1.replacingOccurrences(of: "¦", with: "") }
            XCTAssertEqual(rows.count, 20)
            source = (0..<10).flatMap { _ in rows }.joined(separator: "\n")
        }
        #endif
        #if os(macOS)
        // EditorHarness.init settles for a fixed interval and warms layout before focus has necessarily settled.
        _ = NSApplication.shared
        let editor = EditorController()
        let frame = NSRect(x: 0, y: 0, width: 900, height: 650)
        let window = NSWindow(contentRect: frame, styleMask: [.titled, .resizable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.appearance = NSAppearance(named: .aqua)
        editor.scrollView.frame = frame
        window.contentView = editor.scrollView
        defer { window.orderOut(nil) }
        let pixel = 1 / window.backingScaleFactor
        let platform = "macOS"
        #else
        func activeScene() -> UIWindowScene? {
            UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
                .first { $0.activationState == .foregroundActive }
        }
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while activeScene() == nil, ContinuousClock.now < deadline { try await Task.sleep(for: .milliseconds(20)) }
        let scene = try XCTUnwrap(activeScene(), "No foreground iOS scene, state=\(UIApplication.shared.applicationState.rawValue)")
        let previous = scene.keyWindow
        let window = UIWindow(windowScene: scene)
        let editor = EditorController()
        let root = UIViewController()
        root.view = editor.view
        window.rootViewController = root
        window.makeKeyAndVisible()
        defer {
            window.endEditing(true)
            window.isHidden = true
            window.rootViewController = nil
            previous?.makeKeyAndVisible()
        }
        root.view.layoutIfNeeded()
        let pixel = 1 / max(1, window.traitCollection.displayScale)
        let platform = "iOS"
        #endif

        #if DEBUG
        let probe = h2.map { H2Probe($0) }
        editor.layoutManager.h2 = probe
        defer { editor.layoutManager.h2 = nil }
        #endif
        editor.load(text: source, folder: nil, title: "Trip", meta: "")
        editor.makeTextFirstResponder()
        guard try await ready(editor, source: source, lines: lines) else { return }
        #if DEBUG
        if let probe, language == "check" || language == "transitions" {
            checkActions(editor, probe, platform: platform, h4: h4, extra: language == "transitions")
            return
        }
        #endif
        let label = "platform=\(platform) lang=\(language) lines=\(lines) utf16=\(editor.storage.length) " +
            "width=\(editor.visibleRect.width) height=\(editor.visibleRect.height) topInset=\(editor.topInset) bottomInset=\(editor.bottomInset)"
        #if DEBUG
        if h4, let probe {
            h4Keys(editor, probe, he: language == "he", rtlOnly: rtlOnly, label: label)
            return
        }
        #endif
        let keys = String(repeating: language == "he" ? "טקסט " : "text ", count: 4)
        let middle = editor.document.lines[lines / 2].range.location
        let positions = [("start", 0), ("middle", middle), ("end", editor.storage.length)]
        var series: [String: [[Double]]] = [:]
        for pass in 0..<passes {
            // Re-establish the same selection, top and warm extent after the last burst was removed.
            editor.setSelection(NSRange(location: 0, length: 0))
            editor.layoutManager.ensureLayout(for: editor.container)
            editor.scrollToTop()
            layoutViewport(editor)
            let top = editor.scrollTop
            XCTAssertEqual(top, -editor.topInset, accuracy: pixel)
            let distance = editor.maxScrollTop - top
            guard distance > 0 else { return XCTFail("The note must scroll") }
            var scroll: [Double] = []
            for step in 1...24 {
                let target = top + distance * CGFloat(step) / 24
                let before = editor.scrollTop
                scroll.append(milliseconds {
                    editor.setScrollTop(target)
                    self.layoutViewport(editor)
                })
                XCTAssertGreaterThan(editor.scrollTop, before)
            }
            XCTAssertEqual(editor.scrollTop, editor.maxScrollTop, accuracy: pixel, "Missed bottom on pass \(pass + 1)")
            series["action=scroll kind=jump", default: []].append(scroll)

            #if DEBUG
            if let p = probe {
                for (position, offset) in positions where position != "end" {
                    let caret = NSRange(location: offset, length: 0)
                    editor.setSelection(caret)
                    editor.layoutManager.ensureLayout(for: editor.container)
                    editor.scrollCaretIntoView()
                    layoutViewport(editor)
                    XCTAssertEqual(editor.selection, caret)
                    assertCaretVisible(editor, at: position)
                    let key = language == "he" ? "ט" : "t"
                    for number in 1...2 {
                        let tag = "\(label) variant=\(p.variant) pos=\(position) key=\(number)"
                        h2Key(p, editor: editor, key: key, tag: tag)
                    }
                    guard editor.replace(NSRange(location: offset, length: 2), with: "", select: caret),
                          editor.text == source else { return XCTFail("H2 restore failed") }
                }
                return
            }
            #endif

            for index in positions.indices {
                let (position, offset) = positions[(pass + index) % positions.count]
                let caret = NSRange(location: offset, length: 0)
                editor.setSelection(caret)
                editor.scrollCaretIntoView()
                layoutViewport(editor)
                XCTAssertEqual(editor.selection, caret)
                assertCaretVisible(editor, at: position)
                var letters: [Double] = [], spaces: [Double] = []
                for character in keys {
                    let key = String(character)
                    let elapsed = milliseconds {
                        #if os(macOS)
                        editor.textView.insertText(key, replacementRange: editor.selection)
                        #else
                        editor.textView.insertText(key)
                        #endif
                        self.layoutViewport(editor)
                    }
                    if character == " " { spaces.append(elapsed) } else { letters.append(elapsed) }
                    assertCaretVisible(editor, at: position)
                }
                let inserted = NSRange(location: offset, length: keys.utf16.count)
                guard editor.selection.location == inserted.upperBound, inserted.upperBound <= editor.storage.length,
                      editor.storage.mutableString.substring(with: inserted) == keys else {
                    return XCTFail("Typing at \(position) did not insert the expected text")
                }
                series["action=type-\(position) kind=letters", default: []].append(letters)
                series["action=type-\(position) kind=spaces", default: []].append(spaces)
                if pass == passes - 1, index == positions.count - 1 {
                    measureOutline(editor, label: label, position: position)
                }
                guard editor.replace(inserted, with: "", select: caret), editor.text == source else {
                    return XCTFail("Could not restore the fixture after typing at \(position)")
                }
            }
        }
        for (condition, samples) in series.sorted(by: { $0.key < $1.key }) {
            report("\(label) \(condition)", passes: samples)
        }
    }

    private func ready(_ editor: EditorController, source: String, lines: Int) async throws -> Bool {
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        let length = source.utf16.count
        var lastInsets: [CGFloat] = []
        repeat {
            #if os(macOS)
            editor.scrollView.layoutSubtreeIfNeeded()
            #else
            editor.textView.layoutIfNeeded()
            #endif
            let bounds = editor.visibleRect
            let insets = [editor.topInset, editor.bottomInset]
            let matches = editor.document.lines.count == lines && editor.document.length == length &&
                editor.storage.length == length && editor.text == source
            if editor.isFocused, editor.isTypingIn, editor.document.typing, matches,
               !bounds.isEmpty, bounds.height > editor.topInset + editor.bottomInset,
               !editor.textView.bounds.isEmpty, insets == lastInsets { return true }
            if ContinuousClock.now >= deadline {
                XCTFail("Editor readiness timeout: focused=\(editor.isFocused) typing=\(editor.isTypingIn) " +
                        "parsedForTyping=\(editor.document.typing) matches=\(matches) lines=\(editor.document.lines.count)/\(lines) " +
                        "utf16=\(editor.document.length)/\(length) storage=\(editor.storage.length) " +
                        "viewport=\(bounds) view=\(editor.textView.bounds) insets=\(insets) previous=\(lastInsets)")
                return false
            }
            lastInsets = insets
            try await Task.sleep(for: .milliseconds(20))
        } while true
    }

    private func assertCaretVisible(_ editor: EditorController, at position: String) {
        let layout = editor.layoutManager
        let character = min(editor.selection.location, editor.storage.length - 1)
        let glyph = layout.glyphIndexForCharacter(at: character)
        // Check existing fragments only. Asking for missing layout here would warm the next key.
        let line = layout.lineFragmentUsedRect(forGlyphAt: glyph, effectiveRange: nil, withoutAdditionalLayout: true)
            .offsetBy(dx: editor.textOrigin.x, dy: editor.textOrigin.y)
        var visible = editor.visibleRect
        visible.origin.y += editor.topInset
        visible.size.height -= editor.topInset + editor.bottomInset
        XCTAssertTrue(!line.isEmpty && line.intersects(visible), "\(position) caret line \(line) outside \(visible)")
    }

    private func measureOutline(_ editor: EditorController, label: String, position: String) {
        let prefix = "PERF \(label) action=outline position=\(position)"
        guard editor.outlineUpdate != nil else {
            print("\(prefix) cpu_ms=unavailable reason=no_pending_update")
            return
        }
        // Run the actual debounced body before restoration cancels it. Exclude queue delay and other threads.
        let start = clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID)
        editor.updateOutline()
        let elapsed = clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID) - start
        XCTAssertEqual(editor.stats.characters, editor.storage.length)
        print("\(prefix) mode=direct cpu_ms=\(format(Double(elapsed) / 1_000_000))")
    }

    private func layoutViewport(_ editor: EditorController) {
        #if os(macOS)
        editor.scrollView.layoutSubtreeIfNeeded()
        #else
        editor.textView.layoutIfNeeded()
        #endif
        let origin = editor.textOrigin
        let rect = editor.visibleRect.offsetBy(dx: -origin.x, dy: -origin.y)
        #if DEBUG
        if let p = editor.layoutManager.h2, p.active { p.origin = "ensure" }
        #endif
        editor.layoutManager.ensureLayout(forBoundingRect: rect, in: editor.container)
    }

    private func milliseconds(_ work: () -> Void) -> Double {
        autoreleasepool {
            let start = DispatchTime.now().uptimeNanoseconds
            work()
            return Double(DispatchTime.now().uptimeNanoseconds - start) / 1_000_000
        }
    }

    private func format(_ ms: Double) -> String {
        String(format: "%.6f", locale: Locale(identifier: "en_US_POSIX"), ms)
    }

    private func report(_ label: String, passes: [[Double]]) {
        func median(_ sorted: [Double]) -> Double {
            (sorted[(sorted.count - 1) / 2] + sorted[sorted.count / 2]) / 2
        }
        for (index, samples) in passes.enumerated() {
            let raw = samples.map(format).joined(separator: ",")
            print("PERF \(label) pass=\(index + 1) n=\(samples.count) median_ms=\(format(median(samples.sorted()))) samples_ms=\(raw)")
        }
        let sorted = passes.flatMap { $0 }.sorted()
        let n = sorted.count
        let p95 = sorted[(95 * n + 99) / 100 - 1] // Nearest rank over individual samples, never pass percentiles.
        print("PERF \(label) pass=all n=\(n) median_ms=\(format(median(sorted))) " +
              "p95_ms=\(format(p95)) worst_ms=\(format(sorted[n - 1]))")
    }
}
