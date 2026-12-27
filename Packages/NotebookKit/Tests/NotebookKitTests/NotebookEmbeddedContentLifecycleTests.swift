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
        let previous = note.onSave
        note.onSave = { [weak note] in
            note?.onSave = previous
            previous?()
            action()
        }
    }

    private func appendLine(_ editor: EditorController) {
        XCTAssertTrue(editor.replace(NSRange(location: editor.storage.length, length: 0), with: "\nLast line"))
    }

    func testPlainNoteRenameKeepsTypingDuringTheFirstSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        let original = note.url, destination = original.deletingLastPathComponent().appendingPathComponent("Groceries.md")
        var injected = false
        onFirstSave(note) { [weak workspace] in
            guard let workspace else { return }
            injected = true
            self.appendLine(workspace.editor)
        }
        let result = await workspace.rename(original, to: "Groceries", updatingLinks: false).value
        XCTAssertTrue(injected)
        XCTAssertEqual(result, destination)
        XCTAssertTrue(renderer.failures.isEmpty, "\(renderer.failures)")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: destination, encoding: .utf8), "First line\nLast line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: destination, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
    }

    func testPlainMoveKeepsTypingEvenWhenClosedDuringMove() async throws {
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
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(result), encoding: .utf8), "First line\nLast line")
        XCTAssertEqual(try String(contentsOf: next, encoding: .utf8), "Other")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    private func typeDuringSave(_ workspace: Workspace, _ note: NoteDocument) {
        onFirstSave(note) {
            XCTAssertTrue(workspace.note === note)
            XCTAssertFalse(note.isClosed)
            self.appendLine(workspace.editor)
        }
    }

    func testLeavingPlainNoteDuringSave() async throws {
        for queued in [false, true] {
            let (workspace, renderer, note) = try plainNote()
            let next = note.url.deletingLastPathComponent().appendingPathComponent("Next.md")
            try "Other".write(to: next, atomically: true, encoding: .utf8)
            if queued {
                _ = workspace.embeddedContentLifecycle.enqueue {}
                typeDuringSave(workspace, note)
            } else {
                // Synchronous departure closes before onSave can run.
                note.saveNow()
                appendLine(workspace.editor)
            }
            workspace.open(next)
            try await until { workspace.embeddedContentLifecycle.pending == 0 }
            XCTAssertTrue(note.isClosed)
            XCTAssertEqual(workspace.editor.text, "Other")
            await NoteDocument.allWritten()
            XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
            XCTAssertEqual(try String(contentsOf: next, encoding: .utf8), "Other")
            XCTAssertTrue(renderer.failures.isEmpty)
        }
    }

    func testNewPlainNoteDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        typeDuringSave(workspace, note)
        let made = await workspace.newNote(in: note.url.deletingLastPathComponent(), title: "Next", text: "Other").value
        XCTAssertNotNil(made)
        XCTAssertTrue(note.isClosed)
        XCTAssertEqual(workspace.editor.text, "Other")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        XCTAssertEqual(try String(contentsOf: XCTUnwrap(made), encoding: .utf8), "Other")
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testTrashKeepsTypingAndDoesNotRecreatePlainNote() async throws {
        let (workspace, renderer, note) = try plainNote()
        let original = note.url
        typeDuringSave(workspace, note)
        let result = await workspace.trashNow(original)
        let place = try XCTUnwrap(result.place)
        defer { try? FileManager.default.removeItem(at: place) }
        XCTAssertTrue(result.done)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: place, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testPlainNoteDuplicateDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        typeDuringSave(workspace, note)
        let copy = await workspace.duplicate(note.url).value
        XCTAssertNil(copy)
        XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
        XCTAssertEqual(workspace.editor.text, "First line\nLast line")
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
    }

    func testPlainDuplicateRefusesConflictingSource() async throws {
        let (workspace, _, note) = try plainNote()
        try "Remote".write(to: note.url, atomically: true, encoding: .utf8)
        let copy = await workspace.duplicate(note.url).value
        XCTAssertNil(copy)
        XCTAssertNotNil(note.conflict)
        XCTAssertEqual(note.text, "First line")
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "Remote")
    }

    // Deny replacement only during each save. The folder must allow the copy or move itself.
    private func refuseWrites(_ note: NoteDocument, alreadyClosed: Bool = false, during action: @MainActor () async throws -> Void) async throws {
        let folder = note.url.deletingLastPathComponent()
        let permissions = try XCTUnwrap(FileManager.default.attributesOfItem(atPath: folder.path)[.posixPermissions] as? NSNumber).intValue
        let previous = NotebookOperation.begin, delays = NoteDocument.retryDelays
        NoteDocument.retryDelays = [60, 60]
        NotebookOperation.begin = { kind in
            guard case .save = kind else { return previous?(kind) }
            let completion = previous?(kind)
            do { try FileManager.default.setAttributes([.posixPermissions: 0o555], ofItemAtPath: folder.path) }
            catch { XCTFail("Could not deny the save: \(error)") }
            return { result in
                do { try FileManager.default.setAttributes([.posixPermissions: permissions], ofItemAtPath: folder.path) }
                catch { XCTFail("Could not restore the folder: \(error)") }
                completion?(result)
            }
        }
        defer {
            NotebookOperation.begin = previous
            NoteDocument.retryDelays = delays
            try? FileManager.default.setAttributes([.posixPermissions: permissions], ofItemAtPath: folder.path)
            note.saveNow()
        }
        try await action()
        XCTAssertGreaterThan(note.failedWrites, 0)
        XCTAssertEqual(note.isClosed, alreadyClosed)
        XCTAssertTrue(note.hasUnsavedChanges)
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line")
    }

    func testReviewDuplicateWriteError() async throws {
        let (workspace, _, note) = try plainNote()
        note.saveNow()
        await note.saved()
        appendLine(workspace.editor)
        try await refuseWrites(note) {
            let copy = await workspace.duplicate(note.url).value
            XCTAssertNil(copy)
        }
        await note.saved()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
    }

    func testReviewTrashWriteFailure() async throws {
        let (workspace, _, note) = try plainNote()
        note.saveNow()
        await note.saved()
        appendLine(workspace.editor)
        let original = note.url
        try await refuseWrites(note) {
            let result = await workspace.trashNow(original)
            defer { if let place = result.place { try? FileManager.default.removeItem(at: place) } }
            XCTAssertFalse(result.done)
            XCTAssertNil(result.place)
            XCTAssertTrue(workspace.note === note)
            XCTAssertTrue(FileManager.default.fileExists(atPath: original.path))
        }
        await note.saved()
        XCTAssertEqual(try String(contentsOf: original, encoding: .utf8), "First line\nLast line")
    }

    func testTrashRefusesFailedSaveAfterTheEditorClosed() async throws {
        let (workspace, _, note) = try plainNote()
        note.saveNow()
        await note.saved()
        appendLine(workspace.editor)
        let original = note.url
        try await refuseWrites(note, alreadyClosed: true) {
            workspace.closeFile()
            let result = await workspace.trashNow(original)
            defer { if let place = result.place { try? FileManager.default.removeItem(at: place) } }
            XCTAssertFalse(result.done)
            XCTAssertNil(result.place)
            XCTAssertTrue(FileManager.default.fileExists(atPath: original.path))
        }
        await note.saved()
        XCTAssertEqual(try String(contentsOf: original, encoding: .utf8), "First line\nLast line")
    }

    func testReviewInputAfterPlan() async throws {
        let (workspace, _, note) = try plainNote()
        let url = note.url
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: url)
        await NoteDocument.save(atOrInside: url)
        let plan = try await workspace.prepareEmbeddedContentCopy(from: url)
        appendLine(workspace.editor)
        let previous = NoteDocument.mayBeEnded
        NoteDocument.mayBeEnded = true
        defer { NoteDocument.mayBeEnded = previous }
        do { try await workspace.saveAllWithEmbeddedContent() }
        catch NotebookEmbeddedContentError.notDurable {}
        let copy = await Task.detached {
            FileOperations.duplicate(url, transform: { try plan.apply(to: $0) })
        }.value
        workspace.finishEmbeddedContentFileMutation()
        await NoteDocument.allWritten()
        XCTAssertNil(copy)
        XCTAssertEqual(try String(contentsOf: url, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(note.hasUnsavedChanges)
    }

    func testReviewLateQuit() async throws {
        let (workspace, _, note) = try plainNote()
        note.saveNow()
        appendLine(workspace.editor)
        try await workspace.saveAllWithEmbeddedContent(quitting: true)
        await NoteDocument.allWritten()
        XCTAssertTrue(note.isClosed)
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
    }

    func testBackgroundSaveBetweenMoveAndRebinding() async throws {
        let (workspace, _, note) = try plainNote()
        let original = note.url, moved = try folder().appendingPathComponent("Moved.md")
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: original)
        let documents = await NoteDocument.beginMoving(original)
        try FileManager.default.moveItem(at: original, to: moved)
        NoteDocument.endMoving(documents, from: original, to: moved)
        appendLine(workspace.editor)
        do { try await workspace.saveAllWithEmbeddedContent() }
        catch { XCTFail("Background save failed: \(error)") }
        await note.saved()
        // Force an edit outside the first save. Finish must start a write before the timer can fire.
        appendLine(workspace.editor)
        workspace.finishEmbeddedContentFileMutation()
        XCTAssertTrue(NoteDocument.isWriting)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: moved, encoding: .utf8), "First line\nLast line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
    }

    func testQuitWhileRenameHoldsLaterTyping() async throws {
        let (workspace, _, note) = try plainNote()
        let original = note.url, renamed = original.deletingLastPathComponent().appendingPathComponent("Groceries.md")
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: original)
        let documents = await NoteDocument.beginMoving(original)
        appendLine(workspace.editor)
        let (started, signal) = AsyncStream<Void>.makeStream()
        let quit = Task { @MainActor in
            signal.finish()
            try await workspace.saveAllWithEmbeddedContent(quitting: true)
        }
        for await _ in started {}
        try await workspace.embeddedContentLifecycle.enqueue {}.value
        XCTAssertFalse(note.isClosed)
        try FileManager.default.moveItem(at: original, to: renamed)
        NoteDocument.endMoving(documents, from: original, to: renamed)
        workspace.finishEmbeddedContentFileMutation()
        try await quit.value
        await NoteDocument.allWritten()
        XCTAssertTrue(note.isClosed)
        XCTAssertEqual(try String(contentsOf: renamed, encoding: .utf8), "First line\nLast line")
        XCTAssertFalse(FileManager.default.fileExists(atPath: original.path))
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

    func testPlainNoteConflictAnswerDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        try "Remote".write(to: note.url, atomically: true, encoding: .utf8)
        note.saveNow()
        await note.saved()
        XCTAssertNotNil(note.conflict)
        onFirstSave(note) { self.appendLine(workspace.editor) }
        workspace.resolveConflict(.keepThis)
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        await note.saved()
        XCTAssertNil(note.conflict)
        XCTAssertEqual(workspace.editor.text, "First line\nLast line")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        XCTAssertTrue(renderer.failures.isEmpty, "\(renderer.failures)")
    }

    func testPlainNoteBackgroundSaveDuringTyping() async throws {
        let (workspace, renderer, note) = try plainNote()
        onFirstSave(note) { self.appendLine(workspace.editor) }
        try await workspace.saveAllWithEmbeddedContent()
        await note.saved()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testPlainNoteQuitDuringSave() async throws {
        let (workspace, _, note) = try plainNote()
        typeDuringSave(workspace, note)
        try await workspace.saveAllWithEmbeddedContent(quitting: true)
        await NoteDocument.allWritten()
        XCTAssertTrue(note.isClosed)
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
    }

    func testQueuedPlainEditorMutationDuringSave() async throws {
        let (workspace, renderer, note) = try plainNote()
        onFirstSave(note) { self.appendLine(workspace.editor) }
        _ = workspace.embeddedContentLifecycle.enqueue {}
        var applied = false
        XCTAssertTrue(workspace.deferEmbeddedContentMutation(editor: workspace.editor, isCurrent: { workspace.note === note }) {
            applied = true
            note.saveNow()
        })
        try await until { workspace.embeddedContentLifecycle.pending == 0 }
        await note.saved()
        XCTAssertTrue(applied)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        XCTAssertTrue(renderer.failures.isEmpty)
    }

    func testPlainWorkspaceFlushDuringTyping() async throws {
        let (workspace, _, note) = try plainNote()
        onFirstSave(note) { self.appendLine(workspace.editor) }
        try await workspace.flushEmbeddedContent()
        XCTAssertEqual(workspace.editor.text, "First line\nLast line")
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
        workspace.closeFile()
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), "First line\nLast line")
    }

    func testPlainFileWindowFlushDuringTyping() async throws {
        try await checkFileWindow(closing: false)
    }

    func testPlainFileWindowCloseDuringSave() async throws {
        try await checkFileWindow(closing: true)
    }

    private func checkFileWindow(closing: Bool) async throws {
        let url = try folder().appendingPathComponent("Window.md")
        try "".write(to: url, atomically: true, encoding: .utf8)
        FileWindows.shared.open(url)
        defer { FileWindows.shared.close(atOrInside: url) }
        let editor = try XCTUnwrap(FileWindows.shared.editor(showing: url))
        let note = try XCTUnwrap(NoteDocument.documents(atOrInside: url).first)
        try editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"], factory: PendingInput().make)
        XCTAssertTrue(editor.replace(NSRange(location: 0, length: 0), with: "First line"))
        onFirstSave(note) { self.appendLine(editor) }
        if closing {
            try await FileWindows.shared.closeEmbeddedContent(atOrInside: url)
            XCTAssertNil(editor.embeddedContentBinding)
        } else {
            try await FileWindows.shared.flushEmbeddedContent()
            XCTAssertNotNil(editor.embeddedContentBinding)
        }
        XCTAssertEqual(editor.text, "First line\nLast line")
        await note.saved()
        XCTAssertEqual(try String(contentsOf: url, encoding: .utf8), "First line\nLast line")
        FileWindows.shared.close(atOrInside: url)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: url, encoding: .utf8), "First line\nLast line")
    }

    func testQueuedFileWindowCloseDuringSave() async throws {
        let url = try folder().appendingPathComponent("Window.md")
        try "".write(to: url, atomically: true, encoding: .utf8)
        let controller = FileWindowController(url: url)
        windows.append(controller)
        controller.showWindow(nil)
        let note = controller.noteDocument, editor = controller.editor
        let lifecycle = Workspace.shared.embeddedContentLifecycle
        let previous = lifecycle.onFailure
        defer { lifecycle.onFailure = previous }
        lifecycle.onFailure = { XCTFail("Unexpected close failure: \($0)") }
        try editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"], factory: PendingInput().make)
        XCTAssertTrue(editor.replace(NSRange(location: 0, length: 0), with: "First line"))
        onFirstSave(note) {
            XCTAssertFalse(note.isClosed)
            self.appendLine(editor)
        }
        _ = lifecycle.enqueue {}
        controller.close()
        try await until { lifecycle.pending == 0 }
        XCTAssertTrue(note.isClosed)
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: url, encoding: .utf8), "First line\nLast line")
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
        try await workspace.prepareEmbeddedContentFileMutation(atOrInside: first)
        defer { workspace.finishEmbeddedContentFileMutation() }
        XCTAssertTrue(binding.staged.isEmpty)
    }

    func testPlainBindingAlreadyFlushingNeedsDrain() async throws {
        let (workspace, _, note) = try plainNote()
        onFirstSave(note) {
            XCTAssertTrue(workspace.editor.embeddedContentBinding?.isFlushing == true)
            XCTAssertTrue(workspace.editor.needsEmbeddedContentDrain)
        }
        try await workspace.editor.flushEmbeddedContent()
        XCTAssertFalse(workspace.editor.needsEmbeddedContentDrain)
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
