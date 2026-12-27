import Foundation
import Synchronization

/// To-dos in no note (`LooseTodos`): added in To-dos, changed there as any other, and moved into a note from there.
extension Workspace {
    /// Whether a file is the one with the to-dos in no note.
    func isLoose(_ url: URL) -> Bool {
        looseTodos.url.map { FileNode.samePath($0, url) } ?? false
    }

    // MARK: - Adding

    /// Adds a to-do in no note after the others, due on `day` (nil: without a date), and shows it in To-dos at once,
    /// without words yet, to type them in. Undo comes once it has them (`keepNewTodo`). Nil while the to-dos in no note
    /// are still being looked up.
    func addTodo(due day: Date?) -> TodoList.Item? {
        guard let url = looseTodos.url else {
            NotebookKit.beep()
            return nil
        }
        let source = "- [ ]" + (day.map { " " + TodoDue($0, time: false).markdown } ?? "")
        let shifts = todos.shifts
        let snapshot = looseTodos.snapshot
        // Where it will be, as far as is known here: the file may have changed since it was read, and others just added
        // may not have been read yet.
        let after = todos.items.filter(\.isLoose).map { $0.todo.line + $0.todo.lines.count + 1 }.max() ?? 0
        let line = max(LooseTodos.adding([source], to: snapshot?.text ?? "").line, after)
        guard let todo = TodoList.todo([source], line: line) else { return nil }
        let addition = TodoList.Addition()
        let item = TodoList.Item(url: url, note: "", modified: snapshot?.modified, todo: todo, isLoose: true, addition: addition)
        todos.add(item)
        writeTodoChange(in: url, { LooseTodos.append([source], to: url, addition: addition, shifts: shifts) == nil ? .failed : .written }, failed: { [weak self] in
            self?.todos.unpatch(addition)
        }, whenWritten: nil)
        return item
    }

    /// A to-do just added was given words: Undo takes it away as it is now, with what was typed in it.
    func keepNewTodo(_ todo: TodoReference) {
        keepTodoChangeForUndo(String(localized: "New To-do", bundle: .module)) { [weak self] in self?.deleteTodo(todo) }
    }

    /// A to-do just added that was left without words goes again, as if it had never been added, and so does the note
    /// made for it in a folder.
    func dropNewTodo(_ todo: TodoReference) {
        guard let addition = todo.addition, addition.claimDrop() else { return }
        let hide: @MainActor () -> Void = { [todos] in
            let line = addition.written?.line
            guard let row = todos.items.first(where: {
                ($0.addition === addition || ($0.addition == nil && $0.todo.line == line)) &&
                FileNode.samePath($0.url, todo.url) && $0.todo.source == todo.source && $0.todo.text.isEmpty && $0.todo.lines.isEmpty
            }) else { return }
            var shown = todo
            shown.line = row.todo.line
            todos.patch(shown, to: nil, under: nil)
        }
        let remove: @Sendable (NSString, MarkdownDocument) -> (range: NSRange, replacement: String)? = { text, document in
            guard let saved = addition.written, text.isEqual(to: saved.text), let line = document.lines[safe: saved.line],
                  text.substring(with: line.range) == todo.source, Todos.parts(of: todo.source)?.words.isEmpty == true,
                  case .listItem(let item) = line.kind, item.isTask, !item.checked,
                  Todos.noteLines(under: saved.line, in: document, string: text).isEmpty else { return nil }
            return Todos.deleting(in: text, document: document, line: saved.line).map { ($0.range, "") }
        }
        // Only a disk write hides the row in advance. The index can't restore an unsaved editor row.
        let editor = editorShowing(todo.url)
        let shifts = todos.shifts
        let hiddenEarly = editor == nil
        if hiddenEarly { hide() }
        let drop: @MainActor (EditorController) -> Void = { [weak self] editor in
            guard let self else { return }
            let name = String(localized: "Delete To-do", bundle: .module)
            if editor.editTodoLines(line: 0, actionName: name, edit: { text, document, _ in remove(text, document) }) {
                if let saved = addition.written { shifts.record(todo.url, from: saved.text, to: editor.text, at: saved.line, deleting: true) }
                if !hiddenEarly { hide() }
                saveNote(showing: todo.url)
            } else if hiddenEarly { todos.unpatch(addition) }
        }
        if let editor, addition.written != nil { return drop(editor) }
        chainTodoWrite { [weak self] in
            guard let self else { return }
            guard let saved = addition.written else { return todos.unpatch(addition) }
            if let editor = editorShowing(todo.url) { return drop(editor) }
            if !hiddenEarly { hide() }
            let outcome = await Task.detached(priority: .userInitiated) { Self.write(todo.url, shifts: shifts, edit: remove) }.value
            if outcome != .written { todos.unpatch(addition) }
            if outcome == .failed { NotebookKit.beep() }
            if isLoose(todo.url) { return looseTodos.read() }
            let folder = todo.url.deletingLastPathComponent()
            if outcome == .written, saved.madeNote, editorShowing(todo.url) == nil,
               await Task.detached(priority: .userInitiated, operation: { FileOperations.removeEmptyNote(todo.url) }).value {
                return showChanges(in: [folder], removing: [todo.url])
            }
            index.refresh(folders: [folder], locations: locations)
        }
    }

    // MARK: - Moving into a note

    /// Moves a to-do in no note, with the lines under it, into a note: after the last to-do of its last checklist, or
    /// at its end (`Todos.inserting`). The note's file is written, which a note open in an editor takes in as it takes
    /// a change from another app, so the move has one Undo, To-dos'. It goes into the note first and only then out of
    /// those in no note: stopped halfway (the app quits, the note can't be written) it is in one or both, never neither.
    /// To-dos shows it under the note's name at once.
    @discardableResult
    func moveTodo(_ todo: TodoReference, toNote note: URL) -> Task<Void, Never>? {
        let todo = current(todo)
        guard isLoose(todo.url), !isLoose(note), let item = looseItem(todo) else {
            NotebookKit.beep()
            return nil
        }
        let note = note.standardizedFileURL
        let lines = [item.todo.source] + item.todo.lines.map(\.source)
        // Where it goes, as far as is known here, to show it there at once.
        let known = editorShowing(note)?.text ?? index.entry(for: note)?.text ?? ""
        let estimate = Todos.inserting(lines, in: known as NSString, document: MarkdownParser.parse(known as NSString))
        var moved = item
        moved.url = note
        // A predicted placement is never a write receipt. Wait for a real read of the destination.
        moved.version = nil
        moved.addition = nil
        moved.unplaced = true
        moved.note = SearchSection.displayName(note)
        moved.modified = index.entry(for: note)?.modified
        moved.isLoose = false
        moved.todo = TodoList.todo([estimate.source] + lines.dropFirst(), line: estimate.line) ?? item.todo
        todos.patch(todo, to: nil, under: nil)
        todos.add(moved)

        let shifts = todos.shifts
        let move = TodoMove(from: todo)
        let undo = keepTodoChangeForUndo(String(localized: "Move to Note", bundle: .module)) { [weak self] in self?.moveBack(move, from: note) }
        func failed() {
            undo.forget()
            todos.unpatch(todo)
            todos.unpatch(moved.reference)
            NotebookKit.beep()
        }
        return chainTodoWrite { [weak self] in
            guard let self else { return }
            // Its lines as they are in the file now.
            guard let lines = await Task.detached(priority: .userInitiated, operation: { Self.lines(of: todo, shifts: shifts) }).value else {
                looseTodos.read()
                return failed()
            }
            let inserted = await Task.detached(priority: .userInitiated) {
                Self.write(note, shifts: shifts) { text, document in
                    let inserting = Todos.inserting(lines, in: text, document: document)
                    move.destination.withLock { $0 = TodoRevision(note, text.replacingCharacters(in: inserting.range, with: inserting.replacement), generation: shifts.generation) }
                    move.placed(line: inserting.line, lines: [inserting.source] + lines.dropFirst())
                    return (inserting.range, inserting.replacement)
                }
            }.value
            index.refresh(folders: [note.deletingLastPathComponent()], locations: locations)
            // The note is gone, or can't be written: the to-do stays where it was.
            guard inserted == .written else {
                move.destination.withLock { $0 = nil }
                return failed()
            }
            #if DEBUG
            await betweenMoveSteps?()
            #endif
            let removed = await Task.detached(priority: .userInitiated) {
                Self.write(todo, shifts: shifts) { text, document, index in
                    // Changed meanwhile, on another device say: it stays as it is now, in both, rather than lose that.
                    guard Self.lines(at: index, in: document, string: text) == lines,
                          let deleting = Todos.deleting(in: text, document: document, line: index) else { return nil }
                    move.removed(deleting.removal)
                    return (deleting.range, "")
                }.outcome
            }.value
            looseTodos.read()
            // Not written, or changed or gone meanwhile: it is in the note, and still among those in no note.
            if removed != .written {
                move.removed(nil)
                todos.unpatch(todo)
            }
        }
    }

    /// The loose row in the layout currently displayed.
    private func looseItem(_ todo: TodoReference) -> TodoList.Item? {
        todos.index(of: todo).map { todos.items[$0] }
    }

    /// A to-do's line and the lines under it as its file has them now, found by what it said; nil when it is gone.
    nonisolated private static func lines(of todo: TodoReference, shifts: TodoShifts) -> [String]? {
        var lines: [String]?
        var error: NSError?
        NSFileCoordinator().coordinate(readingItemAt: todo.url, options: [], error: &error) { url in
            guard let data = try? Data(contentsOf: url), let text = NoteDocument.decode(data) else { return }
            let string = text as NSString
            let document = MarkdownParser.parse(string)
            guard let index = shifts.find(todo, in: document, text: string) else { return }
            lines = Self.lines(at: index, in: document, string: string)
        }
        return lines
    }

    /// The lines of the to-do on line `index`: its own and those under it.
    nonisolated private static func lines(at index: Int, in document: MarkdownDocument, string: NSString) -> [String] {
        let under = Todos.noteLines(under: index, in: document, string: string)
        return ([index] + Array(under)).map { string.substring(with: document.lines[$0].range) }
    }

    /// The lines deleting a to-do took out, without the line endings and blank lines around them.
    nonisolated private static func lines(of removal: TodoRemoval) -> [String] {
        var lines = removal.text.replacingOccurrences(of: "\r\n", with: "\n").components(separatedBy: "\n")
        while lines.first?.trimmingCharacters(in: .whitespaces).isEmpty == true { lines.removeFirst() }
        while lines.last?.trimmingCharacters(in: .whitespaces).isEmpty == true { lines.removeLast() }
        return lines
    }

    /// Undo of moving a to-do into a note, once the move is written, which this waits for: it goes back among those in
    /// no note where it was, and then out of the note, with the lines under it. Redo moves it again.
    private func moveBack(_ move: TodoMove, from note: URL) {
        let shifts = todos.shifts
        let loose = move.todo.url
        // Registered now, as Undo runs: what it moves is known by the time Redo can be chosen.
        let redo = keepTodoChangeForUndo(String(localized: "Move to Note", bundle: .module)) { [weak self] in
            guard move.undone else { NotebookKit.beep(); return }
            let back = move.removal.map { TodoReference(url: loose, line: $0.line, source: Self.lines(of: $0).first ?? "") } ?? move.todo
            self?.moveTodo(back, toNote: note)
        }
        chainTodoWrite { [weak self] in
            guard let self else { return }
            guard let place = move.placement, let version = move.destination.withLock({ $0 }) else {
                redo.forget()
                return beep()
            }
            let inNote = TodoReference(url: note, line: place.line, source: place.lines.first ?? "", version: version)
            if let removal = move.removal {
                let lines = Self.lines(of: removal)
                if let todo = TodoList.todo(lines, line: removal.line) {
                    todos.add(TodoList.Item(url: loose, note: "", modified: nil, todo: todo, isLoose: true))
                }
                todos.patch(inNote, to: nil, under: nil)
                let restored = await Task.detached(priority: .userInitiated) {
                    Self.write(loose, shifts: shifts) { text, document in Todos.restoring(removal, in: text, document: document) }
                }.value
                looseTodos.read()
                // It can't go back now: it stays in the note.
                guard restored == .written else {
                    redo.forget()
                    todos.unpatch(inNote)
                    return beep()
                }
            } else {
                // It never left those in no note: only the note has it twice.
                todos.patch(inNote, to: nil, under: nil)
            }
            let taken = await Task.detached(priority: .userInitiated) {
                Self.write(inNote, shifts: shifts) { text, document, index in
                    // Only as it went in: with lines typed under it since, it stays, and so do they.
                    guard Self.lines(at: index, in: document, string: text) == place.lines else { return nil }
                    return Todos.deleting(in: text, document: document, line: index).map { ($0.range, "") }
                }.outcome
            }.value
            index.refresh(folders: [note.deletingLastPathComponent()], locations: locations)
            // Changed in the note meanwhile: it stays there as it is now, and is among those in no note again too.
            move.undone = taken == .written
            if !move.undone {
                redo.forget()
                todos.unpatch(inNote)
                NotebookKit.beep()
            }
        }
    }
}

/// A to-do being moved into a note: where it was among those in no note, and once written, where it went in the note
/// and what taking it out of those in no note took. Written off the main thread.
final class TodoMove: @unchecked Sendable {
    let todo: TodoReference
    let destination = Mutex<TodoRevision?>(nil)
    @MainActor var undone = false
    private let lock = NSLock()
    private var place: (line: Int, lines: [String])?
    private var taken: TodoRemoval?

    init(from todo: TodoReference) {
        self.todo = todo
    }

    /// Where it went in the note, and the lines it went in as.
    var placement: (line: Int, lines: [String])? { lock.withLock { place } }
    var removal: TodoRemoval? { lock.withLock { taken } }
    func placed(line: Int, lines: [String]) { lock.withLock { place = (line, lines) } }
    func removed(_ removal: TodoRemoval?) { lock.withLock { taken = removal } }
}
