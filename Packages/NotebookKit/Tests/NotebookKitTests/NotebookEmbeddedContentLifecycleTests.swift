import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

/// Native ownership tests. The injected input fixture qualifies the host boundary, not the original Hanlin UI.
@MainActor
final class NotebookEmbeddedContentLifecycleTests: XCTestCase {
    private var folders: [URL] = []
    private var workspaces: [Workspace] = []
    private var renderers: [PendingInput] = []
    private var windows: [FileWindowController] = []
    private var nativeWindows: [NSWindow] = []
    private var additionalDocuments: [NoteDocument] = []

    override func setUp() async throws { _ = NSApplication.shared }

    override func tearDown() async throws {
        for renderer in renderers { renderer.release(); renderer.fail = false; renderer.pending = false }
        try await until { Workspace.shared.embeddedContentLifecycle.pending == 0 }
        for workspace in workspaces {
            try await until { workspace.embeddedContentLifecycle.pending == 0 }
            workspace.editor.retireEmbeddedContent()
            workspace.note?.close()
        }
        for window in windows {
            window.editor.retireEmbeddedContent()
            window.closeAfterEmbeddedContentDrain()
        }
        for window in nativeWindows { window.close() }
        for document in additionalDocuments { document.close() }
        await NoteDocument.allWritten()
        for folder in folders { try? FileManager.default.removeItem(at: folder) }
    }

    private func until(_ condition: () -> Bool, file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(TestRun.patience)
        while !condition() {
            guard Date() < deadline else {
                XCTFail("The original lifecycle gate did not settle", file: file, line: line)
                throw FixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(10))
        }
    }

    private func folder() throws -> URL {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-embedded-lifecycle-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        folders.append(folder)
        return folder
    }

    private func source() throws -> (NotebookEmbeddedContent, String) {
        let content = try NotebookEmbeddedContent(documentID: UUID(), appID: "notebook", title: "Native fixture",
            fallbackSummary: "one", payload: Data(#"{"count":1,"unknown":"עברית"}"#.utf8))
        return (content, "Before\n\n" + (try NotebookEmbeddedContentFormat.source(content, syntax: .markdown))
            + "\n\nAfter\n\n" + NotebookEmbeddedContentFormat.documentMetadata(content.reference.documentID, syntax: .markdown) + "\n")
    }

    private func setup() throws -> (Workspace, PendingInput, URL, URL, URL, String) {
        let folder = try folder()
        let first = folder.appendingPathComponent("First.md"), second = folder.appendingPathComponent("Second.md"), third = folder.appendingPathComponent("Third.md")
        let (content, text) = try source()
        try text.write(to: first, atomically: true, encoding: .utf8)
        try "Second note".write(to: second, atomically: true, encoding: .utf8)
        try "Third note".write(to: third, atomically: true, encoding: .utf8)
        let workspace = Workspace(), renderer = PendingInput()
        workspaces.append(workspace); renderers.append(renderer)
        workspace.embeddedContentLifecycle.onFailure = { renderer.failures.append($0) }
        workspace.installEmbeddedContent(allowedAppIDs: ["notebook"], factory: renderer.make)
        workspace.open(first)
        workspace.editor.updateEmbeddedContentViews()
        let session = try XCTUnwrap(workspace.editor.embeddedContentBinding?.mounts[content.reference.instanceID]?.session)
        try workspace.editor.activateEmbeddedContent(session)
        renderer.pending = true
        return (workspace, renderer, first, second, third, text)
    }

    #if DEBUG
    private func plainNote() throws -> (Workspace, PendingInput, NoteDocument) {
        let url = try folder().appendingPathComponent("Untitled.md")
        try "".write(to: url, atomically: true, encoding: .utf8)
        let workspace = Workspace(), renderer = PendingInput()
        workspaces.append(workspace)
        renderers.append(renderer)
        workspace.embeddedContentLifecycle.onFailure = { renderer.failures.append($0) }
        workspace.installEmbeddedContent(allowedAppIDs: ["notebook"], factory: renderer.make)
        workspace.open(url)
        XCTAssertNotNil(workspace.editor.embeddedContentBinding)
        XCTAssertFalse(workspace.editor.needsEmbeddedContentDrain)
        XCTAssertTrue(workspace.editor.replace(NSRange(location: 0, length: 0), with: "First line"))
        return (workspace, renderer, try XCTUnwrap(workspace.note))
    }

    private func onFirstSave(_ note: NoteDocument, _ action: @escaping @MainActor () -> Void) {
        // Only the action can start the first save or pick up the edit made in its callback.
        note.cancelAutosaveTimerForTesting()
        let previous = note.onSave
        note.onSave = { [weak note] in
            note?.onSave = previous
            previous?()
            action()
            note?.cancelAutosaveTimerForTesting()
        }
    }

    private func appendLine(_ editor: EditorController) {
        XCTAssertTrue(editor.replace(NSRange(location: editor.storage.length, length: 0), with: "\nLast line"))
    }

    func testPlainNoteRenameKeepsTypingDuringTheFirstSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        let original = note.url, destination = original.deletingLastPathComponent().appendingPathComponent("Groceries.md")
        onFirstSave(note) {
            XCTAssertTrue(workspace.editor.embeddedContentBinding?.isFlushing == true)
            self.appendLine(workspace.editor)
        }
        let result = await workspace.rename(original, to: "Groceries", updatingLinks: false).value
        XCTAssertEqual(result, destination)
        XCTAssertTrue(renderer.failures.isEmpty, "\(renderer.failures)")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: destination, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
    }

    func testPlainMoveKeepsTypingWhenNavigationIsQueuedDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        let original = note.url, target = try folder()
        let next = target.appendingPathComponent("Next.md")
        try "Other".write(to: next, atomically: true, encoding: .utf8)
        onFirstSave(note) {
            self.appendLine(workspace.editor)
            workspace.open(next)
        }
        let result = await workspace.move(original, into: target).value
        XCTAssertEqual(result, target.appendingPathComponent("Untitled.md"))
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        XCTAssertTrue(note.isClosed)
        XCTAssertEqual(workspace.editor.text, "Other")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), "First line\nLast line")
        XCTAssertEqual(try String(contentsOf: next, encoding: .utf8), "Other")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testPlainRenameWithNewerLocalWrite() async throws {
        let (workspace, _, note) = try plainNote()
        onFirstSave(note) {
            self.appendLine(workspace.editor)
            note.saveNow()
            self.onFirstSave(note) { self.appendLine(workspace.editor) }
        }
        let result = await workspace.rename(note.url, to: "Later", updatingLinks: false).value
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), "First line\nLast line\nLast line")
    }

    func testFolderMoveKeepsTypingInFileWindow() async throws {
        let root = try folder(), target = try folder()
        let url = root.appendingPathComponent("Window.md")
        try "".write(to: url, atomically: true, encoding: .utf8)
        FileWindows.shared.open(url)
        defer {
            FileWindows.shared.close(atOrInside: root)
            FileWindows.shared.close(atOrInside: target)
        }
        let editor = try XCTUnwrap(FileWindows.shared.editor(showing: url))
        let note = try XCTUnwrap(NoteDocument.documents(atOrInside: url).first)
        try editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"], factory: PendingInput().make)
        XCTAssertTrue(editor.replace(NSRange(location: 0, length: 0), with: "First line"))
        onFirstSave(note) { self.appendLine(editor) }
        let workspace = Workspace()
        workspaces.append(workspace)
        let moved = await workspace.move(root, into: target).value
        let destination = try XCTUnwrap(moved).appendingPathComponent("Window.md")
        await NoteDocument.allWritten()
        XCTAssertEqual(note.url, destination)
        XCTAssertEqual(try String(contentsOf: destination, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: url.path))
    }

    func testMoveSavesHeldTypingAfterBackgroundAndQuitRefuse() async throws {
        let (workspace, _, note) = try plainNote()
        let original = note.url, moved = try folder().appendingPathComponent("Moved.md")
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: original)
        defer { workspace.finishEmbeddedContentFileMutation() }
        let documents = await NoteDocument.beginMoving(original)
        for quitting in [false, true] {
            appendLine(workspace.editor)
            do {
                try await workspace.saveAllWithEmbeddedContent(quitting: quitting)
                XCTFail("A file mutation is still open")
            } catch NotebookEmbeddedContentError.notDurable {}
            XCTAssertFalse(note.isClosed)
        }
        try FileManager.default.moveItem(at: original, to: moved)
        NoteDocument.endMoving(documents, from: original, to: moved)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: moved, encoding: .utf8), "First line\nLast line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
    }

    func testPlainNoteDuplicateDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        onFirstSave(note) { self.appendLine(workspace.editor) }
        let copy = await workspace.duplicate(note.url).value
        XCTAssertNil(copy)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertEqual(workspace.editor.text, "First line\nLast line")
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
    }

    func testTrashRefusesTypingDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        let original = note.url
        onFirstSave(note) { self.appendLine(workspace.editor) }
        let result = await workspace.trashNow(original)
        defer { if let place = result.place { try? FileManager.default.removeItem(at: place) } }
        XCTAssertFalse(result.done)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertFalse(note.isClosed)
        XCTAssertEqual(workspace.editor.text, "First line\nLast line")
        XCTAssertTrue(FileManager.default.fileExists(atPath: original.path))
    }

    func testOwnPlaceholder() async throws {
        let (workspace, _, note) = try plainNote()
        let b = note.url.deletingLastPathComponent().appendingPathComponent("B.md")
        try "B valuable text".write(to: b, atomically: true, encoding: .utf8)
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: note.url)
        defer { workspace.finishEmbeddedContentFileMutation() }
        let delay = FileLoading.debugDelay
        defer { FileLoading.debugDelay = delay }
        FileLoading.debugDelay = 0
        workspace.open(b)
        let other = try XCTUnwrap(workspace.note)
        XCTAssertFalse(other.isLoaded)
        // Hold the real show callback until the background request is queued ahead of it.
        let show = try XCTUnwrap(other.onLoad)
        other.onLoad = nil
        let (gate, release) = AsyncStream<Void>.makeStream()
        defer { release.finish() }
        let queue = workspace.embeddedContentLifecycle
        let blocker = queue.enqueue { for await _ in gate {} }
        let background = Task { @MainActor in try await workspace.saveAllWithEmbeddedContent() }
        try await until { other.isLoaded && queue.pending == 2 }
        show(other.text)
        XCTAssertEqual(queue.pending, 3)
        XCTAssertTrue(workspace.editor.isWaitingForText)
        XCTAssertEqual(other.text, "B valuable text")
        release.finish()
        try await blocker.value
        do {
            try await background.value
            XCTFail("Background save accepted a placeholder")
        } catch NotebookEmbeddedContentError.notDurable {}
        try await queue.enqueue {}.value
        await other.saved()
        XCTAssertEqual(workspace.editor.text, "B valuable text")
        XCTAssertEqual(try String(contentsOf: b, encoding: .utf8), "B valuable text")
    }

    func testRenameAfterUndoOfFailedSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        note.saveNow()
        await note.saved()
        appendLine(workspace.editor)
        let directory = note.url.deletingLastPathComponent()
        let permissions = try XCTUnwrap(FileManager.default.attributesOfItem(atPath: directory.path)[.posixPermissions])
        let delays = NoteDocument.retryDelays
        do {
            try FileManager.default.setAttributes([.posixPermissions: 0o555], ofItemAtPath: directory.path)
            defer {
                try? FileManager.default.setAttributes([.posixPermissions: permissions], ofItemAtPath: directory.path)
                NoteDocument.retryDelays = delays
            }
            NoteDocument.retryDelays = []
            let refused = await workspace.rename(note.url, to: "Blocked", updatingLinks: false).value
            XCTAssertNil(refused)
            XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
            XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
        }
        XCTAssertEqual(note.failedWrites, 1)
        workspace.editor.reload(text: "First line")
        XCTAssertFalse(note.hasUnsavedChanges)
        let result = await workspace.rename(note.url, to: "Clean", updatingLinks: false).value
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), "First line")
    }

    func testRenameAfterCleanExternalChange() async throws {
        let (workspace, _, note) = try plainNote()
        onFirstSave(note) {
            do { try "First line\nRemote".write(to: note.url, atomically: true, encoding: .utf8) }
            catch { XCTFail("External update failed: \(error)") }
            note.presentedItemDidChange()
        }
        let result = await workspace.rename(note.url, to: "Clean", updatingLinks: false).value
        XCTAssertFalse(note.hasUnsavedChanges)
        XCTAssertEqual(note.savedText, "First line\nRemote")
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), note.savedText)
    }

    func testPendingRendererPreventsRenameOnDrainFailure() async throws {
        let (workspace, renderer, first, _, _, _) = try setup()
        XCTAssertTrue(workspace.editor.needsEmbeddedContentDrain)
        renderer.fail = true
        let result = await workspace.rename(first, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(result)
        XCTAssertTrue(renderer.pending)
        XCTAssertEqual(renderer.starts, 1)
        XCTAssertEqual(renderer.revokes, 0)
    }

    func testStagedReceiptWithoutActiveInputStillDrains() async throws {
        let (workspace, _, first, _, _, _) = try setup()
        try await workspace.editor.drainEmbeddedContentInput()
        let binding = try XCTUnwrap(workspace.editor.embeddedContentBinding)
        try XCTUnwrap(binding.mounts.values.first).session.retire()
        XCTAssertFalse(binding.staged.isEmpty)
        XCTAssertTrue(workspace.editor.needsEmbeddedContentDrain)
        let renamed = await workspace.rename(first, to: "Saved", updatingLinks: false).value
        XCTAssertNotNil(renamed)
        XCTAssertTrue(binding.staged.isEmpty)
    }

    func testRenameRefusesConflictDuringMovePreparation() async throws {
        let (workspace, renderer, note) = try plainNote()
        let old = note.url
        onFirstSave(note) {
            XCTAssertTrue(workspace.editor.embeddedContentBinding?.isFlushing == true)
            workspace.editor.reload(text: "Local instead")
            do { try "External instead".write(to: old, atomically: true, encoding: .utf8) }
            catch { XCTFail("Could not replace note: \(error)") }
        }
        let result = await workspace.rename(old, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(result)
        XCTAssertNotNil(note.conflict)
        XCTAssertEqual(note.url, old)
        XCTAssertEqual(note.text, "Local instead")
        XCTAssertEqual(try String(contentsOf: old, encoding: .utf8), "External instead")
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
        let again = await workspace.rename(old, to: "Again", updatingLinks: false).value
        XCTAssertNil(again)
    }

    func testMoveRefusesFailedWriteDuringMovePreparation() async throws {
        let (workspace, renderer, note) = try plainNote()
        let old = note.url, target = try folder(), directory = old.deletingLastPathComponent()
        let permissions = try XCTUnwrap(FileManager.default.attributesOfItem(atPath: directory.path)[.posixPermissions] as? NSNumber).intValue
        let previous = NotebookOperation.begin
        defer {
            NotebookOperation.begin = previous
            try? FileManager.default.setAttributes([.posixPermissions: permissions], ofItemAtPath: directory.path)
        }
        onFirstSave(note) {
            self.appendLine(workspace.editor)
            // Fail only the next write. Restore permission before the filesystem move can run.
            NotebookOperation.begin = { kind in
                guard case .save = kind else { return previous?(kind) }
                NotebookOperation.begin = previous
                let finish = previous?(kind)
                do { try FileManager.default.setAttributes([.posixPermissions: 0o555], ofItemAtPath: directory.path) }
                catch { XCTFail("Could not deny write: \(error)") }
                return { status in
                    if case .failure = status {} else { XCTFail("Expected a failed write") }
                    do { try FileManager.default.setAttributes([.posixPermissions: permissions], ofItemAtPath: directory.path) }
                    catch { XCTFail("Could not restore permissions: \(error)") }
                    finish?(status)
                }
            }
        }
        let result = await workspace.move(old, into: target).value
        XCTAssertNil(result)
        XCTAssertEqual(note.url, old)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
        note.saveNow()
        await note.saved()
        XCTAssertEqual(try String(contentsOf: old, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: target.appendingPathComponent(old.lastPathComponent).path))
    }

    func testRenameAcceptsFullySavedPaste() async throws {
        let (workspace, renderer, note) = try plainNote()
        let (_, block) = try source()
        onFirstSave(note) {
            let editor = workspace.editor
            XCTAssertTrue(editor.replace(NSRange(location: editor.storage.length, length: 0), with: "\n\n" + block))
            note.saveNow()
        }
        let result = await workspace.rename(note.url, to: "Saved", updatingLinks: false).value
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), "First line\n\n" + block)
        XCTAssertFalse(note.hasUnsavedChanges)
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testRenameRefusesBlockPastedDuringPlainSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        let (_, block) = try source()
        onFirstSave(note) {
            let editor = workspace.editor
            XCTAssertTrue(editor.replace(NSRange(location: editor.storage.length, length: 0), with: "\n\n" + block))
        }
        let renamed = await workspace.rename(note.url, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(renamed)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
        XCTAssertTrue(workspace.editor.text.hasSuffix(block))
    }

    func testRenameRefusesAnInFlightFlush() async throws {
        let (workspace, renderer, note) = try plainNote()
        let binding = try XCTUnwrap(workspace.editor.embeddedContentBinding)
        binding.isFlushing = true
        defer { binding.isFlushing = false }
        let renamed = await workspace.rename(note.url, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(renamed)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
    }

    func testInactiveBlockActivatedDuringRenameSaveKeepsItsInput() async throws {
        let (workspace, renderer, first, _, _, _) = try setup()
        renderer.pending = false
        workspace.editor.retireEmbeddedContent()
        workspace.bindOpenEmbeddedContent()
        let session = try XCTUnwrap(workspace.editor.embeddedContentBinding?.mounts.values.first?.session)
        XCTAssertFalse(workspace.editor.needsEmbeddedContentDrain)
        XCTAssertTrue(workspace.editor.replace(NSRange(location: 0, length: 0), with: "More "))
        onFirstSave(try XCTUnwrap(workspace.note)) {
            do { try workspace.editor.activateEmbeddedContent(session) }
            catch { XCTFail("Activation failed: \(error)") }
            renderer.pending = true
        }
        let result = await workspace.rename(first, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(result)
        XCTAssertTrue(session.active)
        XCTAssertTrue(workspace.editor.hasPendingEmbeddedContentInput)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
    }

    func testMountedRendererGetsInputDuringRenameSave() async throws {
        let (workspace, renderer, first, _, _, _) = try setup()
        renderer.pending = false
        XCTAssertTrue(workspace.editor.needsEmbeddedContentDrain)
        XCTAssertTrue(workspace.editor.replace(NSRange(location: 0, length: 0), with: "More "))
        onFirstSave(try XCTUnwrap(workspace.note)) { renderer.pending = true }
        let result = await workspace.rename(first, to: "Blocked", updatingLinks: false).value
        XCTAssertNil(result)
        XCTAssertTrue(renderer.pending)
        XCTAssertEqual(renderer.revokes, 0)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
    }

    #endif

    func testNavigationJoinsInputAndOnlyLatestDestinationChangesHistory() async throws {
        let (workspace, renderer, first, second, third, _) = try setup()
        let originalNote = try XCTUnwrap(workspace.note)
        let history = workspace.history
        renderer.suspend = true
        workspace.open(second)
        try await until { renderer.gate != nil }
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertEqual(workspace.history, history)
        XCTAssertFalse(originalNote.isClosed)
        XCTAssertEqual(renderer.revokes, 0)
        workspace.open(third)
        renderer.release()
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(workspace.currentURL, third)
        XCTAssertEqual(workspace.history, history + [third])
        XCTAssertTrue(originalNote.isClosed)
        XCTAssertTrue(renderer.failures.isEmpty)
        let saved = NotebookEmbeddedContentFormat.scan(try String(contentsOf: first, encoding: .utf8))
        XCTAssertEqual(saved.blocks.first?.content.payload, renderer.nextPayload)
        XCTAssertEqual(renderer.revokes, 1)
    }

    func testFailedInputPreservesNoteHistoryAndQuitAndDoesNotCreateNewFile() async throws {
        let (workspace, renderer, first, second, _, text) = try setup()
        let note = try XCTUnwrap(workspace.note), history = workspace.history
        renderer.fail = true
        workspace.open(second)
        try await until { workspace.embeddedContentLifecycle.pending == 0 && !renderer.failures.isEmpty }
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertEqual(workspace.history, history)
        XCTAssertEqual(workspace.editor.text, text)
        XCTAssertFalse(note.isClosed)
        XCTAssertEqual(renderer.revokes, 0)
        do {
            try await workspace.saveAllWithEmbeddedContent(quitting: true)
            XCTFail("A rejected input frontier cannot authorize termination")
        } catch { XCTAssertTrue(error is FixtureError) }
        XCTAssertFalse(workspace.hasQuit)
        XCTAssertFalse(note.isClosed)
        let made = await workspace.newNote(in: first.deletingLastPathComponent(), title: "Must not exist").value
        XCTAssertNil(made)
        XCTAssertFalse(FileManager.default.fileExists(atPath: first.deletingLastPathComponent().appendingPathComponent("Must not exist.md").path))
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertTrue(renderer.pending)
    }

    func testCancelledCallerDoesNotReleaseSuspendedWriteOrAdmitConcurrentDrain() async throws {
        let (workspace, renderer, first, _, _, _) = try setup()
        renderer.suspend = true
        let firstFlush = Task { try await workspace.flushEmbeddedContent() }
        try await until { renderer.gate != nil }
        firstFlush.cancel()
        let followingSave = Task { try await workspace.saveAllWithEmbeddedContent() }
        await Task.yield()
        XCTAssertEqual(renderer.starts, 1)
        XCTAssertTrue(renderer.pending)
        renderer.release()
        try await firstFlush.value
        try await followingSave.value
        XCTAssertEqual(renderer.maximumConcurrentDrains, 1)
        XCTAssertEqual(renderer.events, ["start", "finish", "start", "finish"])
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(try String(contentsOf: first, encoding: .utf8)).blocks.first?.content.payload,
                       renderer.nextPayload)
        XCTAssertFalse(renderer.pending)
    }

    func testExternalReplacementRetainsRealConflictUntilOriginalInputIsDrained() async throws {
        let (workspace, renderer, first, _, _, original) = try setup()
        let note = try XCTUnwrap(workspace.note)
        let remote = original.replacingOccurrences(of: "Before\n", with: "Before changed elsewhere\n")
        XCTAssertEqual(note.text, note.savedText, "Pending original fields are not yet native source")
        XCTAssertTrue(note.hasPendingEmbeddedInput?() == true)
        try await Task.detached {
            var failure: Error?
            NSFileCoordinator().coordinate(writingItemAt: first, options: .forReplacing, error: nil) { url in
                do { try FileOperations.replace(url, with: Data(remote.utf8)) } catch { failure = error }
            }
            if let failure { throw failure }
        }.value
        note.presentedItemDidChange()
        try await until { note.conflict != nil && note.isEmbeddedContentDraftEditable }
        XCTAssertEqual(note.conflict?.otherText, remote)
        XCTAssertEqual(note.text, original)
        XCTAssertEqual(workspace.editor.text, original)
        XCTAssertTrue(renderer.pending)
        XCTAssertFalse(note.isEmbeddedContentWritable)
        XCTAssertTrue(note.isEmbeddedContentDraftEditable)
        workspace.resolveConflict(.keepBoth)
        try await until { workspace.embeddedContentLifecycle.pending == 0 && note.conflict == nil }
        await note.saved()
        XCTAssertTrue(renderer.failures.isEmpty)
        XCTAssertFalse(renderer.pending)
        let saved = try String(contentsOf: first, encoding: .utf8)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content.payload, renderer.nextPayload)
        XCTAssertTrue(saved.hasPrefix("Before\n"))
        let copies = try FileManager.default.contentsOfDirectory(at: first.deletingLastPathComponent(), includingPropertiesForKeys: nil)
        XCTAssertTrue(copies.filter { $0 != first }.contains { (try? String(contentsOf: $0, encoding: .utf8)) == remote },
                      "The original native Keep Both must preserve the remote source")
    }

    func testRestoreVersionJoinsPendingInputBeforeOriginalUndoableReplacement() async throws {
        let (workspace, renderer, first, _, _, original) = try setup()
        let note = try XCTUnwrap(workspace.note)
        let target = Workspace.VersionTarget(note: note, editor: workspace.editor, window: nil) { [weak workspace, weak note] in
            note != nil && workspace?.note === note
        }
        renderer.suspend = true
        workspace.restore("Restored native version", in: target, actionName: "Restore fixture")
        try await until { renderer.gate != nil }
        XCTAssertEqual(workspace.editor.text, original)
        renderer.release()
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertEqual(workspace.editor.text, "Restored native version")
        XCTAssertTrue(renderer.failures.isEmpty)
        XCTAssertEqual(renderer.revokes, 1)
    }

    func testNewRemoteConflictDuringDrainDoesNotReceiveThePreviousUserDecision() async throws {
        let (workspace, renderer, first, _, _, original) = try setup()
        let note = try XCTUnwrap(workspace.note)
        let approvedRemote = original.replacingOccurrences(of: "Before\n", with: "Approved remote version\n")
        let newerRemote = original.replacingOccurrences(of: "Before\n", with: "Newer unapproved remote version\n")
        try await Task.detached { try FileOperations.replace(first, with: Data(approvedRemote.utf8)) }.value
        note.presentedItemDidChange()
        try await until { note.conflict?.otherText == approvedRemote && note.isEmbeddedContentDraftEditable }
        renderer.suspend = true
        workspace.resolveConflict(.takeOther)
        try await until { renderer.gate != nil }
        try await Task.detached { try FileOperations.replace(first, with: Data(newerRemote.utf8)) }.value
        note.presentedItemDidChange()
        try await until { note.conflict?.otherText == newerRemote && note.isEmbeddedContentDraftEditable }
        renderer.release()
        try await until { workspace.embeddedContentLifecycle.pending == 0 && !renderer.failures.isEmpty }
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertEqual(note.conflict?.otherText, newerRemote)
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), newerRemote)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(workspace.editor.text).blocks.first?.content.payload, renderer.nextPayload)
        XCTAssertTrue(workspace.editor.text.hasPrefix("Before\n"), "The old Take Other decision did not replace the local draft")
        XCTAssertTrue(renderer.failures.contains { error in
            if case NotebookEmbeddedContentLifecycleError.changedConflict = error { return true }
            return false
        })
        workspace.resolveConflict(.keepBoth)
        try await until { workspace.embeddedContentLifecycle.pending == 0 && note.conflict == nil }
        await note.saved()
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(try String(contentsOf: first, encoding: .utf8)).blocks.first?.content.payload,
                       renderer.nextPayload, "A new explicit decision can keep the drained draft")
    }

    func testDuplicateWithoutOriginalRemapperFailsAndCopiedByteRaceNeverPublishes() async throws {
        let (workspace, renderer, first, _, _, _) = try setup()
        renderer.pending = false
        let refusedDuplicate = await workspace.duplicate(first).value
        XCTAssertNil(refusedDuplicate)
        XCTAssertFalse(renderer.failures.isEmpty)
        XCTAssertEqual(workspace.currentURL, first)
        let plain = try folder().appendingPathComponent("Plain.md")
        try "Prepared ordinary text".write(to: plain, atomically: true, encoding: .utf8)
        let plan = try await workspace.prepareEmbeddedContentCopy(from: plain)
        let raced = try source().1
        try raced.write(to: plain, atomically: true, encoding: .utf8)
        let destination = plain.deletingLastPathComponent().appendingPathComponent("Copy.md")
        let copy = await Task.detached {
            FileOperations.duplicate(plain, to: destination, transform: { try plan.apply(to: $0) })
        }.value
        XCTAssertNil(copy)
        XCTAssertFalse(FileManager.default.fileExists(atPath: destination.path))
        XCTAssertEqual(try String(contentsOf: plain, encoding: .utf8), raced)
    }

    func testFailedTransformLeavesOriginalAndExistingDestinationUntouched() async throws {
        let directory = try folder(), original = directory.appendingPathComponent("Original.md")
        let destination = directory.appendingPathComponent("Copy.md")
        try "Original source".write(to: original, atomically: true, encoding: .utf8)
        let failed = await Task.detached {
            FileOperations.duplicate(original, to: destination, transform: { _ in throw FixtureError.rejected })
        }.value
        XCTAssertNil(failed)
        XCTAssertFalse(FileManager.default.fileExists(atPath: destination.path))
        try "Existing copy".write(to: destination, atomically: true, encoding: .utf8)
        let refused = await Task.detached {
            FileOperations.duplicate(original, to: destination, transform: { _ in })
        }.value
        XCTAssertNil(refused)
        XCTAssertEqual(try String(contentsOf: original, encoding: .utf8), "Original source")
        XCTAssertEqual(try String(contentsOf: destination, encoding: .utf8), "Existing copy")
    }

    private func nativeWindow(for workspace: Workspace) -> NSWindow {
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 800, height: 600),
                              styleMask: [.titled, .closable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = workspace.editor.view
        nativeWindows.append(window)
        return window
    }

    func testNativeTextUndoJoinsOriginalInputBeforeReplayAndKeepsRedo() async throws {
        let (workspace, renderer, _, _, _, original) = try setup()
        let window = nativeWindow(for: workspace)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        let manager = try XCTUnwrap(workspace.editor.textView.undoManager)
        XCTAssertFalse(manager.canUndo)
        let undoItem = NSMenuItem(title: "Undo", action: #selector(MarkdownTextView.undo(_:)), keyEquivalent: "z")
        XCTAssertTrue(workspace.editor.textView.validateUserInterfaceItem(undoItem), "The native menu admits the first pending renderer edit")
        renderer.suspend = true
        XCTAssertTrue(workspace.editor.textView.tryToPerform(#selector(MarkdownTextView.undo(_:)), with: nil))
        try await until { renderer.gate != nil }
        XCTAssertEqual(workspace.editor.text, original)
        XCTAssertFalse(manager.isUndoing)
        XCTAssertFalse(manager.canRedo)
        renderer.release()
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(workspace.editor.text, original, "Undo takes back the newly drained original input")
        XCTAssertTrue(workspace.editor.textView.undoManager === manager)
        XCTAssertTrue(manager.canRedo, "The reciprocal registration was made inside the original replay")
        XCTAssertTrue(renderer.failures.isEmpty)
        XCTAssertTrue(workspace.editor.textView.tryToPerform(#selector(MarkdownTextView.redo(_:)), with: nil))
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(workspace.editor.text).blocks.first?.content.payload, renderer.nextPayload)
        XCTAssertTrue(manager.canUndo)
        XCTAssertFalse(manager.isUndoing || manager.isRedoing)
    }

    func testNativeUndoFailureKeepsOriginalStackAndUnserializedInput() async throws {
        let (workspace, renderer, _, _, _, original) = try setup()
        let window = nativeWindow(for: workspace)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        XCTAssertTrue(workspace.editor.restore(text: original + "\nOriginal text edit", actionName: "Original text edit"))
        let manager = try XCTUnwrap(workspace.editor.textView.undoManager)
        let before = workspace.editor.text, action = manager.undoActionName
        renderer.fail = true
        workspace.editor.textView.undo(nil)
        try await until { workspace.embeddedContentLifecycle.pending == 0 && !renderer.failures.isEmpty }
        XCTAssertEqual(workspace.editor.text, before)
        XCTAssertEqual(manager.undoActionName, action)
        XCTAssertTrue(manager.canUndo)
        XCTAssertFalse(manager.canRedo)
        XCTAssertTrue(renderer.pending)
        XCTAssertEqual(renderer.revokes, 0)
        XCTAssertFalse(manager.isUndoing || manager.isRedoing)
    }

    func testSidebarNativeFileUndoWaitsForAnotherOpenNoteBeforeHistoryReplay() async throws {
        let (workspace, firstRenderer, first, _, _, _) = try setup()
        firstRenderer.pending = false
        let window = nativeWindow(for: workspace)
        let sidebar = SidebarController(workspace: workspace)
        window.contentView?.addSubview(sidebar.scrollView)
        XCTAssertTrue(window.makeFirstResponder(sidebar.outline))
        let manager = try XCTUnwrap(sidebar.outline.undoManager)

        let otherURL = first.deletingLastPathComponent().appendingPathComponent("Moved.md")
        let originalURL = first.deletingLastPathComponent().appendingPathComponent("Before Move.md")
        let (content, otherText) = try source()
        try otherText.write(to: otherURL, atomically: true, encoding: .utf8)
        FileWindows.shared.open(otherURL)
        let otherEditor = try XCTUnwrap(FileWindows.shared.editor(showing: otherURL))
        let owner = try XCTUnwrap(otherEditor.textView.window?.windowController as? FileWindowController)
        windows.append(owner)
        let otherRenderer = PendingInput()
        renderers.append(otherRenderer)
        try otherEditor.configureEmbeddedContent(document: owner.noteDocument, allowedAppIDs: ["notebook"], factory: otherRenderer.make)
        otherEditor.updateEmbeddedContentViews()
        let session = try XCTUnwrap(otherEditor.embeddedContentBinding?.mounts[content.reference.instanceID]?.session)
        try otherEditor.activateEmbeddedContent(session)
        otherRenderer.pending = true
        otherRenderer.suspend = true

        // The original file history and writer, with a move that this request must take back.
        let change = FileChange(.move, "Move", from: originalURL)
        change.after = otherURL
        workspace.keepForUndo(change, in: manager)
        XCTAssertTrue(sidebar.outline.validateUserInterfaceItem(NSMenuItem(title: "Undo", action: #selector(SidebarOutlineView.undo(_:)), keyEquivalent: "z")))
        sidebar.outline.undo(nil)
        try await until { otherRenderer.gate != nil }
        XCTAssertTrue(manager.canUndo)
        XCTAssertFalse(manager.canRedo)
        XCTAssertTrue(workspace.fileUndoLog.nextUndo === change)
        XCTAssertTrue(FileManager.default.fileExists(atPath: otherURL.path))
        XCTAssertFalse(FileManager.default.fileExists(atPath: originalURL.path))
        otherRenderer.release()
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        await workspace.changeFiles { _ in () }.value
        XCTAssertTrue(FileManager.default.fileExists(atPath: originalURL.path))
        XCTAssertFalse(FileManager.default.fileExists(atPath: otherURL.path))
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(try String(contentsOf: originalURL, encoding: .utf8)).blocks.first?.content.payload,
                       otherRenderer.nextPayload)
        XCTAssertTrue(workspace.fileUndoLog.nextRedo === change)
        XCTAssertTrue(manager.canRedo)
        XCTAssertTrue(sidebar.outline.undoManager === manager)
        XCTAssertTrue(firstRenderer.failures.isEmpty)
    }

    func testSDKNativeUndoUpdatesOnlyOriginalDraftBeforeRebinding() async throws {
        let (workspace, renderer, _, _, _, original) = try setup()
        let note = try XCTUnwrap(workspace.note)
        let window = nativeWindow(for: workspace)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        let manager = try XCTUnwrap(workspace.editor.textView.undoManager)
        let host = SDKNativeUndoDelegate(nativeDraft: note)
        workspace.editor.delegate = host
        let lifecycle = Workspace.shared.embeddedContentLifecycle
        let previousFailure = lifecycle.onFailure
        lifecycle.onFailure = { renderer.failures.append($0) }
        defer { lifecycle.onFailure = previousFailure }
        renderer.suspend = true
        workspace.editor.textView.undo(nil)
        try await until { renderer.gate != nil }
        XCTAssertFalse(manager.isUndoing)
        renderer.release()
        try await until { lifecycle.pending == 0 }
        XCTAssertGreaterThan(host.unpropagatedUndoCallbacks, 0, "The SDK callback did not synchronously update the native draft")
        XCTAssertEqual(workspace.editor.text, original)
        XCTAssertEqual(note.text, original)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
        XCTAssertTrue(workspace.editor.delegate === host)
        XCTAssertTrue(workspace.editor.textView.undoManager === manager)
        XCTAssertTrue(manager.canRedo)
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testSDKNativeUndoCallbackCannotRebindOldAuthorityOverReplacementDocument() async throws {
        let (workspace, renderer, _, second, _, original) = try setup()
        renderer.pending = false
        let oldNote = try XCTUnwrap(workspace.note)
        let window = nativeWindow(for: workspace)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        let manager = try XCTUnwrap(workspace.editor.textView.undoManager)
        let replacementSource = try source().1
        try replacementSource.write(to: second, atomically: true, encoding: .utf8)
        let replacement = NoteDocument(url: second)
        additionalDocuments.append(replacement)
        let host = SDKNativeUndoDelegate(nativeDraft: oldNote)
        workspace.editor.delegate = host
        let lifecycle = Workspace.shared.embeddedContentLifecycle
        let previousFailure = lifecycle.onFailure
        lifecycle.onFailure = { renderer.failures.append($0) }
        defer { lifecycle.onFailure = previousFailure }
        let oldLoad = workspace.editor.loadCount
        host.nativeUndoAction = {
            XCTAssertTrue(manager.isUndoing)
            workspace.editor.load(text: replacementSource, folder: second.deletingLastPathComponent(), title: "Replacement", meta: "", syntax: .markdown)
            do {
                try workspace.editor.configureEmbeddedContent(document: replacement, allowedAppIDs: ["notebook"], factory: renderer.make)
            } catch { renderer.failures.append(error) }
        }
        manager.beginUndoGrouping()
        manager.registerUndo(withTarget: host) { $0.nativeUndoAction?() }
        manager.endUndoGrouping()
        workspace.editor.textView.undo(nil)
        try await until { lifecycle.pending == 0 && !renderer.failures.isEmpty }
        XCTAssertGreaterThan(workspace.editor.loadCount, oldLoad)
        XCTAssertEqual(workspace.editor.text, replacementSource)
        XCTAssertEqual(replacement.text, replacementSource)
        XCTAssertEqual(oldNote.text, original)
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === replacement)
        XCTAssertTrue(renderer.failures.contains {
            if case NotebookEmbeddedContentLifecycleError.changedDocument = $0 { return true }
            return false
        })
    }

    func testSDKNativeUndoDoesNotOverwriteIndependentDraftMutationInCallback() async throws {
        let (workspace, renderer, _, _, _, original) = try setup()
        renderer.pending = false
        let note = try XCTUnwrap(workspace.note)
        let window = nativeWindow(for: workspace)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        let manager = try XCTUnwrap(workspace.editor.textView.undoManager)
        let host = SDKNativeUndoDelegate(nativeDraft: note)
        workspace.editor.delegate = host
        let lifecycle = Workspace.shared.embeddedContentLifecycle
        let previousFailure = lifecycle.onFailure
        lifecycle.onFailure = { renderer.failures.append($0) }
        defer { lifecycle.onFailure = previousFailure }
        let independent = "New host draft\n\n" + original
        host.nativeUndoAction = {
            XCTAssertTrue(manager.isUndoing)
            note.update(text: independent)
        }
        manager.beginUndoGrouping()
        manager.registerUndo(withTarget: host) { $0.nativeUndoAction?() }
        manager.endUndoGrouping()
        workspace.editor.textView.undo(nil)
        try await until { lifecycle.pending == 0 && !renderer.failures.isEmpty }
        XCTAssertEqual(note.text, independent)
        XCTAssertEqual(workspace.editor.text, original)
        XCTAssertNil(workspace.editor.embeddedContentBinding)
        XCTAssertTrue(renderer.failures.contains {
            if case NotebookEmbeddedContentLifecycleError.changedDocument = $0 { return true }
            return false
        })
    }
}

private enum FixtureError: Error { case rejected, timeout }

/// Like NotebookEditorSession's original edit callback, this host reports changes without synchronously
/// accepting them into a native NoteDocument or acknowledging a provider save.
@MainActor
private final class SDKNativeUndoDelegate: EditorControllerDelegate {
    weak var nativeDraft: NoteDocument?
    var unpropagatedUndoCallbacks = 0
    var nativeUndoAction: (() -> Void)?

    init(nativeDraft: NoteDocument) { self.nativeDraft = nativeDraft }

    func editorTextDidChange(_ editor: EditorController) {
        if editor.textView.undoManager?.isUndoing == true,
           let nativeDraft, !nativeDraft.text.utf8.elementsEqual(editor.text.utf8) {
            unpropagatedUndoCallbacks += 1
        }
    }
    func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
    func editor(_ editor: EditorController, quickLook url: URL) {}
    func editor(_ editor: EditorController, commitTitle title: String) {}
    func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
    func editor(_ editor: EditorController, resolve target: String) -> URL? { nil }
    func editorNoteName(_ editor: EditorController) -> String { "SDK native undo fixture" }
}

@MainActor
private final class PendingInput {
    var pending = false
    var suspend = false
    var fail = false
    var starts = 0
    var concurrentDrains = 0
    var maximumConcurrentDrains = 0
    var revokes = 0
    var events: [String] = []
    var failures: [Error] = []
    var gate: CheckedContinuation<Void, Never>?
    let nextPayload = Data(#"{"count":9,"unknown":"עברית"}"#.utf8)

    func release() { let held = gate; gate = nil; held?.resume() }

    func make(_ content: NotebookEmbeddedContent, changed: @escaping NotebookEmbeddedContentChangeHandler) throws -> NotebookEmbeddedContentPresentation {
        NotebookEmbeddedContentPresentation(view: AnyView(Text(content.reference.title)), commitPendingChanges: { [self] in
            starts += 1; concurrentDrains += 1
            maximumConcurrentDrains = max(maximumConcurrentDrains, concurrentDrains)
            events.append("start")
            defer { concurrentDrains -= 1 }
            if suspend {
                suspend = false
                await withCheckedContinuation { gate = $0 }
            }
            if fail { throw FixtureError.rejected }
            if pending { try changed(nextPayload, "nine"); pending = false }
            events.append("finish")
        }, replaceDocument: { _ in }, revoke: { [self] in revokes += 1 }, hasPendingChanges: { [self] in pending })
    }
}
