#if os(macOS)
import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

/// Exercises Notebook's original editor and coordinated writer with controlled
/// renderer callbacks. These cases do not qualify the original Hanlin UI.
@MainActor
final class NotebookEmbeddedContentCloseTests: XCTestCase {
    private enum FixtureError: Error { case rejectedInput, timeout }
    @MainActor
    private struct Fixture {
        let harness: EditorHarness
        let note: NoteDocument
        let url: URL
        let contents: [NotebookEmbeddedContent]
        var editor: EditorController { harness.editor }
        func session(_ index: Int = 0) throws -> NotebookEmbeddedContentSession {
            let session = editor.embeddedContentBinding?.mounts[contents[index].reference.instanceID]?.session
            return try XCTUnwrap(session)
        }
    }

    @MainActor
    private final class Input {
        let content: NotebookEmbeddedContent
        let changed: NotebookEmbeddedContentChangeHandler
        var pending = false
        var fail = false
        var suspend = false
        var nextPayload: Data?
        var gate: CheckedContinuation<Void, Never>?
        var starts = 0
        var revokes = 0
        var onRevoke: (() -> Void)?

        init(_ content: NotebookEmbeddedContent, _ changed: @escaping NotebookEmbeddedContentChangeHandler) {
            self.content = content
            self.changed = changed
        }

        var presentation: NotebookEmbeddedContentPresentation {
            NotebookEmbeddedContentPresentation(
                view: AnyView(EmptyView()),
                commitPendingChanges: {
                    self.starts += 1
                    if self.suspend {
                        await withCheckedContinuation { self.gate = $0 }
                    }
                    if self.fail { throw FixtureError.rejectedInput }
                    if let payload = self.nextPayload {
                        try self.changed(payload, "Saved draft")
                        self.nextPayload = nil
                    }
                    self.pending = false
                },
                replaceDocument: { _ in },
                revoke: { self.revokes += 1; self.onRevoke?() },
                hasPendingChanges: { self.pending })
        }

        func release() {
            suspend = false
            let previous = gate
            gate = nil
            previous?.resume()
        }
    }

    private var fixtures: [Fixture] = []
    private var inputs: [Input] = []
    private var operations: [Task<Void, Error>] = []

    override func tearDown() async throws {
        for input in inputs { input.release() }
        for operation in operations { operation.cancel(); _ = await operation.result }
        let failed = testRun.map { $0.totalFailureCount > 0 } ?? true
        for fixture in fixtures {
            if failed {
                let draft = XCTAttachment(data: Data(fixture.editor.text.utf8), uniformTypeIdentifier: "public.utf8-plain-text")
                draft.name = "Retained original editor draft — \(fixture.url.lastPathComponent)"
                draft.lifetime = .keepAlways
                add(draft)
                if let bytes = try? Data(contentsOf: fixture.url) {
                    let saved = XCTAttachment(data: bytes, uniformTypeIdentifier: "public.data")
                    saved.name = "Retained exact native file — \(fixture.url.path)"
                    saved.lifetime = .keepAlways
                    add(saved)
                }
            }
            fixture.editor.retireEmbeddedContent()
            fixture.note.close()
            fixture.harness.window.close()
        }
        await NoteDocument.allWritten()
        if !failed {
            for fixture in fixtures { try FileManager.default.removeItem(at: fixture.harness.folder) }
        }
        operations.removeAll()
        inputs.removeAll()
        fixtures.removeAll()
    }

    private func makeFixture(count: Int = 1) throws -> Fixture {
        let documentID = UUID()
        let contents = try (0..<count).map { index in
            try NotebookEmbeddedContent(documentID: documentID, appID: "notebook",
                title: "Instance \(index)", fallbackSummary: "Initial \(index)",
                payload: Data("{\"value\":\(index)}".utf8))
        }
        let blocks = try contents.map { try NotebookEmbeddedContentFormat.source($0, syntax: .markdown) }
        let source = "Before / לפני\n\n" + blocks.joined(separator: "\n\n")
            + "\n\nAfter / אחרי\n\n" + NotebookEmbeddedContentFormat.documentMetadata(documentID, syntax: .markdown) + "\n"
        let harness = EditorHarness(source)
        let url = harness.folder.appendingPathComponent("Close-instance.md")
        try source.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        let fixture = Fixture(harness: harness, note: note, url: url, contents: contents)
        fixtures.append(fixture)
        try configure(fixture)
        return fixture
    }

    private func configure(_ fixture: Fixture) throws {
        try fixture.editor.configureEmbeddedContent(document: fixture.note, allowedAppIDs: ["notebook"]) { content, changed in
            let input = Input(content, changed)
            self.inputs.append(input)
            return input.presentation
        }
    }

    private func until(_ condition: () -> Bool, file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(TestRun.patience))
        while !condition(), ContinuousClock.now < deadline { try await Task.sleep(for: .milliseconds(10)) }
        guard condition() else {
            XCTFail("The original close operation did not reach its controlled input frontier", file: file, line: line)
            throw FixtureError.timeout
        }
    }

    func testClosePreservesSavedInstanceAndReleasesCapacityForReopen() async throws {
        let fixture = try makeFixture(count: 5)
        let sessions = try (0..<5).map { try fixture.session($0) }
        for session in sessions.prefix(4) { try fixture.editor.activateEmbeddedContent(session) }
        XCTAssertThrowsError(try fixture.editor.activateEmbeddedContent(sessions[4])) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .rendererUnavailable)
        }
        let oldInput = try XCTUnwrap(inputs.first)
        let savedPayload = Data(#"{"value":42,"text":"שלום"}"#.utf8)
        oldInput.pending = true
        oldInput.nextPayload = savedPayload
        let binding = try XCTUnwrap(fixture.editor.embeddedContentBinding)

        try await fixture.editor.closeEmbeddedContent(sessions[0])

        XCTAssertTrue(fixture.editor.embeddedContentBinding === binding)
        XCTAssertFalse(sessions[0].active)
        XCTAssertNil(sessions[0].presentation)
        XCTAssertTrue(sessions[0].editor === fixture.editor)
        XCTAssertEqual(oldInput.revokes, 1)
        XCTAssertEqual(inputs.dropFirst().map(\.revokes), [0, 0, 0])
        XCTAssertTrue(sessions[1...3].allSatisfy(\.active))
        XCTAssertEqual(fixture.editor.embeddedContentHeight(for: sessions[0].content.reference.instanceID), 148)
        let saved = try String(contentsOf: fixture.url, encoding: .utf8)
        let scan = NotebookEmbeddedContentFormat.scan(saved)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.documentID, fixture.contents[0].reference.documentID)
        XCTAssertEqual(scan.blocks.count, 5)
        let first = try XCTUnwrap(scan.blocks.first { $0.content.reference.instanceID == fixture.contents[0].reference.instanceID })
        XCTAssertEqual(first.content.payload, savedPayload)
        XCTAssertGreaterThan(first.content.reference.revision, 0)
        XCTAssertEqual(saved, fixture.note.savedText)
        XCTAssertEqual(saved, fixture.editor.text)
        XCTAssertTrue(binding.staged.isEmpty)
        XCTAssertThrowsError(try oldInput.changed(Data(#"{"value":999}"#.utf8), "Late retired input")) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }

        try fixture.editor.activateEmbeddedContent(sessions[4])
        XCTAssertThrowsError(try fixture.editor.activateEmbeddedContent(sessions[0])) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .rendererUnavailable)
        }
        try await fixture.editor.closeEmbeddedContent(sessions[4])
        try fixture.editor.activateEmbeddedContent(sessions[0])
        let reopened = try XCTUnwrap(inputs.last)
        XCTAssertTrue(reopened !== oldInput)
        XCTAssertEqual(reopened.content, first.content)
        XCTAssertEqual(sessions[0].content.reference.instanceID, fixture.contents[0].reference.instanceID)
        XCTAssertEqual(fixture.editor.text, saved)
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), saved)
    }

    func testRejectedInputKeepsTheSameActiveRendererUntilSuccessfulRetry() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let input = try XCTUnwrap(inputs.first), presentation = try XCTUnwrap(session.presentation)
        input.pending = true
        input.fail = true
        let original = fixture.editor.text
        session.close()
        try await until { !session.busy }
        XCTAssertNotNil(session.error, "A real input failure remains visible on its current renderer")
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertTrue(fixture.editor.hasPendingEmbeddedContentInput)
        XCTAssertEqual(fixture.editor.text, original)
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), original)

        input.fail = false
        input.nextPayload = Data(#"{"value":7}"#.utf8)
        session.close()
        try await until { !session.busy }
        XCTAssertNil(session.error)
        XCTAssertEqual(input.revokes, 1)
        XCTAssertFalse(session.active)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(fixture.note.savedText).blocks.first?.content.payload,
                       Data(#"{"value":7}"#.utf8))
    }

    func testHeldNativeWriteKeepsTheStagedRendererUntilDurableRetry() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let input = try XCTUnwrap(inputs.first), presentation = try XCTUnwrap(session.presentation)
        input.pending = true
        input.nextPayload = Data(#"{"value":8}"#.utf8)
        let original = fixture.editor.text
        fixture.note.beginMove()
        var held = true
        defer { if held { fixture.note.endMove(to: nil) } }
        session.close()
        try await until { !session.busy }
        XCTAssertNotNil(session.error, "A real native-write failure remains visible on its current renderer")
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertNotNil(fixture.editor.embeddedContentBinding?.staged[session.content.reference.instanceID])
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), original)
        XCTAssertEqual(session.content.payload, Data(#"{"value":8}"#.utf8))

        fixture.note.endMove(to: nil)
        held = false
        session.close()
        try await until { !session.busy }
        XCTAssertNil(session.error)
        XCTAssertFalse(session.active)
        XCTAssertEqual(input.revokes, 1)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(try String(contentsOf: fixture.url, encoding: .utf8))
            .blocks.first?.content.payload, Data(#"{"value":8}"#.utf8))
    }

    func testSuspendedCloseCannotRevokeAnAuthoritativeReplacementRenderer() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let oldInput = try XCTUnwrap(inputs.first)
        oldInput.suspend = true
        let operation = Task { try await fixture.editor.closeEmbeddedContent(session) }
        operations.append(operation)
        try await until { oldInput.gate != nil }
        let replacement = try NotebookEmbeddedContentFormat.replacing(in: fixture.editor.text,
            expected: session.content.reference, payload: Data(#"{"value":99}"#.utf8),
            fallbackSummary: "Authoritative replacement", operationID: UUID())
        XCTAssertTrue(fixture.editor.restore(text: replacement.text, actionName: "Replace fixture"))
        fixture.editor.updateEmbeddedContentViews()
        let newInput = try XCTUnwrap(inputs.last), newPresentation = try XCTUnwrap(session.presentation)
        XCTAssertTrue(newInput !== oldInput)
        XCTAssertEqual(oldInput.revokes, 1)
        oldInput.release()
        do {
            try await operation.value
            XCTFail("The old close operation cannot retire a replacement presentation")
        } catch { XCTAssertEqual(error as? NotebookEmbeddedContentError, .closed) }
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === newPresentation)
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(session.content.payload, Data(#"{"value":99}"#.utf8))
        XCTAssertEqual(fixture.editor.text, replacement.text)
        XCTAssertThrowsError(try oldInput.changed(Data(#"{"value":100}"#.utf8), "Retired input")) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
    }

    func testSuspendedCloseCannotRevokeSameIdentityInANewBinding() async throws {
        let fixture = try makeFixture(), oldSession = try fixture.session()
        try fixture.editor.activateEmbeddedContent(oldSession)
        let oldInput = try XCTUnwrap(inputs.first)
        oldInput.suspend = true
        let operation = Task { try await fixture.editor.closeEmbeddedContent(oldSession) }
        operations.append(operation)
        try await until { oldInput.gate != nil }
        fixture.editor.retireEmbeddedContent()
        try configure(fixture)
        let newSession = try fixture.session()
        try fixture.editor.activateEmbeddedContent(newSession)
        let newInput = try XCTUnwrap(inputs.last), newPresentation = try XCTUnwrap(newSession.presentation)
        XCTAssertTrue(newSession !== oldSession)
        XCTAssertEqual(newSession.content.reference.instanceID, oldSession.content.reference.instanceID)
        oldInput.release()
        do {
            try await operation.value
            XCTFail("The old close operation cannot retire a new native binding")
        } catch { XCTAssertEqual(error as? NotebookEmbeddedContentError, .closed) }
        XCTAssertTrue(newSession.active)
        XCTAssertTrue(newSession.presentation === newPresentation)
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(oldInput.revokes, 1)
    }

    func testCloseCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let oldInput = try XCTUnwrap(inputs.first)
        let originalDisk = try String(contentsOf: fixture.url, encoding: .utf8)
        session.close()
        XCTAssertTrue(session.busy)
        // No suspension: replace the original presentation after the actual UI
        // command returns and before its scheduled asynchronous work can start.
        let replacement = try NotebookEmbeddedContentFormat.replacing(in: fixture.editor.text,
            expected: session.content.reference, payload: Data(#"{"value":64}"#.utf8),
            fallbackSummary: "New presentation draft", operationID: UUID())
        XCTAssertTrue(fixture.editor.restore(text: replacement.text, actionName: "Replace before close task"))
        fixture.editor.updateEmbeddedContentViews()
        let newInput = try XCTUnwrap(inputs.last), newPresentation = try XCTUnwrap(session.presentation)
        XCTAssertTrue(newInput !== oldInput)
        session.error = "Status owned by the replacement"
        try await until { !session.busy }
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === newPresentation)
        XCTAssertEqual(session.error, "Status owned by the replacement")
        XCTAssertEqual(oldInput.starts, 0)
        XCTAssertEqual(newInput.starts, 0, "The old Close command must not even drain the new presentation")
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(oldInput.revokes, 1)
        XCTAssertEqual(fixture.editor.text, replacement.text)
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), originalDisk)
    }

    func testSynchronousReopenDuringCleanupIsNotOverwrittenByRetiredClose() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let oldInput = try XCTUnwrap(inputs.first)
        var reopenError: Error?
        oldInput.onRevoke = {
            do { try fixture.editor.activateEmbeddedContent(session) }
            catch { reopenError = error }
            session.error = "Status owned by the reopened renderer"
        }
        session.close()
        try await until { !session.busy }
        XCTAssertNil(reopenError)
        XCTAssertEqual(session.error, "Status owned by the reopened renderer")
        XCTAssertTrue(session.active)
        XCTAssertNotNil(session.presentation)
        XCTAssertEqual(oldInput.revokes, 1)
        let newInput = try XCTUnwrap(inputs.last)
        XCTAssertTrue(newInput !== oldInput)
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(newInput.content.reference.instanceID, fixture.contents[0].reference.instanceID)
        oldInput.onRevoke = nil
    }

    func testExpandCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts() async throws {
        try await checkReplacementBeforeTransitionTask(expanding: true)
    }

    func testReturnCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts() async throws {
        try await checkReplacementBeforeTransitionTask(expanding: false)
    }

    private func checkReplacementBeforeTransitionTask(expanding: Bool) async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        if !expanding {
            session.expand()
            try await until { !session.busy }
            XCTAssertTrue(session.fullScreen)
        }
        let originalRoute = session.fullScreen
        let oldInput = try XCTUnwrap(inputs.last)
        let originalDisk = try String(contentsOf: fixture.url, encoding: .utf8)

        if expanding { session.expand() } else { session.returnToNote() }
        XCTAssertTrue(session.busy)
        // No suspension: replace the renderer after the user's command and
        // before its asynchronous work can start, as in the original Close case.
        let replacement = try NotebookEmbeddedContentFormat.replacing(in: fixture.editor.text,
            expected: session.content.reference, payload: Data(#"{"value":64}"#.utf8),
            fallbackSummary: "Replacement before transition", operationID: UUID())
        XCTAssertTrue(fixture.editor.restore(text: replacement.text, actionName: "Replace before transition task"))
        fixture.editor.updateEmbeddedContentViews()
        let newInput = try XCTUnwrap(inputs.last), newPresentation = try XCTUnwrap(session.presentation)
        XCTAssertTrue(newInput !== oldInput)
        session.error = "Status owned by the replacement"
        try await until { !session.busy }

        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === newPresentation)
        XCTAssertEqual(session.fullScreen, originalRoute, "A retired command cannot move its replacement")
        XCTAssertEqual(session.error, "Status owned by the replacement")
        XCTAssertEqual(oldInput.starts, 0)
        XCTAssertEqual(newInput.starts, 0, "The retired command must not drain the new renderer")
        XCTAssertEqual(oldInput.revokes, 1)
        XCTAssertEqual(newInput.revokes, 0)
        XCTAssertEqual(fixture.editor.text, replacement.text)
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), originalDisk)
    }

    func testReturnCleanupCannotOverwriteASynchronouslyReopenedPresentationOrItsStatus() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        session.expand()
        try await until { !session.busy }
        XCTAssertTrue(session.fullScreen)
        let oldInput = try XCTUnwrap(inputs.last)
        var reopenedPresentation: NotebookEmbeddedContentPresentation?
        var reopenedInput: Input?
        var reopenError: Error?
        oldInput.onRevoke = {
            do { try fixture.editor.activateEmbeddedContent(session) }
            catch { reopenError = error }
            reopenedPresentation = session.presentation
            reopenedInput = self.inputs.last
            session.error = "Status owned by the reopened renderer"
        }
        defer { oldInput.onRevoke = nil }

        session.returnToNote()
        try await until { !session.busy }

        XCTAssertNil(reopenError)
        let presentation = try XCTUnwrap(reopenedPresentation), input = try XCTUnwrap(reopenedInput)
        XCTAssertTrue(input !== oldInput)
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertTrue(session.fullScreen, "The reopened owner retains its original route")
        XCTAssertEqual(session.error, "Status owned by the reopened renderer")
        XCTAssertEqual(oldInput.revokes, 1)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertEqual(input.starts, 0)
        XCTAssertEqual(input.content.reference.instanceID, fixture.contents[0].reference.instanceID)
    }

    func testRejectedExpandKeepsTheCurrentRendererAndCanRetryItsOriginalInput() async throws {
        let fixture = try makeFixture(), session = try fixture.session()
        try fixture.editor.activateEmbeddedContent(session)
        let input = try XCTUnwrap(inputs.first), presentation = try XCTUnwrap(session.presentation)
        input.pending = true
        input.fail = true
        let originalDisk = try String(contentsOf: fixture.url, encoding: .utf8)

        session.expand()
        try await until { !session.busy }

        XCTAssertNotNil(session.error, "A current renderer's real input failure remains visible")
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.presentation === presentation)
        XCTAssertFalse(session.fullScreen)
        XCTAssertEqual(input.revokes, 0)
        XCTAssertTrue(fixture.editor.hasPendingEmbeddedContentInput)
        XCTAssertEqual(try String(contentsOf: fixture.url, encoding: .utf8), originalDisk)

        input.fail = false
        input.nextPayload = Data(#"{"value":77}"#.utf8)
        session.expand()
        try await until { !session.busy }

        XCTAssertNil(session.error)
        XCTAssertTrue(session.active)
        XCTAssertTrue(session.fullScreen)
        XCTAssertEqual(input.revokes, 1)
        let expanded = try XCTUnwrap(inputs.last)
        XCTAssertTrue(expanded !== input)
        XCTAssertEqual(expanded.content.payload, Data(#"{"value":77}"#.utf8))
        XCTAssertEqual(expanded.content.reference.instanceID, fixture.contents[0].reference.instanceID)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(try String(contentsOf: fixture.url, encoding: .utf8))
            .blocks.first?.content.payload, expanded.content.payload)
    }
}
#endif
