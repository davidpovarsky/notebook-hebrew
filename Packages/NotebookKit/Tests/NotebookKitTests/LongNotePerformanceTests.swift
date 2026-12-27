#if os(macOS)
import AppKit
#else
import UIKit
#endif
import Darwin
import XCTest
@testable import NotebookKit

/// NOTEBOOK_BENCH_EDITOR=1 swift test --filter LongNotePerformanceTests
/// Warm, synchronous input or scrolling plus viewport layout, not time to display.
/// Full layout warmup, positioning, queue settling, validation (including any layout from caret
/// queries), restoration, deferred work and autorelease pool drainage are outside the clock.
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

    private func measureNote(language: String, lines: Int, passes: Int) async throws {
        let source = note(hebrew: language == "he", lines: lines)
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
        window.frame = scene.coordinateSpace.bounds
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

        editor.load(text: source, folder: nil, title: "Trip", meta: "")
        editor.makeTextFirstResponder()
        try await prepare(editor, source: source, lines: lines, pixel: pixel)
        let label = "platform=\(platform) lang=\(language) lines=\(lines) utf16=\(editor.storage.length) " +
            "width=\(editor.visibleRect.width) height=\(editor.visibleRect.height) topInset=\(editor.topInset) bottomInset=\(editor.bottomInset)"
        let keys = String(repeating: language == "he" ? "טקסט " : "text ", count: 4)
        let middle = editor.document.lines[lines / 2].range.location
        let positions = [("start", 0), ("middle", middle), ("end", editor.storage.length)]
        var series: [String: [[Double]]] = [:]
        for pass in 0..<passes {
            if pass > 0 { try await prepare(editor, source: source, lines: lines, pixel: pixel) }
            let top = editor.scrollTop
            let distance = editor.maxScrollTop - top
            try check(distance > 0, "The note must scroll")
            var scroll: [Double] = []
            for step in 1...24 {
                let target = top + distance * CGFloat(step) / 24
                let before = editor.scrollTop
                scroll.append(milliseconds {
                    editor.setScrollTop(target)
                    self.layoutViewport(editor)
                })
                try check(editor.scrollTop > before, "Scroll stalled at step \(step) on pass \(pass + 1)")
            }
            try check(abs(editor.scrollTop - editor.maxScrollTop) <= pixel, "Missed bottom on pass \(pass + 1)")
            series["action=scroll kind=jump", default: []].append(scroll)

            for index in positions.indices {
                let (position, offset) = positions[(pass + index) % positions.count]
                let caret = NSRange(location: offset, length: 0)
                try await prepare(editor, source: source, lines: lines, pixel: pixel, caret: caret)
                try checkCaretVisible(editor, at: position)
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
                    try checkCaretVisible(editor, at: position)
                }
                let inserted = NSRange(location: offset, length: keys.utf16.count)
                guard editor.selection.location == inserted.upperBound, inserted.upperBound <= editor.storage.length,
                      editor.storage.mutableString.substring(with: inserted) == keys else {
                    throw InvalidMeasurement("Typing at \(position) did not insert the expected text")
                }
                series["action=type-\(position) kind=letters", default: []].append(letters)
                series["action=type-\(position) kind=spaces", default: []].append(spaces)
                if pass == passes - 1, index == positions.count - 1 {
                    try measureOutline(editor, label: label, position: position)
                }
                guard editor.replace(inserted, with: "", select: caret), editor.text == source else {
                    throw InvalidMeasurement("Could not restore the fixture after typing at \(position)")
                }
            }
        }
        for (condition, samples) in series.sorted(by: { $0.key < $1.key }) {
            report("\(label) \(condition)", passes: samples)
        }
    }

    // A failed assertion alone would let later samples and fixtures print PERF records.
    private struct InvalidMeasurement: Error, CustomStringConvertible {
        let description: String
        init(_ description: String) { self.description = description }
    }

    private func check(_ valid: Bool, _ message: @autoclosure () -> String) throws {
        if !valid { throw InvalidMeasurement(message()) }
    }

    private func prepare(_ editor: EditorController, source: String, lines: Int, pixel: CGFloat,
                         caret: NSRange? = nil) async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        let length = source.utf16.count
        let selection = caret ?? NSRange(location: 0, length: 0)
        editor.setSelection(selection)
        #if os(macOS)
        editor.textView.breakUndoCoalescing()
        editor.textView.undoManager?.removeAllActions()
        #else
        editor.undoStack.clear()
        editor.openStep = nil
        #endif

        var previous: [CGRect] = []
        var stableSince = ContinuousClock.now
        var readings = 0
        repeat {
            #if os(macOS)
            let focused = editor.isFocused
            #else
            let focused = editor.textView.window?.isKeyWindow == true && editor.isFocused
            #endif
            editor.layoutManager.ensureLayout(for: editor.container)
            layoutViewport(editor)
            let visible = visibleArea(editor)
            let geometry = [editor.visibleRect, editor.textView.bounds, visible]
            let matches = editor.document.lines.count == lines && editor.document.length == length &&
                editor.storage.length == length && editor.text == source
            let now = ContinuousClock.now
            guard now < deadline else {
                throw InvalidMeasurement("Editor readiness timeout: focused=\(focused) typing=\(editor.isTypingIn) " +
                    "parsedForTyping=\(editor.document.typing) matches=\(matches) lines=\(editor.document.lines.count)/\(lines) " +
                    "selection=\(editor.selection)/\(selection) geometry=\(geometry) previous=\(previous)")
            }
            #if os(iOS)
            if !focused {
                if let window = editor.textView.window, !window.isKeyWindow { window.makeKey() }
                editor.makeTextFirstResponder()
            }
            #endif

            // Scroll runs start at the top. Anchor the typing line halfway down, clamped at either end.
            var target = -editor.topInset
            if let caret, matches {
                let centered = editor.yPosition(of: caret.location) - editor.topInset - visible.height / 2
                target = min(editor.maxScrollTop, max(target, centered))
            }
            let positioned = !previous.isEmpty && abs(editor.scrollTop - target) <= pixel
            if !positioned { editor.setScrollTop(target) }
            let ready = focused && editor.isTypingIn && editor.document.typing && matches &&
                editor.selection == selection && visible.size.height > 0 && visible.size.width > 0 &&
                !editor.textView.bounds.isEmpty &&
                positioned && !editor.embeddedContentLayoutScheduled
            if !ready || previous != geometry { readings = 0 }
            if readings == 0 { stableSince = now }
            if ready { readings += 1 }
            if readings >= 3, now >= stableSince.advanced(by: .milliseconds(200)) {
                editor.outlineUpdate?.cancel()
                editor.outlineUpdate = nil
                return
            }
            previous = geometry
            // Yield the main actor for queued layout, selection and keyboard adjustments.
            try await Task.sleep(for: .milliseconds(20))
        } while true
    }

    private func visibleArea(_ editor: EditorController) -> CGRect {
        #if os(macOS)
        let insets = editor.scrollView.contentInsets
        let bounds = editor.visibleRect
        return CGRect(x: bounds.minX + insets.left, y: bounds.minY + insets.top,
                      width: bounds.width - insets.left - insets.right,
                      height: bounds.height - insets.top - insets.bottom)
        #else
        return editor.visibleRect.inset(by: editor.textView.adjustedContentInset)
        #endif
    }

    private func checkCaretVisible(_ editor: EditorController, at position: String) throws {
        let view = editor.textView
        try check(editor.selection.length == 0, "Expected an insertion point at \(position)")
        #if os(macOS)
        // Match MarkdownTextView.drawInsertionPoint, including its two-point stroke at EOF.
        let window = try XCTUnwrap(view.window)
        let screen = view.firstRect(forCharacterRange: editor.selection, actualRange: nil)
        try check(!screen.isNull && !screen.isInfinite && screen.height > 0, "Missing caret at \(position)")
        var proposed = view.convert(window.convertFromScreen(screen), from: nil)
        proposed.size.width = 2
        let caret = editor.caretRect(proposed: proposed)
        #else
        let range = try XCTUnwrap(view.selectedTextRange)
        let caret = view.caretRect(for: range.start)
        #endif
        let visible = visibleArea(editor)
        try check(!caret.isEmpty && visible.contains(caret), "\(position) caret \(caret) outside \(visible)")
    }

    private func measureOutline(_ editor: EditorController, label: String, position: String) throws {
        let prefix = "PERF \(label) action=outline position=\(position)"
        guard editor.outlineUpdate != nil else {
            print("\(prefix) cpu_ms=unavailable reason=no_pending_update")
            return
        }
        // Run the actual debounced body before restoration cancels it. Exclude queue delay and other threads.
        let start = clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID)
        editor.updateOutline()
        let elapsed = clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID) - start
        try check(editor.stats.characters == editor.storage.length, "Outline character count mismatch")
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
        let percentile = label.hasSuffix("kind=spaces") && n < 20 ? "" : "p95_ms=\(format(p95)) "
        print("PERF \(label) pass=all n=\(n) median_ms=\(format(median(sorted))) " +
              "\(percentile)worst_ms=\(format(sorted[n - 1]))")
    }
}
