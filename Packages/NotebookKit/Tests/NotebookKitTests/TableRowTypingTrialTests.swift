#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Local measurement only. Never merge this trial or use its counts as assertions.
@MainActor
final class TableRowTypingTrialTests: XCTestCase {
    private let prefix = "| A | B |\n| --- | --- |\n"
    private let row = "| one | two |"

    func testTableRowTypingTrials() {
        let count = ProcessInfo.processInfo.environment["TABLE_TRIAL_COUNT"]
            .flatMap { Int($0) }.flatMap { $0 > 0 ? $0 : nil } ?? 20
        let settings = NotebookSettings.shared
        let previous = settings.editsTablesAsMarkdown
        settings.editsTablesAsMarkdown = false
        defer { settings.editsTablesAsMarkdown = previous }

        for character in ["*", "_", "a", "א"] {
            for (wait, label) in [(0.0, "0"), (0.05, "0.05"), (1.0, "1")] {
                for how in ["range", "click+keyboard"] {
                    let key = "char=\(character) wait=\(label) how=\(how)"
                    var wrong = 0, whole = 0, exact = 0
                    for trial in 1...count {
                        autoreleasepool {
                            let h = EditorHarness(prefix + row)
                            defer { try? FileManager.default.removeItem(at: h.folder) }
                            let requested = h.range(of: row)
                            let editor = h.editor
                            let initial = "initial=\(h.selection) initialBlock=\(String(describing: editor.activeBlock)) initialFocused=\(editor.isFocused) initialTyping=\(editor.isTypingIn)"
                            var work = "callbacks=unavailable"
                            #if DEBUG
                            var glyphs = 0, fragments = 0, drains = 0
                            editor.layoutManager.onGenerateGlyphs = { glyphs += $0.count }
                            editor.layoutManager.onLayoutFragment = { _ in fragments += 1 }
                            editor.onGlyphDrain = { _ in drains += 1 }
                            #endif
                            let input: String
                            if how == "range" {
                                input = "setSelectedRange"
                                h.select(requested)
                            } else {
                                input = selectLastRowByInput(h, rowStart: requested.location)
                            }
                            let immediate = h.selection
                            if wait > 0 { h.settle(wait) }
                            #if DEBUG
                            work = "generated=\(glyphs) fragments=\(fragments) drains=\(drains)"
                            #endif
                            let before = snapshot(h, requested: requested)
                            h.type(character)
                            let actual = h.text
                            let failed = actual != prefix + "| \(character) |  |"
                            if actual == character { whole += 1 }

                            var restored = false
                            if let manager = h.textView.undoManager, manager.canUndo {
                                manager.undo()
                                h.settle(0)
                                restored = actual != prefix + row && h.text.utf8.elementsEqual((prefix + row).utf8)
                            }
                            if restored { exact += 1 }
                            if failed {
                                if wrong == 0 {
                                    print("TABLESTATE \(key) trial=\(trial) \(initial) input=\(input) immediate=\(immediate) \(work) \(before) actual=\(String(reflecting: actual)) undo_exact=\(restored)")
                                }
                                wrong += 1
                            }
                        }
                    }
                    print("TABLE \(key) trials=\(count) wrong=\(wrong) whole_note_replaced=\(whole) undo_exact=\(exact)")
                }
            }
        }
    }

    /// The late state on purpose: the editor has just been given the focus and hasn't looked at the table yet.
    func testTableRowTypingBeforeFocusIsNoticed() {
        let settings = NotebookSettings.shared
        let previous = settings.editsTablesAsMarkdown
        settings.editsTablesAsMarkdown = false
        defer { settings.editsTablesAsMarkdown = previous }
        for around in ["alone", "inNote"] {
            let text = around == "alone" ? prefix + row : "Before\n\n" + prefix + row + "\n\nAfter"
            for how in ["rangeAtOnce", "rangeAfterWait", "clickAtOnce"] {
                for character in ["*", "_", "a", "א"] {
                    for wait in [0.0, 1.0] {
                        let h = EditorHarness(text)
                        defer { try? FileManager.default.removeItem(at: h.folder) }
                        h.window.makeFirstResponder(nil)
                        h.settle(0.1)
                        let left = String(describing: h.editor.activeBlock)
                        if how != "clickAtOnce" { h.window.makeFirstResponder(h.textView) }
                        if how == "rangeAfterWait" { h.settle(0.5) }
                        let requested = h.range(of: row)
                        if how == "clickAtOnce" { _ = selectLastRowByInput(h, rowStart: requested.location) } else { h.textView.setSelectedRange(requested) }
                        let selected = h.selection
                        if wait > 0 { h.settle(wait) }
                        let typedOver = h.selection
                        h.type(character)
                        let actual = h.text
                        let right = actual == text.replacingOccurrences(of: row, with: "| \(character) |  |")
                        var steps = 0
                        while h.text != text, steps < 5, let manager = h.textView.undoManager, manager.canUndo { manager.undo(); h.settle(0); steps += 1 }
                        print("LATE \(around) how=\(how) char=\(character) wait=\(wait) block=\(left) asked=\(requested) selected=\(selected) typedOver=\(typedOver) right=\(right) undoSteps=\(steps) undoExact=\(h.text == text) actual=\(String(reflecting: actual))")
                    }
                }
            }
        }
    }

    // A grid drag and Shift-arrow stop at the cell boundary. Extend from the first
    // cell to the document end through AppKit, keeping whatever selection it gives us.
    private func selectLastRowByInput(_ h: EditorHarness, rowStart: Int) -> String {
        let entry: String
        if let grid = h.editor.gridTable(at: rowStart), let drawn = h.editor.gridDrawing(grid),
           let caret = drawn.model.caretRect(row: 1, column: 0, at: 0, in: drawn.rect) {
            entry = "click"
            h.click(at: NSPoint(x: caret.midX + 1, y: caret.midY))
        } else {
            entry = "downFallback"
            h.command(#selector(NSResponder.moveDown(_:)))
        }
        h.command(#selector(NSResponder.moveToBeginningOfLine(_:)))
        let anchor = h.selection
        h.command(#selector(NSResponder.moveToEndOfDocumentAndModifySelection(_:)))
        return "\(entry) anchorBeforeExtension=\(anchor)"
    }

    private func snapshot(_ h: EditorHarness, requested: NSRange) -> String {
        let e = h.editor
        let range = h.selection
        let grid = e.activeGrid
        let candidate = e.gridTable(at: requested.location)
        let cell = grid?.cell(at: range.location)
        let layout = e.layoutManager
        let manager = h.textView.undoManager
        let responder = h.window.firstResponder.map { String(describing: type(of: $0)) } ?? "nil"
        let focus = e.tableFocus.map { "\($0.location)/\($0.focus.row),\($0.focus.column)" } ?? "nil"
        let visibleGlyphs = layout.glyphRange(forBoundingRectWithoutAdditionalLayout: h.textView.bounds, in: e.container)
        var drawn = "none"
        if let object = layout.object(at: 0), case .table(let model) = object.kind {
            drawn = model.focus.map { "\($0.row),\($0.column)" } ?? "unfocused"
        }
        // Inspect the queue without flushing it or driving another run-loop turn.
        let fields = Mirror(reflecting: e).children
        let pending = fields.first { $0.label == "pendingGlyphs" }?.value as? IndexSet
        let queued = fields.first { $0.label == "isGlyphFlushScheduled" }?.value as? Bool
        let composing = fields.first { $0.label == "composing" }?.value as? Bool
        func timer(_ animator: Any) -> Bool {
            let fallback = Mirror(reflecting: animator).children.first { $0.label == "fallback" }?.value as? Timer
            return fallback?.isValid == true
        }
        return [
            "requested=\(requested) selected=\(range) ranges=\(e.selectedRanges) layoutSelection=\(layout.selectedRanges)",
            "expandedNow=\(e.expandSelection(requested)) exact=\(e.selectsExactly) anchor=\(String(describing: e.gridAnchor))",
            "syntax=\(e.syntax) markdownSetting=\(NotebookSettings.shared.editsTablesAsMarkdown) length=\(e.storage.length)",
            "lines=\(e.document.lines.count) block=\(String(describing: e.activeBlock)) target=\(String(describing: e.revealTarget().block))",
            "candidate=\(String(describing: candidate?.range)) grid=\(String(describing: grid?.range)) cell=\(String(describing: cell)) slots=\(String(describing: candidate?.slots.last))",
            "focus=\(focus) drawnFocus=\(drawn) inTable=\(e.caretContext.isInTable) revealed=\(e.revealed)",
            "responder=\(responder) focused=\(e.isFocused) keyWindow=\(h.window.isKeyWindow) typing=\(e.isTypingIn) tracking=\(e.isTracking)",
            "loading=\(e.isLoading) performing=\(e.isPerformingEdit) editable=\(h.textView.isEditable) marked=\(e.hasMarkedText) composing=\(String(describing: composing))",
            "undoing=\(manager?.isUndoing == true) redoing=\(manager?.isRedoing == true) group=\(manager?.groupingLevel ?? -1)",
            "container=\(e.container.size) laidGlyphs=\(visibleGlyphs) hiddenRow=\(layout.isHidden(requested.location)) softBreak=\(layout.isSoftBreak(requested.location - 1))",
            "editMask=\(e.storage.editedMask.rawValue) pendingGlyphs=\(pending?.count ?? -1) flushScheduled=\(String(describing: queued))",
            "revealRunning=\(e.revealAnimator.isRunning) revealTimer=\(timer(e.revealAnimator)) styleRunning=\(e.styleAnimator.isRunning) styleTimer=\(timer(e.styleAnimator))"
        ].joined(separator: " ")
    }
}
#endif
