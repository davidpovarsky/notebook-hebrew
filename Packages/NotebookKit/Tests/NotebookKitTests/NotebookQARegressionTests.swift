import Synchronization
import XCTest
@testable import NotebookKit
#if os(macOS)
import AppKit
#endif

@MainActor
final class NotebookQARegressionTests: XCTestCase {
    private var library: URL!

    override func setUp() async throws {
        library = TestRun.folder.appendingPathComponent(UUID().uuidString, isDirectory: true).standardizedFileURL
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        try TestRun.setLibrary(library.path)
    }

    override func tearDown() async throws {
        UserDefaults.standard.removeObject(forKey: "NotebookLibrary")
        try FileManager.default.removeItem(at: library)
    }

    private func trashURL(for note: URL) throws -> URL {
        let folder = TestRun.folder.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        return folder.appendingPathComponent(note.lastPathComponent)
    }

    func testExternalWriteAfterEmptyReadStaysAtOriginalPath() async throws {
        let note = library.appendingPathComponent("draft.md")
        let trash = try trashURL(for: note)
        for atomic in [true, false] {
            try Data("   ".utf8).write(to: note)
            let result = EmptyNoteRemoval.trash(note, sendToTrash: { source in
                do {
                    try Data("abc".utf8).write(to: note, options: atomic ? .atomic : [])
                    try FileManager.default.moveItem(at: source, to: trash)
                } catch { XCTFail("fixture failed: \(error)") }
                return (true, trash)
            })
            XCTAssertFalse(result.done)
            XCTAssertEqual(try Data(contentsOf: note), Data("abc".utf8))
            XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: library.path), ["draft.md"])
        }
    }

    func testIdenticalReplacementIsNotTheCheckedFile() async throws {
        let note = library.appendingPathComponent("draft.md")
        let trash = try trashURL(for: note)
        try Data().write(to: note)
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { source in
            do {
                try Data().write(to: note, options: .atomic)
                try FileManager.default.moveItem(at: source, to: trash)
            } catch { XCTFail("fixture failed: \(error)") }
            return (true, trash)
        })
        XCTAssertFalse(result.done)
        XCTAssertEqual(try Data(contentsOf: note), Data())
    }

    func testFailedTrashCannotDiscardANewerWriteOrOverwriteAnotherArrival() async throws {
        let note = library.appendingPathComponent("draft.md")
        try Data().write(to: note)
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { source in
            do { try Data("replacement".utf8).write(to: source, options: .atomic) }
            catch { XCTFail("fixture failed: \(error)") }
            return (false, nil)
        })
        XCTAssertFalse(result.done)
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), "replacement")
    }

    func testReplacementMovedToTrashKeepsItsNameAndNeverOverwritesASecondArrival() async throws {
        let note = library.appendingPathComponent("draft.md")
        let trash = try trashURL(for: note)
        try Data().write(to: note)
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { source in
            XCTAssertEqual(source, note)
            do {
                try Data("first".utf8).write(to: note, options: .atomic)
                try FileManager.default.moveItem(at: source, to: trash)
                // Even if the process ends here, the original name and bytes are in Trash.
                XCTAssertEqual(try String(contentsOf: trash, encoding: .utf8), "first")
                try Data("second".utf8).write(to: note)
            } catch { XCTFail("fixture failed: \(error)") }
            return (true, trash)
        })
        XCTAssertFalse(result.done)
        XCTAssertEqual(try String(contentsOf: trash, encoding: .utf8), "first")
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), "second")
    }

    func testOpenDescriptorCanStillWriteAfterSuccessfulTrash() async throws {
        let note = library.appendingPathComponent("draft.md")
        let trash = try trashURL(for: note)
        try Data().write(to: note)
        let writer = try FileHandle(forWritingTo: note)
        defer { try? writer.close() }
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { source in
            XCTAssertEqual(source, note)
            do { try FileManager.default.moveItem(at: source, to: trash) }
            catch { XCTFail("fixture failed: \(error)") }
            return (true, trash)
        })
        XCTAssertTrue(result.done)
        try writer.write(contentsOf: Data("late".utf8))
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result.place), encoding: .utf8), "late")
    }

    #if os(iOS)
    func testLaunchCleanupPreservesWritesToAutomaticUndoBeforeAndAfterLaunch() async throws {
        let note = library.appendingPathComponent("draft.md")
        try Data().write(to: note)
        let writer = try FileHandle(forWritingTo: note)
        defer { try? writer.close() }
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { _ in throw CocoaError(.featureUnsupported) })
        XCTAssertTrue(result.done)
        let place = try XCTUnwrap(result.place)
        defer { try? FileManager.default.removeItem(at: place.deletingLastPathComponent()) }
        XCTAssertEqual(place.lastPathComponent, note.lastPathComponent)
        XCTAssertFalse(FileNode.isSameOrInside(place, FileManager.default.temporaryDirectory))
        FileOperations.emptyDeleted()
        try writer.write(contentsOf: Data("late".utf8))
        FileOperations.emptyDeleted()
        XCTAssertEqual(try String(contentsOf: place, encoding: .utf8), "late")
    }

    func testOnlyUnsupportedTrashUsesAutomaticUndo() async throws {
        let note = library.appendingPathComponent("draft.md")
        try Data().write(to: note)
        for code in [CocoaError.fileWriteNoPermission, .fileWriteOutOfSpace, .userCancelled] {
            let result = EmptyNoteRemoval.trash(note, sendToTrash: { _ in throw CocoaError(code) })
            XCTAssertFalse(result.done)
            XCTAssertEqual(try Data(contentsOf: note), Data())
        }
        XCTAssertFalse(EmptyNoteRemoval.trash(note, sendToTrash: { _ in (false, nil) }).done)
        XCTAssertTrue(FileManager.default.fileExists(atPath: note.path))
        let taken = EmptyNoteRemoval.trash(note, sendToTrash: { _ in throw CocoaError(.featureUnsupported) })
        let place = try XCTUnwrap(taken.place)
        defer { try? FileManager.default.removeItem(at: place.deletingLastPathComponent()) }
        XCTAssertTrue(taken.done)
        XCTAssertFalse(FileManager.default.fileExists(atPath: note.path))
        XCTAssertEqual(try Data(contentsOf: place), Data())
    }

    private var storeRoot: URL { library.appendingPathComponent("Deleted.noindex", isDirectory: true) }

    private func launch(in folder: URL?, inbox: URL? = nil) async {
        let root = storeRoot
        await Task.detached {
            AutomaticNoteStore(root: root).recover(defaultFolder: folder, inbox: inbox)
        }.value
    }

    func testLaunchRestoresLateWritesExclusivelyAndPreservesCurrentUndo() async throws {
        let drafts = library.appendingPathComponent("Drafts", isDirectory: true)
        try FileManager.default.createDirectory(at: drafts, withIntermediateDirectories: true)
        let note = drafts.appendingPathComponent("draft.md")
        let store = AutomaticNoteStore(root: storeRoot)
        try Data().write(to: note)
        let writer = try FileHandle(forWritingTo: note)
        let place = try XCTUnwrap(store.take(note, expecting: .text))
        store.recover(defaultFolder: library, inbox: nil)
        XCTAssertTrue(FileManager.default.fileExists(atPath: place.path))
        try writer.write(contentsOf: Data("late".utf8))
        try writer.close()
        try Data("replacement".utf8).write(to: note)
        try Data("also taken".utf8).write(to: drafts.appendingPathComponent("draft 2.md"))
        await launch(in: library)
        XCTAssertEqual(try Data(contentsOf: note), Data("replacement".utf8))
        XCTAssertEqual(try Data(contentsOf: drafts.appendingPathComponent("draft 2.md")), Data("also taken".utf8))
        XCTAssertEqual(try Data(contentsOf: drafts.appendingPathComponent("draft 3.md")), Data("late".utf8))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }

    func testLaunchErasesOnlyWhitespaceAndExactGeneratedPaper() async throws {
        let store = AutomaticNoteStore(root: storeRoot)
        let note = library.appendingPathComponent("draft.md")
        try Data("  \n".utf8).write(to: note)
        _ = try XCTUnwrap(store.take(note, expecting: .text))
        let blank = try XCTUnwrap(NotebookPaper.document(.lined, size: PaperSize.a4.size))
        let changed = try XCTUnwrap(NotebookPaper.document(.cornell, size: PaperSize.letter.size))
        for name in ["plain.pdf", "changed.pdf"] {
            let pdf = library.appendingPathComponent(name)
            try blank.write(to: pdf)
            let place = try XCTUnwrap(store.take(pdf, expecting: .paper(blank)))
            if name == "changed.pdf" { try changed.write(to: place, options: .atomic) }
        }
        await launch(in: nil)
        XCTAssertFalse(FileManager.default.fileExists(atPath: note.path))
        XCTAssertFalse(FileManager.default.fileExists(atPath: library.appendingPathComponent("plain.pdf").path))
        XCTAssertEqual(try Data(contentsOf: library.appendingPathComponent("changed.pdf")), changed)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }

    func testMissingFolderUsesNewNoteFolderAndFailedReturnRetries() async throws {
        let drafts = library.appendingPathComponent("Drafts", isDirectory: true)
        try FileManager.default.createDirectory(at: drafts, withIntermediateDirectories: true)
        let note = drafts.appendingPathComponent("draft.md")
        try Data().write(to: note)
        let place = try XCTUnwrap(AutomaticNoteStore(root: storeRoot).take(note, expecting: .text))
        try Data("late".utf8).write(to: place)
        try FileManager.default.removeItem(at: drafts)
        let chosen = library.appendingPathComponent("Chosen", isDirectory: true)
        try Data().write(to: chosen)
        await launch(in: chosen)
        XCTAssertEqual(try Data(contentsOf: place), Data("late".utf8))
        try FileManager.default.removeItem(at: chosen)
        try FileManager.default.createDirectory(at: chosen, withIntermediateDirectories: false)
        await launch(in: chosen)
        XCTAssertEqual(try Data(contentsOf: chosen.appendingPathComponent("draft.md")), Data("late".utf8))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }

    func testLaunchFindsLegacyContentAndClearsAbandonedFolders() async throws {
        let inbox = library.appendingPathComponent("Inbox", isDirectory: true)
        for name in ["draft.md", "unknown.pdf", ""] {
            let folder = storeRoot.appendingPathComponent(UUID().uuidString, isDirectory: true)
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
            if !name.isEmpty { try Data(name == "draft.md" ? "text".utf8 : " ".utf8).write(to: folder.appendingPathComponent(name)) }
        }
        await launch(in: inbox, inbox: inbox)
        XCTAssertEqual(try Data(contentsOf: inbox.appendingPathComponent("draft.md")), Data("text".utf8))
        XCTAssertEqual(try Data(contentsOf: inbox.appendingPathComponent("unknown.pdf")), Data(" ".utf8))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }

    func testGoneDefaultAndOriginalFoldersUseExistingInbox() async throws {
        let inbox = library.appendingPathComponent("Inbox", isDirectory: true)
        let missing = library.appendingPathComponent("Gone", isDirectory: true)
        for folder in [inbox, missing] { try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true) }
        let note = missing.appendingPathComponent("draft.md")
        try Data().write(to: note)
        let place = try XCTUnwrap(AutomaticNoteStore(root: storeRoot).take(note, expecting: .text))
        try Data("late".utf8).write(to: place)
        try FileManager.default.removeItem(at: missing)
        await launch(in: missing, inbox: inbox)
        XCTAssertEqual(try Data(contentsOf: inbox.appendingPathComponent("draft.md")), Data("late".utf8))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }

    func testFailedAutomaticMoveLeavesNoUUIDFolder() async throws {
        let store = AutomaticNoteStore(root: storeRoot)
        XCTAssertNil(store.take(library.appendingPathComponent("vanished.md"), expecting: .text))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: storeRoot.path), [])
    }
    #endif

    func testCurrentCloudBlankWithUnavailableConflictFlagCanGoToTrash() async throws {
        let note = library.appendingPathComponent("cloud.md")
        let trash = try trashURL(for: note)
        try Data().write(to: note)
        let result = EmptyNoteRemoval.trash(note, sendToTrash: { url in
            try FileManager.default.moveItem(at: url, to: trash)
            return (true, trash)
        }, provider: { _ in .init(ubiquitous: true, status: .current, conflicts: nil) })
        XCTAssertTrue(result.done)
        XCTAssertEqual(try Data(contentsOf: trash), Data())
    }

    func testHardLinkAndUncertainCloudVersionsNeverReachTrash() async throws {
        let note = library.appendingPathComponent("draft.md")
        let link = library.appendingPathComponent("link.md")
        try Data().write(to: note)
        try FileManager.default.linkItem(at: note, to: link)
        let forbidden: EmptyNoteRemoval.Move = { _ in XCTFail("unsafe move"); return (false, nil) }
        XCTAssertFalse(EmptyNoteRemoval.trash(note, sendToTrash: forbidden).done)
        try FileManager.default.removeItem(at: link)
        typealias State = EmptyNoteRemoval.ProviderState
        let current = State(ubiquitous: true, status: .current, conflicts: false)
        for unsafe in [State(ubiquitous: true, status: .current, conflicts: true),
                       State(ubiquitous: true, status: .downloaded, conflicts: false),
                       State(ubiquitous: true, status: .notDownloaded, conflicts: false),
                       State(ubiquitous: true, status: nil, conflicts: false),
                       State(ubiquitous: true, status: nil, conflicts: nil)] {
            var reads = 0
            let result = EmptyNoteRemoval.trash(note, sendToTrash: forbidden) { _ in
                reads += 1
                return reads == 1 ? current : unsafe
            }
            XCTAssertEqual(reads, 2)
            XCTAssertFalse(result.done)
        }
        XCTAssertTrue(FileManager.default.fileExists(atPath: note.path))
    }

    func testFolderRefreshDuringTrashAndNewArrivalKeepRecentAndHistory() async throws {
        let folder = library.appendingPathComponent("Papers", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let note = folder.appendingPathComponent("draft.md")
        let other = library.appendingPathComponent("other.md")
        let trash = try trashURL(for: note)
        try Data().write(to: note)
        try Data("other".utf8).write(to: other)
        let workspace = Workspace()
        workspace.start()
        try await TestRun.wait { !workspace.hasReadLocations || !workspace.reader.isIdle }
        await withCheckedContinuation { done in workspace.readFolders(to: folder, including: true) { done.resume() } }
        workspace.open(note)
        NoteHistory.shared.keep("earlier", of: note)
        let entered = Mutex(false)
        let resume = DispatchSemaphore(value: 0)
        EmptyNoteRemoval.$move.withValue({ source in
            entered.withLock { $0 = true }
            guard resume.wait(timeout: .now() + TestRun.patience) == .success else { XCTFail("refresh timed out"); return (false, nil) }
            do {
                try FileManager.default.moveItem(at: source, to: trash)
                try Data("arrival".utf8).write(to: note)
            } catch { XCTFail("fixture failed: \(error)") }
            return (true, trash)
        }) { workspace.open(other) }
        try await TestRun.wait { !entered.withLock { $0 } }
        XCTAssertTrue(entered.withLock { $0 })
        await workspace.readAgain(folder)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: folder.path), ["draft.md"])
        XCTAssertTrue(workspace.isLeaving(note))
        #if os(iOS)
        XCTAssertTrue(workspace.visibleChildren(of: folder).isEmpty)
        #endif
        resume.signal()
        await workspace.changeFiles { _ in }.value
        try await TestRun.wait { !workspace.reader.isIdle }
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), "arrival")
        XCTAssertTrue(workspace.recents.contains { FileNode.samePath(URL(fileURLWithPath: $0), note) })
        XCTAssertFalse(workspace.isLeaving(note))
        XCTAssertNotNil(workspace.node(for: note, reading: false))
        let versions = await NoteHistory.shared.versions(of: note)
        XCTAssertFalse(versions.isEmpty)
    }

    func testHistoryQueueRechecksOccupancy() async throws {
        let note = library.appendingPathComponent("draft.md")
        NoteHistory.shared.keep("earlier", of: note)
        try Data("new".utf8).write(to: note)
        NoteHistory.shared.trash(note, as: NoteHistory.trashedName(), ifVacant: true)
        let versions = await NoteHistory.shared.versions(of: note)
        XCTAssertFalse(versions.isEmpty)
    }

    func testRedoAfterUndoPreservesExternalText() async throws {
        let note = library.appendingPathComponent("draft.md")
        let other = library.appendingPathComponent("other.md")
        try Data(" ".utf8).write(to: note)
        try Data("other".utf8).write(to: other)
        let workspace = Workspace()
        workspace.start()
        try await TestRun.wait { !workspace.hasReadLocations || !workspace.reader.isIdle }
        workspace.open(note)
        workspace.open(other)
        await workspace.changeFiles { _ in }.value
        XCTAssertFalse(FileManager.default.fileExists(atPath: note.path))
        let manager = workspace.fileUndoManager
        try await TestRun.wait { manager.groupingLevel != 0 }
        XCTAssertTrue(manager.canUndo)
        manager.undo()
        await workspace.changeFiles { _ in }.value
        XCTAssertEqual(try Data(contentsOf: note), Data(" ".utf8))
        try Data("external".utf8).write(to: note, options: .atomic)
        XCTAssertTrue(manager.canRedo)
        manager.redo()
        await workspace.changeFiles { _ in }.value
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), "external")
    }

    func testFolderTodoCleanupDoesNotFollowASymlink() async throws {
        let note = library.appendingPathComponent("draft.md")
        let link = library.appendingPathComponent("link.md")
        try Data().write(to: note)
        try FileManager.default.createSymbolicLink(at: link, withDestinationURL: note)
        let removed = await Task.detached { FileOperations.removeEmptyNote(link) }.value
        XCTAssertFalse(removed)
        XCTAssertEqual(try FileManager.default.destinationOfSymbolicLink(atPath: link.path), note.path)
        XCTAssertTrue(FileManager.default.fileExists(atPath: note.path))
    }

    func testChangedHandwrittenNoteStaysAfterLeaving() async throws {
        let workspace = Workspace()
        workspace.start()
        try await TestRun.wait { !workspace.hasReadLocations || !workspace.reader.isIdle }
        let made = await workspace.newHandwrittenNote(in: library).value
        let note = try XCTUnwrap(made)
        let original = try Data(contentsOf: note)
        let changed = try XCTUnwrap(NotebookPaper.document(.cornell, size: PaperSize.letter.size))
        XCTAssertNotEqual(original, changed)
        try changed.write(to: note, options: .atomic)
        #if os(iOS)
        workspace.closeFile()
        await workspace.changeFiles { _ in }.value
        #else
        let result = await Task.detached { EmptyNoteRemoval.trash(note, expecting: .paper(original)) }.value
        XCTAssertFalse(result.done)
        #endif
        XCTAssertEqual(try Data(contentsOf: note), changed)
    }

    #if os(macOS)
    func testQuitKeepsAnExternalWrite() async throws {
        let note = library.appendingPathComponent("draft.md")
        try Data().write(to: note)
        let workspace = Workspace()
        workspace.start()
        try await TestRun.wait { !workspace.hasReadLocations || !workspace.reader.isIdle }
        workspace.open(note)
        XCTAssertTrue(try XCTUnwrap(workspace.note).isEmpty)
        try Data("new".utf8).write(to: note, options: .atomic)
        workspace.saveAll(quitting: true)
        XCTAssertEqual(try Data(contentsOf: note), Data("new".utf8))
    }

    func testSidebarUsesTheInboxDisplayNameOnlyForItsOwnFolder() async throws {
        let workspace = Workspace()
        workspace.start()
        try await TestRun.wait { !workspace.hasReadLocations || !workspace.reader.isIdle }
        let sidebar = SidebarController(workspace: workspace)
        let inbox = try XCTUnwrap(workspace.inboxFolder)
        let node = FileNode(url: inbox, kind: .folder, parent: nil, linkedAs: "raw folder label")
        let cell = try XCTUnwrap(sidebar.outlineView(sidebar.outline, viewFor: nil, item: node) as? SidebarFileCell)
        XCTAssertEqual(cell.label.stringValue, String(localized: "Inbox", bundle: .module))
        XCTAssertEqual(node.name, "raw folder label")
        XCTAssertEqual(node.url.lastPathComponent, "Inbox")
        let other = FileNode(url: library.appendingPathComponent("Other/Inbox"), kind: .folder, parent: nil)
        let second = try XCTUnwrap(sidebar.outlineView(sidebar.outline, viewFor: nil, item: other) as? SidebarFileCell)
        XCTAssertEqual(second.label.stringValue, "Inbox")
    }
    #endif

    func testHebrewFolderAndPictureErrors() throws {
        let he = try XCTUnwrap(Bundle.module.path(forResource: "he", ofType: "lproj").flatMap(Bundle.init(path:)))
        func translated(_ key: String) -> String { he.localizedString(forKey: key, value: nil, table: nil) }
        XCTAssertEqual(translated("Notebook Can’t Read This Folder"), "מחברת לא יכולה לקרוא תיקייה זו")
        XCTAssertEqual(String(format: translated("Choose “%@” again to let Notebook read it."), "תיקייה A"),
                       "כדי לאפשר למחברת לקרוא את התיקייה ״תיקייה A״, יש לבחור בה שוב.")
        XCTAssertEqual(translated("Choose Again…"), "בחירה מחדש…")
        XCTAssertEqual(translated("Some pictures couldn’t be added."), "לא ניתן היה להוסיף חלק מהתמונות.")
        XCTAssertEqual(String(format: translated("Pictures that couldn’t be read: %lld"), 2), "מספר התמונות שלא ניתן היה לקרוא: 2")
    }
}
