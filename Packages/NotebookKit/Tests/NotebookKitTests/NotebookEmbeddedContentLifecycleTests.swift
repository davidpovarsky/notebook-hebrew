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

    private func kbPlain() async throws -> KBCase {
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
        let incoming = "Remote\n\nOut"
        let c = try KBCase(workspace, first, base: base, remote: incoming)
        c.state(base, saved: base)
        try c.files(Data(base.utf8))
        editor.textView.insertText(" unsaved", replacementRange: NSRange(location: editor.storage.length, length: 0))
        c.draft = base + " unsaved"
        try FileOperations.replace(first, with: Data(incoming.utf8))
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_700_000_000)],
                                              ofItemAtPath: first.path)
        note.presentedItemDidChange()
        await note.saved()
        c.state(c.draft, saved: base, conflict: incoming)
        return c
    }

    private func kbEmbedded() async throws -> KBCase {
        let (workspace, renderer, first, _, _, base) = try setup()
        let remote = base.replacingOccurrences(of: "Before\n", with: "Before changed elsewhere\n")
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
    private func kbHold(_ c: KBCase, bytes: Data? = nil,
                        whileHeld: @MainActor () async throws -> Void) async throws {
        let ready = expectation(description: "read completion parked")
        var release: (() -> Void)?
        c.note.kbReadReady = { disk, resume in
            release = resume
            XCTAssertEqual(Data(disk.utf8), bytes ?? Data(c.remote.utf8))
            ready.fulfill()
        }
        defer {
            c.note.kbReadReady = nil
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

    func testKB2RetryOnlyMissingSafetyCopy() async throws {
        for failLocal in [true, false] {
            let c = try await kbPlain()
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

    func testKB2FailedLocalAfterOtherRetainsBothDrafts() async throws {
        let c = try await kbPlain()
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
        let c = try await kbPlain()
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

    func testKB2CloseOpenEmbedded() async throws {
        let c = try await kbEmbedded()
        let next = c.first.deletingLastPathComponent().appendingPathComponent("Second.md")
        try await kbHold(c) { c.workspace.open(next) }
        try await c.idle()
        XCTAssertFalse(c.note.isClosed)
        XCTAssertTrue(c.workspace.note === c.note)
        XCTAssertEqual(c.renderer?.revokes, 0)
        let local = try c.local
        c.state(local, saved: c.base, conflict: c.remote)
        try c.files(Data(c.remote.utf8))
        c.workspace.resolveConflict(.keepBoth)
        try await c.idle()
        c.state(local, saved: local)
        try c.files(Data(local.utf8), [Data(c.remote.utf8)])
    }

    func testKB2RealFolderRefusal() async throws {
        for answer in [NoteDocument.Resolution.keepBoth, .keepThis] {
            for newer in [false, true] {
                let c = try await kbPlain()
                let before = Data((newer ? "Newer" : c.remote).utf8)
                if newer { try FileOperations.replace(c.first, with: before) }
                let previous = UnsavedNotes.folder
                UnsavedNotes.keep(in: c.first.appendingPathComponent("unavailable"))
                defer { UnsavedNotes.keep(in: previous) }
                var restore: (() -> Void)?
                defer { restore?() }
                try await kbHold(c, bytes: before) {
                    restore = try kbDeny(c.first.deletingLastPathComponent())
                    await kbChoose(c, answer)
                }
                try await c.idle()
                try c.files(before)
                c.state(c.draft, saved: c.base, conflict: c.remote)
            }
        }
    }

    private func kbUntouched() async throws -> KBCase {
        let dir = try folder(), first = dir.appendingPathComponent("First.md"), w = Workspace()
        workspaces.append(w)
        try Data("Saved".utf8).write(to: first)
        try Data("Second note".utf8).write(to: dir.appendingPathComponent("Second.md"))
        try Data("Third note".utf8).write(to: dir.appendingPathComponent("Third.md"))
        w.open(first)
        let c = try KBCase(w, first, base: "Saved", remote: "Other")
        await c.note.history?.written()
        c.note.conflict = .init(otherText: c.remote, source: "Phone", date: nil)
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

    func testKB2ClosePreservesFailedDisplacedRemote() async throws {
        let previous = UnsavedNotes.folder, recovery = try folder()
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let c = try await kbPlain()
        let new = Data("Next".utf8), remote = Data(c.remote.utf8)
        try FileOperations.replace(c.first, with: new)
        // An unconsumed gate shows that even the copy attempt is missing.
        kbRefuse(c, remote, once: true)
        try await kbHold(c, bytes: new) {}
        await c.note.saved()
        XCTAssertTrue(c.note.gates.copy.withLock { $0 == nil })
        c.note.close()
        await NoteDocument.allWritten()
        try c.files(new, [Data(c.draft.utf8)])
        try kbRecovery(recovery, [remote])
    }

    // Permanent sibling refusal traps ff269c72 on R. Base has no protection loop, but lacks
    // these durable versions. All three answers must reach the actual decision about N.
    func testKB2RefusedFolderAllAnswersAndClose() async throws {
        for answer in [NoteDocument.Resolution.keepThis, .keepBoth, .takeOther] {
            let c = try await kbPlain()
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
            // The primary itself cannot be replaced here. Keep answers reopen the current question.
            if answer == .takeOther { c.state("Next", saved: "Next") }
            else { c.state(c.draft, saved: c.base, conflict: "Next") }
            c.note.close()
            await NoteDocument.allWritten()
            try c.files(new)
            try kbRecovery(recovery, [other, local] + (answer == .keepBoth ? [new] : []))
        }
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
            XCTAssertEqual(c.note.conflict.map { Data($0.otherText.utf8) }, new)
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

    // ff269c72 can cancel the retry with a save. Base also lacks the outstanding list.
    func testKB2ClosedCopyRetrySurvivesReplacementAndSave() async throws {
        let c = try await kbPlain()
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

    // ff269c72 reopens the question. c1bda0cd may write the draft without an independent other file.
    func testKB2KeepBothProceedsAfterSiblingRefusal() async throws {
        let c = try await kbPlain()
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
        let c = try await kbPlain()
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
        let c = try await kbPlain()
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
        let c = try await kbPlain()
        let recovery = try folder(), previous = UnsavedNotes.folder
        UnsavedNotes.keep(in: recovery)
        defer { UnsavedNotes.keep(in: previous) }
        let r = Data(c.remote.utf8), next = Data("Next".utf8), draft = Data(c.draft.utf8)
        for bytes in [next, r, next] {
            try FileOperations.replace(c.first, with: bytes)
            try await kbHold(c, bytes: bytes) {}
            await c.note.saved()
            XCTAssertEqual(c.note.conflict.map { Data($0.otherText.utf8) }, bytes)
            c.workspace.saveAll() // The entire Mac resign path on c1bda0cd.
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
        let c = try await kbPlain()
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

    private func kbWatchPublication(_ c: KBCase) {
        c.published = false
        withObservationTracking { _ = c.note.conflict } onChange: {
            MainActor.assumeIsolated { c.published = true }
        }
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
        c.note.conflict = .init(otherText: c.remote, source: "Phone", date: nil)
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
        if continuous { kbWatchPublication(c) }
        let late = try XCTUnwrap(drained)
        late.pending = true
        blocked?.release()
        try await c.idle()
        try c.files(remote)
        if continuous {
            XCTAssertEqual(starts, 6)
            XCTAssertTrue(editor.hasPendingEmbeddedContentInput)
            XCTAssertEqual(a.revokes + b.revokes, 0)
            XCTAssertEqual(c.note.conflict.map { Data($0.otherText.utf8) }, remote)
            XCTAssertNil(c.staged)
            guard c.note.conflict != nil else { return XCTFail("Dismissed the pending question") }
            XCTAssertTrue(c.published, "No question was republished")
            a.onDrain = nil
            b.onDrain = nil
            w.resolveConflict(.keepThis)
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
        NotebookEmbeddedContentPresentation(view: AnyView(Text(content.reference.title)), commitPendingChanges: { [self] in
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
