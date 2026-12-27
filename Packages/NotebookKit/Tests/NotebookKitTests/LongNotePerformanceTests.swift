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
