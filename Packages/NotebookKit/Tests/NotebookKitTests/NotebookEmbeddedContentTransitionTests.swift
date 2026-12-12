#if os(macOS)
import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

/// Uses the original editor, bound capability, Undo manager and coordinated writer.
/// Controlled renderer callbacks qualify the generic option, not Hanlin's mounted UI.
@MainActor
final class NotebookEmbeddedContentTransitionTests: XCTestCase {
    private enum FixtureError: Error { case missingOwner, rejectedInput, timeout }

    @MainActor
    private final class Input {
        let initial: NotebookEmbeddedContent
        let access: NotebookEmbeddedContentAccess
        var pending = false
        var nextPayload: Data?
        var nextOperation = UUID()
        var reject = false
        var suspend = false
        var cancelAfterStaging = false
        var gate: CheckedContinuation<Void, Never>?
        var starts = 0
        var revokes = 0
        var replacements: [Data] = []
        var commits: [NotebookEmbeddedContentCommit] = []

        init(_ content: NotebookEmbeddedContent, _ access: NotebookEmbeddedContentAccess) {
            initial = content
            self.access = access
        }

        func queue(_ payload: Data) {
            pending = true
            nextPayload = payload
            nextOperation = UUID()
        }

        func drain() async throws {
            starts += 1
            if suspend { await withCheckedContinuation { gate = $0 } }
            // An empty frontier may complete after retirement. The native request,
            // not a cooperative producer check, must reject that stale transition.
            if reject { throw FixtureError.rejectedInput }
            if let payload = nextPayload {
                let current = try access.readContent()
                switch access.stage(expected: current.reference, payload: payload,
                                    fallbackSummary: "Original staged input", operationID: nextOperation) {
                case .applied(_, let commit):
                    commits.append(commit)
                    nextPayload = nil
                case .notApplied(let error), .unresolved(let error):
                    throw error
                }
            }
            pending = false
            if cancelAfterStaging {
                // Cancel the actual transition task. The original native persistence
                // boundary must still preserve any applied effect and refuse the move.
                withUnsafeCurrentTask { $0?.cancel() }
            }
        }

        func presentation(_ behavior: NotebookEmbeddedContentPresentation.TransitionBehavior?)
            -> NotebookEmbeddedContentPresentation {
            let commit: @MainActor () async throws -> Void = { try await self.drain() }
            let replace: @MainActor (Data) throws -> Void = { payload in
                self.replacements.append(payload)
                self.pending = false
                self.nextPayload = nil
            }
            let revoke: @MainActor () -> Void = {
                self.revokes += 1
                self.pending = false
                self.nextPayload = nil
            }
            let hasPending: @MainActor () -> Bool = { self.pending }
            if let behavior {
                return NotebookEmbeddedContentPresentation(
                    view: AnyView(EmptyView()), commitPendingChanges: commit,
                    replaceDocument: replace, revoke: revoke,
                    transitionBehavior: behavior, hasPendingChanges: hasPending)
            }
            // Exercise source compatibility and the actual omitted-option default.
            return NotebookEmbeddedContentPresentation(
                view: AnyView(EmptyView()), commitPendingChanges: commit,
                replaceDocument: replace, revoke: revoke, hasPendingChanges: hasPending)
        }

        func release() {
            suspend = false
            let continuation = gate
            gate = nil
            continuation?.resume()
        }
    }

    @MainActor
    private final class Fixture {
        let harness: EditorHarness
        let note: NoteDocument
        let url: URL
        let original: String
        let contents: [NotebookEmbeddedContent]
        let behavior: NotebookEmbeddedContentPresentation.TransitionBehavior?
        var inputs: [Input] = []
        var sessions: [NotebookEmbeddedContentSession] = []
        var held = false
        var editor: EditorController { harness.editor }

        init(harness: EditorHarness, note: NoteDocument, url: URL, original: String,
             contents: [NotebookEmbeddedContent],
             behavior: NotebookEmbeddedContentPresentation.TransitionBehavior?) {
            self.harness = harness
            self.note = note
            self.url = url
            self.original = original
            self.contents = contents
            self.behavior = behavior
        }

        func session(_ index: Int = 0) throws -> NotebookEmbeddedContentSession {
            let session = try XCTUnwrap(editor.embeddedContentBinding?
                .mounts[contents[index].reference.instanceID]?.session)
            if !sessions.contains(where: { $0 === session }) { sessions.append(session) }
            return session
        }
    }

    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for fixture in fixtures {
            for input in fixture.inputs { input.release() }
            if fixture.held {
                fixture.note.endMove(to: nil)
                fixture.held = false
            }
        }
        // Join the actual session commands and the original native Undo coordinator
        // before disposing of any native note/window used by these fixtures.
        do {
            try await until {
                self.fixtures.allSatisfy { $0.sessions.allSatisfy { !$0.busy } }
                    && Workspace.shared.embeddedContentLifecycle.pending == 0
            }
        } catch {
            // until records the failure; still retire the owned native fixtures.
        }
        let failed = testRun.map { $0.totalFailureCount > 0 } ?? true
        for fixture in fixtures {
            if failed {
                let draft = XCTAttachment(data: Data(fixture.editor.text.utf8),
                                          uniformTypeIdentifier: "public.utf8-plain-text")
                draft.name = "Retained transition draft — \(fixture.url.lastPathComponent)"
                draft.lifetime = .keepAlways
                add(draft)
                if let bytes = try? Data(contentsOf: fixture.url) {
                    let saved = XCTAttachment(data: bytes, uniformTypeIdentifier: "public.data")
                    saved.name = "Retained exact native file — \(fixture.url.path)"
                    saved.lifetime = .keepAlways
                    add(saved)
                }
            }
            fixture.harness.onTextChange = nil
            fixture.editor.retireEmbeddedContent()
            fixture.note.close()
            fixture.harness.window.close()
        }
        await NoteDocument.allWritten()
        if !failed {
            for fixture in fixtures { try FileManager.default.removeItem(at: fixture.harness.folder) }
        }
        fixtures.removeAll()
    }

    private func makeFixture(count: Int = 1,
                             behavior: NotebookEmbeddedContentPresentation.TransitionBehavior? = .preserve)
        throws -> Fixture {
        let documentID = UUID()
        let contents = try (0..<count).map { index in
            try NotebookEmbeddedContent(documentID: documentID, appID: "notebook",
                title: "Instance \(index)", fallbackSummary: "Initial \(index)",
                payload: Data("{\"value\":\(index),\"unknown\":{\"עברית\":\"e\\u0301\"}}".utf8))
        }
        let source = "Before / לפני\n\n"
            + (try contents.map { try NotebookEmbeddedContentFormat.source($0, syntax: .markdown) })
                .joined(separator: "\n\nBetween\n\n")
            + "\n\nAfter / אחרי\n\n"
            + NotebookEmbeddedContentFormat.documentMetadata(documentID, syntax: .markdown) + "\n"
        let harness = EditorHarness(source)
        let url = harness.folder.appendingPathComponent("Presentation-transition.md")
        do {
            try source.write(to: url, atomically: true, encoding: .utf8)
        } catch {
            harness.window.close()
            try? FileManager.default.removeItem(at: harness.folder)
            throw error
        }
        let fixture = Fixture(harness: harness, note: NoteDocument(url: url), url: url,
                              original: source, contents: contents, behavior: behavior)
        fixtures.append(fixture)
        try configure(fixture)
        return fixture
    }

    private func configure(_ fixture: Fixture) throws {
        let factory = fixture.editor.makeBoundEmbeddedContentFactory { [weak fixture] content, access in
            guard let fixture else { throw FixtureError.missingOwner }
            let input = Input(content, access)
            fixture.inputs.append(input)
            return input.presentation(fixture.behavior)
        }
        try fixture.editor.configureEmbeddedContent(document: fixture.note, allowedAppIDs: ["notebook"],
                                                     factory: factory)
    }

    private func activate(_ fixture: Fixture, index: Int = 0)
        throws -> (NotebookEmbeddedContentSession, Input, NotebookEmbeddedContentPresentation, UUID) {
        let session = try fixture.session(index)
        try fixture.editor.activateEmbeddedContent(session)
        let input = try XCTUnwrap(fixture.inputs.last {
            $0.initial.reference.instanceID == fixture.contents[index].reference.instanceID
        })
        return (session, input, try XCTUnwrap(session.presentation), session.rendererGeneration)
    }

    private func until(_ condition: () -> Bool, file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(TestRun.patience))
        while !condition(), ContinuousClock.now < deadline { try await Task.sleep(for: .milliseconds(10)) }
        guard condition() else {
            XCTFail("The original transition did not reach its controlled native boundary", file: file, line: line)
            throw FixtureError.timeout
        }
    }

    private func move(_ session: NotebookEmbeddedContentSession, expanding: Bool) {
        if expanding { session.expand() } else { session.returnToNote() }
    }

    private func prepareRoute(_ session: NotebookEmbeddedContentSession, expanding: Bool) async throws {
        if !expanding {
            session.expand()
            try await until { !session.busy }
            XCTAssertTrue(session.fullScreen)
        }
    }

    private func assertClosed(_ input: Input, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertThrowsError(try input.access.requireCurrent(), file: file, line: line) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed, file: file, line: line)
        }
        let result = input.access.stage(expected: input.initial.reference, payload: Data("{}".utf8),
                                        fallbackSummary: "Retired input", operationID: UUID())
        guard case .notApplied(let error) = result else {
            return XCTFail("A retired native capability must refuse the edit", file: file, line: line)
        }
        XCTAssertEqual(error as? NotebookEmbeddedContentError, .closed, file: file, line: line)
    }

    private func savedContent(_ fixture: Fixture, index: Int = 0) throws -> NotebookEmbeddedContent {
        let saved = try String(contentsOf: fixture.url, encoding: .utf8)
        let scan = NotebookEmbeddedContentFormat.scan(saved)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(saved, fixture.note.savedText)
        return try XCTUnwrap(scan.blocks.first {
            $0.content.reference.instanceID == fixture.contents[index].reference.instanceID
        }?.content)
    }

    func testDefaultTransitionsStillRecreateAndRevokeOldAccess() async throws {
        let fixture = try makeFixture(behavior: nil)
        let (session, first, firstPresentation, firstGeneration) = try activate(fixture)
        session.expand()
        try await until { !session.busy }
        XCTAssertTrue(session.fullScreen)
        XCTAssertEqual(first.starts, 1)
        XCTAssertEqual(first.revokes, 1)
        XCTAssertFalse(session.presentation === firstPresentation)
        XCTAssertNotEqual(session.rendererGeneration, firstGeneration)
        XCTAssertEqual(fixture.inputs.count, 2)
        assertClosed(first)
        let expanded = try XCTUnwrap(fixture.inputs.last)
        let expandedPresentation = try XCTUnwrap(session.presentation)
        session.returnToNote()
        try await until { !session.busy }
        XCTAssertFalse(session.fullScreen)
        XCTAssertEqual(expanded.starts, 1)
        XCTAssertEqual(expanded.revokes, 1)
        XCTAssertFalse(session.presentation === expandedPresentation)
        XCTAssertEqual(fixture.inputs.count, 3)
        assertClosed(expanded)
        XCTAssertEqual(try savedContent(fixture), fixture.contents[0])
    }

    func testPreservedRoundTripKeepsOnePresentationAndPersistsBothInputFrontiers() async throws {
        let fixture = try makeFixture()
        let (session, input, presentation, generation) = try activate(fixture)
        let expandedPayload = Data(#"{"value":17,"text":"שלום","unknown":{"kept":true}}"#.utf8)
        input.queue(expandedPayload)
        let firstOperation = input.nextOperation
        session.expand()
        try await until { !session.busy }
        XCTAssertTrue(session.fullScreen)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(session.rendererGeneration, generation)
        XCTAssertEqual(fixture.inputs.count, 1)
        XCTAssertEqual(input.starts, 1)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertEqual(input.commits.map(\.operationID), [firstOperation])
        XCTAssertEqual(try savedContent(fixture).payload, expandedPayload)
        XCTAssertEqual(try input.access.readContent(), session.content)
        XCTAssertTrue(fixture.editor.embeddedContentBinding?.staged.isEmpty == true)

        let returnedPayload = Data(#"{"value":18,"text":"English / עברית","unknown":{"kept":true}}"#.utf8)
        input.queue(returnedPayload)
        let secondOperation = input.nextOperation
        session.returnToNote()
        try await until { !session.busy }
        XCTAssertFalse(session.fullScreen)
        XCTAssertNil(session.error)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(session.rendererGeneration, generation)
        XCTAssertEqual(fixture.inputs.count, 1, "Moving the same mounted owner never calls its factory again")
        XCTAssertEqual(input.starts, 2)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertEqual(input.commits.map(\.operationID), [firstOperation, secondOperation])
        XCTAssertEqual(try savedContent(fixture).payload, returnedPayload)
        XCTAssertEqual(try input.access.readContent(), session.content)
        XCTAssertEqual(fixture.editor.text, fixture.note.savedText)
        XCTAssertTrue(fixture.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testRejectedPreservedInputKeepsItsRouteAndCanRetry() async throws {
        for expanding in [true, false] {
            let fixture = try makeFixture()
            let (session, input, presentation, generation) = try activate(fixture)
            try await prepareRoute(session, expanding: expanding)
            let originalRoute = session.fullScreen
            let before = try Data(contentsOf: fixture.url)
            let payload = Data(#"{"value":21}"#.utf8)
            input.queue(payload)
            input.reject = true
            move(session, expanding: expanding)
            try await until { !session.busy }
            XCTAssertEqual(session.fullScreen, originalRoute)
            XCTAssertNotNil(session.error)
            XCTAssertTrue(session.presentation === presentation)
            XCTAssertEqual(session.rendererGeneration, generation)
            XCTAssertTrue(input.pending)
            XCTAssertEqual(input.revokes, 0)
            XCTAssertTrue(input.commits.isEmpty)
            XCTAssertEqual(try Data(contentsOf: fixture.url), before)

            input.reject = false
            move(session, expanding: expanding)
            try await until { !session.busy }
            XCTAssertEqual(session.fullScreen, expanding)
            XCTAssertNil(session.error)
            XCTAssertTrue(session.presentation === presentation)
            XCTAssertEqual(session.rendererGeneration, generation)
            XCTAssertEqual(input.revokes, 0)
            XCTAssertEqual(fixture.inputs.count, 1)
            XCTAssertEqual(input.commits.count, 1)
            XCTAssertEqual(try savedContent(fixture).payload, payload)
        }
    }

    func testHeldNativeWriteKeepsPreservedPresentationUntilDurableRetry() async throws {
        for expanding in [true, false] {
            let fixture = try makeFixture()
            let (session, input, presentation, generation) = try activate(fixture)
            try await prepareRoute(session, expanding: expanding)
            let originalRoute = session.fullScreen
            let before = try Data(contentsOf: fixture.url)
            let payload = Data(#"{"value":31}"#.utf8)
            input.queue(payload)
            fixture.note.beginMove()
            fixture.held = true
            move(session, expanding: expanding)
            try await until { !session.busy }
            XCTAssertEqual(session.fullScreen, originalRoute)
            XCTAssertNotNil(session.error)
            XCTAssertTrue(session.presentation === presentation)
            XCTAssertEqual(session.rendererGeneration, generation)
            XCTAssertEqual(input.revokes, 0)
            XCTAssertEqual(session.content.payload, payload)
            XCTAssertEqual(input.commits.count, 1)
            let staged = try XCTUnwrap(fixture.editor.embeddedContentBinding?
                .staged[session.content.reference.instanceID])
            XCTAssertEqual(staged, input.commits[0])
            XCTAssertEqual(try Data(contentsOf: fixture.url), before)

            fixture.note.endMove(to: nil)
            fixture.held = false
            move(session, expanding: expanding)
            try await until { !session.busy }
            XCTAssertEqual(session.fullScreen, expanding)
            XCTAssertNil(session.error)
            XCTAssertTrue(session.presentation === presentation)
            XCTAssertEqual(session.rendererGeneration, generation)
            XCTAssertEqual(input.revokes, 0)
            XCTAssertEqual(input.commits, [staged], "Retry persists the existing native effect, not another edit")
            XCTAssertTrue(fixture.editor.embeddedContentBinding?.staged.isEmpty == true)
            XCTAssertEqual(try savedContent(fixture).payload, payload)
        }
    }

    func testPreservedCommandsCannotMoveAReplacementInstalledBeforeTheirTask() async throws {
        for expanding in [true, false] {
            let fixture = try makeFixture()
            let (session, oldInput, _, _) = try activate(fixture)
            try await prepareRoute(session, expanding: expanding)
            let route = session.fullScreen, starts = oldInput.starts
            let originalDisk = try Data(contentsOf: fixture.url)
            move(session, expanding: expanding)
            XCTAssertTrue(session.busy)
            // No await: replace the actual owner after capture but before task entry.
            let replacement = try NotebookEmbeddedContentFormat.replacing(in: fixture.editor.text,
                expected: session.content.reference, payload: Data(#"{"value":41}"#.utf8),
                fallbackSummary: "New authoritative owner", operationID: UUID())
            XCTAssertTrue(fixture.editor.restore(text: replacement.text, actionName: "Replace before move"))
            fixture.editor.updateEmbeddedContentViews()
            let newInput = try XCTUnwrap(fixture.inputs.last)
            let newPresentation = try XCTUnwrap(session.presentation)
            let newGeneration = session.rendererGeneration
            session.error = "Status belonging to the replacement"
            try await until { !session.busy }
            XCTAssertTrue(newInput !== oldInput)
            XCTAssertTrue(session.presentation === newPresentation)
            XCTAssertEqual(session.rendererGeneration, newGeneration)
            XCTAssertEqual(session.fullScreen, route)
            XCTAssertEqual(session.error, "Status belonging to the replacement")
            XCTAssertEqual(oldInput.starts, starts)
            XCTAssertEqual(newInput.starts, 0)
            XCTAssertEqual(oldInput.revokes, 1)
            XCTAssertEqual(newInput.revokes, 0)
            assertClosed(oldInput)
            XCTAssertEqual(fixture.editor.text, replacement.text)
            XCTAssertEqual(try Data(contentsOf: fixture.url), originalDisk)
        }
    }

    func testSuspendedPreservedCommandsCannotMoveAuthoritativeReplacement() async throws {
        for expanding in [true, false] {
            let fixture = try makeFixture()
            let (session, oldInput, _, _) = try activate(fixture)
            try await prepareRoute(session, expanding: expanding)
            let route = session.fullScreen
            oldInput.suspend = true
            move(session, expanding: expanding)
            try await until { oldInput.gate != nil }
            let replacement = try NotebookEmbeddedContentFormat.replacing(in: fixture.editor.text,
                expected: session.content.reference, payload: Data(#"{"value":51}"#.utf8),
                fallbackSummary: "Replacement during input", operationID: UUID())
            XCTAssertTrue(fixture.editor.restore(text: replacement.text, actionName: "Replace suspended move"))
            fixture.editor.updateEmbeddedContentViews()
            let newInput = try XCTUnwrap(fixture.inputs.last)
            let presentation = try XCTUnwrap(session.presentation)
            let generation = session.rendererGeneration
            session.error = "Replacement keeps its status"
            oldInput.release()
            try await until { !session.busy }
            XCTAssertTrue(session.presentation === presentation)
            XCTAssertEqual(session.rendererGeneration, generation)
            XCTAssertEqual(session.fullScreen, route)
            XCTAssertEqual(session.error, "Replacement keeps its status")
            XCTAssertEqual(oldInput.revokes, 1)
            XCTAssertEqual(newInput.revokes, 0)
            XCTAssertEqual(newInput.starts, 0)
            assertClosed(oldInput)
            XCTAssertEqual(fixture.editor.text, replacement.text)
        }
    }

    func testCancelledPreservedTransitionRetainsAppliedDraftAndSameOwner() async throws {
        let fixture = try makeFixture()
        let (session, input, presentation, generation) = try activate(fixture)
        let payload = Data(#"{"value":61}"#.utf8)
        input.queue(payload)
        input.cancelAfterStaging = true
        session.expand()
        try await until { !session.busy }
        XCTAssertFalse(session.fullScreen)
        XCTAssertNotNil(session.error)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(session.rendererGeneration, generation)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertEqual(input.commits.count, 1)
        XCTAssertEqual(session.content.payload, payload)
        XCTAssertEqual(try input.access.readContent(), session.content)
        let staged = try XCTUnwrap(fixture.editor.embeddedContentBinding?
            .staged[session.content.reference.instanceID])
        XCTAssertEqual(staged, input.commits[0])
        // Cancellation is checked after the original saved() boundary. It must not
        // turn an applied/saved effect into a rollback or authorize route movement.
        XCTAssertEqual(try savedContent(fixture).payload, payload)

        input.cancelAfterStaging = false
        session.expand()
        try await until { !session.busy }
        XCTAssertTrue(session.fullScreen)
        XCTAssertNil(session.error)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(session.rendererGeneration, generation)
        XCTAssertEqual(input.commits, [staged])
        XCTAssertTrue(fixture.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testSuspendedPreservedCommandCannotMoveSameIdentityInANewBinding() async throws {
        let fixture = try makeFixture()
        let (oldSession, oldInput, _, _) = try activate(fixture)
        oldInput.suspend = true
        oldSession.expand()
        try await until { oldInput.gate != nil }
        fixture.editor.retireEmbeddedContent()
        try configure(fixture)
        let (newSession, newInput, newPresentation, newGeneration) = try activate(fixture)
        XCTAssertTrue(newSession !== oldSession)
        XCTAssertEqual(newSession.content.reference, oldSession.content.reference)
        newSession.error = "New binding owns its status"
        oldInput.release()
        try await until { !oldSession.busy }
        XCTAssertFalse(newSession.fullScreen)
        XCTAssertTrue(newSession.presentation === newPresentation)
        XCTAssertEqual(newSession.rendererGeneration, newGeneration)
        XCTAssertEqual(newSession.error, "New binding owns its status")
        XCTAssertEqual(newInput.starts, 0)
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(oldInput.revokes, 1)
        assertClosed(oldInput)
        try newInput.access.requireCurrent()
    }

    func testNativeUndoRedoAndCloseStillRevokePreservedAccess() async throws {
        let fixture = try makeFixture()
        let (originalSession, originalInput, _, _) = try activate(fixture)
        let payload = Data(#"{"value":71}"#.utf8)
        originalInput.queue(payload)
        originalSession.expand()
        try await until { !originalSession.busy }
        let manager = try XCTUnwrap(fixture.editor.textView.undoManager)
        XCTAssertTrue(manager.canUndo)

        fixture.editor.textView.undo(nil)
        try await until { Workspace.shared.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(fixture.editor.text, fixture.original)
        XCTAssertTrue(fixture.editor.textView.undoManager === manager)
        XCTAssertTrue(manager.canRedo)
        XCTAssertEqual(originalInput.revokes, 1)
        assertClosed(originalInput)
        let (afterUndo, undoInput, _, _) = try activate(fixture)
        XCTAssertTrue(afterUndo !== originalSession)
        XCTAssertFalse(afterUndo.fullScreen)
        XCTAssertEqual(try undoInput.access.readContent(), fixture.contents[0])

        fixture.editor.textView.redo(nil)
        try await until { Workspace.shared.embeddedContentLifecycle.pending == 0 }
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(fixture.editor.text).blocks.first?.content.payload, payload)
        XCTAssertTrue(manager.canUndo)
        XCTAssertEqual(undoInput.revokes, 1)
        assertClosed(undoInput)
        let (afterRedo, redoInput, _, redoGeneration) = try activate(fixture)
        XCTAssertTrue(afterRedo !== afterUndo)
        XCTAssertEqual(try redoInput.access.readContent().payload, payload)
        afterRedo.expand()
        try await until { !afterRedo.busy }
        XCTAssertTrue(afterRedo.fullScreen)
        afterRedo.close()
        try await until { !afterRedo.busy }
        XCTAssertFalse(afterRedo.active)
        XCTAssertFalse(afterRedo.fullScreen)
        XCTAssertEqual(redoInput.revokes, 1)
        assertClosed(redoInput)
        XCTAssertEqual(try savedContent(fixture).payload, payload)
        let (_, reopened, _, reopenedGeneration) = try activate(fixture)
        XCTAssertTrue(reopened !== redoInput)
        XCTAssertNotEqual(reopenedGeneration, redoGeneration)
        XCTAssertEqual(try reopened.access.readContent().payload, payload)
    }

    func testPreservedRouteIsScopedToActualWindowAndInstance() async throws {
        let first = try makeFixture(count: 2)
        let second = Fixture(harness: EditorHarness(first.original), note: first.note, url: first.url,
                             original: first.original, contents: first.contents, behavior: .preserve)
        fixtures.append(second)
        try configure(second)
        let (firstSession, firstInput, firstPresentation, firstGeneration) = try activate(first)
        let (otherSession, otherInput, otherPresentation, otherGeneration) = try activate(first, index: 1)
        let (secondSession, secondInput, secondPresentation, secondGeneration) = try activate(second)
        XCTAssertTrue(first.note === second.note)
        XCTAssertEqual(firstSession.content.reference, secondSession.content.reference)
        XCTAssertTrue(firstSession !== secondSession)
        firstSession.expand()
        try await until { !firstSession.busy }
        XCTAssertTrue(firstSession.fullScreen)
        XCTAssertTrue(firstSession.presentation === firstPresentation)
        XCTAssertEqual(firstSession.rendererGeneration, firstGeneration)
        XCTAssertFalse(otherSession.fullScreen)
        XCTAssertTrue(otherSession.presentation === otherPresentation)
        XCTAssertEqual(otherSession.rendererGeneration, otherGeneration)
        XCTAssertFalse(secondSession.fullScreen)
        XCTAssertTrue(secondSession.presentation === secondPresentation)
        XCTAssertEqual(secondSession.rendererGeneration, secondGeneration)
        XCTAssertEqual(firstInput.starts, 1)
        XCTAssertEqual(otherInput.starts, 1, "The original flush still drains every active instance in this editor")
        XCTAssertEqual(secondInput.starts, 0, "A different actual window is not this transition's renderer owner")
        XCTAssertEqual(first.inputs.count, 2)
        XCTAssertEqual(second.inputs.count, 1)

        let secondPayload = Data(#"{"window":"second"}"#.utf8)
        let effect = secondInput.access.stage(expected: secondSession.content.reference,
            payload: secondPayload, fallbackSummary: "Second window draft", operationID: UUID())
        guard case .applied(let secondContent, _) = effect else {
            return XCTFail("The second window's real native capability must retain its own draft authority")
        }
        XCTAssertEqual(secondSession.content, secondContent)
        XCTAssertEqual(first.editor.text, first.original)
        XCTAssertEqual(otherSession.content, first.contents[1])
        firstSession.returnToNote()
        try await until { !firstSession.busy }
        XCTAssertFalse(firstSession.fullScreen)
        XCTAssertTrue(firstSession.presentation === firstPresentation)
        XCTAssertEqual(firstSession.rendererGeneration, firstGeneration)
        XCTAssertEqual(secondSession.content, secondContent)
        XCTAssertEqual(secondInput.starts, 0)
        first.editor.retireEmbeddedContent()
        assertClosed(firstInput)
        assertClosed(otherInput)
        XCTAssertEqual(try secondInput.access.readContent(), secondContent)
        XCTAssertTrue(secondSession.presentation === secondPresentation)
        XCTAssertEqual(secondInput.revokes, 0)
    }
}
#endif
