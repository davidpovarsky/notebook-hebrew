import XCTest
@testable import NotebookKit

/// Links follow the notes, files and folders Notebook renames and moves, from the sidebar, by drag and drop, Move To
/// and Undo alike: written off the main thread in the notes' files, and in a note shown in an editor as an edit of its
/// text. Undo puts them back as they were; copies change nothing.
@MainActor
final class LinkFollowingTests: XCTestCase {
    private var library: URL!
    private var outside: URL!
    private var papers: URL { library.appendingPathComponent("Papers") }
    private var archive: URL { library.appendingPathComponent("Archive") }
    private var later: URL { library.appendingPathComponent("Later") }
    private var draft: URL { papers.appendingPathComponent("Draft.md") }
    private var plan: URL { papers.appendingPathComponent("Plan.md") }
    private var index: URL { library.appendingPathComponent("Index.md") }
    #if os(macOS)
    private var window: NSWindow?
    private var fileWindows: [NSWindow] = []
    #endif

    private let draftText = "# Draft\n\n![Chart](.assets/chart.png)\n\nSee [[Plan]].\n"
    private let indexText = "[[Papers/Plan|the plan]] and [[Draft]]\n"

    override func setUp() async throws {
        library = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-following-\(UUID().uuidString)").standardizedFileURL
        outside = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-outside-\(UUID().uuidString)").standardizedFileURL
        for folder in [papers.appendingPathComponent(".assets"), archive, later, outside!] {
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        }
        try draftText.write(to: draft, atomically: true, encoding: .utf8)
        try "# Plan\n".write(to: plan, atomically: true, encoding: .utf8)
        try "# Old plan\n".write(to: archive.appendingPathComponent("Plan.md"), atomically: true, encoding: .utf8)
        try indexText.write(to: index, atomically: true, encoding: .utf8)
        try Data([0x89, 0x50, 0x4E, 0x47]).write(to: papers.appendingPathComponent(".assets/chart.png"))
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        UserDefaults.standard.set("Notes", forKey: "NotebookLibraryName")
        UserDefaults.standard.removeObject(forKey: "expandedFolders")
        UserDefaults.standard.removeObject(forKey: "collapsedSections")
    }

    override func tearDown() async throws {
        for key in ["NotebookLibrary", "NotebookLibraryName", "NotebookSlowWrites", "expandedFolders", "collapsedSections"] {
            UserDefaults.standard.removeObject(forKey: key)
        }
        #if os(macOS)
        if let sheet = window?.attachedSheet { window?.endSheet(sheet) }
        window?.close()
        for window in fileWindows { window.close() }
        #endif
        try? FileManager.default.removeItem(at: library)
        try? FileManager.default.removeItem(at: outside)
    }

    #if os(macOS)
    /// The library read and its index built, with the sidebar and the note in one window, as in the app.
    private func makeWindow() async throws -> (Workspace, UndoManager) {
        let workspace = Workspace()
        let sidebar = SidebarController(workspace: workspace)
        workspace.start()
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 900, height: 600), styleMask: [.titled], backing: .buffered, defer: false)
        self.window = window
        sidebar.scrollView.frame = NSRect(x: 0, y: 0, width: 260, height: 600)
        window.contentView!.addSubview(sidebar.scrollView)
        workspace.editor.view.frame = NSRect(x: 260, y: 0, width: 640, height: 600)
        window.contentView!.addSubview(workspace.editor.view)
        try await until("the library was read") { workspace.hasReadLocations && workspace.reader.isIdle }
        for folder in [papers, archive, later] {
            await withCheckedContinuation { done in workspace.readFolders(to: folder, including: true) { done.resume() } }
        }
        try await until("the index was built") { workspace.index.hasBuilt && !workspace.index.isBuilding }
        return (workspace, try XCTUnwrap(window.undoManager))
    }
    #endif

    private func until(_ what: String, seconds: Double = TestRun.patience, _ condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(seconds)
        while !condition() {
            guard Date() < end else { return XCTFail("never: \(what)") }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    /// Everything asked for is written, links and all, and the undo manager's group for it is closed, as after an event.
    private func settle(_ workspace: Workspace, _ manager: UndoManager) async throws {
        try await until("written") { manager.groupingLevel == 0 }
        await workspace.changeFiles { _ in }.value
        await workspace.linksFollowed()
    }

    private func undo(_ workspace: Workspace, _ manager: UndoManager) async throws {
        try await until("the group closed") { manager.groupingLevel == 0 }
        manager.undo()
        try await settle(workspace, manager)
    }

    private func redo(_ workspace: Workspace, _ manager: UndoManager) async throws {
        try await until("the group closed") { manager.groupingLevel == 0 }
        manager.redo()
        try await settle(workspace, manager)
    }

    private func text(_ url: URL) -> String? { try? String(contentsOf: url, encoding: .utf8) }
    private func exists(_ url: URL) -> Bool { FileManager.default.fileExists(atPath: url.path) }
    private var mainThreadWrites: Int { FileOperations.mainThreadWrites.withLock { $0 } }

    #if os(macOS)
    // MARK: - Moving

    /// Moved where another note of its name comes first, a note keeps its links: they say which it is now. Undo puts
    /// them back as they were written, Redo has them follow again; nothing is written on the main thread.
    func testAMovedNotesLinksFollowItAndComeBackWithUndo() async throws {
        let (workspace, manager) = try await makeWindow()
        let writes = mainThreadWrites
        _ = await workspace.move(plan, into: later).value
        try await settle(workspace, manager)
        XCTAssertTrue(exists(later.appendingPathComponent("Plan.md")))
        XCTAssertEqual(text(draft), draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Later/Plan]]"))
        XCTAssertEqual(text(index), "[[Later/Plan|the plan]] and [[Draft]]\n")
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Move")

        try await undo(workspace, manager)
        XCTAssertTrue(exists(plan))
        XCTAssertEqual(text(draft), draftText)
        XCTAssertEqual(text(index), indexText)

        try await redo(workspace, manager)
        XCTAssertTrue(exists(later.appendingPathComponent("Plan.md")))
        XCTAssertEqual(text(index), "[[Later/Plan|the plan]] and [[Draft]]\n")
        try await undo(workspace, manager)
        XCTAssertEqual(text(draft), draftText)
        XCTAssertEqual(text(index), indexText)
        XCTAssertEqual(mainThreadWrites, writes, "files changed on the main thread")
    }

    #if DEBUG
    func testRedoFollowsLinksWhileUndoIsStillIndexingTheRestoredNote() async throws {
        let (workspace, manager) = try await makeWindow()
        let moved = later.appendingPathComponent("Plan.md")
        let movedDraft = draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Later/Plan]]")
        let movedIndex = "[[Later/Plan|the plan]] and [[Draft]]\n"
        _ = await workspace.move(plan, into: later).value
        try await settle(workspace, manager)
        let search = workspace.index
        try await until("the first move was indexed") {
            search.entry(for: moved) != nil && search.entry(for: self.plan) == nil &&
                search.entry(for: self.draft)?.text == movedDraft && search.entry(for: self.index)?.text == movedIndex
        }

        // Undo refreshes both folders (A), then its link edits refresh Papers and the root (B).
        let a = AsyncStream<Void>.makeStream()
        let b = AsyncStream<Void>.makeStream()
        let moveFolders = Set([papers.path, later.path])
        let linkFolders = Set([papers.path, library.path])
        var sawA = false, sawB = false
        search.refreshGate = { paths in
            if paths == moveFolders && !sawA { sawA = true; return a.stream }
            if paths == linkFolders && sawA && !sawB { sawB = true; return b.stream }
            // Once Redo has moved the file its snapshot is fixed. Let its own refreshes run normally.
            if sawB && self.exists(moved) { return AsyncStream { $0.finish() } }
            return nil
        }
        defer {
            search.refreshGate = nil
            a.continuation.finish()
            b.continuation.finish()
        }
        try await undo(workspace, manager)
        guard sawA && sawB else { return XCTFail("Undo did not request both folder and link refreshes") }
        XCTAssertTrue(exists(plan))
        XCTAssertEqual(text(draft), draftText)
        XCTAssertEqual(text(index), indexText)

        // A removes Later/Plan, but B owns Papers now. Keep B held through Redo's snapshot.
        a.continuation.finish()
        try await until("Later/Plan was removed from the index") { search.entry(for: moved) == nil }
        XCTAssertNil(search.entry(for: plan))
        XCTAssertNotNil(search.entry(for: archive.appendingPathComponent("Plan.md")))
        try await redo(workspace, manager)
        search.refreshGate = nil
        b.continuation.finish()
        XCTAssertTrue(exists(moved))
        XCTAssertEqual(text(draft), movedDraft)
        XCTAssertEqual(text(index), movedIndex)
        try await undo(workspace, manager)
        XCTAssertEqual(text(draft), draftText)
        XCTAssertEqual(text(index), indexText)
    }

    func testRedoFollowsLinksWhileUndoIsStillIndexingTheRestoredFolder() async throws {
        let sub = papers.appendingPathComponent("Parts")
        let moved = later.appendingPathComponent("Papers")
        let oldPlan = archive.appendingPathComponent("Plan.md")
        let originalIndex = "[draft](Papers/Draft.md) and [part](Papers/Parts/One.md)\n"
        let movedIndex = "[draft](Later/Papers/Draft.md) and [part](Later/Papers/Parts/One.md)\n"
        let inside = draftText + "[part](Parts/One.md) and "
        let originalDraft = inside + "[home](../Index.md)\n"
        let movedDraft = inside + "[home](../../Index.md)\n"
        try FileManager.default.createDirectory(at: sub, withIntermediateDirectories: true)
        try "# One\n".write(to: sub.appendingPathComponent("One.md"), atomically: true, encoding: .utf8)
        try originalDraft.write(to: draft, atomically: true, encoding: .utf8)
        try originalIndex.write(to: index, atomically: true, encoding: .utf8)
        let (workspace, manager) = try await makeWindow()
        let search = workspace.index
        func checkNotes(moved isMoved: Bool, line: UInt = #line) {
            let folder = isMoved ? moved : papers
            XCTAssertFalse(exists(isMoved ? papers : moved), line: line)
            XCTAssertEqual(text(index), isMoved ? movedIndex : originalIndex, line: line)
            XCTAssertEqual(text(folder.appendingPathComponent("Draft.md")), isMoved ? movedDraft : originalDraft, line: line)
            XCTAssertEqual(text(folder.appendingPathComponent("Parts/One.md")), "# One\n", line: line)
            XCTAssertEqual(text(folder.appendingPathComponent("Plan.md")), "# Plan\n", line: line)
            XCTAssertEqual(text(oldPlan), "# Old plan\n", line: line)
        }

        // Admit only the first move's parent, deep and link scans. A watcher must not fill the gap later.
        let parentPaths = Set([library.path, later.path])
        var initial = Set([parentPaths, Set([moved.path]), Set([library.path, moved.path])])
        search.refreshGate = { paths in
            guard self.exists(moved), initial.remove(paths) != nil else { return nil }
            return AsyncStream { $0.finish() }
        }
        defer { search.refreshGate = nil }
        _ = await workspace.move(papers, into: later).value
        try await settle(workspace, manager)
        checkNotes(moved: true)
        try await until("the moved folder and its rewritten notes were indexed") {
            initial.isEmpty && search.entry(for: self.papers) == nil && search.entry(for: moved) != nil &&
                search.entry(for: moved.appendingPathComponent("Draft.md"))?.text == movedDraft &&
                search.entry(for: moved.appendingPathComponent("Parts/One.md"))?.text == "# One\n" &&
                search.entry(for: moved.appendingPathComponent("Plan.md")) != nil &&
                search.entry(for: self.index)?.text == movedIndex
        }
        // Retire the fully indexed forward move so only Undo can supply missing targets.
        XCTAssertTrue(workspace.linkSnapshot().recent.isEmpty)

        let parents = AsyncStream<Void>.makeStream()
        let deep = AsyncStream<Void>.makeStream()
        let edits = AsyncStream<Void>.makeStream()
        let editPaths = Set([library.path, papers.path])
        var sawParents = false, sawDeep = false, sawEdits = false
        search.refreshGate = { paths in
            if self.exists(moved) { return sawEdits ? AsyncStream { $0.finish() } : nil }
            if paths == parentPaths && !sawParents { sawParents = true; return parents.stream }
            if paths == [self.papers.path] && sawParents && !sawDeep { sawDeep = true; return deep.stream }
            if paths == editPaths && sawDeep && !sawEdits { sawEdits = true; return edits.stream }
            return nil
        }
        defer {
            parents.continuation.finish()
            deep.continuation.finish()
            edits.continuation.finish()
        }
        try await undo(workspace, manager)
        checkNotes(moved: false)
        guard sawParents && sawDeep && sawEdits else { return XCTFail("Missing an Undo refresh") }

        // The edits already own the root. Only Later merges, removing the entire moved tree.
        parents.continuation.finish()
        try await until("Later/Papers left the index") { search.entry(for: moved) == nil }
        for folder in [papers, moved] {
            XCTAssertNil(search.entry(for: folder))
            for path in ["Draft.md", "Plan.md", "Parts", "Parts/One.md"] {
                XCTAssertNil(search.entry(for: folder.appendingPathComponent(path)))
            }
        }
        XCTAssertEqual(search.entry(for: index)?.text, movedIndex)
        try await redo(workspace, manager)
        search.refreshGate = nil
        deep.continuation.finish()
        edits.continuation.finish()
        checkNotes(moved: true)
        try await undo(workspace, manager)
        checkNotes(moved: false)
    }
    #endif

    func testLinklessSourceDoesNotNominateAReplacementForLinkEdits() async throws {
        let oldPeer = papers.appendingPathComponent("Peer.md")
        let newPeer = later.appendingPathComponent("Peer.md")
        try "Papers peer".write(to: oldPeer, atomically: true, encoding: .utf8)
        try "Later peer".write(to: newPeer, atomically: true, encoding: .utf8)
        let move = LinkUpdate.Move(from: plan, to: later.appendingPathComponent("Plan.md"))
        let original = try XCTUnwrap(LinkTargets.reading(library, deep: true).entry(for: plan))
        try FileManager.default.moveItem(at: plan, to: outside.appendingPathComponent("Plan.md"))
        var snapshot = Workspace.LinkSnapshot(targets: .reading(library, deep: true),
                                              recent: [.init(move: move.reversed, note: nil)])

        // The original has moved on by the time Redo's link work runs. This link belongs to another Plan.
        let replacement = Data("[peer](Peer.md)\n".utf8)
        try replacement.write(to: move.to)
        XCTAssertNil(snapshot.before(move).entry(for: plan), "No known source")
        snapshot.recent.insert(.init(move: move, note: original), at: 0)
        XCTAssertEqual(snapshot.before(move).entry(for: plan)?.text, "# Plan\n")
        var updated = snapshot
        updated.texts[original.path] = "# Plan after Undo\n"
        XCTAssertEqual(updated.before(move).entry(for: plan)?.text, "# Plan after Undo\n")
        let workspace = Workspace()
        let following = workspace.followLinks(move, from: snapshot)
        await workspace.linksFollowed()
        XCTAssertEqual(try Data(contentsOf: move.to), replacement)
        XCTAssertEqual(text(oldPeer), "Papers peer")
        XCTAssertEqual(text(newPeer), "Later peer")
        XCTAssertEqual(Set(following.edits.map(\.note.lastPathComponent)), ["Draft.md", "Index.md"])
    }

    /// Dragged onto a folder, a note's links follow; Option-dragged, it is copied, and a copy changes no link, nor
    /// does a duplicate.
    func testDropsMoveWithTheirLinksAndCopiesChangeNone() async throws {
        let (workspace, manager) = try await makeWindow()
        workspace.drop([plan], into: archive, copying: true)
        _ = await workspace.duplicate(plan).value
        try await settle(workspace, manager)
        XCTAssertTrue(exists(archive.appendingPathComponent("Plan 2.md")), "copied")
        XCTAssertTrue(exists(papers.appendingPathComponent("Plan copy.md")))
        XCTAssertEqual(text(draft), draftText)
        XCTAssertEqual(text(index), indexText)

        workspace.drop([plan], into: later)
        try await settle(workspace, manager)
        XCTAssertTrue(exists(later.appendingPathComponent("Plan.md")))
        XCTAssertEqual(text(index), "[[Later/Plan|the plan]] and [[Draft]]\n")
    }

    /// Undo pressed while the links are still being written takes them back too, however far it had got.
    func testUndoAtOnceTakesBackLinksStillBeingWritten() async throws {
        var notes: [URL: String] = [:]
        for number in 0..<5 {
            let note = papers.appendingPathComponent("Note \(number).md")
            notes[note] = "Note \(number) links to [[Plan]] and [[Plan#Top|the top]].\n"
            try notes[note]!.write(to: note, atomically: true, encoding: .utf8)
        }
        let (workspace, manager) = try await makeWindow()
        UserDefaults.standard.set(0.2, forKey: "NotebookSlowWrites")
        workspace.move(plan, into: later)
        try await until("moved") { self.exists(self.later.appendingPathComponent("Plan.md")) }
        try await until("a link written") { notes.keys.contains { self.text($0) != notes[$0] } }
        try await undo(workspace, manager)
        XCTAssertTrue(exists(plan))
        for (note, original) in notes { XCTAssertEqual(text(note), original, note.lastPathComponent) }
        XCTAssertEqual(text(index), indexText)
    }

    #endif
    /// A note the index has no text of, as one still in iCloud: read once it has come down, and written when a link in
    /// it changes. Stopped before it began, nothing is.
    func testANoteTheIndexHasntReadIsReadWhenItComes() async throws {
        let unread = archive.appendingPathComponent("Unread.md")
        try "[[Plan]] here, [[Papers/Plan]] there".write(to: unread, atomically: true, encoding: .utf8)
        var targets = LinkTargets.reading(library, deep: true)
        let key = try XCTUnwrap(targets.entry(for: unread)).path
        targets.byPath[key]?.text = nil
        targets.byPath[key]?.folded = nil
        let moved = later.appendingPathComponent("Plan.md")
        try FileManager.default.moveItem(at: plan, to: moved)
        let workspace = Workspace()
        let stopped = workspace.followLinks(LinkUpdate.Move(from: plan, to: moved), from: Workspace.LinkSnapshot(targets: targets))
        stopped.stop()
        await workspace.linksFollowed()
        XCTAssertEqual(text(unread), "[[Plan]] here, [[Papers/Plan]] there")

        let following = workspace.followLinks(LinkUpdate.Move(from: plan, to: moved), from: Workspace.LinkSnapshot(targets: targets))
        await workspace.linksFollowed()
        XCTAssertEqual(text(unread), "[[Plan]] here, [[Later/Plan]] there")
        XCTAssertEqual(text(draft), draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Later/Plan]]"), "the others too")
        XCTAssertEqual(Set(following.edits.map(\.note.lastPathComponent)), ["Unread.md", "Draft.md", "Index.md"])
    }

    #if os(macOS)
    // MARK: - Folders

    /// A renamed folder takes the links into it along, as short as they can be, and gives them back with Undo.
    func testARenamedFolderTakesTheLinksIntoItAlong() async throws {
        let (workspace, manager) = try await makeWindow()
        let work = library.appendingPathComponent("Work")
        _ = await workspace.rename(papers, to: "Work").value
        try await settle(workspace, manager)
        XCTAssertEqual(text(index), "[[Work/Plan|the plan]] and [[Draft]]\n")
        XCTAssertEqual(text(work.appendingPathComponent("Draft.md")), draftText, "the links inside find what they found")
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Rename")

        try await undo(workspace, manager)
        XCTAssertTrue(exists(papers))
        XCTAssertEqual(text(index), indexText)
        try await redo(workspace, manager)
        XCTAssertEqual(text(index), "[[Work/Plan|the plan]] and [[Draft]]\n")
    }

    /// A folder moved into another one: links that still find what they found by its name stay, and one that found a
    /// note in it because it was shallower than another of its name says which it means now.
    func testAMovedFolderTakesTheLinksIntoItAlong() async throws {
        let deep = archive.appendingPathComponent("2025/Old")
        try FileManager.default.createDirectory(at: deep, withIntermediateDirectories: true)
        try FileManager.default.moveItem(at: archive.appendingPathComponent("Plan.md"), to: deep.appendingPathComponent("Plan.md"))
        let top = library.appendingPathComponent("Top.md")
        try "[[Plan]] and [[Old/Plan]]".write(to: top, atomically: true, encoding: .utf8)
        let (workspace, manager) = try await makeWindow()
        _ = await workspace.move(papers, into: archive.appendingPathComponent("2025")).value
        try await settle(workspace, manager)
        XCTAssertEqual(text(index), "[[Papers/Plan|the plan]] and [[Draft]]\n", "still found by its folder's name")
        XCTAssertEqual(text(archive.appendingPathComponent("2025/Papers/Draft.md")), draftText)
        XCTAssertEqual(text(top), "[[Papers/Plan]] and [[Old/Plan]]")

        try await undo(workspace, manager)
        XCTAssertTrue(exists(draft))
        XCTAssertEqual(text(top), "[[Plan]] and [[Old/Plan]]")
    }

    // MARK: - Open notes

    /// The note open in the editor changes there, with what was typed and not saved yet, and the caret where it was;
    /// the change to its text is a step of Undo of its own, before the move's.
    func testTheOpenNoteChangesInTheEditor() async throws {
        let (workspace, manager) = try await makeWindow()
        let writes = mainThreadWrites
        workspace.open(draft)
        try await until("open") { workspace.note?.isLoaded == true }
        let textView = workspace.editor.textView
        window?.makeFirstResponder(textView)
        textView.setSelectedRange(NSRange(location: workspace.editor.text.utf16.count, length: 0))
        textView.insertText("Typed.", replacementRange: textView.selectedRange())
        // The typing's step of Undo closes, as at the end of an event; it may not be saved yet.
        try await until("the group closed") { manager.groupingLevel == 0 }
        _ = await workspace.move(plan, into: later).value
        try await settle(workspace, manager)
        XCTAssertEqual(workspace.editor.text, draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Later/Plan]]") + "Typed.")
        XCTAssertEqual(textView.selectedRange(), NSRange(location: workspace.editor.text.utf16.count, length: 0), "the caret stayed")
        try await until("saved") { self.text(self.draft) == workspace.editor.text }
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Update Links")

        try await undo(workspace, manager)
        XCTAssertEqual(workspace.editor.text, draftText + "Typed.")
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Move")
        try await undo(workspace, manager)
        XCTAssertTrue(exists(plan))
        XCTAssertEqual(workspace.editor.text, draftText + "Typed.")
        try await until("saved") { self.text(self.draft) == self.draftText + "Typed." }
        XCTAssertEqual(text(index), indexText)
        XCTAssertEqual(mainThreadWrites, writes, "files changed on the main thread")
    }

    /// The open note moved: its own links look in its new folder first, so the one that would find another note
    /// there says which it means; its picture comes along.
    func testTheMovedOpenNoteKeepsItsLinksAndPicture() async throws {
        let (workspace, manager) = try await makeWindow()
        workspace.open(draft)
        try await until("open") { workspace.note?.isLoaded == true }
        let moved = archive.appendingPathComponent("Draft.md")
        _ = await workspace.move(draft, into: archive).value
        try await settle(workspace, manager)
        XCTAssertEqual(workspace.currentURL?.path, moved.path)
        XCTAssertEqual(workspace.editor.text, draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Papers/Plan]]"))
        try await until("saved") { self.text(moved) == workspace.editor.text }
        try await until("its picture came along") { self.exists(self.archive.appendingPathComponent(".assets/chart.png")) }
        XCTAssertEqual(workspace.index.resolve("Papers/Plan", from: moved)?.path, plan.path)

        try await undo(workspace, manager)
        try await undo(workspace, manager)
        XCTAssertTrue(exists(draft))
        XCTAssertEqual(workspace.editor.text, draftText)
        try await until("saved") { self.text(self.draft) == self.draftText }
    }

    // MARK: - Pictures

    /// Moved into a folder whose `.assets` has another picture of the same name, a note's picture comes along under a
    /// name of its own, which the note says; the other picture stays as it was. Undo takes the note back to its own.
    func testAPictureWhoseNameIsTakenThereComesUnderItsOwn() async throws {
        let ownPicture = Data([0x89, 0x50, 0x4E, 0x47])
        let otherPicture = Data([1, 2, 3])
        try FileManager.default.createDirectory(at: archive.appendingPathComponent(".assets"), withIntermediateDirectories: true)
        try otherPicture.write(to: archive.appendingPathComponent(".assets/chart.png"))
        let report = archive.appendingPathComponent("Report.md")
        try "![Other chart](.assets/chart.png)\n".write(to: report, atomically: true, encoding: .utf8)
        let (workspace, manager) = try await makeWindow()
        let moved = archive.appendingPathComponent("Draft.md")
        _ = await workspace.move(draft, into: archive).value
        try await settle(workspace, manager)
        XCTAssertEqual(try Data(contentsOf: archive.appendingPathComponent(".assets/chart 2.png")), ownPicture)
        XCTAssertEqual(try Data(contentsOf: archive.appendingPathComponent(".assets/chart.png")), otherPicture)
        XCTAssertEqual(text(moved), "# Draft\n\n![Chart](.assets/chart%202.png)\n\nSee [[Papers/Plan]].\n")
        XCTAssertEqual(text(report), "![Other chart](.assets/chart.png)\n")

        try await undo(workspace, manager)
        XCTAssertTrue(exists(draft))
        XCTAssertEqual(text(draft), "# Draft\n\n![Chart](.assets/chart%202.png)\n\nSee [[Plan]].\n", "the links back, the picture under its new name")
        try await until("its picture came back") { self.exists(self.papers.appendingPathComponent(".assets/chart 2.png")) }
        XCTAssertEqual(try Data(contentsOf: papers.appendingPathComponent(".assets/chart 2.png")), ownPicture)
        XCTAssertEqual(try Data(contentsOf: papers.appendingPathComponent(".assets/chart.png")), ownPicture, "kept where it was")
    }

    /// The same with the note open: it shows its own picture under its new name at once.
    func testThePictureOfTheOpenNoteMovedWhereItsNameIsTaken() async throws {
        try FileManager.default.createDirectory(at: archive.appendingPathComponent(".assets"), withIntermediateDirectories: true)
        try Data([1, 2, 3]).write(to: archive.appendingPathComponent(".assets/chart.png"))
        let (workspace, manager) = try await makeWindow()
        workspace.open(draft)
        try await until("open") { workspace.note?.isLoaded == true }
        _ = await workspace.move(draft, into: archive).value
        try await settle(workspace, manager)
        XCTAssertEqual(workspace.editor.text, "# Draft\n\n![Chart](.assets/chart%202.png)\n\nSee [[Papers/Plan]].\n")
        try await until("saved") { self.text(self.archive.appendingPathComponent("Draft.md")) == workspace.editor.text }
        // Undo takes back the links, the picture's name and the move, one after another, as each came.
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Update Links")
        try await undo(workspace, manager)
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Change from Another Device")
        try await undo(workspace, manager)
        XCTAssertEqual(manager.undoMenuItemTitle, "Undo Move")
        try await undo(workspace, manager)
        XCTAssertTrue(exists(draft))
        XCTAssertEqual(workspace.editor.text, draftText)
        try await until("saved") { self.text(self.draft) == self.draftText }
        XCTAssertEqual(try Data(contentsOf: papers.appendingPathComponent(".assets/chart.png")), Data([0x89, 0x50, 0x4E, 0x47]))
    }

    /// Another note open while a move's links are taken back by Undo: it changes in its editor too.
    func testUndoChangesTheNoteOpenThen() async throws {
        let (workspace, manager) = try await makeWindow()
        _ = await workspace.move(plan, into: later).value
        try await settle(workspace, manager)
        XCTAssertEqual(text(index), "[[Later/Plan|the plan]] and [[Draft]]\n")
        workspace.open(index)
        try await until("open") { workspace.note?.isLoaded == true }
        try await undo(workspace, manager)
        XCTAssertEqual(workspace.editor.text, indexText)
        try await until("saved") { self.text(self.index) == self.indexText }
        XCTAssertEqual(text(draft), draftText)
    }

    // MARK: - Renaming

    /// A renamed note's links follow it, only those that found it, and keep what they show.
    func testARenamedNotesLinksFollowIt() async throws {
        let (workspace, manager) = try await makeWindow()
        let other = archive.appendingPathComponent("Notes.md")
        try "[[Plan]] is the old one, [[Papers/Plan]] the new.".write(to: other, atomically: true, encoding: .utf8)
        workspace.index.refresh(folders: [archive], locations: workspace.locations)
        try await until("indexed") { workspace.index.entry(for: other)?.text != nil }
        _ = await workspace.rename(plan, to: "Proposal").value
        try await settle(workspace, manager)
        XCTAssertEqual(text(draft), draftText.replacingOccurrences(of: "[[Plan]]", with: "[[Proposal]]"))
        XCTAssertEqual(text(index), "[[Proposal|the plan]] and [[Draft]]\n")
        XCTAssertEqual(text(other), "[[Plan]] is the old one, [[Proposal]] the new.")
        try await undo(workspace, manager)
        XCTAssertEqual(text(other), "[[Plan]] is the old one, [[Papers/Plan]] the new.")
        XCTAssertEqual(text(index), indexText)
    }

    /// A note from outside the locations, renamed in its own window: the links to it in the notes next to it follow.
    func testANoteFromOutsideRenamedInItsWindow() async throws {
        let note = outside.appendingPathComponent("Draft.md")
        try "# Draft\n\n[[Other]]\n".write(to: note, atomically: true, encoding: .utf8)
        try "See [[Draft]] and [[Draft#Top|the top]].\n".write(to: outside.appendingPathComponent("Other.md"), atomically: true, encoding: .utf8)
        try "[[draft.md]]\n".write(to: outside.appendingPathComponent("Third.md"), atomically: true, encoding: .utf8)
        FileWindows.shared.open(note)
        let controller = try XCTUnwrap(FileWindows.shared.windows.compactMap { $0.windowController as? FileWindowController }.first { FileNode.samePath($0.url, note) })
        fileWindows.append(try XCTUnwrap(controller.window))
        try await until("open") { controller.isLoaded }
        controller.editor(controller.editor, commitTitle: "Plan")
        try await until("renamed") { self.exists(self.outside.appendingPathComponent("Plan.md")) }
        try await until("its window followed") { FileNode.samePath(controller.url, self.outside.appendingPathComponent("Plan.md")) }
        await Workspace.shared.linksFollowed()
        XCTAssertEqual(text(outside.appendingPathComponent("Other.md")), "See [[Plan]] and [[Plan#Top|the top]].\n")
        XCTAssertEqual(text(outside.appendingPathComponent("Third.md")), "[[Plan.md]]\n")
        XCTAssertEqual(text(outside.appendingPathComponent("Plan.md")), "# Draft\n\n[[Other]]\n")
    }
    #endif
}
