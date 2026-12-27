import SwiftUI
import XCTest
@testable import NotebookKit

/// To-dos in the app: every open checkbox of every note, read from what search knows, grouped by when it's due, and
/// changed in the note's editor or in its file.
@MainActor
final class TodoListTests: XCTestCase {
    private var base: URL!
    private var library: URL { base.appendingPathComponent("Library") }
    private var doctor: URL { library.appendingPathComponent("Personal/Doctor.md") }
    private var trip: URL { library.appendingPathComponent("Kyoto trip.md") }
    private var hidden: URL { library.appendingPathComponent("Archive/Old.md") }

    override func setUp() async throws {
        base = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-todos-\(UUID().uuidString)").standardizedFileURL
        for folder in ["Personal", "Archive"] {
            try FileManager.default.createDirectory(at: library.appendingPathComponent(folder), withIntermediateDirectories: true)
        }
        try "# Doctor\n\n- [ ] Call Dr. Weber ⏰ 2026-10-24 14:00\n    - ask about the results\n- [x] Book the taxi\n".write(to: doctor, atomically: true, encoding: .utf8)
        try "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n".write(to: trip, atomically: true, encoding: .utf8)
        try "- [ ] Something old\n".write(to: hidden, atomically: true, encoding: .utf8)
    }

    override func tearDown() async throws {
        UserDefaults.standard.removeObject(forKey: "NotebookLibrary")
        try? FileManager.default.removeItem(at: base)
    }

    private func makeWorkspace() async throws -> Workspace {
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        let workspace = Workspace()
        workspace.start()
        try await until { !workspace.index.isBuilding && workspace.todos.isReady }
        return workspace
    }

    private func until(_ condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(TestRun.patience)
        while !condition(), Date() < end {
            try await Task.sleep(for: .milliseconds(25))
        }
        XCTAssertTrue(condition(), "timed out")
    }

    func testEveryOpenTodoIsListed() async throws {
        let workspace = try await makeWorkspace()
        XCTAssertEqual(Set(workspace.todos.items.map(\.todo.text)), ["Call Dr. Weber", "Pack the adapter", "Print the tickets", "Something old"])
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        XCTAssertEqual(call.note, "Doctor")
        XCTAssertEqual(call.todo.notes, ["• ask about the results"])

        // A hidden folder's to-dos go, as its notes go from search.
        workspace.setHidden(library.appendingPathComponent("Archive"), true)
        try await until { !workspace.todos.items.contains { $0.todo.text == "Something old" } }

        // A note changed elsewhere is read again.
        try "- [ ] Pack the adapter\n- [ ] Buy yen\n".write(to: trip, atomically: true, encoding: .utf8)
        workspace.readAgain([library])
        try await until { workspace.todos.items.contains { $0.todo.text == "Buy yen" } }
        XCTAssertFalse(workspace.todos.items.contains { $0.todo.text == "Print the tickets" })
    }

    func testTickingAndDatingATodoInItsFile() async throws {
        let workspace = try await makeWorkspace()
        let pack = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Pack the adapter" })
        let due = TodoDue(year: 2099, month: 3, day: 4)
        await workspace.setTodo(pack.reference, due: due, place: nil)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Pack the adapter 📅 2099-03-04\n- [ ] Print the tickets 📅 2099-01-02\n")

        // Undo takes it back, in the file, and Redo brings it again.
        let manager = workspace.fileUndoManager
        XCTAssertEqual(manager.undoActionName, "Set Reminder")
        manager.undo()
        try await until { (try? String(contentsOf: trip, encoding: .utf8)) == "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n" }
        XCTAssertTrue(manager.canRedo)
        manager.redo()
        try await until { (try? String(contentsOf: trip, encoding: .utf8)) == "- [ ] Pack the adapter 📅 2099-03-04\n- [ ] Print the tickets 📅 2099-01-02\n" }
        manager.undo()
        try await until { (try? String(contentsOf: trip, encoding: .utf8)) == "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n" }
        // Two changes at once, before the list has caught up: the second finds the line the first made.
        let tickets = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Print the tickets" })
        workspace.setTodo(tickets.reference, due: TodoDue(year: 2099, month: 1, day: 3), place: nil)
        await workspace.setTodo(tickets.reference, due: TodoDue(year: 2099, month: 1, day: 4), place: nil)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-04\n")
        try "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n".write(to: trip, atomically: true, encoding: .utf8)
        workspace.readAgain([library])
        try await until { workspace.todos.items.contains { $0.todo.due?.day == 2 } }

        // The note changed in between: the to-do is found by what it says.
        try "Intro\n\n- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n".write(to: trip, atomically: true, encoding: .utf8)
        await workspace.setTodoDone(pack.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "Intro\n\n- [x] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n")
        try await until { !workspace.todos.items.contains { $0.todo.text == "Pack the adapter" } }

        // A to-do that isn't there any more changes nothing.
        let before = try String(contentsOf: trip, encoding: .utf8)
        await workspace.setTodoDone(pack.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), before)
    }

    func testATodoInTheOpenNoteChangesInItsEditor() async throws {
        let workspace = try await makeWorkspace()
        workspace.open(doctor)
        try await until { workspace.note?.isLoaded == true }
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        workspace.moveTodo(call.reference, to: Calendar.current.date(from: DateComponents(year: 2099, month: 5, day: 6)))
        XCTAssertEqual(workspace.editor.text, "# Doctor\n\n- [ ] Call Dr. Weber ⏰ 2099-05-06 14:00\n    - ask about the results\n- [x] Book the taxi\n", "the time stays")
        // The list's row still has the line from before it moved: it finds the line as it is now.
        workspace.setTodoDone(call.reference, true)
        XCTAssertTrue(workspace.editor.text.contains("- [x] Call Dr. Weber ⏰ 2099-05-06 14:00"))
        // A to-do that isn't there at all changes nothing.
        workspace.setTodoDone(TodoReference(url: doctor, line: 2, source: "- [ ] Something else"), true)
        XCTAssertTrue(workspace.editor.text.contains("- [x] Call Dr. Weber ⏰ 2099-05-06 14:00\n    - ask about the results\n- [x] Book the taxi"))
    }

    func testATickedRowKeepsItsPlaceWhileItShows() {
        func row(_ text: String) -> TodoRow {
            .todo(TodoList.Item(url: trip, note: "Kyoto trip", todo: Todo(line: 0, source: "- [ ] " + text, text: text)))
        }
        let (a, b, c, d) = (row("A"), row("B"), row("C"), row("D"))
        let order = [a, b, c, d].map(\.id)
        // B ticked: the group no longer has it, and it goes back after A, not to the end.
        var rows = [a, c, d]
        TodoGroups.keep(b, in: &rows, order: order)
        XCTAssertEqual(rows, [a, b, c, d])
        // B and C ticked, in either order, and C still after A once B has gone.
        rows = [a, d]
        TodoGroups.keep(c, in: &rows, order: order)
        TodoGroups.keep(b, in: &rows, order: order)
        XCTAssertEqual(rows, [a, b, c, d])
        rows = [a, d]
        TodoGroups.keep(c, in: &rows, order: order)
        XCTAssertEqual(rows, [a, c, d])
        // The first: first again.
        rows = [b, c]
        TodoGroups.keep(a, in: &rows, order: order)
        XCTAssertEqual(rows, [a, b, c])
    }

    #if DEBUG
    // MARK: - Acting on a listed occurrence

    private let twins = "- [ ] Call\n    Home\n- [ ] Call\n    Work\n"

    private func listedWorkspace(_ text: String) async throws -> Workspace {
        try text.write(to: trip, atomically: true, encoding: .utf8)
        // Even a same-size tick must get a different index version on a coarse filesystem.
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_600_000_000)], ofItemAtPath: trip.path)
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        let workspace = Workspace()
        workspace.index.refreshGate = { _ in nil }
        let ready = expectation(description: "Initial to-do list published")
        let changed = workspace.todos.onChange
        workspace.todos.onChange = { [weak workspace] in
            changed?()
            guard let workspace, workspace.todos.isReady else { return }
            workspace.todos.onChange = changed
            ready.fulfill()
        }
        workspace.start()
        await fulfillment(of: [ready], timeout: TestRun.patience)
        await workspace.todos.finishReads()
        XCTAssertNil(workspace.editorShowing(trip))
        XCTAssertEqual(workspace.index.entry(for: trip)?.text, text)
        return workspace
    }

    private func listedCall(_ workspace: Workspace, line: Int) throws -> TodoList.Item {
        try XCTUnwrap(workspace.todos.items.first {
            FileNode.samePath($0.url, trip) && $0.todo.line == line && $0.todo.source == "- [ ] Call"
        })
    }

    private func rereadTodos(_ workspace: Workspace) async {
        // Admit exactly one real refresh. A patched row alone wouldn't prove a read.
        let refreshed = expectation(description: "To-do change indexed")
        let previous = workspace.index.onRefreshed
        workspace.index.onRefreshed = {
            previous?()
            refreshed.fulfill()
        }
        workspace.index.refreshGate = nil
        workspace.index.refresh(folders: [library], locations: workspace.locations)
        workspace.index.refreshGate = { _ in nil }
        await fulfillment(of: [refreshed], timeout: TestRun.patience)
        workspace.index.onRefreshed = previous
        await workspace.todos.finishReads()
    }

    private func secondTwin(renameFirst: Bool, reread: Bool) async throws -> (Workspace, TodoReference) {
        let workspace = try await listedWorkspace(twins)
        let first = try listedCall(workspace, line: 0)
        let second = try listedCall(workspace, line: 2)
        if renameFirst {
            let editing = TodoEditing(workspace: workspace, item: first)
            editing.title = "Call Lee"
            editing.end()
        } else {
            workspace.setTodoDone(first.reference, true)
        }
        await workspace.todosWritten()
        let header = renameFirst ? "- [ ] Call Lee" : "- [x] Call"
        let written = header + "\n    Home\n- [ ] Call\n    Work\n"
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), written)
        XCTAssertEqual(workspace.index.entry(for: trip)?.text, twins)
        guard reread else { return (workspace, second.reference) }

        await rereadTodos(workspace)
        let fresh = try listedCall(workspace, line: 2)
        XCTAssertEqual(workspace.index.entry(for: trip)?.text, written)
        XCTAssertNotEqual(fresh.modified, second.modified)
        XCTAssertEqual(fresh.modified, workspace.index.entry(for: trip)?.modified)
        return (workspace, fresh.reference)
    }

    func testTodoFaultRenameFirstThenDeleteSecondTwin() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: true, reread: false)
        await workspace.deleteTodo(second)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call Lee\n    Home\n")
    }

    func testTodoFaultRenameFirstThenDeleteSecondTwinAfterRead() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: true, reread: true)
        await workspace.deleteTodo(second)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call Lee\n    Home\n")
    }

    func testTodoFaultTickFirstThenDeleteSecondTwin() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: false, reread: false)
        await workspace.deleteTodo(second)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n")
    }

    func testTodoFaultTickFirstThenDeleteSecondTwinAfterRead() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: false, reread: true)
        await workspace.deleteTodo(second)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n")
    }

    func testTodoFaultTickFirstThenTickSecondTwin() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: false, reread: false)
        await workspace.setTodoDone(second, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n- [x] Call\n    Work\n")
    }

    func testTodoFaultTickFirstThenTickSecondTwinAfterRead() async throws {
        let (workspace, second) = try await secondTwin(renameFirst: false, reread: true)
        await workspace.setTodoDone(second, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n- [x] Call\n    Work\n")
    }

    private func checkDeletion(prefix: String, under: String = "") async throws {
        let original = prefix + "- [ ] Call" + under
        let workspace = try await listedWorkspace(original)
        let call = try listedCall(workspace, line: prefix.isEmpty ? 0 : 1)
        let deleted = Data((prefix.isEmpty ? "" : "intro").utf8)
        await workspace.deleteTodo(call.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
        XCTAssertTrue(workspace.fileUndoManager.canUndo)
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data(original.utf8))
        XCTAssertTrue(workspace.fileUndoManager.canRedo)
        workspace.fileUndoManager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
    }

    func testTodoFaultDeleteLastWithoutFinalLineBreak() async throws {
        try await checkDeletion(prefix: "intro\n")
    }

    func testTodoFaultDeleteLastWithTextUnderIt() async throws {
        try await checkDeletion(prefix: "intro\n", under: "\n    Home")
    }

    func testTodoFaultDeleteLastCRLF() async throws {
        try await checkDeletion(prefix: "intro\r\n")
    }

    func testTodoFaultDeleteLastCRLFWithTextUnderIt() async throws {
        try await checkDeletion(prefix: "intro\r\n", under: "\r\n    Home")
    }

    func testDeleteOnlyLine() async throws {
        try await checkDeletion(prefix: "")
    }

    private func rename(_ row: TodoList.Item, in workspace: Workspace) {
        let editing = TodoEditing(workspace: workspace, item: row)
        editing.title = "Call Lee"
        editing.end()
    }

    // MARK: - Actions through rows offered before another block moved

    private enum ShiftAction { case delete, tick, rename, repeatThenDelete }

    private func checkShift(_ action: ShiftAction, first: String, last: String, open: Bool) async throws {
        let repeatLine = "- [ ] Read 🔁 every day\n"
        let prefix = action == .repeatThenDelete ? repeatLine : "- [ ] \(first)\n    Remove\n"
        let middle = "- [ ] Call\n" + (action == .repeatThenDelete ? "" : "    Home\n")
        let tail = "- [ ] \(last)\n    Work\n"
        let original = prefix + middle + tail
        let workspace = try await listedWorkspace(original)
        let rows = workspace.todos.items.filter { FileNode.samePath($0.url, trip) }
        guard rows.count == 3 else { return XCTFail("Expected three rows") }
        if open {
            workspace.open(trip)
            let note = try XCTUnwrap(workspace.note)
            if !note.isLoaded {
                let loaded = expectation(description: "Loaded shift fixture")
                let show = note.onLoad
                note.onLoad = { text in show?(text); loaded.fulfill() }
                await fulfillment(of: [loaded], timeout: TestRun.patience)
            }
            XCTAssertTrue(workspace.editorShowing(trip) === workspace.editor)
        }
        // Submit both in a single turn. listedWorkspace holds back the index read.
        let expected: String
        if action == .repeatThenDelete {
            workspace.setTodoDone(rows[0].reference, true)
            workspace.deleteTodo(rows[2].reference)
            expected = repeatLine + "- [x] Read 🔁 every day ✅ \(TodoDay.today)\n" + middle
        } else {
            workspace.deleteTodo(rows[0].reference)
            switch action {
            case .delete:
                workspace.deleteTodo(rows[1].reference)
                expected = tail
            case .tick:
                workspace.setTodoDone(rows[1].reference, true)
                expected = "- [x] Call\n    Home\n" + tail
            case .rename:
                rename(rows[1], in: workspace)
                expected = "- [ ] Call Lee\n    Home\n" + tail
            case .repeatThenDelete: return XCTFail()
            }
        }
        await workspace.todosWritten()
        if open {
            XCTAssertEqual(workspace.editor.text, expected)
            await workspace.note?.saved()
        }
        XCTAssertEqual(try Data(contentsOf: trip), Data(expected.utf8), "\(action), \(first), \(last), open \(open)")
        XCTAssertEqual(workspace.index.entry(for: trip)?.text, original)
    }

    private func checkShift(_ action: ShiftAction) async throws {
        for open in [false, true] {
            try await checkShift(action, first: "Start", last: "Call", open: open)
            if action != .repeatThenDelete { try await checkShift(action, first: "Call", last: "Call", open: open) }
            try await checkShift(action, first: "Start", last: "Walk", open: open)
        }
    }

    func testShiftDeleteThenDelete() async throws { try await checkShift(.delete) }
    func testShiftDeleteThenTick() async throws { try await checkShift(.tick) }
    func testShiftDeleteThenEdit() async throws { try await checkShift(.rename) }
    func testShiftRepeatThenDelete() async throws { try await checkShift(.repeatThenDelete) }

    func testShiftDatedRepeatUndoRedo() async throws {
        let before = "- [ ] Read 🔁 every day 📅 2099-01-02\n"
        let after = "- [ ] Read 🔁 every day 📅 2099-01-03\n- [x] Read 🔁 every day 📅 2099-01-02 ✅ \(TodoDay.today)\n"
        let workspace = try await listedWorkspace(before + twins)
        let read = try XCTUnwrap(workspace.todos.items.first { $0.todo.source.hasPrefix("- [ ] Read 🔁") })
        let work = try listedCall(workspace, line: 3)
        await workspace.setTodoDone(read.reference, true)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data((after + twins).utf8))
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data((before + twins).utf8))
        workspace.fileUndoManager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data((after + twins).utf8))
        await workspace.deleteTodo(work.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data((after + "- [ ] Call\n    Home\n").utf8))
    }

    func testShiftCheckedDeleteAfterEarlierDeletion() async throws {
        let repeatLine = "- [ ] Read 🔁 every day\n"
        let details = "    Chapter two\n"
        let workspace = try await listedWorkspace("- [ ] Start\n    Remove\n" + repeatLine + details + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let read = try XCTUnwrap(workspace.todos.items.first { $0.todo.source.hasPrefix("- [ ] Read 🔁") })
        let home = try listedCall(workspace, line: 4)
        workspace.fileUndoManager.groupsByEvent = false
        workspace.deleteTodo(start.reference)
        let tick = try XCTUnwrap(workspace.tickTodoRow(read.reference))
        await workspace.deleteTodo(read.reference, ticked: tick)?.value
        let expected = repeatLine + twins
        XCTAssertEqual(try Data(contentsOf: trip), Data(expected.utf8))
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        let checked = repeatLine + "- [x] Read 🔁 every day ✅ \(TodoDay.today)\n" + details + twins
        XCTAssertEqual(try Data(contentsOf: trip), Data(checked.utf8))
        workspace.fileUndoManager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data(expected.utf8))
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data((repeatLine + "- [ ] Call\n    Work\n").utf8))
    }

    func testShiftDetailsThenDateInTwoNotes() async throws {
        let other = library.appendingPathComponent("Other.md")
        let original = "- [ ] Start\n" + twins
        try original.write(to: other, atomically: true, encoding: .utf8)
        let workspace = try await listedWorkspace(original)
        let start = try XCTUnwrap(workspace.todos.items.first { FileNode.samePath($0.url, trip) && $0.todo.text == "Start" })
        let work = try listedCall(workspace, line: 3)
        let otherWork = try XCTUnwrap(workspace.todos.items.first { FileNode.samePath($0.url, other) && $0.todo.line == 3 })
        workspace.changeTodoLines(start.reference, from: ["- [ ] Start"], to: ["- [ ] Start", "    One", "    Two"], actionName: "Edit")
        let due = TodoDue(year: 2099, month: 3, day: 4)
        workspace.setTodo(work.reference, due: due, place: nil)
        await workspace.setTodo(otherWork.reference, due: due, place: nil)?.value
        let dated = "- [ ] Call\n    Home\n- [ ] Call 📅 2099-03-04\n    Work\n"
        XCTAssertEqual(try Data(contentsOf: trip), Data(("- [ ] Start\n    One\n    Two\n" + dated).utf8))
        XCTAssertEqual(try Data(contentsOf: other), Data(("- [ ] Start\n" + dated).utf8))
    }

    func testShiftRemovedRowCannotDeleteRemainingTwin() async throws {
        let workspace = try await listedWorkspace(twins)
        let home = try listedCall(workspace, line: 0)
        workspace.deleteTodo(home.reference)
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data("- [ ] Call\n    Work\n".utf8))
    }

    func testShiftLooseMoveThenDelete() async throws {
        let workspace = try await listedWorkspace(twins)
        let url = await workspace.looseTodos.fileURL()
        let prefix = "- [ ] Start\n    Move me\n"
        let loose = prefix + twins
        let read = expectation(description: "Loose rows before move")
        let previous = workspace.looseTodos.onRead
        workspace.looseTodos.onRead = { [weak workspace] snapshot in
            previous?(snapshot)
            guard snapshot.text == loose else { return }
            workspace?.looseTodos.onRead = previous
            read.fulfill()
        }
        try Data(loose.utf8).write(to: url)
        workspace.looseTodos.read()
        await fulfillment(of: [read], timeout: TestRun.patience)
        await workspace.todos.finishReads()
        let start = try XCTUnwrap(workspace.todos.items.first { $0.isLoose && $0.todo.line == 0 })
        let home = try XCTUnwrap(workspace.todos.items.first { $0.isLoose && $0.todo.line == 2 })
        workspace.moveTodo(start.reference, toNote: trip)
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try Data(contentsOf: url), Data("- [ ] Call\n    Work\n".utf8))
        XCTAssertEqual(try Data(contentsOf: trip), Data((twins + prefix).utf8))
    }

    func testShiftRefusedDeleteLeavesCRLFLinesAlone() async throws {
        let text = "- [ ] Start\r\n- [ ] Call\r\n    Home\r\n- [ ] Call\r\n    Work"
        let workspace = try await listedWorkspace(text)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let home = try listedCall(workspace, line: 1)
        await workspace.deleteTodo(start.reference)?.value
        workspace.deleteTodo(start.reference)
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data("- [ ] Call\r\n    Work".utf8))
    }

    func testShiftCannotAssumeAnOutsideEditKeptTheChosenTwin() async throws {
        let workspace = try await listedWorkspace(twins)
        let home = try listedCall(workspace, line: 0)
        let outside = "- [ ] Call\n    Work\n"
        try Data(outside.utf8).write(to: trip)
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(outside.utf8))
    }

    func testShiftOutsideChangeWinsUntilFreshRead() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n    Remove\n" + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let home = try listedCall(workspace, line: 2)
        await workspace.deleteTodo(start.reference)?.value
        let outside = "# Elsewhere\n\n" + twins
        try outside.write(to: trip, atomically: true, encoding: .utf8)
        await workspace.deleteTodo(home.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), outside)
        await rereadTodos(workspace)
        let fresh = try listedCall(workspace, line: 2)
        await workspace.deleteTodo(fresh.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "# Elsewhere\n\n- [ ] Call\n    Work\n")
    }

    func testShiftFailedDeleteLeavesLinesAlone() async throws {
        let prefix = "- [ ] Start\n    Remove\n"
        let workspace = try await listedWorkspace(prefix + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let work = try listedCall(workspace, line: 4)
        let path = HiddenFolders.withoutPrivate(trip.path)
        FileOperations.failNextWrite.withLock { _ = $0.insert(path) }
        workspace.deleteTodo(start.reference)
        await workspace.deleteTodo(work.reference)?.value
        // The failed write must not connect this hypothetical result to the old Work row.
        XCTAssertNil(workspace.todos.shifts.find(work.reference, in: MarkdownParser.parse(twins), text: twins as NSString))
        XCTAssertNil(FileOperations.failNextWrite.withLock { $0.remove(path) })
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), prefix + "- [ ] Call\n    Home\n")
    }

    func testShiftTwoDeletesUndoRedoInOneAndTwoGroups() async throws {
        let original = "- [ ] Start\n    Remove\n" + twins
        let remaining = Data("- [ ] Call\n    Work\n".utf8)
        for together in [false, true] {
            let workspace = try await listedWorkspace(original)
            let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
            let home = try listedCall(workspace, line: 2)
            let manager = workspace.fileUndoManager
            manager.groupsByEvent = false
            if together { manager.beginUndoGrouping() }
            workspace.deleteTodo(start.reference)
            workspace.deleteTodo(home.reference)
            if together { manager.endUndoGrouping() }
            await workspace.todosWritten()
            XCTAssertEqual(try Data(contentsOf: trip), remaining)
            manager.undo()
            await workspace.todosWritten()
            XCTAssertEqual(try Data(contentsOf: trip), Data((together ? original : twins).utf8))
            manager.redo()
            await workspace.todosWritten()
            XCTAssertEqual(try Data(contentsOf: trip), remaining)
        }
    }

    func testShiftDeleteUndoRedoAndReread() async throws {
        let prefix = "- [ ] Start\n\n"
        let workspace = try await listedWorkspace(prefix + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let kept = try listedCall(workspace, line: 2)
        await workspace.deleteTodo(start.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), twins)
        await rereadTodos(workspace)
        let fresh = try listedCall(workspace, line: 0)
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), prefix + twins)
        workspace.fileUndoManager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), twins)
        rename(fresh, in: workspace)
        await workspace.deleteTodo(kept.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call\n    Work\n")
    }

    private func openReviewNote(_ workspace: Workspace) async throws {
        workspace.open(trip)
        let note = try XCTUnwrap(workspace.note)
        if !note.isLoaded {
            let loaded = expectation(description: "Editor loaded the current bytes")
            let show = note.onLoad
            note.onLoad = { text in show?(text); loaded.fulfill() }
            await fulfillment(of: [loaded], timeout: TestRun.patience)
        }
        XCTAssertTrue(workspace.editorShowing(trip) === workspace.editor)
    }

    func testRestoreAfterMovedAnchorRecordsActualInsertion() async throws {
        let restored = "Anchor\n- [ ] Removed\n    Detail\nTail\n"
        for open in [false, true] {
            let workspace = try await listedWorkspace(restored)
            let removed = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Removed" })
            await workspace.deleteTodo(removed.reference)?.value
            try Data(("Preface\n" + twins + "Anchor\nTail\n").utf8).write(to: trip)
            await rereadTodos(workspace)
            let home = try listedCall(workspace, line: 1)
            if open { try await openReviewNote(workspace) }
            workspace.fileUndoManager.undo()
            await workspace.todosWritten()
            if open { await workspace.note?.saved() }
            XCTAssertEqual(try Data(contentsOf: trip), Data(("Preface\n" + twins + restored).utf8))
            await workspace.deleteTodo(home.reference)?.value
            if open { await workspace.note?.saved() }
            XCTAssertEqual(try Data(contentsOf: trip), Data(("Preface\n- [ ] Call\n    Work\n" + restored).utf8))
        }
    }

    func testCheckedAndSelectedRowsDoNotFollowReusedID() async throws {
        for checked in [false, true] {
            let workspace = try await listedWorkspace("- [ ] Start\n    Away\n" + twins)
            let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
            let home = try listedCall(workspace, line: 2)
            let held = TodoRow.todo(home)
            let tick = checked ? workspace.tickTodoRow(home.reference) : nil
            await workspace.deleteTodo(start.reference)?.value
            await rereadTodos(workspace)
            let work = try listedCall(workspace, line: 2)
            XCTAssertEqual(home.id, work.id)
            let live = workspace.todos.items.filter { held.matches(.todo($0), shifts: workspace.todos.shifts) }
            XCTAssertEqual(live.count, checked ? 0 : 1)
            XCTAssertFalse(held.matches(.todo(work), shifts: workspace.todos.shifts))
            // A checked row absent from the open list keeps its original reference.
            await workspace.deleteTodo((live.first ?? home).reference, ticked: tick)?.value
            XCTAssertEqual(try Data(contentsOf: trip), Data("- [ ] Call\n    Work\n".utf8))
        }
    }

    func testTitleSessionDoesNotFollowReusedID() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n    Away\n" + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let home = try listedCall(workspace, line: 2)
        let session = TodoEditing(workspace: workspace, item: home)
        await workspace.deleteTodo(start.reference)?.value
        await rereadTodos(workspace)
        XCTAssertTrue(session.shows(try listedCall(workspace, line: 0)))
        XCTAssertFalse(session.shows(try listedCall(workspace, line: 2)))
        session.title = "Phone"
        session.end()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data("- [ ] Phone\n    Home\n- [ ] Call\n    Work\n".utf8))
    }

    func testSavedTickCannotDeleteHistoryAfterParentDeletion() async throws {
        let source = "    - [ ] Read 🔁 every day 📅 2099-01-02"
        let earlier = "- [ ] Earlier\n    - [x] Read 🔁 every day 📅 2099-01-02 ✅ \(TodoDay.today)\n"
        let workspace = try await listedWorkspace("- [ ] Project\n" + source + "\n" + earlier)
        let parent = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Project" })
        let child = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source })
        let tick = try XCTUnwrap(workspace.tickTodoRow(child.reference))
        await workspace.deleteTodo(parent.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(earlier.utf8))
        await workspace.deleteTodo(child.reference, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(earlier.utf8))
    }

    func testSavedTickCannotBeReusedOrBorrowAnOlderCompletion() async throws {
        enum Loss { case editorUndo, outside, consumed }
        let source = "- [ ] Read 🔁 every day\n"
        let history = "History\n- [x] Read 🔁 every day ✅ \(TodoDay.today)\n    Shared\n"
        let original = source + "    Shared\n" + history
        for loss in [Loss.editorUndo, .outside, .consumed] {
            let workspace = try await listedWorkspace(original)
            let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == String(source.dropLast()) })
            if loss == .editorUndo {
                try await openReviewNote(workspace)
                #if os(macOS)
                workspace.editor.sessionUndoManager = UndoManager()
                #endif
            }
            let manager = try XCTUnwrap(loss == .editorUndo ? workspace.editor.textView.undoManager : workspace.fileUndoManager)
            manager.groupsByEvent = false
            manager.beginUndoGrouping()
            let tick = try XCTUnwrap(workspace.tickTodoRow(row.reference))
            manager.endUndoGrouping()
            await workspace.todosWritten()
            switch loss {
            case .editorUndo:
                manager.undo()
                workspace.saveNote(showing: trip)
                await workspace.note?.saved()
            case .outside: try Data((source + history).utf8).write(to: trip)
            case .consumed: await workspace.deleteTodo(row.reference, ticked: tick)?.value
            }
            let expected = Data((loss == .editorUndo ? original : source + history).utf8)
            XCTAssertEqual(try Data(contentsOf: trip), expected)
            await workspace.deleteTodo(row.reference, ticked: tick)?.value
            if loss == .editorUndo { await workspace.note?.saved() }
            XCTAssertEqual(try Data(contentsOf: trip), expected)
        }
    }

    func testNewTitleFollowsBlankWhenRepeatAboveMovesIt() async throws {
        let url = library.appendingPathComponent("To-dos.md")
        let repeatLine = "- [ ] Read 🔁 every day"
        try Data((repeatLine + "\n- [ ]\n").utf8).write(to: url)
        let workspace = try await listedWorkspace("note\n")
        let first = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == repeatLine })
        let added = try XCTUnwrap(workspace.addTodo(due: nil, in: library))
        XCTAssertEqual(added.todo.line, 2)
        _ = workspace.tickTodoRow(first.reference)
        await workspace.changeTodoLines(added.reference, from: [added.todo.source], to: ["- [ ] New"],
                                        actionName: "Edit", undoable: false)?.value
        let expected = repeatLine + "\n- [x] Read 🔁 every day ✅ \(TodoDay.today)\n- [ ]\n- [ ] New\n"
        XCTAssertEqual(try Data(contentsOf: url), Data(expected.utf8))
    }

    func testDroppedOrFailedAdditionCannotDeleteOrTickOlderBlank() async throws {
        let url = library.appendingPathComponent("To-dos.md")
        let original = Data("- [ ]\n    Keep this\n".utf8)
        for fail in [false, true] {
            for tick in [false, true] {
                try original.write(to: url)
                let workspace = try await listedWorkspace("note\n")
                let path = HiddenFolders.withoutPrivate(url.path)
                if fail { FileOperations.failNextWrite.withLock { _ = $0.insert(path) } }
                let row = try XCTUnwrap(workspace.addTodo(due: nil, in: library))
                if !fail { workspace.dropNewTodo(row.reference) }
                if tick { _ = workspace.tickTodoRow(row.reference) } else { workspace.deleteTodo(row.reference) }
                await workspace.todosWritten()
                XCTAssertNil(FileOperations.failNextWrite.withLock { $0.remove(path) })
                XCTAssertEqual(try Data(contentsOf: url), original, "fail \(fail), tick \(tick)")
            }
        }
    }

    private func moveFixture() async throws -> (Workspace, URL, TodoReference) {
        let workspace = try await listedWorkspace("- [ ] Call\n    Work\n")
        let url = await workspace.looseTodos.fileURL()
        let loose = "- [ ] Call\n    Home\n- [ ] Other\n"
        let read = expectation(description: "Loose Call loaded")
        let previous = workspace.looseTodos.onRead
        workspace.looseTodos.onRead = { [weak workspace] snapshot in
            previous?(snapshot)
            guard snapshot.text == loose else { return }
            workspace?.looseTodos.onRead = previous
            read.fulfill()
        }
        try Data(loose.utf8).write(to: url)
        workspace.looseTodos.read()
        await fulfillment(of: [read], timeout: TestRun.patience)
        await workspace.todos.finishReads()
        let home = try XCTUnwrap(workspace.todos.items.first { $0.isLoose && $0.todo.line == 0 })
        return (workspace, url, home.reference)
    }

    func testFailedMoveCannotAuthorizeDestinationDelete() async throws {
        let (workspace, loose, home) = try await moveFixture()
        let path = HiddenFolders.withoutPrivate(trip.path)
        FileOperations.failNextWrite.withLock { _ = $0.insert(path) }
        workspace.moveTodo(home, toNote: trip)
        let predicted = try listedCall(workspace, line: 2)
        workspace.deleteTodo(predicted.reference)
        await workspace.todosWritten()
        XCTAssertNil(FileOperations.failNextWrite.withLock { $0.remove(path) })
        XCTAssertEqual(try Data(contentsOf: trip), Data("- [ ] Call\n    Work\n".utf8))
        XCTAssertEqual(try Data(contentsOf: loose), Data("- [ ] Call\n    Home\n- [ ] Other\n".utf8))
    }

    func testPartialMoveUndoForgetsRedo() async throws {
        let (workspace, loose, home) = try await moveFixture()
        let manager = workspace.fileUndoManager
        manager.groupsByEvent = false
        await workspace.moveTodo(home, toNote: trip)?.value
        let changed = Data("- [ ] Call\n    Work\n- [ ] Call\n    Home\nFooter\n".utf8)
        XCTAssertEqual(try Data(contentsOf: trip), changed.dropLast(7))
        try changed.write(to: trip)
        manager.undo()
        await workspace.todosWritten()
        XCTAssertFalse(manager.canRedo)
        if manager.canRedo { manager.redo(); await workspace.todosWritten() }
        XCTAssertEqual(try Data(contentsOf: trip), changed)
        XCTAssertEqual(try Data(contentsOf: loose), Data("- [ ] Call\n    Home\n- [ ] Other\n".utf8))
    }

    func testRemovedPatchedTwinStaysRemovedAcrossOutsideChange() async throws {
        for open in [false, true] {
            let workspace = try await listedWorkspace("- [ ] Alpha\n    Mine\n- [ ] Call\n    Work\n")
            if open { try await openReviewNote(workspace) }
            let alpha = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Alpha" })
            await workspace.changeTodoLines(alpha.reference, from: [alpha.todo.source], to: ["- [ ] Call"], actionName: "Rename")?.value
            let patched = try listedCall(workspace, line: 0)
            await workspace.deleteTodo(patched.reference)?.value
            let outside = "Text\n- [ ] Call\n    Work\n"
            if open {
                _ = workspace.editor.replace(NSRange(location: 0, length: 0), with: "Text\n")
                workspace.saveNote(showing: trip)
                await workspace.note?.saved()
            } else { try Data(outside.utf8).write(to: trip) }
            await workspace.deleteTodo(patched.reference)?.value
            if open { await workspace.note?.saved() }
            XCTAssertEqual(try Data(contentsOf: trip), Data(outside.utf8))
        }
    }

    func testDeletionReturningToAnEarlierVersionStillBarsOutsideFallback() async throws {
        let before = "- [ ] Keep\n"
        let added = before + "- [ ] Call\n    Mine\n"
        let workspace = try await listedWorkspace(added)
        workspace.todos.shifts.record(trip, from: before, to: added, at: 1, inserting: true)
        let mine = try listedCall(workspace, line: 1)
        await workspace.deleteTodo(mine.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(before.utf8))
        let outside = Data((before + "- [ ] Call\n    Work\n").utf8)
        try outside.write(to: trip)
        await workspace.deleteTodo(mine.reference)?.value
        XCTAssertEqual(try Data(contentsOf: trip), outside)
    }

    func testRemovedReferenceStaysRemovedWhenHistoryExpires() async throws {
        let workspace = try await listedWorkspace("- [ ] A\n    Mine\n- [ ] B\n    Work\n")
        let a = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "A" }).reference
        let b = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "B" }).reference
        await workspace.deleteTodo(a)?.value
        await workspace.changeTodoLines(b, from: [b.source], to: [a.source], actionName: "Rename")?.value
        let other = library.appendingPathComponent("Other.md")
        let text = "- [ ] A\n    Work\n"
        for i in 0..<510 { workspace.todos.shifts.record(other, from: "\(i)", to: "\(i + 1)", at: 0) }
        XCTAssertNil(workspace.todos.shifts.find(a, in: MarkdownParser.parse(text), text: text as NSString))
        workspace.todos.shifts.record(other, from: "510", to: "511", at: 0)
        await workspace.deleteTodo(a)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(text.utf8))
    }

    func testHistoryExpiryClearsRewrites() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n- [ ] A\n    Mine\n- [ ] Z\n    Work\n")
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        await workspace.deleteTodo(start.reference)?.value
        await rereadTodos(workspace)
        let a = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "A" }).reference
        await workspace.changeTodoLines(a, from: [a.source], to: ["- [ ] B"], actionName: "Rename")?.value
        XCTAssertEqual(workspace.current(a).source, "- [ ] B")
        XCTAssertFalse(workspace.todoRewrites.isEmpty)
        let other = library.appendingPathComponent("Other.md")
        for i in 0..<511 { workspace.todos.shifts.record(other, from: "\(i)", to: "\(i + 1)", at: 0) }
        XCTAssertTrue(workspace.todoRewrites.isEmpty)
        XCTAssertEqual(workspace.current(a).source, a.source)
    }

    func testTodoFaultEarlierDeleteMovesBothTwins() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n" + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let first = try listedCall(workspace, line: 1)
        let second = try listedCall(workspace, line: 3)
        rename(first, in: workspace)
        await workspace.deleteTodo(start.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call Lee\n    Home\n- [ ] Call\n    Work\n")
        await workspace.deleteTodo(second.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call Lee\n    Home\n")
    }

    func testTodoFaultAddingALineUnderAnEarlierRowThenActingOnBothTwins() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n" + twins)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let first = try listedCall(workspace, line: 1)
        let second = try listedCall(workspace, line: 3)
        rename(first, in: workspace)
        workspace.changeTodoLines(start.reference, from: [start.todo.source], to: [start.todo.source, "    Before"], actionName: "Edit")
        workspace.setTodoDone(first.reference, true)
        await workspace.deleteTodo(second.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Start\n    Before\n- [x] Call Lee\n    Home\n")
    }

    func testUniqueRowFollowsInsertionAndRemovalUnderAnEarlierTodo() async throws {
        let workspace = try await listedWorkspace("- [ ] Start\n- [ ] Call\n")
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Start" })
        let call = try listedCall(workspace, line: 1)
        let under = [start.todo.source, "    Before"]
        rename(call, in: workspace)
        await workspace.changeTodoLines(start.reference, from: [start.todo.source], to: under, actionName: "Edit")?.value
        await workspace.setTodoDone(call.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Start\n    Before\n- [x] Call Lee\n")
        await workspace.changeTodoLines(start.reference, from: under, to: [start.todo.source], actionName: "Edit")?.value
        await workspace.untickTodo(call.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Start\n- [ ] Call Lee\n")
    }

    func testRenameToEachNeighbourThenDeleteTheEditedRow() async throws {
        let workspace = try await listedWorkspace("- [ ] A\n- [ ] B\n- [ ] C\n    Keep\n")
        let first = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "A" })
        let edit = TodoEditing(workspace: workspace, item: first)
        edit.title = "B"
        edit.end()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] B\n- [ ] B\n- [ ] C\n    Keep\n")
        await rereadTodos(workspace)
        let next = try XCTUnwrap(workspace.todos.items.first { FileNode.samePath($0.url, trip) && $0.todo.line == 0 })
        XCTAssertEqual(next.todo.source, "- [ ] B")
        let again = TodoEditing(workspace: workspace, item: next)
        again.title = "C"
        again.end()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] C\n- [ ] B\n- [ ] C\n    Keep\n")
        let shown = try XCTUnwrap(workspace.todos.items.first { FileNode.samePath($0.url, trip) && $0.todo.line == 0 })
        XCTAssertEqual(shown.todo.source, "- [ ] C")
        await workspace.deleteTodo(shown.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] B\n- [ ] C\n    Keep\n")
    }

    func testQueuedDeleteThenTickAndUntickKeepsHistoryClosed() async throws {
        let home = "- [ ] A\n    Home\n    Phone\n"
        let work = "- [ ] A\n    Work\n    Address\n"
        let history = "- [x] A\n    History\n"
        let workspace = try await listedWorkspace("- [ ] S\n" + home + work + history)
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "S" })
        let kept = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "A" && $0.todo.line == 4 })
        workspace.deleteTodo(start.reference)
        workspace.setTodoDone(kept.reference, true)
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), home + "- [x] A\n    Work\n    Address\n" + history)
        await workspace.untickTodo(kept.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), home + work + history)
    }

    func testTickUntickAndTickAgainBesideAnOpenTwin() async throws {
        let workspace = try await listedWorkspace(twins)
        let first = try listedCall(workspace, line: 0)
        let ticked = "- [x] Call\n    Home\n- [ ] Call\n    Work\n"
        await workspace.setTodoDone(first.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), ticked)
        await workspace.untickTodo(first.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), twins)
        await workspace.setTodoDone(first.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), ticked)
    }

    func testUndoTickBesideADoneTwin() async throws {
        let original = "- [ ] Call\n    Home\n- [x] Call\n    History\n"
        let workspace = try await listedWorkspace(original)
        let first = try listedCall(workspace, line: 0)
        await workspace.setTodoDone(first.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n- [x] Call\n    History\n")
        XCTAssertTrue(workspace.fileUndoManager.canUndo)
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), original)
    }

    func testUniqueQuickChainThroughTheOldRowAfterDeletion() async throws {
        let workspace = try await listedWorkspace("- [ ] S\n- [ ] A\n")
        let start = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "S" })
        let original = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "A" })
        let edit = TodoEditing(workspace: workspace, item: original)
        edit.title = "B"
        edit.end()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] S\n- [ ] B\n")
        await workspace.deleteTodo(start.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] B\n")
        let kept = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "B" })
        XCTAssertEqual(kept.todo.line, 1)
        let again = TodoEditing(workspace: workspace, item: kept)
        again.title = "C"
        again.end()
        await workspace.todosWritten()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] C\n")
        await workspace.setTodoDone(original.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] C\n")
    }

    func testQuickChangesThroughTheOriginalRow() async throws {
        let workspace = try await listedWorkspace(twins)
        let first = try listedCall(workspace, line: 0)
        rename(first, in: workspace)
        await workspace.setTodo(first.reference, due: TodoDue(year: 2099, month: 1, day: 2), place: nil)?.value
        let dated = "- [ ] Call Lee 📅 2099-01-02\n    Home\n- [ ] Call\n    Work\n"
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), dated)
        workspace.setTodoDone(first.reference, true)
        await workspace.untickTodo(first.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), dated)
        workspace.setTodo(first.reference, due: nil, place: nil)
        await workspace.deleteTodo(first.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Call\n    Work\n")
    }

    func testTodoFaultLooseTwins() async throws {
        let workspace = try await listedWorkspace(twins)
        let url = await workspace.looseTodos.fileURL()
        let read = expectation(description: "Loose checklist read")
        let previous = workspace.looseTodos.onRead
        workspace.looseTodos.onRead = { [weak workspace] snapshot in
            previous?(snapshot)
            guard snapshot.text == self.twins else { return }
            workspace?.looseTodos.onRead = previous
            read.fulfill()
        }
        try Data(twins.utf8).write(to: url)
        workspace.looseTodos.read()
        await fulfillment(of: [read], timeout: TestRun.patience)
        await workspace.todos.finishReads()
        let rows = workspace.todos.items.filter(\.isLoose)
        let first = try XCTUnwrap(rows.first)
        let second = try XCTUnwrap(rows.last)
        XCTAssertEqual(rows.map(\.todo.line), [0, 2])
        rename(first, in: workspace)
        await workspace.deleteTodo(second.reference)?.value
        XCTAssertEqual(try String(contentsOf: second.url, encoding: .utf8), "- [ ] Call Lee\n    Home\n")
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), twins)
    }

    func testTodoFaultTwinsInTheEditor() async throws {
        let workspace = try await listedWorkspace(twins)
        let first = try listedCall(workspace, line: 0)
        let second = try listedCall(workspace, line: 2)
        workspace.open(trip)
        let note = try XCTUnwrap(workspace.note)
        if !note.isLoaded {
            let loaded = expectation(description: "Note loaded")
            let show = note.onLoad
            note.onLoad = { text in
                show?(text)
                loaded.fulfill()
            }
            await fulfillment(of: [loaded], timeout: TestRun.patience)
        }
        XCTAssertTrue(workspace.editorShowing(trip) === workspace.editor)
        workspace.setTodoDone(first.reference, true)
        workspace.deleteTodo(second.reference)
        XCTAssertEqual(workspace.editor.text, "- [x] Call\n    Home\n")
        await note.saved()
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [x] Call\n    Home\n")
    }

    // MARK: - The checked row that stays in To-dos for three seconds

    private func checkTickedRepeat(_ rule: String, next: String, open: Bool, reread: Bool) async throws {
        let source = "- [ ] Stretch 🔁 " + rule
        let successor = "- [ ] Stretch 🔁 " + next
        let done = "- [x] Stretch 🔁 \(rule) ✅ \(TodoDay.today)"
        let details = "    - [ ] Warm up\n    Five minutes\n"
        let older = done + "\n    Yesterday's notes\n"
        let original = source + "\n" + details + older
        let checked = successor + "\n" + done + "\n" + details + older
        let deleted = successor + "\n" + older
        let workspace = try await listedWorkspace(original)
        let item = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source })
        if open {
            workspace.open(trip)
            let note = try XCTUnwrap(workspace.note)
            if !note.isLoaded {
                let loaded = expectation(description: "Loaded repeat")
                let show = note.onLoad
                note.onLoad = { text in show?(text); loaded.fulfill() }
                await fulfillment(of: [loaded], timeout: TestRun.patience)
            }
            XCTAssertTrue(workspace.editorShowing(trip) === workspace.editor)
            #if os(macOS)
            workspace.editor.sessionUndoManager = UndoManager()
            #endif
        }
        let manager = try XCTUnwrap(open ? workspace.editor.textView.undoManager : workspace.fileUndoManager)
        // Separate user events, even when both actions are issued in one turn.
        manager.groupsByEvent = false
        func check(_ expected: String) async throws {
            await workspace.todosWritten()
            if open {
                XCTAssertEqual(Data(workspace.editor.text.utf8), Data(expected.utf8))
                await workspace.note?.saved()
            }
            XCTAssertEqual(try Data(contentsOf: trip), Data(expected.utf8), "\(rule), open \(open), reread \(reread)")
        }

        if open { manager.beginUndoGrouping() }
        let tick = workspace.tickTodoRow(item.reference)
        if open { manager.endUndoGrouping() }
        XCTAssertNotNil(tick)
        var row = item.reference
        if reread {
            try await check(checked)
            await rereadTodos(workspace)
            let fresh = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == successor })
            // With the same ID the live item supplies the checked row. Otherwise the view keeps the old one.
            if fresh.id == item.id { row = fresh.reference }
        }
        if open { manager.beginUndoGrouping() }
        workspace.deleteTodo(row, ticked: tick)
        if open { manager.endUndoGrouping() }
        try await check(deleted)
        XCTAssertTrue(manager.canUndo)
        manager.undo()
        if open { workspace.saveNote(showing: trip) }
        try await check(checked)
        XCTAssertTrue(manager.canRedo)
        manager.redo()
        if open { workspace.saveNote(showing: trip) }
        try await check(deleted)
    }

    private func checkRepeatDates(open: Bool, reread: Bool) async throws {
        let tomorrow = TodoDay.today.adding(days: 1)
        try await checkTickedRepeat("every day", next: "every day", open: open, reread: reread)
        try await checkTickedRepeat("every day 📅 2099-01-02", next: "every day 📅 2099-01-03", open: open, reread: reread)
        for day in [TodoDay.today, tomorrow] {
            try await checkTickedRepeat("every day when done 📅 \(day)", next: "every day when done 📅 \(tomorrow)", open: open, reread: reread)
        }
    }

    func testDeleteTickedRepeat() async throws { try await checkRepeatDates(open: false, reread: false) }
    func testDeleteTickedRepeatAfterRead() async throws { try await checkRepeatDates(open: false, reread: true) }
    func testDeleteTickedRepeatInEditor() async throws { try await checkRepeatDates(open: true, reread: false) }
    func testDeleteTickedRepeatInEditorAfterRead() async throws { try await checkRepeatDates(open: true, reread: true) }

    private func repeatBetweenOpenAndDone() async throws -> (workspace: Workspace, row: TodoReference, original: Data, checked: Data, deleted: Data) {
        let source = "- [ ] Stretch 🔁 every day\r\n"
        let done = "- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\r\n"
        let older = done + "    Keep me"
        let original = source + source + older
        let workspace = try await listedWorkspace(original)
        let row = try XCTUnwrap(workspace.todos.items.first { FileNode.samePath($0.url, trip) && $0.todo.line == 1 }).reference
        return (workspace, row, Data(original.utf8), Data((source + done + older).utf8), Data((source + older).utf8))
    }

    func testDeleteTickedRepeatWithNextAlreadyAboveAndOlderDoneBelow() async throws {
        let (workspace, row, _, checked, deleted) = try await repeatBetweenOpenAndDone()
        let manager = workspace.fileUndoManager
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        // Delete is a second user event. The tick's Undo group closes independently of its file write.
        try await until { manager.groupingLevel == 0 }
        await workspace.deleteTodo(row, ticked: tick)?.value
        try await until { manager.groupingLevel == 0 }
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
        manager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), checked)
        XCTAssertTrue(manager.canUndo, "The tick is still a separate step")
        manager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
    }

    func testTickAndDeleteRepeatInOneUndoGroup() async throws {
        let (workspace, row, original, _, deleted) = try await repeatBetweenOpenAndDone()
        let manager = workspace.fileUndoManager
        manager.groupsByEvent = false
        manager.beginUndoGrouping()
        let tick = workspace.tickTodoRow(row)
        if let tick { workspace.deleteTodo(row, ticked: tick) }
        manager.endUndoGrouping()
        XCTAssertNotNil(tick)
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
        manager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), original)
        manager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), deleted)
    }

    func testPlainRepeatTickUndoRedoWithNextAlreadyAboveAndOlderDoneBelow() async throws {
        let (workspace, row, original, checked, _) = try await repeatBetweenOpenAndDone()
        let manager = workspace.fileUndoManager
        await workspace.setTodoDone(row, true)?.value
        XCTAssertEqual(try Data(contentsOf: trip), checked)
        manager.undo()
        await workspace.todosWritten()
        // Reopening the older completion instead would give the same byte count.
        XCTAssertEqual(try Data(contentsOf: trip), original)
        manager.redo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), checked)
    }

    func testNotDoneOnTickedRepeat() async throws {
        let source = "- [ ] Stretch 🔁 every day"
        let original = source + "\r\n    Five minutes\r\n"
        let workspace = try await listedWorkspace(original)
        let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source }).reference
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        await workspace.untickTodo(row, to: .open, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(original.utf8))
    }

    func testDeleteTickedRepeatWhenTickWriteFails() async throws {
        let original = "- [ ] Stretch 🔁 every day\n- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\n    Keep me\n"
        let workspace = try await listedWorkspace(original)
        let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == "- [ ] Stretch 🔁 every day" }).reference
        let path = HiddenFolders.withoutPrivate(trip.path)
        FileOperations.failNextWrite.withLock { _ = $0.insert(path) }
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        await workspace.deleteTodo(row, ticked: tick)?.value
        XCTAssertNil(FileOperations.failNextWrite.withLock { $0.remove(path) })
        XCTAssertEqual(try Data(contentsOf: trip), Data(original.utf8))
    }

    func testDeleteTickedRepeatAfterDetailsChanged() async throws {
        let workspace = try await listedWorkspace("- [ ] Stretch 🔁 every day\n    Warm up\n")
        let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == "- [ ] Stretch 🔁 every day" }).reference
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        await workspace.todosWritten()
        let changed = "- [ ] Stretch 🔁 every day\n- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\n    New instructions\n"
        try changed.write(to: trip, atomically: true, encoding: .utf8)
        await workspace.deleteTodo(row, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(changed.utf8))
        await workspace.untickTodo(row, to: .open, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(changed.utf8))
    }

    private enum InterveningChange { case repeatTick, ordinaryTick, typing }

    private func checkRepeatAfterChange(_ change: InterveningChange, open: Bool, delete: Bool) async throws {
        let source = "- [ ] Stretch 🔁 every day"
        let details = "    - [ ] Warm up\n    Five minutes\n"
        let done = "- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\n"
        let other = change == .repeatTick ? "- [ ] Read 🔁 every week" : "- [ ] Read"
        // The second tick is above the first, so a new occurrence also moves the first completion.
        let original = other + "\n" + source + "\n" + details
        let workspace = try await listedWorkspace(original)
        let first = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source }).reference
        let second = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == other }).reference
        if open {
            workspace.open(trip)
            let note = try XCTUnwrap(workspace.note)
            if !note.isLoaded {
                let loaded = expectation(description: "Loaded repeats")
                let show = note.onLoad
                note.onLoad = { text in show?(text); loaded.fulfill() }
                await fulfillment(of: [loaded], timeout: TestRun.patience)
            }
            XCTAssertTrue(workspace.editorShowing(trip) === workspace.editor)
        }
        let tick = try XCTUnwrap(workspace.tickTodoRow(first))
        let prefix: String
        switch change {
        case .repeatTick:
            XCTAssertNotNil(workspace.tickTodoRow(second))
            prefix = other + "\n- [x] Read 🔁 every week ✅ \(TodoDay.today)\n"
        case .ordinaryTick:
            XCTAssertNil(workspace.tickTodoRow(second))
            prefix = "- [x] Read\n"
        case .typing:
            await workspace.todosWritten()
            let added = "New paragraph\n\n"
            if open {
                XCTAssertTrue(workspace.editor.replace(NSRange(location: 0, length: 0), with: added))
            } else {
                let text = try String(contentsOf: trip, encoding: .utf8)
                XCTAssertEqual(text, other + "\n" + source + "\n" + done + details)
                try (added + text).write(to: trip, atomically: true, encoding: .utf8)
            }
            prefix = added + other + "\n"
        }
        if delete {
            await workspace.deleteTodo(first, ticked: tick)?.value
        } else {
            await workspace.untickTodo(first, to: .open, ticked: tick)?.value
        }
        let expected = Data((prefix + source + "\n" + (delete ? "" : details)).utf8)
        if open {
            XCTAssertEqual(Data(workspace.editor.text.utf8), expected)
            await workspace.note?.saved()
        }
        XCTAssertEqual(try Data(contentsOf: trip), expected, "\(change), open \(open), delete \(delete)")
    }

    func testNotDoneAfterAnotherChange() async throws {
        for open in [false, true] {
            for change in [InterveningChange.repeatTick, .ordinaryTick, .typing] {
                try await checkRepeatAfterChange(change, open: open, delete: false)
            }
        }
    }

    func testDeleteTickedRepeatAfterAnotherChange() async throws {
        for open in [false, true] {
            for change in [InterveningChange.repeatTick, .ordinaryTick, .typing] {
                try await checkRepeatAfterChange(change, open: open, delete: true)
            }
        }
    }

    func testDeleteThroughCheckedRowAfterUndoLeavesOpenRepeatAlone() async throws {
        let source = "- [ ] Stretch 🔁 every day"
        let workspace = try await listedWorkspace(source)
        let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source }).reference
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        await workspace.todosWritten()
        workspace.fileUndoManager.undo()
        await workspace.todosWritten()
        XCTAssertEqual(try Data(contentsOf: trip), Data(source.utf8))
        await workspace.deleteTodo(row, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(source.utf8))
    }

    func testChangedNoteWithTwoIdenticalDoneLinesRefusesBothActions() async throws {
        let source = "- [ ] Stretch 🔁 every day"
        let done = "- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\n"
        let workspace = try await listedWorkspace(source + "\n    Warm up\n")
        let row = try XCTUnwrap(workspace.todos.items.first { $0.todo.source == source }).reference
        let tick = try XCTUnwrap(workspace.tickTodoRow(row))
        await workspace.todosWritten()
        // Even matching details at the saved line do not resolve a duplicate header in a changed note.
        let changed = source + "\n" + done + "    Warm up\n" + done + "    Different details\n"
        try changed.write(to: trip, atomically: true, encoding: .utf8)
        await workspace.deleteTodo(row, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(changed.utf8))
        await workspace.untickTodo(row, to: .open, ticked: tick)?.value
        XCTAssertEqual(try Data(contentsOf: trip), Data(changed.utf8))
    }
    #endif

    // MARK: - Deleting

    func testDeletingATodoInItsFileAndUndo() async throws {
        let workspace = try await makeWorkspace()
        let original = try String(contentsOf: doctor, encoding: .utf8)
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        let task = workspace.deleteTodo(call.reference)
        // To-dos lets it go at once, before the note is written.
        XCTAssertFalse(workspace.todos.items.contains { $0.todo.text == "Call Dr. Weber" })
        await task?.value
        XCTAssertEqual(try String(contentsOf: doctor, encoding: .utf8), "# Doctor\n\n- [x] Book the taxi\n", "with the line under it")

        // One Undo puts both lines back, and To-dos lists it again; Redo deletes it again.
        let manager = workspace.fileUndoManager
        XCTAssertEqual(manager.undoActionName, "Delete To-do")
        manager.undo()
        try await until { (try? String(contentsOf: doctor, encoding: .utf8)) == original }
        try await until { workspace.todos.items.contains { $0.todo.text == "Call Dr. Weber" } }
        XCTAssertEqual(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" }?.todo.notes, ["• ask about the results"])
        XCTAssertTrue(manager.canRedo)
        manager.redo()
        try await until { (try? String(contentsOf: doctor, encoding: .utf8)) == "# Doctor\n\n- [x] Book the taxi\n" }
        manager.undo()
        try await until { (try? String(contentsOf: doctor, encoding: .utf8)) == original }

        // Undo at once, before the deletion is written, waits for it.
        let pack = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Pack the adapter" })
        workspace.deleteTodo(pack.reference)
        manager.undo()
        await workspace.lastTodoWrite?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n")

        // Gone from the note meanwhile: nothing changes, nothing to undo, and the list shows the note as it is.
        try "- [ ] Print the tickets 📅 2099-01-02\n".write(to: trip, atomically: true, encoding: .utf8)
        let undos = manager.canUndo ? manager.undoActionName : nil
        await workspace.deleteTodo(pack.reference)?.value
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Print the tickets 📅 2099-01-02\n")
        XCTAssertEqual(manager.canUndo ? manager.undoActionName : nil, undos)
    }

    func testDeletingATodoInTheOpenNoteDeletesItInItsEditor() async throws {
        let workspace = try await makeWorkspace()
        workspace.open(doctor)
        try await until { workspace.note?.isLoaded == true }
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        workspace.deleteTodo(call.reference)
        XCTAssertEqual(workspace.editor.text, "# Doctor\n\n- [x] Book the taxi\n")
        XCTAssertFalse(workspace.todos.items.contains { $0.todo.text == "Call Dr. Weber" })
    }

    #if os(macOS)
    /// The note open in a window of its own: the edit is made there, and To-dos' own Undo takes it back and Redo deletes
    /// it again, as one step each.
    func testDeletingATodoWhoseNoteIsOpenInItsOwnWindow() async throws {
        let workspace = try await makeWorkspace()
        workspace.showTodos()
        let original = try String(contentsOf: doctor, encoding: .utf8)
        FileWindows.shared.open(doctor)
        let controller = try XCTUnwrap(FileWindows.shared.windows.compactMap { $0.windowController as? FileWindowController }.first { FileNode.samePath($0.url, doctor) })
        defer { controller.window?.close() }
        try await until { controller.isLoaded }
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        workspace.deleteTodo(call.reference)
        XCTAssertEqual(controller.editor.text, "# Doctor\n\n- [x] Book the taxi\n")
        let manager = workspace.fileUndoManager
        XCTAssertFalse(manager === controller.window?.undoManager, "another window's")
        try await until { manager.groupingLevel == 0 }
        XCTAssertEqual(manager.undoActionName, "Delete To-do")
        manager.undo()
        XCTAssertEqual(controller.editor.text, original)
        try await until { manager.groupingLevel == 0 }
        XCTAssertTrue(manager.canRedo)
        manager.redo()
        XCTAssertEqual(controller.editor.text, "# Doctor\n\n- [x] Book the taxi\n")
    }
    #endif

    // MARK: - Repeating to-dos

    private var plants: URL { library.appendingPathComponent("Plants.md") }
    private let repeating = "- [ ] Water the plants 🔁 every week ⏰ 2099-01-05 18:00\n    - the fern too\n- [ ] Call mum\n"
    private var repeatingTicked: String {
        "- [ ] Water the plants 🔁 every week ⏰ 2099-01-12 18:00\n- [x] Water the plants 🔁 every week ⏰ 2099-01-05 18:00 ✅ \(TodoDay.today)\n    - the fern too\n- [ ] Call mum\n"
    }

    private func dues(_ workspace: Workspace) -> [Int?] {
        workspace.todos.items.filter { $0.todo.text == "Water the plants" }.map(\.todo.due?.day)
    }

    func testTickingARepeatingTodoInItsFileWritesTheNextOne() async throws {
        try repeating.write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        let water = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Water the plants" })
        let before = try XCTUnwrap(workspace.todoJobs().first { $0.source == water.todo.source })
        XCTAssertEqual(workspace.todoJobIdentifiers(of: water.reference), [before.identifier])
        // The next one's notification, put in at once, is named as the to-dos' own scheduling names it later.
        let nextJob = try XCTUnwrap(workspace.todoJob(for: TodoReference(url: plants, line: 0, source: "- [ ] Water the plants 🔁 every week ⏰ 2099-01-12 18:00"), asItWillBe: true))

        await workspace.setTodoDone(water.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), repeatingTicked)
        // To-dos lists the next one in its place, and its notification is the next one's.
        XCTAssertEqual(dues(workspace), [12])
        try await until { workspace.todoJobs().contains { $0.source.contains("2099-01-12") } }
        XCTAssertFalse(workspace.todoJobs().contains { $0.identifier == before.identifier }, "the done one reminds no more")
        let next = try XCTUnwrap(workspace.todoJobs().first { $0.source.contains("2099-01-12") })
        XCTAssertEqual(next.date, TodoDue(year: 2099, month: 1, day: 12, hour: 18, minute: 0).date())
        XCTAssertEqual(next.identifier, nextJob.identifier)
        XCTAssertEqual(next.date, nextJob.date)
        workspace.readAgain([library])
        try await until { workspace.todos.items.contains { $0.todo.text == "Water the plants" && $0.modified != water.modified } }
        XCTAssertEqual(workspace.todoJobs().first { $0.source.contains("2099-01-12") }?.identifier, nextJob.identifier, "and once the note is read again")

        // One Undo takes back both lines, and Redo brings them again.
        let manager = workspace.fileUndoManager
        XCTAssertEqual(manager.undoActionName, "Check")
        manager.undo()
        try await until { (try? String(contentsOf: self.plants, encoding: .utf8)) == self.repeating }
        manager.redo()
        try await until { (try? String(contentsOf: self.plants, encoding: .utf8)) == self.repeatingTicked }
        try await until { self.dues(workspace) == [12] }

        // Unticked in To-dos while it still shows ticked: it is as it was, without the next one.
        await workspace.untickTodo(water.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), repeating)
        try await until { self.dues(workspace) == [5] }
        // Ticked again: one next one.
        await workspace.setTodoDone(water.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), repeatingTicked)
    }

    func testTheNextOnesReminderComesOnceTheTickIsWritten() async throws {
        try repeating.write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        let water = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Water the plants" })
        let next = "- [ ] Water the plants 🔁 every week ⏰ 2099-01-12 18:00"
        // Changed on another device before the tick is written: nothing is ticked, and the reminders stay as they are.
        let elsewhere = repeating.replacingOccurrences(of: "Water the plants", with: "Water the ferns")
        try elsewhere.write(to: plants, atomically: true, encoding: .utf8)
        await workspace.setTodoDone(water.reference, true, fromNotification: true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), elsewhere)
        XCTAssertTrue(workspace.remindedOfNext.isEmpty)
        // Written: the next one's reminder, from its notification as it will be before To-dos lists it.
        try repeating.write(to: plants, atomically: true, encoding: .utf8)
        await workspace.setTodoDone(water.reference, true, fromNotification: true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), repeatingTicked)
        XCTAssertEqual(workspace.remindedOfNext.map(\.source), [next])
        XCTAssertEqual(workspace.remindedOfNext.map(\.asItWillBe), [true])
    }

    func testTickingInTheEditorRemindsOfTheNextOneAsListed() async throws {
        try repeating.write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        workspace.open(plants)
        try await until { workspace.note?.isLoaded == true }
        workspace.editor.toggleCheckbox(line: 0)
        XCTAssertEqual(workspace.editor.text, repeatingTicked)
        XCTAssertEqual(workspace.remindedOfNext.map(\.source), ["- [ ] Water the plants 🔁 every week ⏰ 2099-01-12 18:00"])
        XCTAssertEqual(workspace.remindedOfNext.map(\.asItWillBe), [false], "only what To-dos lists, as the to-dos' own scheduling")
    }

    func testTheNextOnesNotificationAsItWillBe() async throws {
        let workspace = try await makeWorkspace()
        let next = "- [ ] Water the plants 🔁 every week ⏰ 2099-01-12 18:00"
        XCTAssertNil(workspace.todoJob(for: TodoReference(url: plants, line: 0, source: next)), "To-dos doesn't list it yet")
        let job = try XCTUnwrap(workspace.todoJob(for: TodoReference(url: plants, line: 0, source: next), asItWillBe: true))
        XCTAssertEqual(job.identifier, Workspace.todoIdentifier(path: plants.path, source: next, notes: ""))
        XCTAssertEqual(job.title, "Water the plants")
        XCTAssertEqual(job.noteName, "Plants")
        XCTAssertNil(workspace.todoJob(for: TodoReference(url: base.appendingPathComponent("Elsewhere.md"), line: 0, source: next), asItWillBe: true),
                     "not in a location")
        workspace.setHidden(library.appendingPathComponent("Archive"), true)
        try await until { !workspace.todos.items.contains { $0.todo.text == "Something old" } }
        XCTAssertNil(workspace.todoJob(for: TodoReference(url: hidden, line: 0, source: next), asItWillBe: true), "in a hidden folder")
    }

    func testATodoWhoseNextOneSaysTheSame() async throws {
        let original = "- [ ] Stretch 🔁 every day\n- [ ] Call mum\n"
        let ticked = "- [ ] Stretch 🔁 every day\n- [x] Stretch 🔁 every day ✅ \(TodoDay.today)\n- [ ] Call mum\n"
        try original.write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        let stretch = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Stretch" })
        await workspace.setTodoDone(stretch.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), ticked)
        // The line it was on is the next one's: what is done to it from To-dos goes there, not into the done one.
        XCTAssertEqual(workspace.current(stretch.reference), stretch.reference)
        XCTAssertEqual(workspace.todos.items.filter { $0.todo.text == "Stretch" }.count, 1)
        // Unticked during its three seconds: as it was.
        await workspace.untickTodo(stretch.reference, to: .open)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), original)
        // Ticked again, then a day from To-dos, and ticked once more: each on the open one.
        await workspace.setTodoDone(stretch.reference, true)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), ticked)
        await workspace.setTodo(stretch.reference, due: TodoDue(year: 2099, month: 1, day: 2), place: nil)?.value
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8), ticked.replacingOccurrences(of: "- [ ] Stretch 🔁 every day\n", with: "- [ ] Stretch 🔁 every day 📅 2099-01-02\n"))
        await workspace.setTodoDone(workspace.current(stretch.reference), true)?.value
        XCTAssertTrue(try String(contentsOf: plants, encoding: .utf8).hasPrefix("- [ ] Stretch 🔁 every day 📅 2099-01-03\n- [x] Stretch 🔁 every day 📅 2099-01-02 ✅ "))
    }

    func testRepeatingTodosInANoteWithCRLF() async throws {
        try "- [ ] Water 🔁 every week 📅 2099-01-05\r\n- [ ] Clean the flat\r\n    - [ ] Hoover 🔁 every week\r\n".write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        let water = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Water" })
        await workspace.setTodoDone(water.reference, true)?.value
        let today = TodoDay.today
        XCTAssertEqual(try String(contentsOf: plants, encoding: .utf8),
                       "- [ ] Water 🔁 every week 📅 2099-01-12\r\n- [x] Water 🔁 every week 📅 2099-01-05 ✅ \(today)\r\n- [ ] Clean the flat\r\n    - [ ] Hoover 🔁 every week\r\n")
        let clean = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Clean the flat" })
        workspace.toggle(0, under: clean)
        try await until {
            (try? String(contentsOf: self.plants, encoding: .utf8))?.hasSuffix("- [ ] Clean the flat\r\n    - [ ] Hoover 🔁 every week\r\n    - [x] Hoover 🔁 every week ✅ \(today)\r\n") == true
        }
    }

    func testARepeatingSubTodoTickedInTodos() async throws {
        try "- [ ] Clean the flat\n    - [ ] Hoover 🔁 every week\n    - [ ] Windows\n".write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        let clean = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Clean the flat" })
        workspace.toggle(0, under: clean)
        let ticked = "- [ ] Clean the flat\n    - [ ] Hoover 🔁 every week\n    - [x] Hoover 🔁 every week ✅ \(TodoDay.today)\n    - [ ] Windows\n"
        try await until { (try? String(contentsOf: self.plants, encoding: .utf8)) == ticked }
        workspace.fileUndoManager.undo()
        try await until { (try? String(contentsOf: self.plants, encoding: .utf8)) == "- [ ] Clean the flat\n    - [ ] Hoover 🔁 every week\n    - [ ] Windows\n" }
    }

    func testTickingARepeatingTodoInTheOpenNote() async throws {
        try repeating.write(to: plants, atomically: true, encoding: .utf8)
        let workspace = try await makeWorkspace()
        workspace.open(plants)
        try await until { workspace.note?.isLoaded == true }
        let water = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Water the plants" })
        workspace.setTodoDone(water.reference, true)
        XCTAssertEqual(workspace.editor.text, repeatingTicked)
        XCTAssertEqual(dues(workspace), [12])
        workspace.untickTodo(water.reference, to: .open)
        XCTAssertEqual(workspace.editor.text, repeating)
        // Written to the file at once, as a notification's Done may have only a moment. The file says what it said at
        // first until the tick is written, which on a busy Mac can be after this looks.
        await workspace.note?.saved()
        try await until { (try? String(contentsOf: self.plants, encoding: .utf8)) == self.repeating }
    }

    // MARK: - Editing in To-dos

    func testEditingATodoAndItsLinesInItsFile() async throws {
        let workspace = try await makeWorkspace()
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        let editing = TodoEditing(workspace: workspace, item: call)
        XCTAssertEqual(editing.title, "Call Dr. Weber", "the words without the time")
        // A line for notes waits under the words, as the to-do has none.
        XCTAssertEqual(editing.lines.map(\.words), ["", "ask about the results"])
        XCTAssertEqual(editing.lines[0].kind, .text)

        // New words, a sub-to-do under them, and the point turned into one with "[ ] ".
        editing.title = "Call Dr. Weber's office"
        editing.addTodo()
        let added = try XCTUnwrap(editing.lines.last)
        editing.lines[editing.lines.count - 1].words = "bring the letter"
        editing.typed(added.id)
        editing.lines[1].words = "[ ] ask about the results"
        editing.typed(editing.lines[1].id)
        editing.commit()
        // The list shows it at once, before the note is read again.
        XCTAssertEqual(workspace.todos.items.first { $0.url == call.url }?.todo.notes, ["○ ask about the results", "○ bring the letter"])
        await workspace.lastTodoWrite?.value
        XCTAssertEqual(try String(contentsOf: doctor, encoding: .utf8),
                       "# Doctor\n\n- [ ] Call Dr. Weber's office ⏰ 2026-10-24 14:00\n    - [ ] ask about the results\n    - [ ] bring the letter\n- [x] Book the taxi\n")

        // Return after a sub-to-do makes the next; Tab takes it in under the one above; an empty one goes again.
        editing.lines[2].selection = TextSelection(insertionPoint: editing.lines[2].words.endIndex)
        XCTAssertTrue(editing.split(editing.lines[2].id))
        editing.lines[3].words = "the blue one"
        editing.indent(editing.lines[3].id)
        XCTAssertEqual(editing.lines[3].depth, 2)
        editing.commit()
        await workspace.lastTodoWrite?.value
        XCTAssertTrue(try String(contentsOf: doctor, encoding: .utf8).contains("    - [ ] bring the letter\n      - [ ] the blue one\n- [x] Book the taxi"))

        // Ticking a sub-to-do in the list; Undo takes it back.
        try await until { workspace.todos.items.first { $0.url == call.url }?.todo.lines.count == 3 }
        let edited = try XCTUnwrap(workspace.todos.items.first { $0.url == call.url })
        workspace.toggle(0, under: edited)
        await workspace.lastTodoWrite?.value
        XCTAssertTrue(try String(contentsOf: doctor, encoding: .utf8).contains("    - [x] ask about the results"))
        workspace.fileUndoManager.undo()
        try await until { (try? String(contentsOf: doctor, encoding: .utf8))?.contains("    - [ ] ask about the results") == true }

        // Lines that changed in the note meanwhile are left alone.
        try "# Doctor\n\n- [ ] Call Dr. Weber's office ⏰ 2026-10-24 14:00\n    - [ ] something else\n".write(to: doctor, atomically: true, encoding: .utf8)
        editing.title = "Call the office"
        editing.commit()
        await workspace.lastTodoWrite?.value
        XCTAssertEqual(try String(contentsOf: doctor, encoding: .utf8), "# Doctor\n\n- [ ] Call Dr. Weber's office ⏰ 2026-10-24 14:00\n    - [ ] something else\n")
    }

    func testNotesTypedUnderATodoAreALineUnderIt() async throws {
        let workspace = try await makeWorkspace()
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        let editing = TodoEditing(workspace: workspace, item: call)
        let original = try String(contentsOf: doctor, encoding: .utf8)
        // Left empty, the line for notes is never written.
        editing.title = "Call Dr. Weber"
        editing.commit()
        XCTAssertEqual(try String(contentsOf: doctor, encoding: .utf8), original)

        // Typed in, it is the first line under the to-do, as far in as the others.
        editing.lines[0].words = "Bring the referral"
        editing.commit()
        await workspace.lastTodoWrite?.value
        XCTAssertEqual(try String(contentsOf: doctor, encoding: .utf8),
                       "# Doctor\n\n- [ ] Call Dr. Weber ⏰ 2026-10-24 14:00\n    Bring the referral\n    - ask about the results\n- [x] Book the taxi\n")

        // A to-do with notes gets no second line for them.
        try await until { workspace.todos.items.first { $0.url == call.url }?.todo.lines.count == 2 }
        let again = TodoEditing(workspace: workspace, item: try XCTUnwrap(workspace.todos.items.first { $0.url == call.url }))
        XCTAssertEqual(again.lines.map(\.words), ["Bring the referral", "ask about the results"])

        // One without lines under it gets one, and loses it again when editing ends with it empty.
        let pack = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Pack the adapter" })
        let packing = TodoEditing(workspace: workspace, item: pack)
        XCTAssertEqual(packing.lines.map(\.words), [""])
        packing.end()
        XCTAssertTrue(packing.lines.isEmpty)
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Pack the adapter\n- [ ] Print the tickets 📅 2099-01-02\n")
    }

    func testWhatIsTypedInATodoIsWrittenAsTheAppQuits() async throws {
        let workspace = try await makeWorkspace()
        let pack = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Pack the adapter" })
        let editing = TodoEditing(workspace: workspace, item: pack)
        workspace.todoEditing = editing
        editing.title = "Pack the adapter and its cable"
        workspace.saveAll(quitting: true)
        XCTAssertEqual(try String(contentsOf: trip, encoding: .utf8), "- [ ] Pack the adapter and its cable\n- [ ] Print the tickets 📅 2099-01-02\n")
    }

    func testEditingATodoInTheOpenNoteChangesItsEditor() async throws {
        let workspace = try await makeWorkspace()
        workspace.open(doctor)
        try await until { workspace.note?.isLoaded == true }
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        let editing = TodoEditing(workspace: workspace, item: call)
        editing.addLineUnderTitle()
        // Shift-Return on the words starts a line of the kind under them, a point here, before the others but after
        // the line for notes, which isn't written while it is empty.
        XCTAssertEqual(editing.lines.map(\.kind), [.text, .bullet, .bullet])
        editing.lines[1].words = "the letter"
        editing.commit()
        XCTAssertEqual(workspace.editor.text, "# Doctor\n\n- [ ] Call Dr. Weber ⏰ 2026-10-24 14:00\n    - the letter\n    - ask about the results\n- [x] Book the taxi\n")
        // A date set from its buttons in between keeps what is typed after it.
        workspace.moveTodo(editing.beforeChanging(), to: Calendar.current.date(from: DateComponents(year: 2099, month: 5, day: 6)))
        editing.title = "Call Dr. Weber again"
        editing.end()
        XCTAssertTrue(workspace.editor.text.hasPrefix("# Doctor\n\n- [ ] Call Dr. Weber again ⏰ 2099-05-06 14:00\n    - the letter\n"))
    }

    func testTodosAndNotesAreGroupedByWhenTheyAreDue() throws {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = .current
        let now = try XCTUnwrap(calendar.date(from: DateComponents(year: 2026, month: 10, day: 23, hour: 12)))
        func item(_ text: String, _ due: TodoDue?, place: TodoPlace? = nil) -> TodoList.Item {
            TodoList.Item(url: URL(fileURLWithPath: "/n/\(text).md"), note: text, modified: nil,
                          todo: Todo(line: 0, source: "- [ ] " + text, text: text, due: due, place: place))
        }
        let items = [
            item("late", TodoDue(year: 2026, month: 10, day: 23, hour: 9, minute: 0)),
            item("today", TodoDue(year: 2026, month: 10, day: 23)),
            item("tonight", TodoDue(year: 2026, month: 10, day: 23, hour: 20, minute: 0)),
            item("yesterday", TodoDue(year: 2026, month: 10, day: 22)),
            item("tomorrow", TodoDue(year: 2026, month: 10, day: 24, hour: 8, minute: 0)),
            item("week", TodoDue(year: 2026, month: 10, day: 30)),
            item("later", TodoDue(year: 2026, month: 10, day: 31)),
            item("someday", nil),
            item("pharmacy", nil, place: TodoPlace(name: "Pharmacy", latitude: 1, longitude: 2)),
        ]
        let note = NoteReminderRow(reminder: Reminder(id: UUID(), note: "n/Doctor.md", date: calendar.date(byAdding: .hour, value: 3, to: now)), url: nil, name: "Doctor")
        let sections = TodoGroups.sections(todos: items, notes: [note], now: now, calendar: calendar)
        func names(_ kind: TodoSection.Kind) -> [String] {
            sections.first { $0.kind == kind }?.rows.map { row in
                switch row {
                case .todo(let item): item.todo.text
                case .note(let note): note.name
                }
            } ?? []
        }
        XCTAssertEqual(sections.map(\.kind), [.overdue, .today, .tomorrow, .week, .later, .someday])
        XCTAssertEqual(names(.overdue), ["yesterday", "late"])
        XCTAssertEqual(names(.today), ["today", "Doctor", "tonight"], "a day without a time first, then by time")
        XCTAssertEqual(names(.tomorrow), ["tomorrow"])
        XCTAssertEqual(names(.week), ["week"])
        XCTAssertEqual(names(.later), ["later"])
        XCTAssertEqual(names(.someday), ["someday", "pharmacy"])
        XCTAssertNil(TodoSection.day(for: .overdue, now: now, calendar: calendar), "nothing can be dragged into Overdue")
        XCTAssertEqual(TodoSection.day(for: .tomorrow, now: now, calendar: calendar), calendar.date(from: DateComponents(year: 2026, month: 10, day: 24)))
        XCTAssertEqual(TodoSection.day(for: .someday, now: now, calendar: calendar), .some(nil))
    }

    func testNotificationsOfTodosWithAReminder() async throws {
        let workspace = try await makeWorkspace()
        let jobs = workspace.todoJobs()
        XCTAssertEqual(jobs.map(\.title).sorted(), ["Call Dr. Weber", "Print the tickets"])
        let call = try XCTUnwrap(jobs.first { $0.title == "Call Dr. Weber" })
        XCTAssertEqual(call.body, "• ask about the results")
        XCTAssertEqual(call.noteName, "Doctor")
        XCTAssertTrue(call.identifier.hasPrefix(ReminderNotifications.todoPrefix))
        XCTAssertEqual(call.subtitle(forPlace: false), TodoDue(year: 2026, month: 10, day: 24, hour: 14, minute: 0).date().formatted(date: .omitted, time: .shortened) + " · Doctor")
        let tickets = try XCTUnwrap(jobs.first { $0.title == "Print the tickets" })
        XCTAssertEqual(Calendar.current.component(.hour, from: try XCTUnwrap(tickets.date)), TodoDue.dayAlertHour, "a day without a time reminds in the morning")
        XCTAssertEqual(workspace.todoJobs().map(\.identifier), jobs.map(\.identifier), "the same each time")
    }

    /// Remind Me in 1 Hour puts a notification in at once, named as the to-do's own will be, so the two are one.
    func testRemindingAgainNamesTheNotificationAsTheTodoWillBe() async throws {
        let workspace = try await makeWorkspace()
        let call = try XCTUnwrap(workspace.todos.items.first { $0.todo.text == "Call Dr. Weber" })
        let date = try XCTUnwrap(Calendar.current.date(from: DateComponents(year: 2099, month: 1, day: 2, hour: 15, minute: 30)))
        let later = workspace.remindOfTodoAgain(call.reference, at: date, notes: call.todo.notes.joined(separator: "\n"))
        await later.task?.value
        XCTAssertTrue(try String(contentsOf: doctor, encoding: .utf8).contains("- [ ] Call Dr. Weber ⏰ 2099-01-02 15:30"))
        try await until { workspace.todos.items.contains { $0.todo.text == "Call Dr. Weber" && $0.todo.due?.year == 2099 } }
        XCTAssertTrue(workspace.todoJobs().contains { $0.identifier == later.identifier })
    }

    /// A place reminds you once: what was waiting and isn't any more has come, and isn't scheduled again.
    func testAPlaceRemindsOnce() {
        let defaults = UserDefaults.standard
        defer { ["armedPlaces", "firedPlaces"].forEach(defaults.removeObject(forKey:)) }
        defaults.set(["todo.a.place", "todo.b.place", "reminder.X.place"], forKey: "armedPlaces")
        defaults.set([String](), forKey: "firedPlaces")
        // a came (it isn't waiting any more); b still waits; the note's place belongs to the other scheduling.
        XCTAssertEqual(ReminderNotifications.firedPlaces(prefix: "todo.", pending: ["todo.b.place"]), ["todo.a.place"])
        XCTAssertEqual(ReminderNotifications.firedPlaces(prefix: "reminder.", pending: ["reminder.X.place"]), [])
        XCTAssertEqual(ReminderNotifications.firedPlaces(prefix: "todo.", pending: []), ["todo.a.place", "todo.b.place"], "b has come since")
    }

    func testANoteReminderAtAPlace() async throws {
        let workspace = try await makeWorkspace()
        let pharmacy = TodoPlace(name: "Pharmacy", latitude: 52.52, longitude: 13.4, leaving: true)
        workspace.setReminder(for: doctor, at: nil, place: pharmacy)
        let reminder = try XCTUnwrap(workspace.reminder(for: doctor))
        XCTAssertNil(reminder.date)
        XCTAssertEqual(reminder.place, pharmacy)
        XCTAssertEqual(reminder.text, "Leaving Pharmacy")
        XCTAssertFalse(reminder.isOverdue)
        workspace.setReminder(for: doctor, at: nil, place: nil)
        XCTAssertNil(workspace.reminder(for: doctor), "neither a time nor a place: no reminder")
    }
}
