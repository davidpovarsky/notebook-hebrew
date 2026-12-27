#if os(macOS)
import AppKit
#else
import UIKit
#endif
import CoreText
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
    func testH1Baseline() async throws {
        for language in ["he", "en"] {
            for size in [100, 200, 400] {
                try await measureNote(language: language, lines: size, passes: 1, h1: "base")
            }
        }
    }

    func testH1Threshold() async throws {
        for language in ["en", "he"] {
            for size in [1540, 1700] {
                try await measureNote(language: language, lines: size, passes: 1, h1: "base")
            }
            try await measureNote(language: language, lines: 200, passes: 1, h1: "partial")
        }
    }

    func testH1Factors() async throws {
        for variant in ["natural", "ltr", "right", "font", "plain", "noProtect", "noFlush", "noStyle"] {
            try await measureNote(language: "he", lines: 200, passes: 1, h1: variant)
        }
        try await measureNote(language: "en", lines: 200, passes: 1, h1: "rtl")
    }

    func testH1Attributes() async throws {
        for language in ["en", "he"] {
            for variant in ["sameStyle", "equalStyle", "sameEmbedding", "equalEmbedding", "tailBase", "tailEmbedding", "tailSpacing", "tailFont"] {
                try await measureNote(language: language, lines: 200, passes: 1, h1: variant)
            }
        }
    }

    #if os(macOS)
    private typealias Face = NSFont
    #else
    private typealias Face = UIFont
    #endif

    private func configureH1(_ variant: String, _ editor: EditorController) throws -> H1Probe {
        let p = H1Probe(variant)
        editor.layoutManager.h1 = p
        if variant == "font" {
            let letters = Array("אבגדהוזחטיךכלםמןנסעףפץצקרשתAa0.".utf16)
            func covers(_ face: Face) -> Bool {
                var glyphs = [CGGlyph](repeating: 0, count: letters.count)
                return CTFontGetGlyphsForCharacters(face as CTFont, letters, &glyphs, letters.count)
            }
            let name = try XCTUnwrap(["Arial", "ArialHebrew", "TimesNewRomanPSMT", "Helvetica"].first { name in
                guard let face = Face(name: name, size: 16) else { return false }
                return covers(face)
            }, "No verified Hebrew face")
            print("H1 font=\(name) body=\(EditorStyle.body.fontName) bodyCovers=\(covers(EditorStyle.body))")
            p.transform = { storage, r in
                var runs: [(NSRange, CGFloat)] = []
                storage.enumerateAttribute(.font, in: r) { value, range, _ in
                    if let face = value as? Face { runs.append((range, face.pointSize)) }
                }
                for (range, size) in runs { storage.addAttribute(.font, value: Face(name: name, size: size)!, range: range) }
            }
        }
        if variant.hasPrefix("tail") || variant.hasPrefix("equal") || variant.hasPrefix("same") {
            p.inject = { [weak editor, weak p] storage in
                guard let editor, let p else { return }
                let line = editor.document.lines[180]
                var r = line.fullRange
                let style = (storage.attribute(.paragraphStyle, at: r.location, effectiveRange: nil)
                             as! NSParagraphStyle).mutableCopy() as! NSMutableParagraphStyle
                var key = NSAttributedString.Key.paragraphStyle
                var value: Any = style
                switch variant {
                case "sameStyle": value = storage.attribute(key, at: r.location, effectiveRange: nil)!
                case "tailBase":
                    style.baseWritingDirection = style.baseWritingDirection == .rightToLeft ? .leftToRight : .rightToLeft
                case "tailSpacing": style.paragraphSpacing += 1
                case "tailFont":
                    key = .font
                    let face = storage.attribute(key, at: r.location, effectiveRange: nil) as! Face
                    value = Face.systemFont(ofSize: face.pointSize + 2)
                case "tailEmbedding":
                    key = .writingDirection
                    r = line.range
                    value = [NSWritingDirection.leftToRight.rawValue | NSWritingDirectionFormatType.embedding.rawValue]
                case "sameEmbedding", "equalEmbedding":
                    key = .writingDirection
                    let search = editor.document.lines[184].range
                    var run = NSRange()
                    guard let old = storage.attribute(key, at: search.location, effectiveRange: &run) as? NSArray
                    else { return XCTFail("Expected protected bold marker") }
                    r = NSIntersectionRange(run, search)
                    if variant == "sameEmbedding" { value = old } else { value = old.mutableCopy() }
                default: break // equalStyle writes a fresh, equal copy.
                }
                p.add("injected", r)
                storage.addAttribute(key, value: value, range: r)
            }
        }
        return p
    }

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

    private func h1Key(_ p: H1Probe, editor: EditorController, key: String, tag: String) {
        let lm = editor.layoutManager, storage = editor.storage
        let offset = editor.selection.location
        XCTAssertEqual(lm.allowsNonContiguousLayout, storage.length > 20_000 || p.variant == "partial")
        let before = suffix(storage, from: offset)
        let viewport = H1Probe(p.variant)
        viewport.origin = "view"
        p.reset(storage.length + 1)
        viewport.reset(storage.length + 1)
        lm.h1 = p
        p.active = true
        let inputMS = milliseconds {
            #if os(macOS)
            editor.textView.insertText(key, replacementRange: editor.selection)
            #else
            editor.textView.insertText(key)
            #endif
        }
        p.active = false
        lm.h1 = viewport
        viewport.active = true
        let layoutMS = milliseconds { self.layoutViewport(editor) }
        viewport.active = false
        lm.h1 = p
        XCTAssertEqual(lm.allowsNonContiguousLayout, storage.length > 20_000 || p.variant == "partial")
        let start = offset + 1
        guard storage.length >= start, editor.selection == NSRange(location: start, length: 0),
              storage.mutableString.substring(with: NSRange(location: offset, length: 1)) == key else {
            return XCTFail("Wrong insertion or selection \(tag)")
        }
        if p.inject != nil { XCTAssertTrue(p.events.keys.contains { $0.hasSuffix(".injected") }) }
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
        print("H1 \(tag) calls=\(calls) glyphs=\(total) uniqueG=\(unique) fragments=\(sets) " +
              "tailVisits=\(tail.reduce(0, +)) tailAnchors=\(coverage) peak=\(visits.max() ?? 0) edit=\(offset)+1 lineEnd=\(end) partial=\(lm.allowsNonContiguousLayout) " +
              "base=\(style.baseWritingDirection.rawValue) align=\(style.alignment.rawValue) face=\(face?.fontName ?? "-") \(diff)")
        print("H1 \(tag) input_ms=\(format(inputMS)) \(p.summary())")
        print("H1 \(tag) viewport_ms=\(format(layoutMS)) \(viewport.summary())")
        assertCaretVisible(editor, at: tag)
    }
    #endif

    private func measureNote(language: String, lines: Int, passes: Int, h1: String? = nil) async throws {
        var source = note(hebrew: language == "he", lines: lines)
        #if DEBUG
        if h1 == "plain" {
            source = String(source.map { $0.isWhitespace || ($0 >= "א" && $0 <= "ת") ? $0 : "א" })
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
        let probe = try h1.map { try configureH1($0, editor) }
        defer { editor.layoutManager.h1 = nil }
        #endif
        editor.load(text: source, folder: nil, title: "Trip", meta: "")
        editor.makeTextFirstResponder()
        guard try await ready(editor, source: source, lines: lines) else { return }
        let label = "platform=\(platform) lang=\(language) lines=\(lines) utf16=\(editor.storage.length) " +
            "width=\(editor.visibleRect.width) height=\(editor.visibleRect.height) topInset=\(editor.topInset) bottomInset=\(editor.bottomInset)"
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
                for (position, offset) in positions {
                    if position != "start", p.variant != "base" || lines != 200 { continue }
                    let caret = NSRange(location: offset, length: 0)
                    editor.setSelection(caret)
                    editor.layoutManager.ensureLayout(for: editor.container)
                    editor.scrollCaretIntoView()
                    layoutViewport(editor)
                    XCTAssertEqual(editor.selection, caret)
                    assertCaretVisible(editor, at: position)
                    let key = language == "he" ? "ט" : "t"
                    let count = lines == 200 && p.variant == "base" ? 2 : 1
                    for number in 1...count {
                        let tag = "\(label) variant=\(p.variant) pos=\(position) key=\(number)"
                        h1Key(p, editor: editor, key: key, tag: tag)
                    }
                    guard editor.replace(NSRange(location: offset, length: count), with: "", select: caret),
                          editor.text == source else { return XCTFail("H1 restore failed") }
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
        if let p = editor.layoutManager.h1, p.active { p.origin = "ensure" }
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
