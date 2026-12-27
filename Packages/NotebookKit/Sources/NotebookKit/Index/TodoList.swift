import CryptoKit
import Foundation
import Synchronization

/// Lines are relative to the note that supplied the row, including rows held across a reread.
struct TodoRevision: Hashable, Sendable {
    let path: String
    let digest: SHA256.Digest

    var generation: UInt64

    init(_ url: URL, _ text: String, generation: UInt64 = 0) {
        self.generation = generation
        path = HiddenFolders.withoutPrivate(url.standardizedFileURL.path)
        digest = SHA256.hash(data: Data(text.utf8))
    }
}

/// Translate both sides of a rewrite to the same earlier line. A deleted line has no successor,
/// even if the next line has exactly the same words. Undo can return to an earlier revision.
final class TodoShifts: Sendable {
    private struct Step: Sendable {
        let before: TodoRevision
        let start, removed, inserted: Int
    }

    private struct History: Sendable {
        var generation: UInt64 = 0
        var steps: [TodoRevision: Step] = [:]
        var removals: Set<String> = []
        var rewrites: [String: TodoReference] = [:]

        func origin(_ version: TodoRevision, _ line: Int) -> (TodoRevision, Int) {
            var v = version, n = line
            while let step = steps[v] {
                if n >= step.start {
                    if n < step.start + step.inserted { break }
                    n += step.removed - step.inserted
                }
                v = step.before
            }
            return (v, n)
        }

        func key(_ todo: TodoReference) -> String? {
            guard !todo.unplaced else { return nil }
            let prefix = HiddenFolders.withoutPrivate(todo.url.standardizedFileURL.path) + "\n" + todo.source + "\u{0}"
            if let addition = todo.addition { return prefix + addition.id.uuidString }
            guard let version = todo.version else { return prefix + String(todo.line) }
            guard version.generation == generation else { return nil }
            let (base, line) = origin(version, todo.line)
            return prefix + "\(Data(base.digest).base64EncodedString()):\(line)"
        }
    }

    private let history = Mutex(History())
    var generation: UInt64 { history.withLock { $0.generation } }
    #if DEBUG
    var rewrites: [String: TodoReference] { history.withLock { $0.rewrites } }
    #endif

    func record(_ url: URL, from old: String, to new: String, at line: Int, deleting: Bool = false, inserting: Bool = false, replacing: Int = 0) {
        var before = TodoRevision(url, old), after = TodoRevision(url, new)
        guard before != after else { return }
        func breaks(_ text: String) -> Int { text.utf8.reduce(0) { $1 == 10 ? $0 + 1 : $0 } }
        let delta = breaks(new) - breaks(old)
        let start = line + (deleting || inserting ? 0 : 1)
        let removed = max(deleting ? 1 : replacing, -delta)
        history.withLock { state in
            before.generation = state.generation
            after.generation = state.generation
            // Returning to an ancestor needs no reverse edge, but still rules out guessing by words.
            defer { if removed > 0 { state.removals.insert(before.path) } }
            var ancestor = before
            while let step = state.steps[ancestor] {
                ancestor = step.before
                if ancestor == after { return }
            }
            if state.steps.count >= 512 {
                state = History(generation: state.generation + 1)
                before.generation = state.generation
                after.generation = state.generation
            }
            state.steps[after] = Step(before: before, start: start, removed: removed, inserted: removed + delta)
        }
    }

    func current(_ reference: TodoReference) -> TodoReference {
        history.withLock { state in
            var todo = reference
            var seen: Set<String> = [todo.source]
            while let key = state.key(todo), let newer = state.rewrites[key], seen.insert(newer.source).inserted { todo = newer }
            return todo
        }
    }

    func rewrote(_ todo: TodoReference, to changed: TodoReference) {
        guard changed.source != todo.source else { return }
        history.withLock { state in
            guard let key = state.key(todo), let destination = state.key(changed) else { return }
            if state.rewrites.count > 200 { state.rewrites.removeAll() }
            state.rewrites[destination] = nil
            state.rewrites[key] = changed
        }
    }

    func forget(_ todo: TodoReference, ifChangedTo changed: TodoReference) {
        history.withLock { state in
            if let key = state.key(todo), state.rewrites[key] == changed { state.rewrites[key] = nil }
        }
    }

    /// A reread can give an unrelated row the same presentation ID. Only reuse a proven position.
    func samePosition(_ a: TodoReference, _ b: TodoReference) -> Bool {
        guard FileNode.samePath(a.url, b.url), !a.unplaced, !b.unplaced else { return false }
        if let addition = a.addition, addition === b.addition {
            return addition.placement.map { $0.version.generation == generation } ?? true
        }
        guard let left = a.position, let right = b.position else { return false }
        return history.withLock { state in
            left.version.generation == state.generation && right.version.generation == state.generation &&
            state.origin(left.version, left.line) == state.origin(right.version, right.line)
        }
    }

    func find(_ todo: TodoReference, in document: MarkdownDocument, text: NSString, checking: TodoTick.Written? = nil) -> Int? {
        guard !todo.unplaced else { return nil }
        if let checking { return checking.doneLine(in: text, document: document, todo: todo, shifts: self) }
        if let addition = todo.addition, addition.dropped && !todo.editingAddition { return nil }
        guard let position = todo.position else {
            guard todo.addition == nil else { return nil }
            return Todos.find(todo.source, near: todo.line, in: document, string: text)
        }
        let version = position.version
        let now = TodoRevision(todo.url, text as String, generation: version.generation)
        return history.withLock { state in
            guard version.generation == state.generation else { return nil }
            // Preserve the existing title session if its estimate differed at insertion. Never
            // let a later shift transfer that session, or the separate right to drop the new row.
            if todo.editingAddition, todo.line != position.line, !state.removals.contains(version.path),
               state.origin(now, todo.line) == state.origin(version, todo.line),
               let line = document.lines[safe: todo.line], text.substring(with: line.range) == todo.source { return todo.line }
            let expected = state.origin(version, position.line)
            var unique: Int?
            for (i, line) in document.lines.enumerated() {
                guard case .listItem(let item) = line.kind, item.isTask,
                      text.substring(with: line.range) == todo.source else { continue }
                if state.origin(now, i) == expected { return i }
                unique = unique == nil ? i : -1
            }
            // A disconnected note cannot prove survival across a removal, even several edits later.
            guard let unique, unique >= 0,
                  state.origin(now, -1) != state.origin(version, -1),
                  !state.removals.contains(version.path) else { return nil }
            if todo.editingAddition { return unique == todo.line ? unique : nil }
            return todo.addition == nil && !todo.hadTwin ? unique : nil
        }
    }
}

/// Every open to-do in the locations, for the To-dos list and their notifications. Read off the main thread from the
/// text search already keeps of every note, after it changed; a note that didn't change since isn't read again.
/// Folders you hide leave their to-dos out, as they leave search. After them, the to-dos in no note (`LooseTodos`).
@MainActor
@Observable
final class TodoList {
    nonisolated let shifts = TodoShifts()

    /// An open to-do and the note it is in.
    struct Item: Identifiable, Hashable, Sendable {
        var url: URL
        /// The note's name, without ".md".
        var note: String
        /// When the note was last changed, to put the to-dos of the notes you work on first.
        var modified: Date?
        var todo: Todo
        var version: TodoRevision? = nil
        var hadTwin = false
        var unplaced = false
        var retainedID: String?
        /// In no note: added in To-dos (`LooseTodos`).
        var isLoose = false
        /// Kept by the editing session even after a read retires the list patch.
        var addition: Addition? = nil

        var id: String { url.path + "\u{0}\(todo.line)\u{0}" + todo.source }
        /// In no note and without words or lines under it: just added, or left so.
        var isNewAndEmpty: Bool { isLoose && todo.text.isEmpty && todo.lines.isEmpty }
        var reference: TodoReference { TodoReference(url: url, line: todo.line, source: todo.source, addition: addition, version: version, hadTwin: hadTwin, unplaced: unplaced) }

        /// Where it is under a folder, for To-dos limited to that folder: the folders on the way and its note,
        /// "Challenge Roth 2027 › Logistics", or only its note when that is right in the folder.
        func place(under folder: URL) -> String {
            let top = HiddenFolders.withoutPrivate(folder.standardizedFileURL.path)
            let parent = HiddenFolders.withoutPrivate(url.standardizedFileURL.deletingLastPathComponent().path)
            guard parent.hasPrefix(top + "/") else { return note }
            return (parent.dropFirst(top.count + 1).split(separator: "/").map(String.init) + [note]).joined(separator: " › ")
        }
    }

    /// Every open to-do, by note (most recently changed first) and in each note in order.
    private(set) var items: [Item] = []
    /// True once the to-dos of every note search knows have been read.
    private(set) var isReady = false
    /// Called after the to-dos changed: their notifications are scheduled again.
    @ObservationIgnored var onChange: (() -> Void)?

    /// What each note had, by its address, with the date and size it had then.
    @ObservationIgnored private var cache: [String: Cached] = [:]
    @ObservationIgnored private var task: Task<Void, Never>?
    /// What to read next: the notes search knows and the folders hidden, and the to-dos in no note.
    @ObservationIgnored private var entries: [String: SearchIndex.Entry] = [:]
    @ObservationIgnored private var hidden: [String] = []
    @ObservationIgnored private var loose: LooseTodos.Snapshot?
    /// The to-dos in no note as `items` has them: the reading of them last finished.
    @ObservationIgnored private var shownLoose: LooseTodos.Snapshot?
    @ObservationIgnored private var isWanted = false
    /// The to-dos in no note are read too: ready only once they have been, or couldn't be (`looseUnread`).
    @ObservationIgnored var waitsForLoose = false
    /// The to-dos in no note couldn't be read yet: their notifications are left as they are until they are.
    @ObservationIgnored private(set) var isLooseUnread = false

    private struct Cached: Sendable {
        var modified: Date?
        var size: Int?
        var todos: [Todo]
        var version: TodoRevision?
    }

    /// Reads the to-dos again from what search knows now. Called whenever it changed: one reading at a time, and after
    /// a burst of changes one for all of them.
    func update(entries: [String: SearchIndex.Entry], hidden: [String], built: Bool) {
        self.entries = entries
        self.hidden = hidden
        if built { buildDone = true }
        isWanted = true
        guard task == nil else { return }
        readNext()
    }

    /// The to-dos in no note couldn't be read, or not yet: the others don't wait for them.
    func looseUnread() {
        guard loose == nil, !isLooseUnread else { return }
        isLooseUnread = true
        isWanted = true
        guard task == nil else { return }
        readNext()
    }

    /// The to-dos in no note were read again.
    func update(loose: LooseTodos.Snapshot) {
        self.loose = loose
        isWanted = true
        guard task == nil else { return }
        readNext()
    }

    @ObservationIgnored private var buildDone = false

    private func readNext() {
        guard isWanted else { return }
        isWanted = false
        let generation = shifts.generation
        let cache = self.cache
        let ready = buildDone && (!waitsForLoose || loose != nil || isLooseUnread)
        let entries = entries, hidden = hidden, loose = loose
        task = Task.detached(priority: .utility) { [weak self] in
            let (items, fresh) = Self.read(entries, hidden: hidden, loose: loose, cache: cache, generation: generation)
            await self?.finished(items, cache: fresh, ready: ready, loose: loose)
        }
    }

    private func finished(_ fresh: [Item], cache: [String: Cached], ready: Bool, loose: LooseTodos.Snapshot?) {
        task = nil
        self.cache = cache
        shownLoose = loose
        // Their notifications are scheduled from `items` again, now that it has them.
        let wasUnread = isLooseUnread
        if loose != nil { isLooseUnread = false }
        var fresh = fresh
        applyPatches(to: &fresh, read: true)
        let changed = fresh != items
        if changed { items = fresh }
        let becameReady = ready && !isReady
        if becameReady { isReady = true }
        if changed || becameReady || wasUnread != isLooseUnread { onChange?() }
        readNext()
    }

    // MARK: - Changes not yet read

    /// Shared with the coordinated writer. The row can be dropped before the write finishes.
    final class Addition: Hashable, Sendable {
        typealias Written = (line: Int, modified: Date?, text: String, madeNote: Bool)
        let id = UUID()
        private let saved = Mutex((written: nil as Written?, spent: false, dropped: false, placement: nil as (version: TodoRevision, line: Int)?))
        var placement: (version: TodoRevision, line: Int)? { saved.withLock { $0.placement } }
        var dropped: Bool { saved.withLock { $0.dropped } }
        var written: Written? { saved.withLock { $0.written } }

        func claimDrop() -> Bool {
            saved.withLock { state in
                defer { state.spent = true; state.dropped = true }
                return !state.spent
            }
        }

        // A later edit may have found a twin. Once the chain breaks, no edit can start it again.
        func record(line: Int, text: String, url: URL? = nil, madeNote: Bool? = nil, version: TodoRevision? = nil, from before: String? = nil) {
            let modified = url.flatMap { NoteDocument.modificationDate(URL(fileURLWithPath: $0.path)) }
            saved.withLock { state in
                if let madeNote {
                    state.placement = version.map { ($0, line) }
                    state.written = (line, modified, text, madeNote)
                } else if let before, let last = state.written, last.line == line, last.text.utf8.elementsEqual(before.utf8) {
                    state.written = (line, modified, text, last.madeNote)
                } else { state.written = nil; state.spent = true }
            }
        }

        static func == (lhs: Addition, rhs: Addition) -> Bool { lhs === rhs }
        func hash(into hasher: inout Hasher) { hasher.combine(ObjectIdentifier(self)) }
    }

    /// A change Notebook just made to a to-do, shown until its note has been read again.
    private struct Patch {
        var url: URL
        /// The to-do's line before the change.
        var source: String
        var line: Int
        /// When the note had last changed, as read then: a reading with another date has the change, or a later one.
        var modified: Date?
        /// The to-do after the change; nil once it is done or deleted.
        var todo: Todo?
        var until: Date
        /// A to-do just added, kept until a reading has it, even if it was already dropped.
        var added: Item?
        var addition: Addition? = nil
        var dropped: Bool { added != nil && todo == nil }
    }

    @ObservationIgnored private var patches: [Patch] = []

    /// Shows a change to a to-do at once, before its note is read again: what its line says now, and the lines under it
    /// when they changed too; without a line, the to-do was deleted.
    func patch(_ todo: TodoReference, to source: String?, under: [String]?) {
        guard let index = index(of: todo) else { return }
        let old = items[index].todo
        let changed = source.flatMap { Self.todo([$0] + (under ?? old.lines.map(\.source)), line: old.line) }
        // One just added and not read yet stays added, as it is now: found by what its line says now too, as it was
        // added saying something else, before you typed in it. Another just added can say the same: it keeps its own.
        func isThis(_ patch: Patch) -> Bool {
            guard FileNode.samePath(patch.url, todo.url) else { return false }
            guard patch.added != nil else { return patch.line == old.line && patch.source == todo.source }
            return patch.line == old.line && (patch.source == todo.source || patch.todo?.source == todo.source)
        }
        let pending = patches.first(where: isThis)
        var added = pending?.added
        added?.todo = changed ?? old
        patches.removeAll(where: isThis)
        if source == nil, (!items[index].isLoose || todo.addition != nil), todo.url.lastPathComponent == LooseTodos.fileName,
           old.text.isEmpty, old.lines.isEmpty {
            // Remove the selected row once. Reapplying this to the displayed list could take a neighbour.
            let drop = Patch(url: todo.url, source: todo.source, line: old.line,
                             modified: added == nil ? items[index].modified : nil, todo: nil,
                             until: .now.addingTimeInterval(10), added: items[index], addition: pending?.addition ?? todo.addition)
            patches.append(drop)
            expireDrop(drop)
            items.remove(at: index)
            onChange?()
            return
        }
        patches.append(Patch(url: todo.url, source: todo.source, line: old.line, modified: items[index].modified,
                             todo: changed, until: .now.addingTimeInterval(10), added: changed == nil ? nil : added,
                             addition: pending?.addition))
        show()
    }

    /// Shows a to-do Notebook just added at once, before its note is read again: after the others of its note. It goes
    /// once a reading of the note after the one shown now has it.
    func add(_ item: Item) {
        var item = item
        item.modified = item.isLoose ? shownLoose?.modified : items.first { FileNode.samePath($0.url, item.url) }?.modified ?? item.modified
        patches.removeAll { FileNode.samePath($0.url, item.url) && $0.source == item.todo.source && $0.line == item.todo.line }
        patches.append(Patch(url: item.url, source: item.todo.source, line: item.todo.line, modified: item.modified, todo: item.todo,
                             until: .now.addingTimeInterval(10), added: item, addition: item.addition))
        show()
    }

    #if DEBUG
    @ObservationIgnored var holdDropExpiry = false

    func finishReads() async {
        while let task { await task.value }
    }
    #endif

    // Let an in-flight read finish with the patch. If the same version is still current, check it
    // again without the patch so even a replacement with an identical date cannot stay hidden.
    private func expireDrop(_ drop: Patch) {
        #if DEBUG
        if holdDropExpiry { return }
        #endif
        Task { [weak self] in
            try? await Task.sleep(for: .seconds(max(0, drop.until.timeIntervalSinceNow)))
            await self?.task?.value
            guard let self, let i = self.patches.firstIndex(where: {
                $0.dropped && $0.until == drop.until && $0.added?.id == drop.added?.id
            }) else { return }
            patches.remove(at: i)
            // Check both spellings accepted by FileNode.samePath without walking the whole index.
            let path = HiddenFolders.withoutPrivate(drop.url.path)
            guard let date = drop.addition?.written?.modified ?? drop.modified,
                  (drop.added?.isLoose == true && loose?.modified == date) ||
                  entries[path]?.modified == date || entries["/private" + path]?.modified == date else { return }
            isWanted = true
            if task == nil { readNext() }
        }
    }

    private func show() {
        var changed = items
        applyPatches(to: &changed)
        guard changed != items else { return }
        items = changed
        onChange?()
    }

    /// A change that couldn't be written: the note, read again, shows what is there.
    func unpatch(_ todo: TodoReference) {
        patches.removeAll { FileNode.samePath($0.url, todo.url) && $0.source == todo.source }
    }

    func unpatch(_ addition: Addition) {
        patches.removeAll { $0.addition === addition }
        // The index need not publish again when a refused drop left its snapshot unchanged.
        isWanted = true
        if task == nil { readNext() }
    }

    /// The changes in `items` that a reading may not have caught up with yet.
    /// `read`: `items` is what a reading of the notes found, not what shows.
    private func applyPatches(to items: inout [Item], read: Bool = false) {
        // Discard the old version before it can acknowledge a second addition at the same place.
        if read {
            for patch in patches where patch.dropped {
                let written = patch.addition?.written
                guard let date = written?.modified ?? patch.modified else { continue }
                items.removeAll {
                    $0.modified == date && $0.todo.line == (written?.line ?? patch.line) &&
                    $0.todo.source == patch.source && $0.todo.text.isEmpty && $0.todo.lines.isEmpty &&
                    FileNode.samePath($0.url, patch.url)
                }
            }
        }
        let loose = shownLoose
        patches.removeAll { patch in
            if patch.dropped { return false } // expireDrop also handles a slow reading.
            if patch.until < .now { return true }
            // One just added goes once a reading has it as it is now: a reading begun before its line was written is
            // of a note changed since, without it.
            if let added = patch.added {
                guard read, let todo = patch.todo else { return false }
                // A previous identical checkbox must not acknowledge a new addition.
                let line = patch.addition?.written?.line ?? patch.line
                return items.contains {
                    FileNode.samePath($0.url, added.url) && $0.todo.source == todo.source && (patch.addition == nil || $0.todo.line == line)
                }
            }
            // Read again since the change: the note says what it says now.
            return items.contains { FileNode.samePath($0.url, patch.url) && $0.modified != patch.modified }
                || loose.map { FileNode.samePath($0.url, patch.url) && $0.modified != patch.modified } == true
        }
        for patch in patches where !patch.dropped {
            // One just added is where it was added: two added a moment apart can say the same, without words yet.
            let found = items.firstIndex { FileNode.samePath($0.url, patch.url) && $0.todo.source == patch.source && $0.todo.line == patch.line }
            guard let index = found else {
                if var added = patch.added, let todo = patch.todo {
                    added.todo = todo
                    let after = items.lastIndex { FileNode.samePath($0.url, added.url) }.map { $0 + 1 }
                    items.insert(added, at: after ?? (added.isLoose ? items.endIndex : 0))
                }
                continue
            }
            if let todo = patch.todo {
                items[index].todo = todo
                for other in items.indices where other != index && items[other].todo.source == todo.source && FileNode.samePath(items[other].url, patch.url) {
                    items[index].hadTwin = true
                    items[other].hadTwin = true
                }
            } else { items.remove(at: index) }
        }
    }

    func index(of todo: TodoReference) -> Int? {
        guard !todo.unplaced else { return nil }
        return items.firstIndex {
            FileNode.samePath($0.url, todo.url) && $0.todo.source == todo.source &&
            (todo.version == nil && todo.addition == nil ? $0.todo.line == todo.line : shifts.samePosition($0.reference, todo))
        }
    }

    /// An open to-do made of its line and the lines under it, read on their own: nil once it is done.
    nonisolated static func todo(_ lines: [String], line: Int) -> Todo? {
        guard let first = lines.first else { return nil }
        // Without the to-do's indent, which on its own would make it code.
        let indent = String(first.prefix { $0 == " " || $0 == "\t" })
        let alone = lines.map { $0.hasPrefix(indent) ? String($0.dropFirst(indent.count)) : $0.trimmingCharacters(in: .whitespaces) }
        guard var todo = Todos.open(in: alone.joined(separator: "\n")).first, todo.line == 0 else { return nil }
        todo.line = line
        todo.source = first
        for index in todo.lines.indices where index + 1 < lines.count {
            let original = lines[index + 1]
            let removed = original.count - alone[index + 1].count
            todo.lines[index].source = original
            todo.lines[index].prefix = String(original.prefix(removed)) + todo.lines[index].prefix
        }
        return todo
    }

    nonisolated private static func read(_ entries: [String: SearchIndex.Entry], hidden: [String], loose: LooseTodos.Snapshot?,
                                         cache: [String: Cached], generation: UInt64) -> ([Item], [String: Cached]) {
        var fresh: [String: Cached] = [:]
        var notes: [(entry: SearchIndex.Entry, todos: [Todo])] = []
        // The locations' notes: not those kept on their own, which search has too (`SearchIndex.files`).
        for (path, entry) in entries where entry.kind == .note && entry.locationID != SearchIndex.filesID {
            guard let text = entry.text, !SearchIndex.isHidden(path, in: hidden) else { continue }
            let todos: [Todo]
            var version: TodoRevision?
            if let kept = cache[path], kept.modified == entry.modified, kept.size == entry.size {
                version = kept.version
                version?.generation = generation
                todos = kept.todos
            } else {
                todos = Todos.open(in: text, syntax: NoteSyntax(url: entry.url))
                version = todos.isEmpty ? nil : TodoRevision(entry.url, text, generation: generation)
            }
            fresh[path] = Cached(modified: entry.modified, size: entry.size, todos: todos, version: version)
            if !todos.isEmpty { notes.append((entry, todos)) }
        }
        notes.sort { a, b in
            let aDate = a.entry.modified ?? .distantPast, bDate = b.entry.modified ?? .distantPast
            return aDate != bDate ? aDate > bDate : a.entry.path < b.entry.path
        }
        var items = notes.flatMap { note in
            let version = fresh[note.entry.path]?.version ?? TodoRevision(note.entry.url, note.entry.text ?? "", generation: generation)
            let counts = Dictionary(grouping: note.todos, by: \.source)
            return note.todos.map { Item(url: note.entry.url, note: note.entry.name, modified: note.entry.modified, todo: $0,
                                         version: version, hadTwin: counts[$0.source]?.count != 1) }
        }
        // Those in no note after them, in the order they were added.
        if let loose {
            let key = "\u{0}loose\u{0}" + loose.url.path
            let todos: [Todo]
            let version = TodoRevision(loose.url, loose.text, generation: generation)
            if let kept = cache[key], kept.version == version {
                todos = kept.todos
            } else {
                todos = Todos.open(in: loose.text)
            }
            fresh[key] = Cached(modified: loose.modified, size: loose.text.utf8.count, todos: todos, version: version)
            let counts = Dictionary(grouping: todos, by: \.source)
            items += todos.map { Item(url: loose.url, note: "", modified: loose.modified, todo: $0, version: version, hadTwin: counts[$0.source]?.count != 1, isLoose: true) }
        }
        return (items, fresh)
    }
}

/// A to-do somewhere in a note: the note, its line then, and what that line said, to find it again after the note changed.
struct TodoReference: Hashable, Identifiable, Sendable {
    var url: URL
    var line: Int
    var source: String
    var addition: TodoList.Addition? = nil
    var version: TodoRevision? = nil
    var hadTwin = false

    var unplaced = false
    var editingAddition = false

    var position: (version: TodoRevision, line: Int)? {
        if let addition { return addition.placement }
        return version.map { ($0, line) }
    }

    // A read from disk has no editing session but still refers to the same row.
    static func == (lhs: Self, rhs: Self) -> Bool {
        lhs.url == rhs.url && lhs.line == rhs.line && lhs.source == rhs.source
    }

    func hash(into hasher: inout Hasher) { hasher.combine(id) }

    var id: String { url.path + "\u{0}\(line)\u{0}" + source }
}

/// A note with a reminder, as To-dos shows it among the to-dos.
struct NoteReminderRow: Hashable {
    var reminder: Reminder
    var url: URL?
    var name: String
}

/// A row of To-dos: an open to-do, or a note with a reminder.
enum TodoRow: Identifiable, Hashable {
    case todo(TodoList.Item)
    case note(NoteReminderRow)

    var id: String {
        switch self {
        case .todo(let item): item.retainedID ?? item.id
        case .note(let note): "note\u{0}" + note.reminder.id.uuidString
        }
    }

    func matches(_ other: TodoRow?, shifts: TodoShifts) -> Bool {
        guard let other else { return false }
        switch (self, other) {
        case (.todo(let a), .todo(let b)):
            return a.todo.source == b.todo.source && shifts.samePosition(a.reference, b.reference)
        case (.note, .note): return id == other.id
        default: return false
        }
    }

    /// Whether it is in a folder or a folder in it. One in no note is in none.
    func isInside(_ folder: URL) -> Bool {
        switch self {
        case .todo(let item): !item.isLoose && FileNode.isSameOrInside(item.url, folder)
        case .note(let note): note.url.map { FileNode.isSameOrInside($0, folder) } ?? false
        }
    }

    /// When it is due: a to-do's day (its start) or time, a note's time.
    var date: Date? {
        switch self {
        case .todo(let item): item.todo.due?.date()
        case .note(let note): note.reminder.date
        }
    }

    var hasTime: Bool {
        switch self {
        case .todo(let item): item.todo.due?.hasTime ?? false
        case .note(let note): note.reminder.date != nil
        }
    }

    var isOverdue: Bool {
        switch self {
        case .todo(let item): item.todo.due?.isOverdue() ?? false
        case .note(let note): note.reminder.isOverdue
        }
    }

    var place: TodoPlace? {
        switch self {
        case .todo(let item): item.todo.place
        case .note(let note): note.reminder.place
        }
    }
}

/// A group of To-dos: what is overdue, today's, tomorrow's, the rest of the coming week's, later ones, and those
/// without a date.
struct TodoSection: Identifiable, Hashable {
    enum Kind: Int, CaseIterable, Hashable {
        case overdue, today, tomorrow, week, later, someday
    }

    var kind: Kind
    var rows: [TodoRow]
    var id: Kind { kind }

    var title: String {
        switch kind {
        case .overdue: String(localized: "Overdue", bundle: .module)
        case .today: String(localized: "Today", bundle: .module)
        case .tomorrow: String(localized: "Tomorrow", bundle: .module)
        case .week: String(localized: "Next 7 Days", bundle: .module)
        case .later: String(localized: "Later", bundle: .module)
        case .someday: String(localized: "No Date", bundle: .module)
        }
    }

    /// The day a to-do dragged into the group gets: today, tomorrow, the first day after tomorrow, a week and a day
    /// from now; none for No Date. Nil for Overdue, where nothing can go.
    static func day(for kind: Kind, now: Date = .now, calendar: Calendar = .current) -> Date?? {
        let today = calendar.startOfDay(for: now)
        func inDays(_ days: Int) -> Date? { calendar.date(byAdding: .day, value: days, to: today) }
        switch kind {
        case .overdue: return nil
        case .today: return .some(today)
        case .tomorrow: return .some(inDays(1))
        case .week: return .some(inDays(2))
        case .later: return .some(inDays(8))
        case .someday: return .some(nil)
        }
    }
}

enum TodoGroups {
    /// The groups that have something in them, in order. Dated rows go by their time (a day without a time first on
    /// its day), the rest by note, as the notes were last changed.
    static func sections(todos: [TodoList.Item], notes: [NoteReminderRow], in folder: URL? = nil, now: Date = .now,
                         calendar: Calendar = .current) -> [TodoSection] {
        var groups: [TodoSection.Kind: [TodoRow]] = [:]
        for row in rows(todos: todos, notes: notes, in: folder) {
            groups[kind(of: row, now: now, calendar: calendar), default: []].append(row)
        }
        return TodoSection.Kind.allCases.compactMap { kind in
            guard var rows = groups[kind] else { return nil }
            if kind != .someday { rows = ordered(rows, now: now, calendar: calendar) }
            return TodoSection(kind: kind, rows: rows)
        }
    }

    /// The rows To-dos lists, notes with a reminder first and then the to-dos, each in the order they come; only those
    /// in `folder` and the folders in it when one is given. The month beside To-dos (Mac) shows the same.
    static func rows(todos: [TodoList.Item], notes: [NoteReminderRow], in folder: URL? = nil) -> [TodoRow] {
        (notes.map(TodoRow.note) + todos.map(TodoRow.todo)).filter { folder.map($0.isInside) ?? true }
    }

    /// Dated rows in To-dos' order: by day, on a day those without a time first, then by time. Stable: rows at the same
    /// time keep the order of their notes.
    static func ordered(_ rows: [TodoRow], now: Date = .now, calendar: Calendar = .current) -> [TodoRow] {
        rows.enumerated().sorted { a, b in
            let aDay = calendar.startOfDay(for: a.element.date ?? now), bDay = calendar.startOfDay(for: b.element.date ?? now)
            if aDay != bDay { return aDay < bDay }
            if a.element.hasTime != b.element.hasTime { return !a.element.hasTime }
            if a.element.date != b.element.date { return (a.element.date ?? now) < (b.element.date ?? now) }
            return a.offset < b.offset
        }.map(\.element)
    }

    /// A row ticked a moment ago, which its group no longer has, back in it where it was while it shows ticked: after
    /// the nearest row that was above it then (`order`) and is still there, or first.
    static func keep(_ row: TodoRow, in rows: inout [TodoRow], order: [String]) {
        let ids = rows.map(\.id)
        let index = order.prefix { $0 != row.id }.reversed().lazy.compactMap { ids.firstIndex(of: $0) }.first.map { $0 + 1 } ?? 0
        rows.insert(row, at: index)
    }

    static func kind(of row: TodoRow, now: Date, calendar: Calendar) -> TodoSection.Kind {
        guard let date = row.date else { return .someday }
        let overdue: Bool = switch row {
        case .todo(let item): item.todo.due?.isOverdue(at: now, calendar: calendar) ?? false
        case .note(let note): (note.reminder.date ?? .distantFuture) <= now
        }
        if overdue { return .overdue }
        let days = calendar.dateComponents([.day], from: calendar.startOfDay(for: now), to: calendar.startOfDay(for: date)).day ?? 0
        switch days {
        case ...0: return .today
        case 1: return .tomorrow
        case 2...7: return .week
        default: return .later
        }
    }
}
