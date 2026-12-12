#if os(macOS)
import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit

/// Exercises the original native draft/CAS/Undo and persistence boundary.
/// These fixtures do not qualify Hanlin's renderer, payload schema or asset retention.
@MainActor
final class NotebookEmbeddedContentStagingTests: XCTestCase {
    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for fixture in fixtures {
            fixture.harness.onTextChange = nil
            fixture.harness.editor.retireEmbeddedContent()
            if fixture.held {
                fixture.note.endMove(to: nil)
                fixture.held = false
            }
            fixture.note.close()
            fixture.harness.window.close()
        }
        await NoteDocument.allWritten()
        for fixture in fixtures {
            try FileManager.default.removeItem(at: fixture.harness.folder)
        }
        fixtures.removeAll()
    }

    private func fixture(twoInstances: Bool = false) throws -> Fixture {
        let initial = try NotebookEmbeddedContent(documentID: UUID(), appID: "notebook",
            title: "Original instance", fallbackSummary: "e\u{301}",
            payload: Data(#"{"schemaVersion":1,"unknown":{"עברית":"e\u0301"},"value":1}"#.utf8))
        let other = twoInstances
            ? try NotebookEmbeddedContent(documentID: initial.reference.documentID, appID: "notebook",
                title: "Independent instance", fallbackSummary: "untouched", payload: Data(#"{"value":99}"#.utf8))
            : nil
        let contents = [initial] + (other.map { [$0] } ?? [])
        let source = "Before 👋\n\n"
            + (try contents.map { try NotebookEmbeddedContentFormat.source($0, syntax: .markdown) }).joined(separator: "\n\nBetween\n\n")
            + "\n\nAfter\n\n"
            + NotebookEmbeddedContentFormat.documentMetadata(initial.reference.documentID, syntax: .markdown) + "\n"
        let harness = EditorHarness(source)
        let url = harness.folder.appendingPathComponent("Staging.md")
        do {
            try source.write(to: url, atomically: true, encoding: .utf8)
        } catch {
            harness.window.close()
            try? FileManager.default.removeItem(at: harness.folder)
            throw error
        }
        let result = Fixture(harness: harness, note: NoteDocument(url: url), url: url,
                             initial: initial, other: other, original: source)
        fixtures.append(result)
        return result
    }

    private func mount(_ fixture: Fixture, failConstruction: Bool = false) throws {
        let editor = fixture.harness.editor
        let factory = editor.makeBoundEmbeddedContentFactory { [weak fixture] _, access in
            guard let fixture else { throw FixtureError.missingOwner }
            fixture.accesses.append(access)
            if failConstruction { throw FixtureError.refusedFactory }
            return NotebookEmbeddedContentPresentation(
                view: AnyView(EmptyView()),
                commitPendingChanges: { [weak fixture] in
                    guard let fixture else { throw FixtureError.missingOwner }
                    fixture.drains += 1
                    try await fixture.drain()
                },
                replaceDocument: { [weak fixture] payload in fixture?.replacements.append(payload) },
                revoke: { [weak fixture] in fixture?.revocations += 1 },
                hasPendingChanges: { [weak fixture] in fixture?.pending ?? false })
        }
        try editor.configureEmbeddedContent(document: fixture.note, allowedAppIDs: ["notebook"], factory: factory)
        let session = try XCTUnwrap(editor.embeddedContentBinding?.mounts[fixture.initial.reference.instanceID]?.session)
        try editor.activateEmbeddedContent(session)
    }

    private func applied(_ result: NotebookEmbeddedContentStagingResult,
                         file: StaticString = #filePath, line: UInt = #line)
        throws -> (content: NotebookEmbeddedContent, commit: NotebookEmbeddedContentCommit) {
        guard case let .applied(content, commit) = result else {
            XCTFail("The original native edit was not observed as applied: \(result)", file: file, line: line)
            throw FixtureError.notApplied
        }
        return (content, commit)
    }

    private func refused(_ result: NotebookEmbeddedContentStagingResult,
                         _ expected: NotebookEmbeddedContentError,
                         file: StaticString = #filePath, line: UInt = #line) {
        guard case let .notApplied(error) = result else {
            return XCTFail("A refused operation must not report an applied or unknown effect", file: file, line: line)
        }
        XCTAssertEqual(error as? NotebookEmbeddedContentError, expected, file: file, line: line)
    }

    func testFullReferenceCASAndCurrentOperationReplayUseOriginalCommit() throws {
        let f = try fixture(twoInstances: true)
        try mount(f)
        let access = try XCTUnwrap(f.accesses.first)
        let reference = f.initial.reference
        let operation = UUID()
        let payload = Data(#"{"schemaVersion":1,"unknown":{"עברית":"e\u0301"},"value":2}"#.utf8)
        var editedEvents = 0
        f.harness.onTextChange = { _ in editedEvents += 1 }
        try access.requireSnapshot(reference: reference, payload: f.initial.payload)

        // Even canonically equivalent summary text is a different full reference.
        let wrongSummary = NotebookEmbeddedContentReference(documentID: reference.documentID,
            instanceID: reference.instanceID, appID: reference.appID, revision: reference.revision,
            payloadDigest: reference.payloadDigest, title: reference.title, fallbackSummary: "\u{e9}")
        refused(access.stage(expected: wrongSummary, payload: payload,
                             fallbackSummary: "two", operationID: operation), .staleRevision)
        XCTAssertEqual(editedEvents, 0)
        XCTAssertEqual(f.harness.text, f.original)

        let first = try applied(access.stage(expected: reference, payload: payload,
                                             fallbackSummary: "two", operationID: operation))
        XCTAssertEqual(first.commit.operationID, operation)
        XCTAssertEqual(first.commit.reference, first.content.reference)
        XCTAssertEqual(first.content.reference.revision, reference.revision + 1)
        XCTAssertEqual(first.content.parentDigest, reference.payloadDigest)
        XCTAssertEqual(first.content.payload, payload)
        XCTAssertEqual(editedEvents, 1)
        let after = f.harness.text
        let scan = NotebookEmbeddedContentFormat.scan(after)
        XCTAssertEqual(scan.blocks.map(\.content), [first.content, try XCTUnwrap(f.other)])
        XCTAssertTrue(after.hasPrefix("Before 👋\n\n"))
        XCTAssertTrue(after.contains("\n\nBetween\n\n"))
        XCTAssertTrue(after.contains("\n\nAfter\n\n"))
        XCTAssertEqual(f.harness.editor.embeddedContentBinding?.staged[reference.instanceID], first.commit)

        let replay = try applied(access.stage(expected: reference, payload: payload,
                                              fallbackSummary: "two", operationID: operation))
        XCTAssertEqual(replay.commit, first.commit)
        XCTAssertEqual(replay.content, first.content)
        XCTAssertEqual(Data(f.harness.text.utf8), Data(after.utf8))
        XCTAssertEqual(editedEvents, 1, "A current-operation replay must not register another native edit")
        refused(access.stage(expected: reference, payload: Data("{}".utf8),
                             fallbackSummary: "two", operationID: operation), .operationMismatch)
        refused(access.stage(expected: reference, payload: payload,
                             fallbackSummary: "two", operationID: UUID()), .staleRevision)
        refused(access.stage(expected: try XCTUnwrap(f.other).reference, payload: payload,
                             fallbackSummary: "foreign instance", operationID: UUID()), .staleRevision)
        XCTAssertEqual(f.harness.text, after)
        XCTAssertEqual(f.harness.editor.embeddedContentBinding?.staged.count, 1)
        XCTAssertThrowsError(try access.requireSnapshot(reference: reference, payload: f.initial.payload))
        try access.requireSnapshot(reference: first.content.reference, payload: first.content.payload)
        XCTAssertEqual(try access.readContent(), first.content)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original, "Staging is not a disk ACK")
    }

    func testAuthoritativeRestoreAndSameByteReloadRevokeCapturedAccess() throws {
        let f = try fixture()
        try mount(f)
        let old = try XCTUnwrap(f.accesses.first)
        _ = try applied(old.stage(expected: f.initial.reference, payload: Data(#"{"value":2}"#.utf8),
                                  fallbackSummary: "two", operationID: UUID()))
        XCTAssertTrue(f.harness.editor.restore(text: f.original, actionName: "Original authoritative restore"))
        f.harness.editor.updateEmbeddedContentViews()
        XCTAssertEqual(f.accesses.count, 2)
        XCTAssertEqual(f.replacements, [f.initial.payload])
        XCTAssertEqual(f.revocations, 1)
        refused(old.stage(expected: f.initial.reference, payload: Data("{}".utf8),
                          fallbackSummary: "late", operationID: UUID()), .closed)
        XCTAssertThrowsError(try old.readContent())
        let current = try XCTUnwrap(f.accesses.last)
        XCTAssertEqual(try current.readContent(), f.initial)

        let oldLoad = f.harness.editor.loadCount
        f.harness.editor.load(text: f.original, folder: f.harness.folder, title: "Same bytes, new load", meta: "")
        XCTAssertNotEqual(f.harness.editor.loadCount, oldLoad)
        refused(current.stage(expected: f.initial.reference, payload: Data("{}".utf8),
                              fallbackSummary: "old load", operationID: UUID()), .closed)
        XCTAssertEqual(f.harness.text, f.original)
        XCTAssertNil(f.harness.editor.embeddedContentBinding)
    }

    func testAppliedReceiptSurvivesSynchronousRetirementAndCancellation() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.accesses.first)
        let binding = try XCTUnwrap(f.harness.editor.embeddedContentBinding)
        let operation = UUID(), payload = Data(#"{"value":2,"unknown":"kept"}"#.utf8)
        let task = Task { @MainActor in
            f.harness.onTextChange = { editor in
                f.harness.onTextChange = nil
                editor.retireEmbeddedContent()
                withUnsafeCurrentTask { $0?.cancel() }
            }
            return access.stage(expected: f.initial.reference, payload: payload,
                                fallbackSummary: "two", operationID: operation)
        }
        let outcome = await task.value
        let actual = try applied(outcome)
        XCTAssertTrue(task.isCancelled)
        XCTAssertEqual(actual.commit.operationID, operation)
        XCTAssertEqual(actual.content.payload, payload)
        XCTAssertEqual(binding.staged[f.initial.reference.instanceID], actual.commit)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(f.harness.text).blocks.first?.content, actual.content)
        XCTAssertNil(f.harness.editor.embeddedContentBinding)
        XCTAssertEqual(f.revocations, 1)
        refused(access.stage(expected: actual.content.reference, payload: Data("{}".utf8),
                             fallbackSummary: "retired", operationID: UUID()), .closed)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    func testReentrantLaterStageRetainsBothEffectsWithoutOverwritingLatestReceipt() throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.accesses.first)
        let firstID = UUID(), secondID = UUID()
        var secondResult: NotebookEmbeddedContentStagingResult?
        var callbackError: (any Error)?
        f.harness.onTextChange = { _ in
            f.harness.onTextChange = nil
            do {
                let current = try access.readContent()
                secondResult = access.stage(expected: current.reference, payload: Data(#"{"value":3}"#.utf8),
                                            fallbackSummary: "three", operationID: secondID)
            } catch { callbackError = error }
        }
        let first = try applied(access.stage(expected: f.initial.reference, payload: Data(#"{"value":2}"#.utf8),
                                             fallbackSummary: "two", operationID: firstID))
        XCTAssertNil(callbackError)
        let second = try applied(try XCTUnwrap(secondResult))
        XCTAssertEqual(first.commit.operationID, firstID)
        XCTAssertEqual(first.content.reference.revision, 1)
        XCTAssertEqual(second.commit.operationID, secondID)
        XCTAssertEqual(second.content.reference.revision, 2)
        XCTAssertEqual(second.content.parentDigest, first.content.reference.payloadDigest)
        XCTAssertEqual(try access.readContent(), second.content)
        XCTAssertEqual(f.harness.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], second.commit)
        let session = try XCTUnwrap(f.harness.editor.embeddedContentBinding?.mounts[f.initial.reference.instanceID]?.session)
        XCTAssertEqual(session.content, second.content)
        XCTAssertFalse(session.applyingRendererChange)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    func testOriginalAppKitEditRefusalDoesNotReturnPreparedCommitAsApplied() throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.accesses.first)
        let originalDelegate = f.harness.textView.delegate
        let refusingDelegate = RefusingTextDelegate()
        f.harness.textView.delegate = refusingDelegate
        defer { f.harness.textView.delegate = originalDelegate }
        refused(access.stage(expected: f.initial.reference, payload: Data(#"{"value":2}"#.utf8),
                             fallbackSummary: "two", operationID: UUID()), .readOnly)
        XCTAssertEqual(refusingDelegate.refusals, 1)
        XCTAssertEqual(f.harness.text, f.original)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true)
        XCTAssertEqual(try access.readContent(), f.initial)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    func testInputFrontierStagesOnceAndOnlyOuterNativeFlushPersistsItsCommit() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.accesses.first)
        let operation = UUID(), payload = Data(#"{"value":2,"unknown":["preserved"]}"#.utf8)
        var staged: NotebookEmbeddedContentStagingResult?
        f.pending = true
        f.drain = { [weak f] in
            guard let f else { throw FixtureError.missingOwner }
            if f.pending {
                XCTAssertTrue(f.harness.editor.embeddedContentBinding?.isFlushing == true)
                staged = access.stage(expected: f.initial.reference, payload: payload,
                                      fallbackSummary: "two", operationID: operation)
                guard let staged, case .applied = staged else { throw FixtureError.notApplied }
                f.pending = false
            }
        }
        f.note.beginMove()
        f.held = true
        do {
            try await f.harness.editor.flushEmbeddedContent()
            XCTFail("A held native save cannot confirm the staged operation")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        let actual = try applied(try XCTUnwrap(staged))
        XCTAssertEqual(f.drains, 1)
        XCTAssertEqual(actual.commit.operationID, operation)
        XCTAssertFalse(f.harness.editor.embeddedContentBinding?.isFlushing ?? true)
        XCTAssertEqual(f.harness.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], actual.commit)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        f.note.endMove(to: nil)
        f.held = false
        try await f.harness.editor.flushEmbeddedContent()
        XCTAssertEqual(f.drains, 2)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true)
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        let savedContent = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content)
        XCTAssertEqual(savedContent.reference, actual.commit.reference)
        XCTAssertEqual(savedContent.operationID, actual.commit.operationID)
        XCTAssertEqual(savedContent.payload, payload)
        let replay = try applied(access.stage(expected: f.initial.reference, payload: payload,
                                              fallbackSummary: "two", operationID: operation))
        XCTAssertEqual(replay.commit, actual.commit)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true,
                      "Replaying the current saved operation must not create another pending receipt")
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), saved)
    }

    func testFactoryCannotIssueAccessOutsideOriginalActivation() throws {
        let f = try fixture()
        var issued: [NotebookEmbeddedContentAccess] = []
        let factory = f.harness.editor.makeBoundEmbeddedContentFactory { _, access in
            issued.append(access)
            return NotebookEmbeddedContentPresentation(view: AnyView(EmptyView()),
                commitPendingChanges: {}, replaceDocument: { _ in }, revoke: {})
        }
        try f.harness.editor.configureEmbeddedContent(document: f.note, allowedAppIDs: ["notebook"], factory: factory)
        let session = try XCTUnwrap(f.harness.editor.embeddedContentBinding?.mounts[f.initial.reference.instanceID]?.session)
        XCTAssertThrowsError(try factory(f.initial, { _, _ in })) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
        XCTAssertTrue(issued.isEmpty)
        XCTAssertFalse(session.active)
        try f.harness.editor.activateEmbeddedContent(session)
        XCTAssertEqual(issued.count, 1)
        XCTAssertEqual(try XCTUnwrap(issued.first).readContent(), f.initial)
        XCTAssertThrowsError(try factory(f.initial, { _, _ in })) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
        XCTAssertEqual(issued.count, 1, "A live presentation does not grant another factory invocation")
        XCTAssertEqual(f.harness.text, f.original)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testFailedFactoryCannotRetainNativeStageAuthority() throws {
        let f = try fixture()
        XCTAssertThrowsError(try mount(f, failConstruction: true)) {
            XCTAssertEqual($0 as? FixtureError, .refusedFactory)
        }
        let access = try XCTUnwrap(f.accesses.first)
        XCTAssertThrowsError(try access.readContent())
        refused(access.stage(expected: f.initial.reference, payload: Data("{}".utf8),
                             fallbackSummary: "escaped factory", operationID: UUID()), .closed)
        XCTAssertEqual(f.harness.text, f.original)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testWorkspaceFactoryBindsEachActualEditorWithTheSameNativeReference() throws {
        let first = try fixture()
        let second = Fixture(harness: EditorHarness(first.original), note: first.note, url: first.url,
                             initial: first.initial, other: nil, original: first.original)
        fixtures.append(second)
        let workspace = Workspace()
        var accesses: [NotebookEmbeddedContentAccess] = []
        var failures: [any Error] = []
        #if DEBUG
        workspace.embeddedContentLifecycle.onFailure = { failures.append($0) }
        #endif
        workspace.installBoundEmbeddedContent(allowedAppIDs: ["notebook"]) { content, access in
            XCTAssertEqual(content, first.initial)
            accesses.append(access)
            return NotebookEmbeddedContentPresentation(view: AnyView(EmptyView()),
                commitPendingChanges: {}, replaceDocument: { _ in }, revoke: {})
        }
        // This is the original binding point used for main and separate native windows.
        // Both editors deliberately show the very same note/reference, so IDs alone
        // cannot distinguish the actual owner of the producer's write capability.
        workspace.bindEmbeddedContent(first.note, editor: first.harness.editor)
        workspace.bindEmbeddedContent(second.note, editor: second.harness.editor)
        let id = first.initial.reference.instanceID
        let firstBinding = try XCTUnwrap(first.harness.editor.embeddedContentBinding)
        let secondBinding = try XCTUnwrap(second.harness.editor.embeddedContentBinding)
        let firstSession = try XCTUnwrap(firstBinding.mounts[id]?.session)
        let secondSession = try XCTUnwrap(secondBinding.mounts[id]?.session)
        try first.harness.editor.activateEmbeddedContent(firstSession)
        try second.harness.editor.activateEmbeddedContent(secondSession)
        XCTAssertTrue(failures.isEmpty)
        XCTAssertEqual(accesses.count, 2)
        XCTAssertFalse(firstBinding === secondBinding)
        XCTAssertFalse(firstSession === secondSession)
        let firstAccess = try XCTUnwrap(accesses.first), secondAccess = try XCTUnwrap(accesses.last)
        let firstID = UUID(), secondID = UUID()
        let firstApplied = try applied(firstAccess.stage(expected: first.initial.reference,
            payload: Data(#"{"window":"first"}"#.utf8), fallbackSummary: "first", operationID: firstID))
        XCTAssertEqual(second.harness.text, second.original)
        XCTAssertTrue(secondBinding.staged.isEmpty)
        let secondApplied = try applied(secondAccess.stage(expected: second.initial.reference,
            payload: Data(#"{"window":"second"}"#.utf8), fallbackSummary: "second", operationID: secondID))
        XCTAssertEqual(firstBinding.staged[id], firstApplied.commit)
        XCTAssertEqual(secondBinding.staged[id], secondApplied.commit)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(first.harness.text).blocks.first?.content, firstApplied.content)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(second.harness.text).blocks.first?.content, secondApplied.content)

        first.harness.editor.retireEmbeddedContent()
        refused(firstAccess.stage(expected: firstApplied.content.reference, payload: Data("{}".utf8),
                                  fallbackSummary: "retired window", operationID: UUID()), .closed)
        XCTAssertEqual(try secondAccess.readContent(), secondApplied.content)
        XCTAssertEqual(secondBinding.staged[id], secondApplied.commit)
        XCTAssertEqual(try String(contentsOf: first.url, encoding: .utf8), first.original,
                       "Independent draft ownership is not a coordinated disk-write claim")
    }

    func testLegacyVoidCallbackPreservesNoOpAndUsesOriginalStaging() throws {
        let f = try fixture()
        var callback: NotebookEmbeddedContentChangeHandler?
        var editedEvents = 0
        f.harness.onTextChange = { _ in editedEvents += 1 }
        try f.harness.editor.configureEmbeddedContent(document: f.note, allowedAppIDs: ["notebook"]) { _, changed in
            callback = changed
            return NotebookEmbeddedContentPresentation(view: AnyView(EmptyView()),
                commitPendingChanges: {}, replaceDocument: { _ in }, revoke: {})
        }
        let session = try XCTUnwrap(f.harness.editor.embeddedContentBinding?.mounts[f.initial.reference.instanceID]?.session)
        try f.harness.editor.activateEmbeddedContent(session)
        let changed = try XCTUnwrap(callback)
        try changed(f.initial.payload, f.initial.reference.fallbackSummary)
        XCTAssertEqual(editedEvents, 0)
        XCTAssertTrue(f.harness.editor.embeddedContentBinding?.staged.isEmpty == true)
        let payload = Data(#"{"value":2}"#.utf8)
        try changed(payload, "two")
        XCTAssertEqual(editedEvents, 1)
        let commit = try XCTUnwrap(f.harness.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID])
        XCTAssertNotNil(commit.operationID)
        XCTAssertEqual(commit.reference, session.content.reference)
        XCTAssertEqual(session.content.payload, payload)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    private enum FixtureError: Error, Equatable {
        case missingOwner, refusedFactory, notApplied
    }

    @MainActor
    private final class Fixture {
        let harness: EditorHarness
        let note: NoteDocument
        let url: URL
        let initial: NotebookEmbeddedContent
        let other: NotebookEmbeddedContent?
        let original: String
        var accesses: [NotebookEmbeddedContentAccess] = []
        var replacements: [Data] = []
        var revocations = 0
        var drains = 0
        var pending = false
        var held = false
        var drain: @MainActor () async throws -> Void = {}

        init(harness: EditorHarness, note: NoteDocument, url: URL, initial: NotebookEmbeddedContent,
             other: NotebookEmbeddedContent?, original: String) {
            self.harness = harness
            self.note = note
            self.url = url
            self.initial = initial
            self.other = other
            self.original = original
        }
    }

    @MainActor
    private final class RefusingTextDelegate: NSObject, NSTextViewDelegate {
        var refusals = 0

        func textView(_ textView: NSTextView, shouldChangeTextIn affectedCharRange: NSRange,
                      replacementString: String?) -> Bool {
            refusals += 1
            return false
        }
    }
}
#endif
