import Foundation
import XCTest
@testable import NotebookKit

/// Diagnostic only. Time publication in the list model, without constructing a view or holding a scan.
@MainActor
final class TodoWindowTests: XCTestCase {
    private enum State: String { case closed, editor }
    private let trials = 10
    private let pauses = [0, 100, 300, 600, 1_000]
    private let cases = [(long: false, others: 1), (long: true, others: 1), (long: false, others: 2_000)]
    private let children = ["Home", "Work", "Keep", "Phone"]
    private let daily = "- [ ] R 🔁 every day"
    private let clock = ContinuousClock()

    // Trace 72430 uses CRLF with no final break. Each label identifies a block independently of its line.
    private func blocks(_ labels: [String], repeating: Bool = false) -> String {
        let header = repeating ? daily : "- [ ] B"
        return labels.map { header + "\r\n    " + $0 }.joined(separator: "\r\n")
    }

    private func withLibrary(_ count: Int, state: State, run: (Workspace, URL) async throws -> Void) async throws {
        let library = TestRun.folder.appendingPathComponent(UUID().uuidString, isDirectory: true).standardizedFileURL
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: library) }
        for n in 0..<count {
            try "# Other \(n)\n".write(to: library.appendingPathComponent("Other \(n).md"), atomically: false, encoding: .utf8)
        }
        let url = library.appendingPathComponent("Target.md")
        try "# Target\n".write(to: url, atomically: false, encoding: .utf8)
        let defaults = UserDefaults.standard
        let saved = defaults.object(forKey: "NotebookLibrary")
        defaults.set(library.path, forKey: "NotebookLibrary")
        defer { defaults.set(saved, forKey: "NotebookLibrary") }

        let workspace = Workspace()
        #if os(macOS)
        workspace.isMainWindowOpen = false
        #endif
        workspace.start()
        try await TestRun.wait { workspace.index.isBuilding || !workspace.todos.isReady }
        #if os(macOS)
        await TestRun.watching()
        #endif
        guard workspace.todos.isReady, !workspace.index.isBuilding, workspace.editorShowing(url) == nil,
              workspace.index.entries.filter({ $0.kind == .note }).count == count + 1 else {
            throw SetupError.library(count)
        }
        if state == .editor {
            // showTodos() would close this document. The list model stays live while the editor is open.
            workspace.open(url)
            try await TestRun.wait { workspace.note?.isLoaded != true || workspace.editor.isWaitingForText }
            guard workspace.editorShowing(url) === workspace.editor, !workspace.editor.isWaitingForText else {
                workspace.note?.close()
                throw SetupError.editor
            }
        }
        defer { workspace.note?.close() }
        try await run(workspace, url)
    }

    private enum SetupError: Error { case library(Int), editor, fixture, reread }

    private func written(_ workspace: Workspace) async {
        await workspace.todosWritten()
        await workspace.note?.saved()
    }

    // Restore through the editor when open so the document's saved base stays in sync. Let its watcher
    // publish the reset before timing the next action, or a pending setup event could shorten the window.
    private func reset(_ workspace: Workspace, _ url: URL, state: State, to text: String) async throws -> TodoList.Item {
        let prior = workspace.index.entry(for: url)?.modified
        let expected = Todos.open(in: text)
        switch state {
        case .editor:
            guard workspace.editorShowing(url) === workspace.editor, !workspace.editor.isWaitingForText,
                  workspace.editor.restore(text: text, actionName: "Reset fixture") else { throw SetupError.editor }
            workspace.saveNote(showing: url)
            await workspace.note?.saved()
            guard workspace.editor.text == text, workspace.note?.hasUnsavedChanges == false else { throw SetupError.editor }
        case .closed:
            guard workspace.editorShowing(url) == nil else { throw SetupError.editor }
            try text.write(to: url, atomically: true, encoding: .utf8)
            workspace.index.refresh(folders: [url.deletingLastPathComponent()], locations: workspace.locations)
        }
        @MainActor func ready() -> Bool {
            guard let entry = workspace.index.entry(for: url), entry.modified != prior, entry.text == text else { return false }
            let items = workspace.todos.items
            return items.map(\.todo) == expected && items.allSatisfy { $0.modified == entry.modified }
        }
        try await TestRun.wait { !ready() }
        guard ready(), let first = workspace.todos.items.first else { throw SetupError.fixture }
        return first
    }

    private func matrix(_ state: State, measure: (Workspace, URL, String, String) async throws -> Void) async throws {
        for sample in cases {
            let prefix = sample.long ? String(repeating: "Paragraph.\r\n\r\n", count: 2_496) : ""
            let fields = "note=\(sample.long ? "long" : "small") state=\(state.rawValue) library=\(sample.others)"
            try await withLibrary(sample.others, state: state) { workspace, url in
                try await measure(workspace, url, prefix, fields)
            }
        }
    }

    private func ms(_ start: ContinuousClock.Instant, _ end: ContinuousClock.Instant) -> Double {
        let parts = start.duration(to: end).components
        return Double(parts.seconds) * 1_000 + Double(parts.attoseconds) / 1e15
    }

    private func stats(_ key: String, _ values: [Double]) -> String {
        let sorted = values.sorted(), n = sorted.count
        guard n > 0 else { return "\(key)_n=0" }
        let median = (sorted[(n - 1) / 2] + sorted[n / 2]) / 2
        let p95 = sorted[(95 * n + 99) / 100 - 1]
        func fmt(_ x: Double) -> String { String(format: "%.4f", locale: Locale(identifier: "en_US_POSIX"), x) }
        return "\(key)_n=\(n) \(key)_median_ms=\(fmt(median)) \(key)_p95_ms=\(fmt(p95)) \(key)_max_ms=\(fmt(sorted[n - 1]))"
    }

    func testWindowsClosed() async throws { try await windows(.closed) }
    func testWindowsEditor() async throws { try await windows(.editor) }

    private func windows(_ state: State) async throws {
        try await matrix(state) { workspace, url, prefix, fields in
            for tick in [false, true] {
                let text = prefix + blocks(children, repeating: tick)
                var row = [Double](), lines = [Double](), gaps = [Double]()
                for _ in 0..<trials {
                    let first = try await reset(workspace, url, state: state, to: text)
                    let sample = await window(workspace, first: first.reference, tick: tick)
                    if let patch = sample.patch { row.append(patch) }
                    if let fresh = sample.fresh { lines.append(fresh) }
                    if let patch = sample.patch, let fresh = sample.fresh { gaps.append(fresh - patch) }
                    if sample.fresh == nil { break }
                }
                print("WINDOW action=\(tick ? "tick" : "delete") \(fields) trials=\(trials)",
                      stats("row", row), stats("lines", lines), stats("gap", gaps))
                XCTAssertEqual(gaps.count, trials, "Incomplete timing samples for \(fields)")
            }
        }
    }

    private func window(_ workspace: Workspace, first: TodoReference, tick: Bool) async -> (patch: Double?, fresh: Double?) {
        let list = workspace.todos
        let prior = list.onChange
        defer { list.onChange = prior }
        let published = XCTestExpectation(description: "Work, Keep and Phone have their new lines")
        let expected = (tick ? [0, 3, 5, 7] : [0, 2, 4]).map { first.line + $0 }
        let labels = (tick ? [""] : []) + children.dropFirst().map { "    " + $0 }
        var patch: ContinuousClock.Instant?, fresh: ContinuousClock.Instant?
        list.onChange = { [clock] in
            let now = clock.now
            defer { prior?() }
            let items = list.items
            // A tick replaces Home by the next occurrence with no children. Its header and ID are unchanged.
            guard fresh == nil, items.map({ $0.todo.lines.first?.source ?? "" }) == labels else { return }
            if patch == nil { patch = now }
            if items.map(\.todo.line) == expected {
                fresh = now
                published.fulfill()
            }
        }
        let start = clock.now
        if tick { workspace.setTodoDone(first, true) } else { workspace.deleteTodo(first) }
        // Timestamp inside the callback, never at waiter resumption. A timeout is a missing observation.
        _ = await XCTWaiter().fulfillment(of: [published], timeout: TestRun.patience)
        await written(workspace)
        return (patch.map { ms(start, $0) }, fresh.map { ms(start, $0) })
    }

    func testSecondDeleteClosed() async throws { try await seconds(.closed, tick: false) }
    func testSecondDeleteEditor() async throws { try await seconds(.editor, tick: false) }
    func testDeleteTickedRepeatClosed() async throws { try await seconds(.closed, tick: true) }
    func testDeleteTickedRepeatEditor() async throws { try await seconds(.editor, tick: true) }

    private func seconds(_ state: State, tick: Bool) async throws {
        try await matrix(state) { workspace, url, prefix, fields in
            let original = prefix + blocks(children, repeating: tick)
            let expected = daily + "\r\n" + blocks(Array(children.dropFirst()), repeating: true)
            for pause in pauses {
                var files = [String: Int]()
                var elapsed = [Double](), wrongAt = [Double]()
                var stale = 0, missing = 0, stillTicked = 0
                for _ in 0..<trials {
                    let first = try await reset(workspace, url, state: state, to: original)
                    let reference = first.reference
                    let start = clock.now
                    if tick { workspace.setTodoDone(reference, true) } else { workspace.deleteTodo(reference) }
                    // Zero means two calls in one turn. Never await the first write before choosing the second row.
                    if pause > 0 { try await clock.sleep(until: start.advanced(by: .milliseconds(pause))) }
                    let rows = TodoGroups.sections(todos: workspace.todos.items, notes: []).flatMap(\.rows)
                    let target = rows.first { row in
                        guard case .todo(let item) = row else { return false }
                        return tick ? row.id == first.id : item.todo.lines.first?.source == "    Work"
                    }
                    guard case .todo(let item)? = target else {
                        missing += 1
                        await written(workspace)
                        continue
                    }
                    let second = item.reference
                    let sent = clock.now
                    workspace.deleteTodo(second)
                    let delta = ms(start, sent)
                    elapsed.append(delta)
                    let old = tick ? item.modified == first.modified : item.todo.line == first.todo.line + 2
                    if old { stale += 1 }
                    if tick && delta < TodosView.tickedFor * 1_000 { stillTicked += 1 }
                    await written(workspace)
                    let disk = try String(contentsOf: url, encoding: .utf8)
                    let file = disk.hasPrefix(prefix) ? String(disk.dropFirst(prefix.count)) : "<prefix changed>"
                    files[file, default: 0] += 1
                    if !tick && (file == blocks(["Work", "Phone"]) || file == blocks(["Work", "Keep"])) {
                        wrongAt.append(delta)
                    }
                }
                let header = "SECOND action=\(tick ? "tick-delete" : "delete-delete") \(fields) pause_ms=\(pause)"
                print(header, "trials=\(trials) missing=\(missing) stale=\(stale)", stats("actual", elapsed),
                      tick ? "within_tick=\(stillTicked) \(remaining(files, expected: expected))" : outcomes(files, wrongAt: wrongAt))
                XCTAssertEqual(elapsed.count, trials, "Incomplete second actions for \(fields)")
            }
        }
    }

    private func remaining(_ files: [String: Int], expected: String) -> String {
        let left = files.keys.sorted().map { "\(files[$0, default: 0])x\(String(reflecting: $0))" }.joined(separator: ",")
        return "left=\(left) expected=\(String(reflecting: expected))"
    }

    private func outcomes(_ files: [String: Int], wrongAt: [Double]) -> String {
        let right = files[blocks(["Keep", "Phone"]), default: 0]
        let refused = files[blocks(["Work", "Keep", "Phone"]), default: 0]
        let other = files.values.reduce(0, +) - right - wrongAt.count - refused
        return "right=\(right) wrong=\(wrongAt.count) refused=\(refused) other=\(other) " + stats("wrong", wrongAt)
    }

    #if !TODO_WINDOW_IPAD
    // Failing regression tests for the upcoming fix. Keep the assertions live. When the next
    // header is identical, Delete currently removes the open occurrence even after a fresh read.
    func testTickedRepeatThenDeleteClosed() async throws {
        try await repeatDelete(.closed, rule: daily)
    }

    func testTickedRepeatThenDeleteEditor() async throws {
        try await repeatDelete(.editor, rule: daily)
    }

    func testTickedRepeatThenDeleteWhenDoneClosed() async throws {
        try await repeatDelete(.closed, rule: daily + " when done")
    }

    func testTickedRepeatThenDeleteWhenDoneEditor() async throws {
        try await repeatDelete(.editor, rule: daily + " when done")
    }

    // Done a day early, tomorrow's "when done" occurrence reuses today's row ID too.
    func testTickedRepeatThenDeleteEarlyClosed() async throws {
        try await repeatDelete(.closed, rule: daily + " when done", dueInDays: 1)
    }

    func testTickedRepeatThenDeleteEarlyEditor() async throws {
        try await repeatDelete(.editor, rule: daily + " when done", dueInDays: 1)
    }

    // Controls. A due date that advances gives the next row a different ID.
    func testTickedRepeatThenDeleteDueTodayClosed() async throws {
        try await repeatDelete(.closed, rule: daily, dueInDays: 0)
    }

    func testTickedRepeatThenDeleteDueTodayEditor() async throws {
        try await repeatDelete(.editor, rule: daily, dueInDays: 0)
    }

    func testTickedRepeatThenDeleteWhenDoneTodayClosed() async throws {
        try await repeatDelete(.closed, rule: daily + " when done", dueInDays: 0)
    }

    func testTickedRepeatThenDeleteWhenDoneTodayEditor() async throws {
        try await repeatDelete(.editor, rule: daily + " when done", dueInDays: 0)
    }

    private func repeatDelete(_ state: State, rule: String, dueInDays: Int? = nil) async throws {
        try await withLibrary(1, state: state) { workspace, url in
            let today = TodoDay.today
            let source = rule + (dueInDays.map { " 📅 \(today.adding(days: $0))" } ?? "")
            let next = rule + (dueInDays == nil ? "" : " 📅 \(today.adding(days: 1))")
            let first = try await reset(workspace, url, state: state, to: source + "\n")
            let start = clock.now
            workspace.setTodoDone(first.reference, true)
            await written(workspace)
            let ticked = try String(contentsOf: url, encoding: .utf8)
            @MainActor func readAgain() -> Bool {
                guard let entry = workspace.index.entry(for: url), entry.modified != first.modified,
                      entry.text == ticked, let item = workspace.todos.items.first else { return false }
                return item.modified == entry.modified && item.todo.source == next
            }
            try await TestRun.wait { !readAgain() }
            guard readAgain(), ticked.contains("- [x] "), ticked.hasPrefix(next + "\n") else { throw SetupError.reread }

            // TodosView.shownSections uses the live row on an ID match. Only an absent ID
            // gets the retained ticked row back. Delete passes that item's original reference.
            let rows = TodoGroups.sections(todos: workspace.todos.items, notes: []).flatMap(\.rows)
            let live = rows.first { $0.id == first.id }
            guard case .todo(let shown) = live ?? TodoRow.todo(first) else { throw SetupError.reread }
            let elapsed = ms(start, clock.now)
            guard elapsed < TodosView.tickedFor * 1_000 else {
                print("REPEAT state=\(state.rawValue) source=\(String(reflecting: source)) missed_tick_ms=\(elapsed)")
                throw SetupError.reread
            }
            workspace.deleteTodo(shown.reference)
            await written(workspace)
            let left = try String(contentsOf: url, encoding: .utf8)
            print("REPEAT state=\(state.rawValue) source=\(String(reflecting: source)) row=\(live == nil ? "kept" : "live")",
                  "elapsed_ms=\(elapsed) left=\(String(reflecting: left)) expected=\(String(reflecting: next + "\n"))")
            XCTAssertEqual(left, next + "\n", "Deleting the checked row must leave the next open occurrence")
        }
    }
    #endif
}

#if TODO_WINDOW_IPAD
// The hosted simulator tests have their own sandbox. Each library uses a fresh temporary directory.
private enum TestRun {
    static var folder: URL { FileManager.default.temporaryDirectory }
    static let patience: TimeInterval = 30

    @MainActor
    static func wait(while condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(patience)
        while condition(), Date() < end { try await Task.sleep(for: .milliseconds(20)) }
    }
}
#endif
