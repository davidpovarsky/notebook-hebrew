import AppKit
import SwiftUI
import XCTest
import Observation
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

    func testRenameRefusesUnwrittenConflictAnswer() async throws {
        for (answer, other) in [(NoteDocument.Resolution.keepBoth, "Remote"), (.keepThis, "Remote"),
                                (.takeOther, "Remote"), (.takeOther, "First line")] {
            let (workspace, renderer, note) = try plainNote()
            let old = note.url, local = "Late typing", remote = Data(other.utf8)
            onFirstSave(note) { workspace.editor.reload(text: local) }
            try await workspace.prepareEmbeddedContentFileMutation(atOrInside: old, moving: true)
            if other == note.savedText {
                // A separate version can match the saved text even though the local draft differs.
                note.conflict = .init(otherText: other, bytes: remote, separateVersion: true, source: "Cloud", date: nil)
            } else {
                try remote.write(to: old, options: .atomic)
            }
            let documents = await NoteDocument.beginMoving(old)
            XCTAssertEqual(note.conflict?.bytes, remote)
            workspace.resolveConflict(answer)
            note.cancelAutosaveTimerForTesting()
            await note.saved()
            XCTAssertNil(note.conflict)
            XCTAssertTrue(note.hasChoice)
            if other == "First line" { XCTAssertFalse(note.hasUnsavedChanges) }

            let allowed = workspace.canMove(documents, from: old)
            if allowed { NoteDocument.endMoving(documents, from: old, to: nil) }
            workspace.finishEmbeddedContentFileMutation()
            XCTAssertFalse(allowed, "\(answer), \(other)")
            XCTAssertEqual(renderer.failures.first as? NotebookEmbeddedContentError, .notDurable)
            XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === note)
            await note.saved()
            XCTAssertFalse(note.hasChoice)
            let history = try XCTUnwrap(note.history)
            await history.written()
            let versions = await history.versions(of: old)
            let copies = try versions.map { try Data(contentsOf: $0.url) }
            XCTAssertTrue(copies.contains(Data(local.utf8)))
            XCTAssertTrue(copies.contains(remote))

            func checkFiles(_ main: URL) throws {
                let files = try FileManager.default.contentsOfDirectory(at: old.deletingLastPathComponent(),
                                                                        includingPropertiesForKeys: nil)
                XCTAssertEqual(try Data(contentsOf: main), answer == .takeOther ? remote : Data(local.utf8))
                // By name: on a Mac the listing says /private/var where the note says /var.
                let siblings = try files.filter { $0.lastPathComponent != main.lastPathComponent }.map { try Data(contentsOf: $0) }
                XCTAssertEqual(siblings, answer == .keepBoth ? [remote] : [])
            }
            try checkFiles(old)
            let renamed = await workspace.rename(old, to: "Retry", updatingLinks: false).value
            XCTAssertEqual(renamed, old.deletingLastPathComponent().appendingPathComponent("Retry.md"))
            try checkFiles(try XCTUnwrap(renamed))
            XCTAssertEqual(renderer.failures.count, 1)
        }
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

    #if DEBUG
    // The extra files in setup() are sentinels. Compare raw bytes and multiplicity, including
    // any unexpected entries. Sibling names depend on localization and the machine's name.
    @MainActor
    private final class KBCase {
        let workspace: Workspace
        let note: NoteDocument
        let first: URL
        let base: String
        let remote: String
        let renderer: PendingInput?
        var draft: String
        var staged: String?
        var published = false

        init(_ workspace: Workspace, _ first: URL, base: String, remote: String, renderer: PendingInput? = nil) throws {
            self.workspace = workspace
            self.note = try XCTUnwrap(workspace.note)
            self.first = first
            self.base = base
            self.remote = remote
            self.renderer = renderer
            draft = workspace.editor.text
        }

        var local: String {
            get throws {
                guard let renderer else { return draft }
                let source = staged ?? workspace.editor.text
                let before = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(draft).blocks.first)
                let operation = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(source).blocks.first?.content.operationID)
                let expected = try NotebookEmbeddedContentFormat.replacing(in: draft, expected: before.content.reference,
                    payload: renderer.nextPayload, fallbackSummary: "nine", operationID: operation).text
                XCTAssertEqual(Data(source.utf8), Data(expected.utf8))
                return expected
            }
        }

        func files(_ original: Data?, _ siblings: [Data] = [], file: StaticString = #filePath, line: UInt = #line) throws {
            let urls = try FileManager.default.contentsOfDirectory(at: first.deletingLastPathComponent(),
                                                                   includingPropertiesForKeys: nil)
            var entries: [String: Data] = [:]
            for url in urls {
                entries[url.lastPathComponent] = try Data(contentsOf: url)
            }
            XCTAssertEqual(entries.removeValue(forKey: first.lastPathComponent), original, file: file, line: line)
            XCTAssertEqual(entries.removeValue(forKey: "Second.md"), Data("Second note".utf8), file: file, line: line)
            XCTAssertEqual(entries.removeValue(forKey: "Third.md"), Data("Third note".utf8), file: file, line: line)
            XCTAssertEqual(entries.values.sorted { $0.lexicographicallyPrecedes($1) },
                           siblings.sorted { $0.lexicographicallyPrecedes($1) }, file: file, line: line)
        }

        func state(_ editor: String, saved: String, conflict: String? = nil,
                   file: StaticString = #filePath, line: UInt = #line) {
            XCTAssertEqual(Data(workspace.editor.text.utf8), Data(editor.utf8), file: file, line: line)
            XCTAssertEqual(Data(note.text.utf8), Data(editor.utf8), file: file, line: line)
            XCTAssertEqual(Data(note.savedText.utf8), Data(saved.utf8), file: file, line: line)
            XCTAssertEqual(note.conflict.map { Data($0.otherText.utf8) }, conflict.map { Data($0.utf8) }, file: file, line: line)
        }

        func idle() async throws {
            try await workspace.embeddedContentLifecycle.enqueue { () }.value
            await note.saved()
        }
    }

    private enum KBPlain { case overlap, separate, separateAtBase, clean, automatic }

    private func kbPlain(_ kind: KBPlain, remote: String = "Remote\n\nEnd") async throws -> KBCase {
        let dir = try folder()
        let first = dir.appendingPathComponent("First.md")
        try Data("Before\n\nEnd".utf8).write(to: first)
        try Data("Second note".utf8).write(to: dir.appendingPathComponent("Second.md"))
        try Data("Third note".utf8).write(to: dir.appendingPathComponent("Third.md"))
        let workspace = Workspace()
        workspaces.append(workspace)
        workspace.open(first)
        let editor = workspace.editor
        XCTAssertNil(editor.embeddedContentBinding)
        editor.textView.insertText(" my words", replacementRange: NSRange(location: 6, length: 0))
        let note = try XCTUnwrap(workspace.note)
        note.saveNow()
        await note.saved()
        let base = "Before my words\n\nEnd"
        let incoming = kind == .overlap ? "Remote\n\nOut" : remote
        let c = try KBCase(workspace, first, base: base, remote: incoming)
        c.state(base, saved: base)
        try c.files(Data(base.utf8))
        if kind != .clean {
            editor.textView.insertText(" unsaved", replacementRange: NSRange(location: editor.storage.length, length: 0))
            c.draft = base + " unsaved"
        }
        // A separate iCloud version need not have reached the current file.
        if kind != .separateAtBase { try FileOperations.replace(first, with: Data(incoming.utf8)) }
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_700_000_000)],
                                              ofItemAtPath: first.path)
        if kind == .overlap {
            note.presentedItemDidChange()
            await note.saved()
        } else if kind != .automatic {
            // Model a separately reported version that did not have to overlap the typed line.
            note.conflict = .init(otherText: incoming, bytes: Data(incoming.utf8), separateVersion: true,
                                  source: "Fixture", date: nil)
        }
        c.state(c.draft, saved: base, conflict: kind == .automatic ? nil : incoming)
        return c
    }

    private func kbEmbedded(withoutBlock: Bool = false) async throws -> KBCase {
        let (workspace, renderer, first, _, _, base) = try setup()
        let remote = withoutBlock ? "Remote without blocks" : base.replacingOccurrences(of: "Before\n", with: "Before changed elsewhere\n")
        let c = try KBCase(workspace, first, base: base, remote: remote, renderer: renderer)
        try FileOperations.replace(first, with: Data(remote.utf8))
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_700_000_000)],
                                              ofItemAtPath: first.path)
        c.note.presentedItemDidChange()
        await c.note.saved()
        c.state(base, saved: base, conflict: remote)
        XCTAssertTrue(renderer.pending)
        return c
    }

    private func kbRefuse(_ c: KBCase, _ bytes: Data, once: Bool = false) {
        let gates = c.note.gates
        gates.copy.withLock { action in
            action = { [weak gates] item in
                guard item == bytes else { return false }
                if once { gates?.copy.withLock { $0 = nil } }
                return true
            }
        }
    }

    // Suspend only delivery of this document's read, leaving isWorking set. No thread or
    // file coordination lock waits for the test. On a throw, always release for teardown.
    private func kbHold(_ c: KBCase, bytes: Data? = nil, fail: Bool = false,
                        whileHeld: @MainActor () async throws -> Void) async throws {
        let ready = expectation(description: "read completion parked")
        var release: (() -> Void)?
        c.note.gates.read = { disk, resume in
            release = { resume(fail) }
            XCTAssertEqual(disk, bytes ?? Data(c.remote.utf8))
            ready.fulfill()
        }
        defer {
            c.note.gates.read = nil
            release?()
        }
        c.note.presentedItemDidChange()
        await fulfillment(of: [ready], timeout: TestRun.patience)
        guard release != nil else { throw FixtureError.timeout }
        try await whileHeld()
    }

    private func kbChoose(_ c: KBCase, _ answer: NoteDocument.Resolution) async {
        let queued = expectation(description: "choice queued behind parked read")
        // The conflict clears after the drain, before Use Other reloads the editor.
        withObservationTracking {
            _ = c.note.conflict
        } onChange: {
            MainActor.assumeIsolated {
                c.staged = c.workspace.editor.text
                queued.fulfill()
            }
        }
        c.workspace.resolveConflict(answer)
        await fulfillment(of: [queued], timeout: TestRun.patience)
    }

    private func kbResult(_ c: KBCase, _ answer: NoteDocument.Resolution,
                          file: StaticString = #filePath, line: UInt = #line) async throws {
        try await c.idle()
        let local = try c.local
        let expected = answer == .takeOther ? c.remote : local
        let siblings = answer == .keepBoth ? [Data(c.remote.utf8)] : []
        try c.files(Data(expected.utf8), siblings, file: file, line: line)
        c.state(expected, saved: expected, file: file, line: line)
        // A fresh notification reads the actual committed bytes. No extra copies or questions.
        c.note.presentedItemDidChange()
        await c.note.saved()
        try c.files(Data(expected.utf8), siblings, file: file, line: line)
        c.state(expected, saved: expected, file: file, line: line)
    }

    private func kbLate(_ c: KBCase, _ answer: NoteDocument.Resolution) async throws {
        try await kbHold(c) { await kbChoose(c, answer) }
        try await kbResult(c, answer)
    }

    // Regressions on c1bda0cd (with the gate): Both and This in the three groups below,
    // CleanBoth and EmbeddedAndUnsavedWords. Other is the control for each group.
    func testKB2TypedBoth() async throws { try await kbLate(kbPlain(.separate), .keepBoth) }
    func testKB2TypedThis() async throws { try await kbLate(kbPlain(.separate), .keepThis) }
    func testKB2TypedOther() async throws { try await kbLate(kbPlain(.separate), .takeOther) }
    func testKB2CleanBoth() async throws { try await kbLate(kbPlain(.clean), .keepBoth) }
    func testKB2OverlapBoth() async throws { try await kbLate(kbPlain(.overlap), .keepBoth) }
    func testKB2OverlapThis() async throws { try await kbLate(kbPlain(.overlap), .keepThis) }
    func testKB2OverlapOther() async throws { try await kbLate(kbPlain(.overlap), .takeOther) }
    func testKB2EmbeddedBoth() async throws { try await kbLate(kbEmbedded(), .keepBoth) }
    func testKB2EmbeddedThis() async throws { try await kbLate(kbEmbedded(), .keepThis) }
    func testKB2EmbeddedOther() async throws { try await kbLate(kbEmbedded(), .takeOther) }

    func testKB2QueuedPlainBoth() async throws { try await kbQueuedPlain(.keepBoth) }
    func testKB2QueuedPlainThis() async throws { try await kbQueuedPlain(.keepThis) }
    func testKB2QueuedPlainOther() async throws { try await kbQueuedPlain(.takeOther) }
    func testKB2QueuedPlainBindsAfterAnswer() async throws { try await kbQueuedPlain(.keepThis, configure: true) }

    // Ordinary unbound taps resolve synchronously. Exercise the queue's own contract directly.
    private func kbQueuedPlain(_ answer: NoteDocument.Resolution, configure: Bool = false) async throws {
        let c = try await kbPlain(.overlap)
        let workspace = c.workspace, editor = workspace.editor
        var failures: [Error] = []
        workspace.embeddedContentLifecycle.onFailure = { failures.append($0) }
        if configure {
            workspace.installEmbeddedContent(allowedAppIDs: ["notebook"], factory: PendingInput().make)
        }
        XCTAssertNil(editor.embeddedContentBinding)
        let reads = c.note.timesTaken
        workspace.resolveEmbeddedContentConflict(answer, document: c.note, editor: editor,
                                                 approvedConflict: try XCTUnwrap(c.note.conflict)) {
            workspace.note === c.note
        }
        try await kbResult(c, answer)
        XCTAssertTrue(failures.isEmpty, "Unexpected report: \(failures)")
        if configure {
            XCTAssertTrue(editor.embeddedContentBinding?.document === c.note)
            XCTAssertGreaterThan(c.note.timesTaken, reads, "Flush the binding created after the conflict cleared")
        } else {
            XCTAssertNil(editor.embeddedContentBinding)
        }
    }

    func testKB2QueuedAnswerSurvivesBindingRetirement() async throws {
        let c = try await kbEmbedded()
        let editor = c.workspace.editor
        try await editor.drainEmbeddedContentInput()
        c.staged = editor.text
        let original = try XCTUnwrap(editor.embeddedContentBinding)
        c.workspace.resolveConflict(.keepBoth)
        // No suspension between the tap and retirement. The queued answer still owns this load.
        editor.retireEmbeddedContent()
        try await kbResult(c, .keepBoth)
        let current = try XCTUnwrap(editor.embeddedContentBinding)
        XCTAssertTrue(current !== original && current.document === c.note)
        XCTAssertTrue(try XCTUnwrap(c.renderer).failures.isEmpty)
    }

    func testKB2OtherRemovedBlockBeforeLayout() async throws { try await kbBeforeLayout(.takeOther, withoutBlock: true) }
    func testKB2OtherChangedBlockBeforeLayout() async throws { try await kbBeforeLayout(.takeOther) }
    func testKB2ThisBeforeLayout() async throws { try await kbBeforeLayout(.keepThis) }
    func testKB2BothBeforeLayout() async throws { try await kbBeforeLayout(.keepBoth) }

    private func kbBeforeLayout(_ answer: NoteDocument.Resolution, withoutBlock: Bool = false) async throws {
        let c = try await kbEmbedded(withoutBlock: withoutBlock)
        let renderer = try XCTUnwrap(c.renderer), editor = c.workspace.editor
        // Hold the queued layout pass until the answer's own flush has checked its receipts.
        // kbLate parks a disk read until the renderer has staged its edit and the answer is queued.
        XCTAssertFalse(editor.embeddedContentLayoutScheduled)
        editor.embeddedContentLayoutScheduled = true
        defer {
            editor.embeddedContentLayoutScheduled = false
            editor.updateEmbeddedContentViews()
        }
        try await kbLate(c, answer)
        XCTAssertTrue(renderer.failures.isEmpty, "Unexpected save report: \(renderer.failures)")
        XCTAssertFalse(c.note.hasChoice)
        XCTAssertTrue(try XCTUnwrap(editor.embeddedContentBinding).staged.isEmpty)
        if answer == .takeOther {
            let local = Data(try c.local.utf8)
            let history = try XCTUnwrap(c.note.history)
            await history.written()
            let versions = await history.versions(of: c.first)
            XCTAssertTrue(versions.contains { (try? Data(contentsOf: $0.url)) == local })
        }
        try await editor.closeEmbeddedContent()
    }

    func testKB2OtherFactoryLoadsAnotherNote() async throws {
        for bindReplacement in [false, true] {
            let (workspace, renderer, first, second, _, base) = try setup()
            let editor = workspace.editor, load = editor.loadCount
            let replacement = NoteDocument(url: second)
            let chosen = "From the phone\n" + base
            let c = try KBCase(workspace, first, base: base, remote: chosen, renderer: renderer)
            // Exercise both an already-current file and a separate version that still needs a write.
            if !bindReplacement { try FileOperations.replace(first, with: Data(chosen.utf8)) }
            c.note.conflict = .init(otherText: chosen, bytes: Data(chosen.utf8), separateVersion: bindReplacement,
                                    source: "Phone", date: nil)
            editor.embeddedContentLayoutScheduled = true
            renderer.onMake = {
                editor.load(text: replacement.text, folder: second.deletingLastPathComponent(), title: "Second", meta: "")
                if bindReplacement { workspace.bindEmbeddedContent(replacement, editor: editor) }
            }
            defer {
                renderer.onMake = nil
                editor.embeddedContentLayoutScheduled = false
                editor.retireEmbeddedContent()
                replacement.close()
            }
            try await kbHold(c, bytes: Data((bindReplacement ? base : chosen).utf8)) {
                await kbChoose(c, .takeOther)
            }
            try await c.idle()
            XCTAssertEqual(editor.loadCount, load + 1)
            XCTAssertEqual(editor.text, "Second note")
            if bindReplacement { XCTAssertTrue(editor.embeddedContentBinding?.document === replacement) }
            else { XCTAssertNil(editor.embeddedContentBinding) }
            XCTAssertEqual(replacement.timesTaken, 0, "The original answer must not flush the new note")
            XCTAssertEqual(replacement.text, "Second note")
            XCTAssertEqual(replacement.savedText, "Second note")
            XCTAssertEqual(Data(c.note.text.utf8), Data(chosen.utf8))
            XCTAssertEqual(Data(c.note.savedText.utf8), Data(chosen.utf8))
            XCTAssertFalse(c.note.hasChoice)
            try c.files(Data(chosen.utf8))
            XCTAssertTrue(renderer.failures.isEmpty, "Unexpected report: \(renderer.failures)")
        }
    }

    // Review regressions. The base is a duplicate only for a separate iCloud version.
    func testKB2SeparateVersionRepeatedBaseNotices() async throws {
        let c = try await kbPlain(.separateAtBase)
        let base = Data(c.base.utf8)
        withObservationTracking {
            _ = c.note.conflict
        } onChange: {
            MainActor.assumeIsolated {
                if !c.note.isClosed { XCTFail("The question changed on a base notice") }
            }
        }
        try await kbHold(c, bytes: base) { c.note.presentedItemDidChange() }
        await c.note.saved()
        c.note.accommodatePresentedItemDeletion { error in XCTAssertNil(error) }
        await c.note.saved()
        try c.files(base)
        c.state(c.draft, saved: c.base, conflict: c.remote)
        XCTAssertEqual(c.note.conflict?.separateVersion, true)
        c.note.close()
        await c.note.saved()
        try c.files(base, [Data(c.draft.utf8)])
    }

    private func kbLateBase(_ answer: NoteDocument.Resolution) async throws {
        let c = try await kbPlain(.separateAtBase)
        try await kbHold(c, bytes: Data(c.base.utf8)) { await kbChoose(c, answer) }
        try await kbResult(c, answer)
    }

    func testKB2LateBaseBoth() async throws { try await kbLateBase(.keepBoth) }
    func testKB2LateBaseThis() async throws { try await kbLateBase(.keepThis) }
    func testKB2LateBaseOther() async throws { try await kbLateBase(.takeOther) }

    func testKB2DiskConflictRevertedToBase() async throws {
        let c = try await kbPlain(.overlap)
        try await kbNew(c, new: Data(c.base.utf8))
    }

    func testKB2MissingDuringDecision() async throws {
        for answer in [NoteDocument.Resolution.keepBoth, .keepThis, .takeOther] {
            let c = try await kbPlain(.overlap)
            try await kbHold(c) {
                await kbChoose(c, answer)
                try FileManager.default.removeItem(at: c.first)
            }
            try await kbResult(c, answer)
        }
    }

    func testKB2AnnouncedDeletionDuringDecision() async throws {
        let c = try await kbPlain(.overlap)
        try await kbHold(c) {
            await kbChoose(c, .keepBoth)
            try FileManager.default.removeItem(at: c.first)
            c.note.accommodatePresentedItemDeletion { error in XCTAssertNil(error) }
            c.note.close()
        }
        await c.note.saved()
        try c.files(nil, [Data(c.draft.utf8), Data(c.remote.utf8)])
        XCTAssertNil(c.note.conflict)
    }

    func testKB2RetryOnlyMissingSafetyCopy() async throws {
        for failLocal in [true, false] {
            let c = try await kbPlain(.overlap)
            // Exercise retry only when both the sibling and Unsaved Notes refuse the copy.
            let previous = UnsavedNotes.folder
            UnsavedNotes.keep(in: c.first.appendingPathComponent("unavailable"))
            defer { UnsavedNotes.keep(in: previous) }
            let local = Data(c.draft.utf8), remote = Data(c.remote.utf8), new = Data("Newer".utf8)
            kbRefuse(c, failLocal ? local : remote)
            defer { c.note.gates.copy.withLock { $0 = nil } }
            try FileOperations.replace(c.first, with: new)
            let answer: NoteDocument.Resolution = failLocal ? .keepBoth : .keepThis
            try await kbHold(c, bytes: new) { await kbChoose(c, answer) }
            for attempt in 0..<3 {
                if attempt > 0 { c.workspace.resolveConflict(answer) }
                try await c.idle()
                try c.files(new, [failLocal ? remote : local])
                c.state(c.draft, saved: c.base, conflict: c.remote)
            }
            c.note.gates.copy.withLock { $0 = nil }
            c.workspace.resolveConflict(.keepBoth)
            try await c.idle()
            try c.files(new, [remote, local])
            c.state(c.draft, saved: c.base, conflict: "Newer")
            c.workspace.resolveConflict(.keepBoth)
            try await c.idle()
            try c.files(local, [remote, local, new])
            c.state(c.draft, saved: c.draft)
        }
    }

    func testKB2EmbeddedAndUnsavedWords() async throws {
        let c = try await kbEmbedded()
        let range = (c.base as NSString).range(of: "After")
        c.workspace.editor.textView.insertText(" unsaved", replacementRange: NSRange(location: range.upperBound, length: 0))
        c.draft = c.base.replacingOccurrences(of: "\nAfter\n", with: "\nAfter unsaved\n")
        XCTAssertNotEqual(c.draft, c.base)
        c.state(c.draft, saved: c.base, conflict: c.remote)
        try await kbLate(c, .keepBoth)
    }

    // Controls: automatic merge, a fresh rewrite after idle, and a still-pending renderer.
    func testKB2AutomaticMergeAndRepeatNotice() async throws {
        let c = try await kbPlain(.automatic)
        try await kbHold(c) {
            c.note.presentedItemDidChange()
            c.note.saveNow()
        }
        await c.note.saved()
        let merged = "Remote\n\nEnd unsaved"
        try c.files(Data(merged.utf8))
        c.state(merged, saved: merged)
        try await kbHold(c, bytes: Data(merged.utf8)) {}
        await c.note.saved()
        try c.files(Data(merged.utf8))
        c.state(merged, saved: merged)
    }

    func testKB2FreshRewriteAfterSettlement() async throws {
        let c = try await kbPlain(.overlap)
        try await kbHold(c) {}
        await c.note.saved()
        c.workspace.resolveConflict(.keepBoth)
        try await kbResult(c, .keepBoth)
        let restored = Data(c.remote.utf8)
        try FileOperations.replace(c.first, with: restored)
        try await kbHold(c) {}
        await c.note.saved()
        try c.files(restored, [restored])
        c.state(c.remote, saved: c.remote)
    }

    func testKB2QuestionOpenPending() async throws {
        let c = try await kbEmbedded()
        try await kbHold(c) {}
        await c.note.saved()
        c.state(c.base, saved: c.base, conflict: c.remote)
        try c.files(Data(c.remote.utf8))
        c.workspace.resolveConflict(.keepBoth)
        try await kbResult(c, .keepBoth)
    }

    // Both fail before the fix: the question remains while the draft underneath changes.
    func testKB2QuestionOpenDrained() async throws {
        let c = try await kbEmbedded()
        try await kbHold(c) { try await c.workspace.editor.drainEmbeddedContentInput() }
        await c.note.saved()
        c.state(try c.local, saved: c.base, conflict: c.remote)
        try c.files(Data(c.remote.utf8))
        c.workspace.resolveConflict(.keepBoth)
        try await kbResult(c, .keepBoth)
    }

    func testKB2QuestionOpenTyped() async throws {
        let c = try await kbPlain(.separate)
        try await kbHold(c) {}
        await c.note.saved()
        c.state(c.draft, saved: c.base, conflict: c.remote)
        try c.files(Data(c.remote.utf8))
        c.workspace.resolveConflict(.keepBoth)
        try await kbResult(c, .keepBoth)
    }

    private func kbClose(_ c: KBCase, decided: Bool) async throws {
        let next = c.first.deletingLastPathComponent().appendingPathComponent("Second.md")
        try await kbHold(c) {
            if decided { await kbChoose(c, .keepBoth) }
            c.workspace.open(next)
            if c.renderer == nil { XCTAssertTrue(c.note.isClosed) }
        }
        try await c.idle()
        if c.renderer != nil && !decided {
            // Navigation cannot retire the active draft while persistence is refused.
            XCTAssertFalse(c.note.isClosed)
            XCTAssertTrue(c.workspace.note === c.note)
            XCTAssertEqual(c.renderer?.revokes, 0)
            c.state(try c.local, saved: c.base, conflict: c.remote)
            try c.files(Data(c.remote.utf8))
            c.workspace.resolveConflict(.keepBoth)
            try await kbResult(c, .keepBoth)
        } else {
            XCTAssertTrue(c.note.isClosed)
            XCTAssertEqual(c.workspace.editor.text, "Second note")
            let local = try c.local
            let original = decided ? local : c.remote
            try c.files(Data(original.utf8), [Data((decided ? c.remote : local).utf8)])
            XCTAssertEqual(Data(c.note.text.utf8), Data(original.utf8))
            XCTAssertEqual(Data(c.note.savedText.utf8), Data(original.utf8))
            XCTAssertNil(c.note.conflict)
        }
    }

    // Open-close controls pass on the base. Both decided-close cases fail.
    func testKB2CloseOpenTyped() async throws { try await kbClose(kbPlain(.overlap), decided: false) }
    func testKB2CloseOpenVersionWithUnsavedWords() async throws { try await kbClose(kbPlain(.separate), decided: false) }
    func testKB2CloseOpenEmbedded() async throws { try await kbClose(kbEmbedded(), decided: false) }
    func testKB2CloseDecidedTyped() async throws { try await kbClose(kbPlain(.separate), decided: true) }
    func testKB2CloseDecidedEmbedded() async throws { try await kbClose(kbEmbedded(), decided: true) }

    private func kbBackground(_ c: KBCase, mobile: Bool, decided: Bool) async throws {
        let old = NoteDocument.mayBeEnded, previous = UnsavedNotes.folder
        let recovery = try folder()
        UnsavedNotes.keep(in: recovery)
        defer {
            NoteDocument.mayBeEnded = old
            UnsavedNotes.keep(in: previous)
        }
        func recovered() throws -> [Data] {
            let files = try FileManager.default.contentsOfDirectory(at: recovery, includingPropertiesForKeys: nil)
            return try files.map { try Data(contentsOf: $0) }
        }
        try await kbHold(c) {
            if decided { await kbChoose(c, .keepBoth) }
            if mobile { NoteDocument.mayBeEnded = true } else { NoteDocument.keepConflictedDrafts() }
            if c.renderer == nil {
                XCTAssertTrue(c.workspace.savesWithoutEmbeddedContent)
                c.workspace.saveAll()
            } else if !decided {
                // The shared slow path drains the renderer but must not acknowledge a conflict.
                do {
                    try await c.workspace.saveAllWithEmbeddedContent()
                    XCTFail("A conflicting document cannot acknowledge persistence")
                } catch NotebookEmbeddedContentError.closed {
                    // The existing conflict remains editable.
                }
            }
        }
        if !decided {
            try await c.idle()
            let draft = try c.local
            XCTAssertEqual(try recovered(), [Data(draft.utf8)])
            c.state(draft, saved: c.base, conflict: c.remote)
            try c.files(Data(c.remote.utf8))
            c.workspace.resolveConflict(.keepBoth)
        }
        try await kbResult(c, .keepBoth)
        XCTAssertEqual(try recovered(), [])
    }

    // All background and newer/duplicate version cases below fail on the base.
    func testKB2ResignTyped() async throws { try await kbBackground(kbPlain(.separate), mobile: false, decided: false) }
    func testKB2BackgroundTyped() async throws { try await kbBackground(kbPlain(.separate), mobile: true, decided: false) }
    func testKB2ResignEmbedded() async throws { try await kbBackground(kbEmbedded(), mobile: false, decided: false) }
    func testKB2BackgroundEmbedded() async throws { try await kbBackground(kbEmbedded(), mobile: true, decided: false) }
    func testKB2BackgroundDecided() async throws { try await kbBackground(kbPlain(.separate), mobile: true, decided: true) }

    func testKB2SameBytesDifferentDate() async throws {
        let c = try await kbPlain(.overlap)
        let later = try XCTUnwrap(NoteDocument.modificationDate(c.first)).addingTimeInterval(120)
        try FileManager.default.setAttributes([.modificationDate: later], ofItemAtPath: c.first.path)
        try await kbLate(c, .keepBoth)
    }

    // New disk N stays at First.md. Both sides of the initial decision must already
    // exist as separate files at the first observable publication of the new question.
    private func kbNew(_ c: KBCase, new: Data, answer: NoteDocument.Resolution = .keepBoth,
                       atSettlement: Bool = false, fail: Bool = false, typeMore: Bool = false) async throws {
        let otherDraft = c.remote + (typeMore ? " more" : "")
        let date = try XCTUnwrap(NoteDocument.modificationDate(c.first))
        func changeDisk() throws {
            try FileOperations.replace(c.first, with: new)
            try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: c.first.path)
            XCTAssertEqual(NoteDocument.modificationDate(c.first), date)
        }
        if !atSettlement { try changeDisk() }
        let decoded = try XCTUnwrap(NoteDocument.decode(new))
        try await kbHold(c, bytes: atSettlement ? nil : new, fail: fail) {
            await kbChoose(c, answer)
            if typeMore {
                let editor = c.workspace.editor
                editor.textView.insertText(" more", replacementRange: NSRange(location: editor.storage.length, length: 0))
                XCTAssertEqual(Data(editor.text.utf8), Data(otherDraft.utf8))
            }
            if atSettlement { try changeDisk() }
            let local = try c.local
            withObservationTracking {
                _ = c.note.conflict
            } onChange: {
                MainActor.assumeIsolated {
                    do { try c.files(new, [Data(local.utf8), Data(c.remote.utf8)]) }
                    catch { XCTFail("Could not inspect the protected versions at publication") }
                }
            }
        }
        try await c.idle()
        let local = try c.local
        let draft = answer == .takeOther ? otherDraft : local
        try c.files(new, [Data(local.utf8), Data(c.remote.utf8)])
        XCTAssertEqual(c.note.conflict.map { Data($0.otherText.utf8) }, Data(decoded.utf8))
        XCTAssertEqual(Data(c.note.text.utf8), Data(draft.utf8))
        XCTAssertEqual(Data(c.workspace.editor.text.utf8), Data(draft.utf8))
        guard c.note.conflict != nil else { return }
        // A duplicate of the new version must not issue more copies.
        c.note.presentedItemDidChange()
        await c.note.saved()
        try c.files(new, [Data(local.utf8), Data(c.remote.utf8)])
        XCTAssertEqual(c.note.conflict.map { Data($0.otherText.utf8) }, Data(decoded.utf8))
        // The first local safety copy is user data. A later decision never deletes it.
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        try c.files(Data(draft.utf8), [Data(c.remote.utf8), Data(local.utf8), new])
        c.state(draft, saved: draft)
        c.note.presentedItemDidChange()
        await c.note.saved()
        try c.files(Data(draft.utf8), [Data(c.remote.utf8), Data(local.utf8), new])
        c.state(draft, saved: draft)
    }

    func testKB2TypingAfterTakeOtherBeforeNewDiskDelivery() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Remote\n\nEnd".utf8), answer: .takeOther, typeMore: true)
    }

    func testKB2NewDiskSameDateAndSize() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Remote\n\nEnd".utf8))
    }

    func testKB2NewDiskKeepThis() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Remote\n\nEnd".utf8), answer: .keepThis)
    }

    func testKB2NewDiskTakeOther() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Remote\n\nEnd".utf8), answer: .takeOther)
    }

    func testKB2NewDiskEmbedded() async throws {
        let c = try await kbEmbedded()
        let new = c.remote.replacingOccurrences(of: "changed elsewhere", with: "newer replacement")
        try await kbNew(c, new: Data(new.utf8))
    }

    func testKB2ChangeBetweenReadAndSettlement() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Second device\n\nEnd".utf8), atSettlement: true)
    }

    func testKB2UnavailableReadRequiresRecheck() async throws {
        try await kbNew(kbPlain(.overlap), new: Data("Second device\n\nEnd".utf8), fail: true)
    }

    func testKB2CanonicalEquivalenceIsNotByteEquality() async throws {
        let old = "a\u{301}\u{323}\n\nEnd"
        let new = "a\u{323}\u{301}\n\nEnd"
        XCTAssertEqual(old, new)
        XCTAssertNotEqual(Data(old.utf8), Data(new.utf8))
        try await kbNew(kbPlain(.separate, remote: old), new: Data(new.utf8))
    }

    func testKB2DistinctEncodingSameDecodedText() async throws {
        let text = "Café\n\nEnd"
        let new = try XCTUnwrap(text.data(using: .isoLatin1))
        XCTAssertEqual(NoteDocument.decode(new), text)
        XCTAssertNotEqual(Data(text.utf8), new)
        try await kbNew(kbPlain(.separate, remote: text), new: new)
    }

    func testKB2PendingInputAfterOtherSurvivesNewVersion() async throws {
        let c = try await kbEmbedded()
        let renderer = try XCTUnwrap(c.renderer)
        let new = Data("Newer".utf8)
        try FileOperations.replace(c.first, with: new)
        var revokes = -1
        try await kbHold(c, bytes: new) {
            await kbChoose(c, .takeOther)
            XCTAssertEqual(c.workspace.editor.text, c.remote)
            revokes = renderer.revokes
            renderer.pending = true
            XCTAssertTrue(c.workspace.editor.hasPendingEmbeddedContentInput)
        }
        try await c.idle()
        let earlier = Data(try c.local.utf8)
        try c.files(new, [earlier, Data(c.remote.utf8)])
        c.state(c.remote, saved: c.base, conflict: "Newer")
        XCTAssertEqual(renderer.revokes, revokes)
        XCTAssertTrue(c.workspace.editor.hasPendingEmbeddedContentInput)
        c.draft = c.remote
        c.staged = nil
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        let live = try c.local
        XCTAssertFalse(renderer.pending)
        c.state(live, saved: live)
        try c.files(Data(live.utf8), [earlier, Data(c.remote.utf8), new])
    }

    func testKB2FailedLocalAfterOtherRetainsBothDrafts() async throws {
        let c = try await kbPlain(.overlap)
        // Exercise retry only when both the sibling and Unsaved Notes refuse the copy.
        let previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: c.first.appendingPathComponent("unavailable"))
        defer { UnsavedNotes.keep(in: previous) }
        let local = Data(c.draft.utf8), remote = Data(c.remote.utf8), new = Data("Newer".utf8)
        try FileOperations.replace(c.first, with: new)
        kbRefuse(c, local)
        defer { c.note.gates.copy.withLock { $0 = nil } }
        try await kbHold(c, bytes: new) {
            await kbChoose(c, .takeOther)
            let editor = c.workspace.editor
            editor.textView.insertText(" more", replacementRange: NSRange(location: editor.storage.length, length: 0))
        }
        let live = c.remote + " more"
        for i in 0..<2 {
            if i == 1 { c.workspace.resolveConflict(.takeOther) }
            try await c.idle()
            c.state(live, saved: c.base, conflict: c.remote)
            try c.files(new, [remote])
        }
        c.note.gates.copy.withLock { $0 = nil }
        c.workspace.resolveConflict(.keepThis)
        try await c.idle()
        c.state(live, saved: c.base, conflict: "Newer")
        try c.files(new, [remote, local])
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        try c.files(Data(live.utf8), [remote, local, new])
    }

    func testKB2FailedLocalAfterOtherRetriesOnClose() async throws {
        let c = try await kbPlain(.overlap)
        // Exercise retry only when both the sibling and Unsaved Notes refuse the copy.
        let previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: c.first.appendingPathComponent("unavailable"))
        defer { UnsavedNotes.keep(in: previous) }
        let local = Data(c.draft.utf8), remote = Data(c.remote.utf8), new = Data("Newer".utf8)
        try FileOperations.replace(c.first, with: new)
        kbRefuse(c, local)
        defer { c.note.gates.copy.withLock { $0 = nil } }
        try await kbHold(c, bytes: new) { await kbChoose(c, .takeOther) }
        try await c.idle()
        try c.files(new, [remote])
        c.note.gates.copy.withLock { $0 = nil }
        c.note.close()
        await c.note.saved()
        try c.files(new, [remote, local])
    }

    func testKB2RejectStaleSheetAndCloudPublicationDuringProtection() async throws {
        let c = try await kbPlain(.overlap)
        let displayed = try XCTUnwrap(c.workspace.conflictQuestion)
        let another = try await kbPlain(.overlap)
        let new = Data("Newer".utf8)
        let old = Data(c.remote.utf8)
        let rejected = expectation(description: "version callback during protection")
        c.note.gates.protect = { offer in
            var cloud = displayed.conflict
            cloud.otherText = "Cloud"
            cloud.bytes = Data("Cloud".utf8)
            cloud.separateVersion = true
            offer(cloud)
            XCTAssertNil(c.note.conflict)
            c.workspace.resolveConflict(.takeOther, for: (c.note, cloud))
            c.state(c.draft, saved: c.base)
            rejected.fulfill()
        }
        defer { c.note.gates.protect = nil }
        try FileOperations.replace(c.first, with: new)
        try await kbHold(c, bytes: new) {
            another.workspace.resolveConflict(.keepThis, for: displayed)
            await another.note.saved()
            another.state(another.draft, saved: another.base, conflict: another.remote)
            try another.files(old)
        }
        await fulfillment(of: [rejected], timeout: TestRun.patience)
        try await c.idle()
        XCTAssertFalse(c.note.accepts(displayed.conflict))
        for answer in [NoteDocument.Resolution.keepBoth, .keepThis, .takeOther] {
            c.workspace.resolveConflict(answer, for: displayed)
            try await c.idle()
            c.state(c.draft, saved: c.base, conflict: "Newer")
            try c.files(new, [old, Data(c.draft.utf8)])
        }
    }

    func testKB2TapDuringDeliveryOfPartialRecheck() async throws {
        for partial in [Data(), Data("VERSION 1".utf8)] {
            let c = try await kbPlain(.overlap)
            let displayed = try XCTUnwrap(c.workspace.conflictQuestion)
            let revision = c.note.conflictRevision
            let latest = "VERSION 10 from outside\n\nLast line\n"
            // A single notice during an in-place write. Both reads see the unfinished file.
            try partial.write(to: c.first)
            c.note.gates.rechecked = { disk in
                XCTAssertEqual(disk, partial)
                XCTAssertNil(c.workspace.conflictQuestion)
                // The writer finishes before the old button fires, without another notice.
                do { try Data(latest.utf8).write(to: c.first) }
                catch { return XCTFail("Finishing the write failed: \(error)") }
                c.workspace.resolveConflict(.takeOther, for: displayed)
            }
            defer { c.note.gates.rechecked = nil }
            c.note.presentedItemDidChange()
            await c.note.saved()
            XCTAssertNil(c.note.gates.rechecked)
            c.state(c.draft, saved: c.base, conflict: latest)
            XCTAssertEqual(c.note.conflictRevision, revision + 1)
            try c.files(Data(latest.utf8), [Data(c.remote.utf8), Data(c.draft.utf8), partial])
        }
    }

    private func kbTypeAfterUnannouncedChange(_ workspace: Workspace, old: String) async throws {
        let note = try XCTUnwrap(workspace.note)
        let date = try XCTUnwrap(NoteDocument.modificationDate(note.url))
        let newer = "Newest" + old.dropFirst(6)
        XCTAssertEqual(newer.utf8.count, old.utf8.count)
        try Data(newer.utf8).write(to: note.url)
        try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: note.url.path)
        // No presenter callback or suspension between the outside write and the next save.
        XCTAssertFalse(note.hasChoice)
        XCTAssertFalse(note.hasUnsavedChanges)
        XCTAssertEqual(workspace.editor.text, old)
        XCTAssertEqual(note.savedText, old)
        workspace.editor.textView.insertText("Typed ", replacementRange: NSRange(location: 0, length: 0))
        note.saveNow()
        await note.saved()
        XCTAssertEqual(workspace.editor.text, "Typed " + old)
        XCTAssertEqual(note.text, "Typed " + old)
        XCTAssertEqual(note.savedText, old)
        XCTAssertEqual(workspace.conflictQuestion?.conflict.bytes, Data(newer.utf8))
        XCTAssertEqual(try Data(contentsOf: note.url), Data(newer.utf8))
    }

    func testKB2NextSaveAfterUnannouncedChange() async throws {
        let first = try folder().appendingPathComponent("First.md")
        let old = "Before\n\nEnd"
        try Data(old.utf8).write(to: first)
        let workspace = Workspace()
        workspaces.append(workspace)
        workspace.open(first)
        try await kbTypeAfterUnannouncedChange(workspace, old: old)
    }

    func testKB2NextSaveAfterKeepThisOrUseOther() async throws {
        for answer in [NoteDocument.Resolution.keepThis, .takeOther] {
            let c = try await kbPlain(.overlap)
            c.workspace.resolveConflict(answer)
            try await c.idle()
            let old = answer == .takeOther ? c.remote : c.draft
            try c.files(Data(old.utf8))
            try await kbTypeAfterUnannouncedChange(c.workspace, old: old)
        }
    }

    func testKB2NoticeBetweenRecheckAndPublication() async throws {
        let c = try await kbPlain(.overlap)
        let revision = c.note.conflictRevision
        let first = Data("VERSION 10".utf8), last = Data("VERSION 11".utf8)
        try first.write(to: c.first)
        c.note.gates.rechecked = { disk in
            XCTAssertEqual(disk, first)
            do { try last.write(to: c.first) }
            catch { return XCTFail("Second change failed: \(error)") }
            c.note.presentedItemDidChange()
        }
        defer { c.note.gates.rechecked = nil }
        c.note.presentedItemDidChange()
        await c.note.saved()
        XCTAssertNil(c.note.gates.rechecked)
        c.state(c.draft, saved: c.base, conflict: "VERSION 11")
        XCTAssertEqual(c.note.conflictRevision, revision + 1)
        try c.files(last, [Data(c.remote.utf8), Data(c.draft.utf8), first])
    }

    func testKB2CloseDuringMoveWithCleanDecision() async throws {
        for answer in [NoteDocument.Resolution.keepThis, .keepBoth] {
            let c = try await kbPlain(.clean)
            c.note.beginMove()
            do { try await kbHold(c) { await kbChoose(c, answer) } }
            catch { c.note.endMove(to: nil); throw error }
            await c.note.saved()
            c.note.close()
            let held = NoteDocument.documents(atOrInside: c.first).contains { $0 === c.note }
            let destination = c.first.deletingLastPathComponent().appendingPathComponent("Moved.md")
            do { try FileManager.default.moveItem(at: c.first, to: destination) }
            catch { c.note.endMove(to: nil); throw error }
            c.note.endMove(to: destination)
            await c.note.saved()
            XCTAssertTrue(held)
            let moved = try KBCase(c.workspace, destination, base: c.base, remote: c.remote)
            try moved.files(Data(c.base.utf8), answer == .keepBoth ? [Data(c.remote.utf8)] : [])
        }
    }

    func testKB2CleanUnansweredCloseChecksActualFile() async throws {
        let c = try await kbPlain(.clean)
        try await kbHold(c) {}
        await c.note.saved()
        c.note.close()
        await c.note.saved()
        try c.files(Data(c.remote.utf8), [Data(c.base.utf8)])
        XCTAssertEqual(c.note.savedBytes, Data(c.remote.utf8))
        let ordinary = try await kbPlain(.clean)
        ordinary.note.conflict = nil
        ordinary.note.close()
        await ordinary.note.saved()
        try ordinary.files(Data(ordinary.remote.utf8))
    }

    func testKB2RecoveryRefreshesWhileDecisionWaitsForMove() async throws {
        let c = try await kbPlain(.overlap)
        let previous = UnsavedNotes.folder, folder = try folder()
        UnsavedNotes.keep(in: folder)
        defer { UnsavedNotes.keep(in: previous) }
        func recoveries() throws -> [Data] {
            try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil).map { try Data(contentsOf: $0) }
        }
        NoteDocument.keepConflictedDrafts()
        await c.note.saved()
        XCTAssertEqual(try recoveries(), [Data(c.draft.utf8)])
        c.note.beginMove()
        do {
            try await kbHold(c) {
                await kbChoose(c, .keepThis)
                let editor = c.workspace.editor
                editor.textView.insertText(" L2", replacementRange: NSRange(location: editor.storage.length, length: 0))
                c.draft += " L2"
            }
            await c.note.saved()
            XCTAssertEqual(try recoveries(), [Data(c.draft.utf8)])
            try c.files(Data(c.remote.utf8))
        } catch { c.note.endMove(to: nil); throw error }
        c.note.endMove(to: nil)
        try await kbResult(c, .keepThis)
        XCTAssertEqual(try recoveries(), [])
    }

    func testKB2Latin1AndEqualTextEncodingChange() async throws {
        for rewrite in [false, true] {
            for answer in [NoteDocument.Resolution.keepThis, .keepBoth] {
                let dir = try folder(), w = Workspace()
                workspaces.append(w)
                let first = dir.appendingPathComponent("First.md")
                let base = "Café", latin = try XCTUnwrap(base.data(using: .isoLatin1))
                try latin.write(to: first)
                try Data("Second note".utf8).write(to: dir.appendingPathComponent("Second.md"))
                try Data("Third note".utf8).write(to: dir.appendingPathComponent("Third.md"))
                w.open(first)
                let c = try KBCase(w, first, base: base, remote: "Other")
                let bytes = rewrite ? Data(base.utf8) : latin
                if rewrite {
                    try FileOperations.replace(first, with: bytes)
                    try await kbHold(c, bytes: bytes) {}
                    await c.note.saved()
                }
                let remote = Data(c.remote.utf8)
                c.note.conflict = .init(otherText: c.remote, bytes: remote, separateVersion: true, source: "Device", date: nil)
                try await kbHold(c, bytes: bytes) { await kbChoose(c, answer) }
                try await c.idle()
                c.state(base, saved: base)
                XCTAssertEqual(c.note.savedBytes, bytes)
                try c.files(bytes, answer == .keepBoth ? [remote] : [])
            }
        }
    }

    func testKB2RoutineAnswersWithRepeatedNotices() async throws {
        for answer in [NoteDocument.Resolution.keepBoth, .keepThis, .takeOther] {
            let c = try await kbPlain(.overlap)
            try await kbHold(c) {
                c.note.presentedItemDidChange()
                await kbChoose(c, answer)
                c.note.presentedItemDidChange()
            }
            try await kbResult(c, answer)
        }
    }

    private enum Refusal { case folder, note, full }
    private func kbRefusal(_ refusal: Refusal, _ answer: NoteDocument.Resolution, newer: Bool) async throws {
        let c = try await kbPlain(.overlap)
        // The retry schedule is exercised separately. Here stop after the first refusal.
        let delays = NoteDocument.retryDelays
        NoteDocument.retryDelays = []
        defer { NoteDocument.retryDelays = delays }
        let manager = FileManager.default, folder = c.first.deletingLastPathComponent()
        let before = Data((newer ? "Newer" : c.remote).utf8)
        if newer { try FileOperations.replace(c.first, with: before) }
        let previous = UnsavedNotes.folder
        if refusal == .folder { UnsavedNotes.keep(in: c.first.appendingPathComponent("unavailable")) }
        defer { UnsavedNotes.keep(in: previous) }
        let target = refusal == .folder ? folder : c.first
        let permissions = try XCTUnwrap(try manager.attributesOfItem(atPath: target.path)[.posixPermissions] as? NSNumber)
        let path = HiddenFolders.withoutPrivate(c.first.path)
        defer {
            _ = FileOperations.failNextWrite.withLock { $0.remove(path) }
            do { try manager.setAttributes([.posixPermissions: permissions], ofItemAtPath: target.path) }
            catch { XCTFail("Could not restore permissions: \(error)") }
        }
        try await kbHold(c, bytes: before) {
            switch refusal {
            case .folder:
                try manager.setAttributes([.posixPermissions: 0o555], ofItemAtPath: folder.path)
                XCTAssertThrowsError(try Data().write(to: folder.appendingPathComponent("probe"), options: .withoutOverwriting))
            case .note:
                try manager.setAttributes([.posixPermissions: 0o444], ofItemAtPath: c.first.path)
                XCTAssertThrowsError(try FileHandle(forWritingTo: c.first))
            case .full:
                _ = FileOperations.failNextWrite.withLock { $0.insert(path) }
            }
            await kbChoose(c, answer)
        }
        try await c.idle()
        let remote = Data(c.remote.utf8), local = Data(c.draft.utf8)
        if newer && refusal != .folder {
            c.state(c.draft, saved: c.base, conflict: "Newer")
            try c.files(before, [remote, local])
            c.workspace.resolveConflict(answer)
            try await c.idle()
        }
        let siblings = refusal == .folder ? [] : (newer ? [remote, local] : []) + (answer == .keepBoth ? [before] : [])
        try c.files(before, siblings)
        let protectionFailed = refusal == .folder && (newer || answer == .keepBoth)
        c.state(c.draft, saved: c.base, conflict: protectionFailed ? c.remote : nil)
        XCTAssertTrue(c.note.hasChoice)
        if !protectionFailed { XCTAssertGreaterThan(c.note.failedWrites, 0) }
        if refusal == .full { XCTAssertFalse(FileOperations.failNextWrite.withLock { $0.contains(path) }) }
    }

    func testKB2RealFolderRefusal() async throws { try await kbRefusals(.folder) }
    func testKB2RealNoteRefusal() async throws { try await kbRefusals(.note) }
    func testKB2InjectedENOSPC() async throws { try await kbRefusals(.full) }

    private func kbRefusals(_ refusal: Refusal) async throws {
        for answer in [NoteDocument.Resolution.keepBoth, .keepThis] {
            for newer in [false, true] { try await kbRefusal(refusal, answer, newer: newer) }
        }
    }

    private enum AfterRefusal: CaseIterable { case retry, close, backgroundClose, save, notice, newer }

    // On 68b545cc the first failure republishes the question instead of scheduling a retry.
    func testKB2ReadOnlyPrimaryAfterAnswer() async throws { try await kbPrimaryFailures(.note) }
    func testKB2FullPrimaryAfterAnswer() async throws { try await kbPrimaryFailures(.full) }

    private func kbPrimaryFailures(_ refusal: Refusal) async throws {
        for answer in [NoteDocument.Resolution.keepThis, .keepBoth] {
            for end in AfterRefusal.allCases {
                try await kbPrimary(refusal, answer, end)
            }
        }
    }

    func testKB2SeparateVersionPrimaryAfterAnswer() async throws {
        for answer in [NoteDocument.Resolution.keepThis, .keepBoth, .takeOther] {
            try await kbPrimary(.full, answer, .retry, separate: true)
        }
        try await kbPrimary(.full, .takeOther, .close, separate: true)
    }

    private func kbReadOnly(_ file: URL) throws -> () -> Void {
        let manager = FileManager.default
        let mode = try XCTUnwrap(try manager.attributesOfItem(atPath: file.path)[.posixPermissions] as? NSNumber)
        try manager.setAttributes([.posixPermissions: 0o444], ofItemAtPath: file.path)
        XCTAssertThrowsError(try FileHandle(forWritingTo: file))
        return {
            do { try manager.setAttributes([.posixPermissions: mode], ofItemAtPath: file.path) }
            catch { XCTFail("Could not restore note permissions: \(error)") }
        }
    }

    private func kbPrimary(_ refusal: Refusal, _ answer: NoteDocument.Resolution,
                           _ end: AfterRefusal, separate: Bool = false) async throws {
        let c = try await kbPlain(separate ? .separateAtBase : .overlap)
        let recovery = try folder(), previous = UnsavedNotes.folder
        let background = NoteDocument.mayBeEnded
        let path = HiddenFolders.withoutPrivate(c.first.path)
        let restore = refusal == .note ? try kbReadOnly(c.first) : nil
        UnsavedNotes.keep(in: recovery)
        var independent: [Data] = []
        var retry: (() -> Void)?
        defer {
            restore?()
            _ = FileOperations.failNextWrite.withLock { $0.remove(path) }
            c.note.gates.retry = nil
            retry?()
            NoteDocument.mayBeEnded = background
            UnsavedNotes.keep(in: previous)
        }
        let other = Data(c.remote.utf8), disk = separate ? Data(c.base.utf8) : other
        let siblings = answer == .keepBoth ? [other] : []
        let editor = c.workspace.editor
        func type(_ suffix: String) {
            editor.textView.insertText(suffix, replacementRange: NSRange(location: editor.storage.length, length: 0))
            c.draft += suffix
        }
        func armFailure() {
            if refusal == .full { _ = FileOperations.failNextWrite.withLock { $0.insert(path) } }
            c.note.gates.retry = { retry = $0 }
        }
        func checkFailure(_ count: Int) throws {
            XCTAssertEqual(c.note.failedWrites, count)
            XCTAssertTrue(c.note.hasChoice)
            c.state(c.draft, saved: c.base)
            try c.files(disk, siblings)
            XCTAssertFalse(FileOperations.failNextWrite.withLock { $0.contains(path) })
        }

        c.note.saveNow() // Cancel the fixture's typing timer while the question still holds saves.
        armFailure()
        c.workspace.resolveConflict(answer)
        if answer == .takeOther { c.draft = c.remote }
        await c.note.saved()
        try checkFailure(1)
        guard let first = retry else { return XCTFail("No retry for the answered version") }
        retry = nil
        try await kbHold(c, bytes: disk) {}
        await c.note.saved()
        try checkFailure(1)

        func exhaustRetries() async throws {
            armFailure()
            first()
            await c.note.saved()
            try checkFailure(2)
            guard let last = retry else { return XCTFail("Missing second retry") }
            retry = nil
            armFailure()
            last()
            await c.note.saved()
            try checkFailure(3)
            XCTAssertNil(retry)
            c.note.gates.retry = nil
        }

        if end == .notice || end == .newer {
            let new = Data("Next version".utf8)
            if end == .notice {
                try new.write(to: c.first, options: .atomic)
                try await kbHold(c, bytes: new) {
                    type(" before retry")
                    first()
                }
            } else {
                try await exhaustRetries()
                try new.write(to: c.first, options: .atomic)
                type(" after retries")
                c.note.saveNow()
            }
            await c.note.saved()
            c.state(c.draft, saved: c.base, conflict: "Next version")
            try c.files(new, [other, Data(c.draft.utf8)])
            try kbRecovery(recovery, [])
            c.note.close()
            await c.note.saved()
            return
        }
        if end == .retry {
            restore?()
            if answer != .takeOther { type(" more") }
            first()
        } else {
            try await exhaustRetries()
            if end != .close {
                if refusal == .note { NoteDocument.keepConflictedDrafts() }
                else { NoteDocument.mayBeEnded = true }
                await c.note.saved()
                try kbRecovery(recovery, [Data(c.draft.utf8)])
                if end == .save && answer == .keepBoth {
                    let files = try FileManager.default.contentsOfDirectory(at: recovery, includingPropertiesForKeys: nil)
                    let edited = Data("Edited in Files".utf8)
                    try edited.write(to: XCTUnwrap(files.first))
                    independent = [edited]
                }
            }
            type(" after retries")
            if end == .close || end == .backgroundClose {
                if refusal == .full { _ = FileOperations.failNextWrite.withLock { $0.insert(path) } }
                if end == .close {
                    c.workspace.open(c.first.deletingLastPathComponent().appendingPathComponent("Second.md"))
                    XCTAssertEqual(editor.text, "Second note")
                } else { c.workspace.saveAll(quitting: true) }
                await NoteDocument.allWritten()
                XCTAssertTrue(c.note.isClosed)
                XCTAssertEqual(c.note.failedWrites, 4)
                XCTAssertNil(c.note.conflict)
                try c.files(disk, siblings)
                try kbRecovery(recovery, [Data(c.draft.utf8)])
                return
            }
            restore?()
            c.note.saveNow()
        }
        try await c.idle()
        XCTAssertFalse(c.note.hasChoice)
        c.state(c.draft, saved: c.draft)
        try c.files(Data(c.draft.utf8), siblings)
        try kbRecovery(recovery, independent)
    }

    func testKB2EmbeddedPrimaryRefusalKeepsBindingUntilSaved() async throws {
        let c = try await kbEmbedded()
        let restore = try kbReadOnly(c.first), delays = NoteDocument.retryDelays
        NoteDocument.retryDelays = []
        defer { restore(); NoteDocument.retryDelays = delays }
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        let local = try c.local, other = Data(c.remote.utf8)
        c.state(local, saved: c.base)
        guard c.note.conflict == nil else { return XCTFail("The conflict was answered") }
        let next = c.first.deletingLastPathComponent().appendingPathComponent("Second.md")
        c.workspace.open(next)
        try await c.idle()
        do {
            try await c.workspace.saveAllWithEmbeddedContent(quitting: true)
            XCTFail("A refused save cannot acknowledge embedded input")
        } catch NotebookEmbeddedContentError.notDurable {}
        XCTAssertTrue(c.workspace.note === c.note)
        XCTAssertNotNil(c.workspace.editor.embeddedContentBinding)
        XCTAssertFalse(c.note.isClosed)
        c.state(local, saved: c.base)
        try c.files(other, [other])
        restore()
        try await c.workspace.saveAllWithEmbeddedContent(quitting: true)
        await NoteDocument.allWritten()
        XCTAssertTrue(c.note.isClosed)
        try c.files(Data(local.utf8), [other])
    }

    // Expected on the earlier trees with equivalent gates: 2a, 2b and 2c lose a captured version
    // on both ff269c72 and c1bda0cd. The unchanged separate-version control passes on both.
    private func kbUntouched() async throws -> KBCase {
        let dir = try folder(), first = dir.appendingPathComponent("First.md"), w = Workspace()
        workspaces.append(w)
        try Data("Saved".utf8).write(to: first)
        try Data("Second note".utf8).write(to: dir.appendingPathComponent("Second.md"))
        try Data("Third note".utf8).write(to: dir.appendingPathComponent("Third.md"))
        w.open(first)
        let c = try KBCase(w, first, base: "Saved", remote: "Other")
        await c.note.history?.written()
        c.note.conflict = .init(otherText: c.remote, bytes: Data(c.remote.utf8), separateVersion: true, source: "Phone", date: nil)
        return c
    }

    private func kbRecovery(_ folder: URL, _ expected: [Data], line: UInt = #line) throws {
        let urls = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
        let all = try urls.map { try Data(contentsOf: $0) }
        XCTAssertEqual(all.sorted { $0.lexicographicallyPrecedes($1) },
                       expected.sorted { $0.lexicographicallyPrecedes($1) }, line: line)
    }

    private func kbDeny(_ folder: URL) throws -> () -> Void {
        let manager = FileManager.default
        let old = try XCTUnwrap(try manager.attributesOfItem(atPath: folder.path)[.posixPermissions] as? NSNumber)
        try manager.setAttributes([.posixPermissions: 0o555], ofItemAtPath: folder.path)
        XCTAssertThrowsError(try Data().write(to: folder.appendingPathComponent("probe"), options: .withoutOverwriting))
        return {
            do { try manager.setAttributes([.posixPermissions: old], ofItemAtPath: folder.path) }
            catch { XCTFail("Could not restore permissions: \(error)") }
        }
    }

    func testKB2UnansweredSeparateUnchangedClose() async throws {
        let c = try await kbUntouched()
        try await kbHold(c, bytes: Data(c.base.utf8)) { c.note.close() }
        await c.note.saved()
        try c.files(Data(c.base.utf8))
    }

    func testKB2CloseHeldReadKeepsOnlyRescueOfCleanBase() async throws {
        let previous = UnsavedNotes.folder, recovery = try folder()
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let c = try await kbUntouched()
        let base = Data(c.base.utf8), other = Data(c.remote.utf8)
        try FileOperations.replace(c.first, with: other)
        NoteDocument.keepConflictedDrafts()
        await c.note.saved()
        try kbRecovery(recovery, [base])
        kbRefuse(c, base, once: true)
        try await kbHold(c) { c.note.close() }
        await NoteDocument.allWritten()
        XCTAssertTrue(c.note.gates.copy.withLock { $0 == nil })
        try c.files(other)
        try kbRecovery(recovery, [base])
    }

    func testKB2ClosePreservesFailedDisplacedRemote() async throws {
        let previous = UnsavedNotes.folder, recovery = try folder()
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let c = try await kbPlain(.overlap)
        let new = Data("Next".utf8), remote = Data(c.remote.utf8)
        try FileOperations.replace(c.first, with: new)
        kbRefuse(c, remote, once: true)
        try await kbHold(c, bytes: new) {}
        await c.note.saved()
        XCTAssertTrue(c.note.gates.copy.withLock { $0 == nil })
        c.note.close()
        await NoteDocument.allWritten()
        try c.files(new, [Data(c.draft.utf8)])
        try kbRecovery(recovery, [remote])
    }

    func testKB2CloseDuringCopiesPreservesDisplacedIncoming() async throws {
        let c = try await kbPlain(.overlap)
        let new = Data("Next".utf8), latest = Data("Latest".utf8)
        try FileOperations.replace(c.first, with: new)
        c.note.gates.protect = { _ in
            do { try FileOperations.replace(c.first, with: latest) } catch { XCTFail("\(error)") }
            c.note.close()
        }
        try await kbHold(c, bytes: new) {}
        await NoteDocument.allWritten()
        XCTAssertTrue(c.note.isClosed)
        try c.files(latest, [Data(c.draft.utf8), Data(c.remote.utf8), new])
    }

    // Permanent sibling refusal traps ff269c72 on R. Base has no protection loop, but lacks
    // these durable versions. All three answers must reach the actual decision about N.
    func testKB2RefusedFolderAllAnswersAndClose() async throws {
        let delays = NoteDocument.retryDelays
        NoteDocument.retryDelays = []
        defer { NoteDocument.retryDelays = delays }
        for answer in [NoteDocument.Resolution.keepThis, .keepBoth, .takeOther] {
            let c = try await kbPlain(.overlap)
            let previous = UnsavedNotes.folder, recovery = try folder()
            UnsavedNotes.keep(in: recovery)
            defer { UnsavedNotes.keep(in: previous) }
            let other = Data(c.remote.utf8), local = Data(c.draft.utf8), new = Data("Next".utf8)
            try FileOperations.replace(c.first, with: new)
            let restore = try kbDeny(c.first.deletingLastPathComponent())
            defer { restore() }
            try await kbHold(c, bytes: new) {}
            try await c.idle()
            c.state(c.draft, saved: c.base, conflict: "Next")
            try c.files(new)
            try kbRecovery(recovery, [other, local])
            c.workspace.resolveConflict(answer)
            try await c.idle()
            // The primary itself cannot be replaced here. Keep answers stay pending.
            if answer == .takeOther { c.state("Next", saved: "Next") }
            else { c.state(c.draft, saved: c.base) }
            var expected = [other, local] + (answer == .keepBoth ? [new] : [])
            if answer == .takeOther {
                c.note.close()
                await NoteDocument.allWritten()
            } else {
                expected += try await kbCloseWithReport(c)
            }
            try c.files(new)
            try kbRecovery(recovery, expected)
        }
    }

    // A permanent recovery may duplicate an earlier safety copy. Count only the reported extra file.
    private func kbCloseWithReport(_ c: KBCase) async throws -> [Data] {
        let folder = UnsavedNotes.folder, previous = NoteDocument.onUnsaved
        let before = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
        var reports: [UnsavedNote] = []
        NoteDocument.onUnsaved = { reports.append($0) }
        defer {
            NoteDocument.onUnsaved = previous
            c.note.letGoOfUnsaved() // Don't strand teardown if both destinations unexpectedly refuse.
        }
        c.note.close()
        await c.note.saved()
        XCTAssertEqual(reports.count, 1)
        let report = try XCTUnwrap(reports.first)
        XCTAssertTrue(report.document === c.note)
        XCTAssertFalse(report.mayStillBeWritten)
        let copy = try XCTUnwrap(report.copy), draft = Data(c.draft.utf8)
        XCTAssertTrue(FileNode.samePath(copy.deletingLastPathComponent(), folder))
        XCTAssertEqual(Data(report.text.utf8), draft)
        XCTAssertEqual(try Data(contentsOf: copy), draft)
        return before.contains { FileNode.samePath($0, copy) } ? [] : [draft]
    }

    func testKB2RefusedPrimaryInsideUnsavedNotesReportsOnClose() async throws {
        let c = try await kbPlain(.overlap)
        let previous = UnsavedNotes.folder, delays = NoteDocument.retryDelays
        UnsavedNotes.keep(in: c.first.deletingLastPathComponent())
        NoteDocument.retryDelays = []
        defer {
            UnsavedNotes.keep(in: previous)
            NoteDocument.retryDelays = delays
        }
        let next = Data("Next".utf8), siblings = [Data(c.remote.utf8), Data(c.draft.utf8)]
        try FileOperations.replace(c.first, with: next)
        try await kbHold(c, bytes: next) {}
        await c.note.saved()
        c.state(c.draft, saved: c.base, conflict: "Next")
        try c.files(next, siblings)
        let restore = try kbReadOnly(c.first)
        defer { restore() }
        c.workspace.resolveConflict(.keepThis)
        await c.note.saved()
        c.state(c.draft, saved: c.base)
        XCTAssertGreaterThan(c.note.failedWrites, 0)
        let extra = try await kbCloseWithReport(c)
        try c.files(next, siblings + extra)
    }

    func testKB2RefusedFolderEmbeddedNavigationAndQuit() async throws {
        for quitting in [false, true] {
            let c = try await kbEmbedded()
            let previous = UnsavedNotes.folder, recovery = try folder()
            UnsavedNotes.keep(in: recovery)
            defer { UnsavedNotes.keep(in: previous) }
            let dir = c.first.deletingLastPathComponent()
            let new = Data(c.remote.replacingOccurrences(of: "changed elsewhere", with: "changed again").utf8)
            try FileOperations.replace(c.first, with: new)
            let restore = try kbDeny(dir)
            defer { restore() }
            try await kbHold(c, bytes: new) { await kbChoose(c, .keepBoth) }
            try await c.idle()
            let local = Data(try c.local.utf8)
            XCTAssertEqual(c.note.conflict?.bytes, new)
            let renderer = try XCTUnwrap(c.renderer)
            let revokes = renderer.revokes
            let second = dir.appendingPathComponent("Second.md")
            if quitting {
                do {
                    try await c.workspace.saveAllWithEmbeddedContent(quitting: true)
                    XCTFail("Quit retired a conflicted editor")
                } catch NotebookEmbeddedContentError.closed {}
                catch { XCTFail("Unexpected quit failure while choosing: \(error)") }
            } else {
                c.workspace.open(second)
                try await c.idle()
            }
            XCTAssertTrue(c.workspace.note === c.note)
            XCTAssertFalse(c.note.isClosed)
            XCTAssertEqual(renderer.revokes, revokes)
            renderer.pending = true
            XCTAssertTrue(c.workspace.editor.hasPendingEmbeddedContentInput)
            try c.files(new)
            try kbRecovery(recovery, [local, Data(c.remote.utf8)])
            c.workspace.resolveConflict(.takeOther)
            try await c.idle()
            XCTAssertFalse(renderer.pending)
            XCTAssertNil(c.note.conflict)
            if quitting {
                do { try await c.workspace.saveAllWithEmbeddedContent(quitting: true) }
                catch { XCTFail("Quit failed after answering: \(error)") }
            } else {
                c.workspace.open(second)
                try await c.idle()
                XCTAssertEqual(c.workspace.editor.text, "Second note")
            }
            await NoteDocument.allWritten()
            XCTAssertTrue(c.note.isClosed)
            try c.files(new)
            try kbRecovery(recovery, [local, Data(c.remote.utf8)])
        }
    }

    // ff269c72 ignores a read during failed protection. Base can overwrite the newer
    // version without asking. The first observable question after retry must be Latest.
    func testKB2RetryRechecksDiskBeforeOfferingIncoming() async throws {
        let c = try await kbPlain(.overlap)
        let recovery = try folder(), previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let remote = Data(c.remote.utf8), new = Data("Next".utf8), latest = Data("Latest".utf8)
        try FileOperations.replace(c.first, with: new)
        kbRefuse(c, remote)
        defer { c.note.gates.copy.withLock { $0 = nil } }
        let restore = try kbDeny(recovery)
        defer { restore() }
        try await kbHold(c, bytes: new) {}
        await c.note.saved()
        c.state(c.draft, saved: c.base, conflict: c.remote)
        try FileOperations.replace(c.first, with: latest)
        c.note.presentedItemDidChange()
        c.note.saveNow()
        await c.note.saved()
        try c.files(latest, [Data(c.draft.utf8)])
        c.note.gates.copy.withLock { $0 = nil }
        let offered = expectation(description: "only offer Latest")
        c.note.gates.protect = { _ in
            withObservationTracking { _ = c.note.conflict } onChange: {
                offered.fulfill()
            }
        }
        c.workspace.resolveConflict(.keepThis)
        await c.note.saved()
        await fulfillment(of: [offered], timeout: TestRun.patience)
        c.state(c.draft, saved: c.base, conflict: "Latest")
        try c.files(latest, [Data(c.draft.utf8), remote, new])
        try kbRecovery(recovery, [])
    }

    // ff269c72 can cancel the retry with a save. Base also lacks the outstanding list.
    func testKB2ClosedCopyRetrySurvivesReplacementAndSave() async throws {
        let c = try await kbPlain(.overlap)
        let previous = UnsavedNotes.folder, recovery = try folder()
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let restore = try kbDeny(recovery)
        defer { restore() }
        let retry = expectation(description: "closed copy retry retained")
        var resume: (() -> Void)?
        c.note.gates.retry = { action in resume = action; retry.fulfill() }
        defer { resume?() }
        let draft = Data(c.draft.utf8), remote = Data(c.remote.utf8), new = Data("Next".utf8)
        try FileOperations.replace(c.first, with: new)
        kbRefuse(c, draft)
        try await kbHold(c, bytes: new) {}
        await c.note.saved()
        c.state(c.draft, saved: c.base, conflict: c.remote)
        c.note.close()
        await fulfillment(of: [retry], timeout: TestRun.patience)
        c.note.gates.copy.withLock { $0 = nil }
        let latest = Data("Latest".utf8)
        try FileOperations.replace(c.first, with: latest)
        c.note.accommodatePresentedItemDeletion { error in XCTAssertNil(error) }
        c.note.saveNow()
        await c.note.saved()
        XCTAssertTrue(NoteDocument.isWriting)
        try c.files(latest, [remote])
        resume?()
        resume = nil
        await NoteDocument.allWritten()
        try c.files(latest, [draft, remote, new])
    }

    // New gap on ff269c72. Base had no interval with a hidden question and pending copies.
    func testKB2EmptyDraftQuitDuringProtectionDoesNotTrashNewVersion() async throws {
        let c = try await kbPlain(.overlap)
        let settings = NotebookSettings.shared, old = settings.deletesEmptyNotes
        settings.deletesEmptyNotes = true
        defer { settings.deletesEmptyNotes = old }
        let editor = c.workspace.editor
        editor.textView.insertText("", replacementRange: NSRange(location: 0, length: editor.storage.length))
        c.note.update(text: editor.text)
        XCTAssertTrue(c.note.isEmpty)
        let new = Data("Next".utf8)
        try FileOperations.replace(c.first, with: new)
        c.note.gates.protect = { _ in
            XCTAssertNil(c.note.conflict)
            XCTAssertTrue(c.note.hasChoice)
            c.workspace.saveAll(quitting: true)
        }
        try await kbHold(c, bytes: new) {}
        await NoteDocument.allWritten()
        XCTAssertTrue(c.note.isClosed)
        try c.files(new, [Data(), Data(c.remote.utf8)])
    }

    // ff269c72 reopens the question. c1bda0cd may write the draft without an independent other file.
    func testKB2KeepBothProceedsAfterSiblingRefusal() async throws {
        let c = try await kbPlain(.overlap)
        let recovery = try folder(), previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let remote = Data(c.remote.utf8)
        kbRefuse(c, remote)
        try await kbHold(c) { await kbChoose(c, .keepBoth) }
        try await c.idle()
        c.state(c.draft, saved: c.draft)
        try c.files(Data(c.draft.utf8))
        try kbRecovery(recovery, [remote])
    }

    // Neither earlier tree retains a read delivered after the unanswered close was queued.
    func testKB2CloseWithIncomingStillHeldKeepsAllThreeVersions() async throws {
        let c = try await kbPlain(.overlap)
        let next = Data("Next".utf8), latest = Data("Latest".utf8)
        try FileOperations.replace(c.first, with: next)
        try await kbHold(c, bytes: next) {
            c.note.close()
            try FileOperations.replace(c.first, with: latest)
        }
        await NoteDocument.allWritten()
        try c.files(latest, [Data(c.draft.utf8), Data(c.remote.utf8), next])
    }

    // Both older trees can drop the new incoming version once the decision is already closed.
    func testKB2CloseBeforeNewReadDeliveryKeepsDecidedDraft() async throws {
        let c = try await kbPlain(.overlap)
        let next = Data("Next".utf8)
        try FileOperations.replace(c.first, with: next)
        let latest = Data("Latest".utf8)
        try await kbHold(c, bytes: next) {
            await kbChoose(c, .keepThis)
            c.note.close()
            try FileOperations.replace(c.first, with: latest)
        }
        await NoteDocument.allWritten()
        try c.files(latest, [Data(c.draft.utf8), Data(c.remote.utf8), next])
    }

    func testKB2RepeatDistinctVersionsAndResignReuseVerifiedCopies() async throws {
        let c = try await kbPlain(.overlap)
        let recovery = try folder(), previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let r = Data(c.remote.utf8), next = Data("Next".utf8), draft = Data(c.draft.utf8)
        for bytes in [next, r, next] {
            try FileOperations.replace(c.first, with: bytes)
            try await kbHold(c, bytes: bytes) {}
            await c.note.saved()
            XCTAssertEqual(c.note.conflict?.bytes, bytes)
            NoteDocument.keepConflictedDrafts()
            await c.note.saved()
            try kbRecovery(recovery, [draft])
        }
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        try c.files(draft, [r, next, draft])
        try kbRecovery(recovery, [])
    }

    // Pause the first sibling after the coordinated read has released the original.
    private func kbCloseRecheck(replacing: Bool) async throws {
        let c = try await kbPlain(.overlap)
        let r = Data(c.remote.utf8), draft = Data(c.draft.utf8)
        let n = Data("Next".utf8), m = Data("Latest".utf8)
        if replacing { try FileOperations.replace(c.first, with: n) }
        let copying = expectation(description: "close read completed")
        let release = DispatchSemaphore(value: 0), gates = c.note.gates
        gates.copy.withLock { action in
            action = { [weak gates] _ in
                gates?.copy.withLock { $0 = nil }
                copying.fulfill()
                if release.wait(timeout: .now() + TestRun.patience) == .timedOut { XCTFail("Copy gate timed out") }
                return false
            }
        }
        c.note.close()
        await fulfillment(of: [copying], timeout: TestRun.patience)
        do {
            defer { release.signal() }
            if replacing { try FileOperations.replace(c.first, with: m) }
            c.note.presentedItemDidChange()
        }
        await NoteDocument.allWritten()
        try c.files(replacing ? m : r, replacing ? [draft, r, n] : [draft])
    }

    func testKB2CloseRecheckKeepsFirstRead() async throws { try await kbCloseRecheck(replacing: true) }
    func testKB2CloseRecheckStableOriginal() async throws { try await kbCloseRecheck(replacing: false) }

    // MARK: The question in a real window

    /// AppKit ends the process when a sheet comes up where nobody is logged in, as over SSH.
    private func kbNeedsScreen() throws {
        try XCTSkipIf(CGSessionCopyCurrentDictionary() == nil, "no one is logged in to show a sheet to")
    }

    private func kbQuestionWindow(_ workspace: Workspace) throws -> NSWindow {
        try kbNeedsScreen()
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 800, height: 600),
                              styleMask: [.titled, .closable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = NSHostingView(rootView: Color.clear.modifier(ConflictAlert(workspace: workspace)))
        nativeWindows.append(window)
        window.orderFront(nil)
        return window
    }

    private func kbPress(_ title: String, in sheet: NSWindow) throws {
        func buttons(_ view: NSView) -> [NSButton] { [view as? NSButton].compactMap { $0 } + view.subviews.flatMap(buttons) }
        let button = try XCTUnwrap(sheet.contentView.map(buttons)?.first { $0.title == title }, "no \(title) in the question")
        button.performClick(nil)
    }

    /// The file changes three times, each time just as the question about the change before is answered.
    private func kbAnswerWhileChanging(_ title: String, in window: NSWindow, note: NoteDocument, first: URL, typed: String, remote: String) async throws {
        try await until { window.attachedSheet != nil }
        var sheet = try XCTUnwrap(window.attachedSheet)
        var texts = [typed, remote]
        for number in 1...3 {
            let new = "Version \(number)\n\nOut"
            texts.append(new)
            try FileOperations.replace(first, with: Data(new.utf8))
            try kbPress(title, in: sheet)
            try await until { note.conflict?.bytes == Data(new.utf8) }
            try await until { window.attachedSheet.map { $0 !== sheet } ?? false }
            sheet = try XCTUnwrap(window.attachedSheet)
        }
        try kbPress(title, in: sheet)
        try await until { note.conflict == nil && window.attachedSheet == nil }
        await note.saved()
        // Once only.
        try await Task.sleep(for: .milliseconds(1500))
        XCTAssertNil(window.attachedSheet)
        XCTAssertNil(note.conflict)
        // The last one was given up on purpose: the note's history has it, not a file of its own.
        if title == "Keep This Version" {
            let last = texts.removeLast(), history = try XCTUnwrap(note.history)
            await history.written()
            var kept: [String] = []
            for version in await history.versions(of: first) { kept.append(await history.text(of: version) ?? "") }
            XCTAssertTrue(kept.contains(last), "not in the history: \(last)")
        }
        try kbInFiles(texts, beside: first)
    }

    private func kbInFiles(_ texts: [String], beside first: URL) throws {
        let files = try FileManager.default.contentsOfDirectory(at: first.deletingLastPathComponent(), includingPropertiesForKeys: nil)
            .map { try Data(contentsOf: $0) }
        for text in texts { XCTAssertTrue(files.contains(Data(text.utf8)), "in no file: \(text)") }
    }

    private func kbMainWindow(_ title: String) async throws {
        let c = try await kbPlain(.overlap)
        try await kbAnswerWhileChanging(title, in: kbQuestionWindow(c.workspace), note: c.note, first: c.first, typed: c.draft, remote: c.remote)
    }

    func testKB2ScreenAsksAgainAfterKeepBoth() async throws { try await kbMainWindow("Keep Both") }
    func testKB2ScreenAsksAgainAfterKeepThis() async throws { try await kbMainWindow("Keep This Version") }
    func testKB2ScreenAsksAgainAfterUseOther() async throws { try await kbMainWindow("Use the Other Version") }

    private func kbFileWindow(_ title: String) async throws {
        try kbNeedsScreen()
        let first = try folder().appendingPathComponent("First.md")
        try Data("Before\n\nEnd".utf8).write(to: first)
        FileWindows.shared.open(first)
        let controller = try XCTUnwrap(FileWindows.shared.windows.compactMap { $0.windowController as? FileWindowController }
            .first { FileNode.samePath($0.url, first) })
        windows.append(controller)
        let note = controller.noteDocument, editor = controller.editor
        editor.textView.insertText(" my words", replacementRange: NSRange(location: 6, length: 0))
        try FileOperations.replace(first, with: Data("Remote\n\nOut".utf8))
        note.presentedItemDidChange()
        await note.saved()
        try await kbAnswerWhileChanging(title, in: XCTUnwrap(controller.window), note: note, first: first,
                                        typed: "Before my words\n\nEnd", remote: "Remote\n\nOut")
    }

    func testKB2ScreenAsksAgainInAFileWindowAfterKeepBoth() async throws { try await kbFileWindow("Keep Both") }
    func testKB2ScreenAsksAgainInAFileWindowAfterKeepThis() async throws { try await kbFileWindow("Keep This Version") }
    func testKB2ScreenAsksAgainInAFileWindowAfterUseOther() async throws { try await kbFileWindow("Use the Other Version") }

    /// The next version can come before the screen has seen the last question go: it has to look like another one.
    func testKB2EveryVersionIsAQuestionOfItsOwn() async throws {
        let c = try await kbPlain(.overlap)
        for number in 1...3 {
            let revision = c.note.conflictRevision
            XCTAssertNotNil(c.workspace.conflictQuestion(at: revision))
            let new = "Version \(number)\n\nOut"
            try FileOperations.replace(c.first, with: Data(new.utf8))
            c.note.presentedItemDidChange()
            try await until { c.note.conflict?.bytes == Data(new.utf8) }
            XCTAssertNotEqual(c.note.conflictRevision, revision)
            XCTAssertNil(c.workspace.conflictQuestion(at: revision))
        }
    }

    // Model a presenter replacing the pending version before any button callback, as on iPad.
    func testKB2ScreenAsksAfterBrieflyClearingConflict() async throws {
        let c = try await kbPlain(.overlap)
        let window = try kbQuestionWindow(c.workspace)
        try await until { window.attachedSheet != nil }
        let old = try XCTUnwrap(window.attachedSheet)
        var next = try XCTUnwrap(c.note.conflict)
        next.otherText = "Version 5\n\nOut"
        next.bytes = Data(next.otherText.utf8)
        try next.bytes.write(to: c.first)
        c.note.conflict = nil
        try await Task.sleep(for: .milliseconds(8))
        c.note.conflict = next
        try await until { window.attachedSheet.map { $0 !== old } ?? false }
        try kbPress("Use the Other Version", in: XCTUnwrap(window.attachedSheet))
        try await until { window.attachedSheet == nil && !c.note.hasChoice }
        await c.note.saved()
        c.state(next.otherText, saved: next.otherText)
        try c.files(next.bytes)
    }

    /// Embedded content takes its time before the answer is done: the same question doesn't come back meanwhile.
    func testKB2ScreenWaitsForAnAnswerUnderway() async throws {
        let c = try await kbEmbedded()
        let window = try kbQuestionWindow(c.workspace)
        try await until { window.attachedSheet != nil }
        let renderer = try XCTUnwrap(c.renderer)
        renderer.suspend = true
        try kbPress("Keep Both", in: XCTUnwrap(window.attachedSheet))
        try await until { renderer.gate != nil && window.attachedSheet == nil }
        XCTAssertNotNil(c.note.conflict)
        try await Task.sleep(for: .milliseconds(1500))
        XCTAssertNil(window.attachedSheet, "asked again during the answer")
        renderer.release()
        try await until { c.note.conflict == nil && c.workspace.conflictAnswersUnderway == 0 }
        try await Task.sleep(for: .milliseconds(1500))
        XCTAssertNil(window.attachedSheet)
        await NoteDocument.allWritten()
        try kbInFiles([c.remote], beside: c.first)
    }

    /// The answer couldn't be given: the question comes back, to be answered again.
    func testKB2ScreenAsksAgainWhenAnAnswerFails() async throws {
        let c = try await kbEmbedded()
        let window = try kbQuestionWindow(c.workspace)
        try await until { window.attachedSheet != nil }
        let renderer = try XCTUnwrap(c.renderer), sheet = try XCTUnwrap(window.attachedSheet)
        renderer.fail = true
        try kbPress("Keep Both", in: sheet)
        try await until { !renderer.failures.isEmpty || c.workspace.conflictAnswersUnderway == 0 }
        XCTAssertNotNil(c.note.conflict)
        try await until { window.attachedSheet.map { $0 !== sheet } ?? false }
        renderer.fail = false
        try kbPress("Keep Both", in: XCTUnwrap(window.attachedSheet))
        try await until { c.note.conflict == nil && window.attachedSheet == nil }
        await NoteDocument.allWritten()
        try kbInFiles([c.remote], beside: c.first)
    }

    /// Another note is opened before the next question is up: it isn't asked over that note, whose own comes once.
    func testKB2ScreenAsksForTheNoteThatIsOpen() async throws {
        let c = try await kbPlain(.overlap)
        let window = try kbQuestionWindow(c.workspace)
        try await until { window.attachedSheet != nil }
        let new = "Version 1\n\nOut"
        try FileOperations.replace(c.first, with: Data(new.utf8))
        try kbPress("Keep Both", in: XCTUnwrap(window.attachedSheet))
        let second = c.first.deletingLastPathComponent().appendingPathComponent("Second.md")
        c.workspace.open(second)
        let note = try XCTUnwrap(c.workspace.note)
        XCTAssertTrue(FileNode.samePath(note.url, second))
        try await until { window.attachedSheet == nil }
        try await Task.sleep(for: .milliseconds(1500))
        XCTAssertNil(window.attachedSheet)
        await NoteDocument.allWritten()
        try kbInFiles([c.draft, c.remote, new], beside: c.first)
        let editor = c.workspace.editor
        editor.textView.insertText("Mine ", replacementRange: NSRange(location: 0, length: 0))
        let mine = editor.text
        try FileOperations.replace(second, with: Data("Theirs".utf8))
        note.presentedItemDidChange()
        await note.saved()
        try await until { window.attachedSheet != nil }
        try kbPress("Keep Both", in: XCTUnwrap(window.attachedSheet))
        try await until { note.conflict == nil && window.attachedSheet == nil }
        await note.saved()
        XCTAssertEqual(try String(contentsOf: second, encoding: .utf8), mine)
        try kbInFiles([c.draft, c.remote, new, "Theirs"], beside: c.first)
    }

    // Observe the same value as the alert. The dismissed presentation must go away before its replacement.
    private func kbWatchPublication(_ c: KBCase) -> Int {
        let revision = c.note.conflictRevision
        c.published = false
        withObservationTracking {
            XCTAssertNotNil(c.workspace.conflictQuestion(at: revision))
        } onChange: { MainActor.assumeIsolated { c.published = true } }
        return revision
    }

    private func kbCheckPublication(_ c: KBCase, after revision: Int) {
        XCTAssertTrue(c.published)
        XCTAssertNil(c.workspace.conflictQuestion(at: revision))
        XCTAssertEqual(c.workspace.conflictQuestion(at: c.note.conflictRevision)?.conflict.bytes, Data(c.remote.utf8))
    }

    func testKB2StaleAnswersRepublishCurrentQuestion() async throws {
        let c = try await kbPlain(.overlap), another = try await kbPlain(.overlap)
        let current = try XCTUnwrap(c.workspace.conflictQuestion)
        var stale = current.conflict
        stale.bytes.append(0)
        for question in [(c.note, stale), (another.note, current.conflict)] {
            let revision = kbWatchPublication(c)
            c.workspace.resolveConflict(.takeOther, for: question)
            kbCheckPublication(c, after: revision)
            c.state(c.draft, saved: c.base, conflict: c.remote)
            try c.files(Data(c.remote.utf8))
        }
        c.workspace.resolveConflict(.keepThis, for: try XCTUnwrap(c.workspace.conflictQuestion))
        try await c.idle()
        c.state(c.draft, saved: c.draft)
        try c.files(Data(c.draft.utf8))
    }

    #if os(macOS)
    // Both earlier trees reload over a fresh pending field. The order of mounts is deliberately unspecified.
    func testKB2OtherDrainsFirstRendererAgain() async throws { try await kbTwoRenderers(continuous: false) }
    func testKB2OtherDefersWhenInputKeepsArriving() async throws { try await kbTwoRenderers(continuous: true) }

    private func kbTwoRenderers(continuous: Bool) async throws {
        let doc = UUID(), dir = try folder(), first = dir.appendingPathComponent("First.md")
        let blocks = try ["A", "B"].map {
            try NotebookEmbeddedContent(documentID: doc, appID: "notebook", title: $0,
                fallbackSummary: "one", payload: Data(#"{"count":1}"#.utf8))
        }
        let source = try blocks.map { try NotebookEmbeddedContentFormat.source($0, syntax: .markdown) }
        let base = "Before\n\n" + source.joined(separator: "\n\n") + "\n\nAfter\n\n"
            + NotebookEmbeddedContentFormat.documentMetadata(doc, syntax: .markdown) + "\n"
        try Data(base.utf8).write(to: first)
        try Data("Second note".utf8).write(to: dir.appendingPathComponent("Second.md"))
        try Data("Third note".utf8).write(to: dir.appendingPathComponent("Third.md"))
        let w = Workspace(), a = PendingInput(), b = PendingInput()
        workspaces.append(w)
        renderers.append(contentsOf: [a, b])
        // Older hosts can flush a removed block. Never open a modal error in the test process.
        w.embeddedContentLifecycle.onFailure = { a.failures.append($0) }
        w.installEmbeddedContent(allowedAppIDs: ["notebook"], factory: { content, changed in
            try (content.reference.title == "A" ? a : b).make(content, changed: changed)
        })
        w.open(first)
        let editor = w.editor
        editor.updateEmbeddedContentViews()
        for block in blocks {
            let session = try XCTUnwrap(editor.embeddedContentBinding?.mounts[block.reference.instanceID]?.session)
            try editor.activateEmbeddedContent(session)
        }
        let c = try KBCase(w, first, base: base, remote: "Remote without blocks")
        let remote = Data(c.remote.utf8)
        c.note.conflict = .init(otherText: c.remote, bytes: remote, source: "Phone", date: nil)
        try FileOperations.replace(first, with: remote)
        let paused = expectation(description: "second renderer draining")
        var drained: PendingInput?, blocked: PendingInput?, starts = 0
        for input in [a, b] {
            input.onDrain = {
                guard c.note.conflict != nil else { return }
                starts += 1
                if starts % 2 == 1 { drained = input }
                else if starts == 2 {
                    blocked = input
                    input.suspend = true
                    paused.fulfill()
                } else if continuous { drained?.pending = true }
            }
        }
        defer { a.onDrain = nil; b.onDrain = nil; blocked?.release() }
        withObservationTracking { _ = c.note.conflict } onChange: {
            MainActor.assumeIsolated { c.staged = editor.text }
        }
        w.resolveConflict(.takeOther)
        await fulfillment(of: [paused], timeout: TestRun.patience)
        let revision = continuous ? kbWatchPublication(c) : nil
        let late = try XCTUnwrap(drained)
        late.pending = true
        blocked?.release()
        try await c.idle()
        try c.files(remote)
        if continuous {
            XCTAssertEqual(starts, 6)
            XCTAssertTrue(editor.hasPendingEmbeddedContentInput)
            XCTAssertEqual(a.revokes + b.revokes, 0)
            XCTAssertEqual(c.note.conflict?.bytes, remote)
            XCTAssertNil(c.staged)
            guard let revision, c.note.conflict != nil else { return XCTFail("Dismissed the pending question") }
            kbCheckPublication(c, after: revision)
            a.onDrain = nil
            b.onDrain = nil
            let question = try XCTUnwrap(w.conflictQuestion)
            w.resolveConflict(.keepThis, for: question)
            try await c.idle()
            XCTAssertFalse(editor.hasPendingEmbeddedContentInput)
            XCTAssertNil(c.note.conflict)
            XCTAssertNotEqual(editor.text, base)
            try c.files(Data(editor.text.utf8))
            c.state(editor.text, saved: editor.text)
        } else {
            XCTAssertEqual(starts, 4)
            XCTAssertFalse(late.pending)
            c.state(c.remote, saved: c.remote)
            let staged = try XCTUnwrap(c.staged)
            let index = late === a ? 0 : 1
            let scan = NotebookEmbeddedContentFormat.scan(staged)
            let id = try XCTUnwrap(scan.blocks.first { $0.content.reference.instanceID == blocks[index].reference.instanceID }?.content.operationID)
            let expected = try NotebookEmbeddedContentFormat.replacing(in: base, expected: blocks[index].reference,
                payload: late.nextPayload, fallbackSummary: "nine", operationID: id).text
            XCTAssertEqual(Data(staged.utf8), Data(expected.utf8))
            let history = try XCTUnwrap(c.note.history)
            await history.written()
            let versions = await history.versions(of: first)
            XCTAssertTrue(versions.contains { (try? Data(contentsOf: $0.url)) == Data(expected.utf8) })
        }
    }
    #endif
    #endif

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
    var onMake: (() -> Void)?
    var onDrain: (() -> Void)?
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
        onMake?()
        return NotebookEmbeddedContentPresentation(view: AnyView(Text(content.reference.title)), commitPendingChanges: { [self] in
            starts += 1; concurrentDrains += 1
            maximumConcurrentDrains = max(maximumConcurrentDrains, concurrentDrains)
            events.append("start")
            onDrain?()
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
