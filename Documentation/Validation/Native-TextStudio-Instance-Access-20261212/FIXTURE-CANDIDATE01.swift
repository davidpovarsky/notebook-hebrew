#if os(macOS)
import AppKit
import Foundation
import HanlinMiniAppCore
import HanlinPlatformContracts
import HanlinTextStudioMiniApp
import SwiftUI
import XCTest
@testable import NotebookInlineMiniApps
@testable import NotebookKit

/// The original native document port under real editor activation. These cases
/// do not instantiate a Text Studio provider, grant host permissions, or qualify
/// its runtime/session/catalog integration or an asset/disk acknowledgement.
@MainActor
final class NotebookTextStudioInstanceAccessTests: XCTestCase {
    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for fixture in fixtures {
            for operation in fixture.operations { operation.cancel() }
            for operation in fixture.operations { _ = await operation.value }
            fixture.operations.removeAll()
            fixture.onTextChange = nil
            fixture.editor.retireEmbeddedContent()
            if fixture.held {
                fixture.note.endMove(to: nil)
                fixture.held = false
            }
            fixture.note.close()
            fixture.window.close()
        }
        await NoteDocument.allWritten()
        if testRun?.totalFailureCount == 0 {
            for fixture in fixtures { try FileManager.default.removeItem(at: fixture.folder) }
        }
        fixtures.removeAll()
    }

    private func fixture() throws -> Fixture {
        let initial = try NotebookEmbeddedContent(documentID: UUID(), instanceID: UUID(),
            appID: "nativeapp.textstudio", title: "טקסט e\u{301}",
            fallbackSummary: "Original source", payload: opaquePayload(),
            payloadFormat: .textStudioState)
        let fixture = try Fixture(initial: initial)
        fixtures.append(fixture)
        return fixture
    }

    private func opaquePayload() throws -> Data {
        let original = try NotebookTextStudioInstanceAccess.initialPayload(draft: "שלום e\u{301}")
        guard case var .object(members) = try HanlinJSONValue.decodeCanonicalJSON(original) else {
            throw FixtureError.invalidState
        }
        members["future"] = .object([
            "decomposed": .string("e\u{301}"),
            "opaque": .array([.integer(9), .string("שמור"), .bool(true)])
        ])
        let payload = try HanlinJSONValue.object(members).canonicalJSONData()
        try NativeAppTextStudioInstancePayload.validate(payload)
        return payload
    }

    private func changedPayload(_ original: Data, draft: String) throws -> Data {
        guard case var .object(members) = try HanlinJSONValue.decodeCanonicalJSON(original) else {
            throw FixtureError.invalidState
        }
        members["draft"] = .string(draft)
        let payload = try HanlinJSONValue.object(members).canonicalJSONData()
        try NativeAppTextStudioInstancePayload.validate(payload)
        return payload
    }

    private func mount(_ fixture: Fixture) throws {
        let factory = fixture.editor.makeBoundEmbeddedContentFactory { [weak fixture] _, native in
            guard let fixture else { throw FixtureError.missingOwner }
            let access = try NotebookTextStudioInstanceAccess(native: native)
            fixture.nativeAccesses.append(native)
            fixture.adapters.append(access)
            return NotebookEmbeddedContentPresentation(
                view: AnyView(Text("Native document port fixture")),
                commitPendingChanges: { [weak fixture, weak access] in
                    guard let fixture, let access else { throw FixtureError.missingOwner }
                    guard let pending = fixture.pendingMutation else { return }
                    fixture.frontierCalls += 1
                    let outcome = await access.compareAndSwapState(pending)
                    fixture.frontierOutcome = outcome
                    guard case .applied = outcome else { throw FixtureError.nativeRefusal }
                    fixture.pendingMutation = nil
                },
                replaceDocument: { payload in
                    let current = try native.readContent()
                    try native.requireSnapshot(reference: current.reference, payload: payload)
                    try NativeAppTextStudioInstancePayload.validate(payload)
                },
                revoke: { [weak fixture] in fixture?.revocations += 1 },
                hasPendingChanges: { [weak fixture] in fixture?.pendingMutation != nil })
        }
        try fixture.editor.configureEmbeddedContent(document: fixture.note,
            allowedAppIDs: ["nativeapp.textstudio"], factory: factory)
        let session = try XCTUnwrap(fixture.editor.embeddedContentBinding?
            .mounts[fixture.initial.reference.instanceID]?.session)
        try fixture.editor.activateEmbeddedContent(session)
    }

    private func applied(_ outcome: HanlinMiniAppInstanceNativeOutcome,
                         file: StaticString = #filePath, line: UInt = #line) throws
        -> (snapshot: HanlinMiniAppInstanceSnapshot, commit: NotebookEmbeddedContentCommit) {
        guard case let .applied(snapshot, transported, durability) = outcome else {
            XCTFail("The original native writer did not return an applied effect", file: file, line: line)
            throw FixtureError.nativeRefusal
        }
        guard case .unconfirmed = durability else {
            XCTFail("Native staging must not claim disk durability", file: file, line: line)
            throw FixtureError.nativeRefusal
        }
        let commit = try JSONDecoder().decode(NotebookEmbeddedContentCommit.self,
                                              from: transported.nativeCommit)
        XCTAssertEqual(commit.operationID, transported.operationID, file: file, line: line)
        XCTAssertEqual(commit.reference.documentID, transported.identity.documentID, file: file, line: line)
        XCTAssertEqual(commit.reference.instanceID, transported.identity.instanceID, file: file, line: line)
        XCTAssertEqual(commit.reference.appID, transported.identity.appID.rawValue, file: file, line: line)
        XCTAssertEqual(try JSONDecoder().decode(NotebookEmbeddedContentReference.self,
            from: snapshot.nativeReference), commit.reference, file: file, line: line)
        return (snapshot, commit)
    }

    func testReadPreservesTheFullNativeReferenceAndOpaqueOriginalState() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let snapshot = try await access.readState()
        let native = try XCTUnwrap(f.nativeAccesses.first).readContent()
        let reference = try JSONDecoder().decode(NotebookEmbeddedContentReference.self,
                                                 from: snapshot.nativeReference)
        XCTAssertEqual(reference, native.reference)
        XCTAssertEqual(snapshot.identity.documentID, native.reference.documentID)
        XCTAssertEqual(snapshot.identity.instanceID, native.reference.instanceID)
        XCTAssertEqual(snapshot.identity.appID.rawValue, native.reference.appID)
        XCTAssertEqual(snapshot.payload, f.initial.payload)
        XCTAssertEqual(Data(reference.title.utf8), Data(f.initial.reference.title.utf8))
        try NativeAppTextStudioInstancePayload.validate(snapshot.payload)
        try access.requireSnapshot(snapshot)
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testCurrentOperationReplayUsesTheOriginalOldReferenceWithoutAnotherEdit() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let before = try await access.readState()
        let payload = try changedPayload(before.payload, draft: "First native edit")
        let operation = UUID()
        let mutation = HanlinMiniAppInstanceMutation(expected: before,
            replacementPayload: payload, fallbackSummary: "Changed", operationID: operation)
        let edits = f.edits
        let first = try applied(await access.compareAndSwapState(mutation))
        XCTAssertEqual(first.commit.operationID, operation)
        XCTAssertEqual(first.commit.reference.revision, f.initial.reference.revision + 1)
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], first.commit)
        let stagedText = f.editor.text
        XCTAssertEqual(f.edits, edits + 1)
        XCTAssertThrowsError(try access.requireSnapshot(before))
        let replay = try applied(await access.compareAndSwapState(mutation))
        XCTAssertEqual(replay.commit, first.commit)
        XCTAssertEqual(replay.snapshot.nativeReference, first.snapshot.nativeReference)
        XCTAssertEqual(replay.snapshot.payload, payload)
        XCTAssertEqual(Data(f.editor.text.utf8), Data(stagedText.utf8))
        XCTAssertEqual(f.edits, edits + 1)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        let stale = HanlinMiniAppInstanceMutation(expected: before,
            replacementPayload: payload, fallbackSummary: "Changed", operationID: UUID())
        guard case .notApplied = await access.compareAndSwapState(stale) else {
            return XCTFail("A different operation cannot reuse a stale native reference")
        }
        let mismatch = HanlinMiniAppInstanceMutation(expected: before,
            replacementPayload: try changedPayload(before.payload, draft: "Different"),
            fallbackSummary: "Changed", operationID: operation)
        guard case .notApplied = await access.compareAndSwapState(mismatch) else {
            return XCTFail("The same operation cannot name different bytes")
        }
        XCTAssertEqual(f.edits, edits + 1)
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], first.commit)
    }

    func testCompleteReferenceIdentityAndExpectedPayloadSubstitutionsDoNotWrite() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let snapshot = try await access.readState()
        let replacement = try changedPayload(snapshot.payload, draft: "Attempt")
        var reference = try XCTUnwrap(JSONSerialization.jsonObject(
            with: snapshot.nativeReference) as? [String: Any])
        var unknown = reference
        unknown["unownedFutureReference"] = "must not be stripped"
        let unknownBytes = try JSONSerialization.data(withJSONObject: unknown, options: [.sortedKeys])
        reference["title"] = "Different native title"
        let changedReference = try JSONSerialization.data(withJSONObject: reference, options: [.sortedKeys])
        let foreign = HanlinMiniAppInstanceIdentity(documentID: UUID(),
            instanceID: snapshot.identity.instanceID, appID: snapshot.identity.appID)
        let substitutions = [
            HanlinMiniAppInstanceSnapshot(identity: snapshot.identity,
                nativeReference: unknownBytes, payload: snapshot.payload),
            HanlinMiniAppInstanceSnapshot(identity: snapshot.identity,
                nativeReference: changedReference, payload: snapshot.payload),
            HanlinMiniAppInstanceSnapshot(identity: snapshot.identity,
                nativeReference: snapshot.nativeReference, payload: replacement),
            HanlinMiniAppInstanceSnapshot(identity: foreign,
                nativeReference: snapshot.nativeReference, payload: snapshot.payload)
        ]
        let edits = f.edits
        for expected in substitutions {
            XCTAssertThrowsError(try access.requireSnapshot(expected))
            let mutation = HanlinMiniAppInstanceMutation(expected: expected,
                replacementPayload: replacement, fallbackSummary: "Attempt", operationID: UUID())
            guard case .notApplied = await access.compareAndSwapState(mutation) else {
                XCTFail("A substituted complete snapshot must not enter a native write")
                continue
            }
        }
        let invalidState = HanlinMiniAppInstanceMutation(expected: snapshot,
            replacementPayload: Data("{}".utf8), fallbackSummary: "Invalid", operationID: UUID())
        guard case .notApplied = await access.compareAndSwapState(invalidState) else {
            return XCTFail("The original Text Studio schema must reject an invalid replacement")
        }
        XCTAssertEqual(f.edits, edits)
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
    }

    func testActualAppliedOutcomeSurvivesSynchronousRetirementAndCancellation() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let context = try HanlinMiniAppInstanceContext(access: access)
        let before = try await context.readState()
        let mutation = HanlinMiniAppInstanceMutation(expected: before,
            replacementPayload: try changedPayload(before.payload, draft: "Applied before retirement"),
            fallbackSummary: "Applied", operationID: UUID())
        let binding = try XCTUnwrap(f.editor.embeddedContentBinding)
        let task = Task { @MainActor in
            f.onTextChange = { editor in
                f.onTextChange = nil
                editor.retireEmbeddedContent()
                withUnsafeCurrentTask { $0?.cancel() }
            }
            return await context.compareAndSwapState(mutation)
        }
        f.operations.append(task)
        let result = await task.value
        guard case let .returned(outcome, delivery) = result.disposition else {
            return XCTFail("A completed native application must not become not-entered")
        }
        let actual = try applied(outcome)
        guard case .requestCancelled = delivery else {
            return XCTFail("The original producer must keep the effect alongside cancelled delivery")
        }
        XCTAssertTrue(task.isCancelled)
        XCTAssertEqual(actual.commit.operationID, mutation.operationID)
        XCTAssertEqual(binding.staged[f.initial.reference.instanceID], actual.commit)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(f.editor.text).blocks.first?.content.reference,
                       actual.commit.reference)
        guard case let .applied(content, commit)? = access.lastNativeResult else {
            return XCTFail("The exact original native effect must remain available")
        }
        XCTAssertEqual(commit, actual.commit)
        XCTAssertEqual(content.payload, mutation.replacementPayload)
        XCTAssertNil(f.editor.embeddedContentBinding)
        XCTAssertThrowsError(try access.requireCurrent())
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    func testOriginalOuterFlushStagesOnceAndHeldSaveRetainsItsUnconfirmedReceipt() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let before = try await access.readState()
        f.pendingMutation = .init(expected: before,
            replacementPayload: try changedPayload(before.payload, draft: "Native outer flush"),
            fallbackSummary: "Pending input", operationID: UUID())
        f.held = true
        f.note.beginMove()
        do {
            try await f.editor.flushEmbeddedContent()
            XCTFail("The held original file writer cannot confirm persistence")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        let actual = try applied(XCTUnwrap(f.frontierOutcome))
        XCTAssertEqual(f.frontierCalls, 1)
        XCTAssertNil(f.pendingMutation)
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], actual.commit)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        guard case let .applied(_, original)? = access.lastNativeResult else {
            return XCTFail("Later persistence failure must not erase the applied draft receipt")
        }
        XCTAssertEqual(original, actual.commit)
        f.note.endMove(to: nil)
        f.held = false
        try await f.editor.flushEmbeddedContent()
        XCTAssertEqual(f.frontierCalls, 1)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        let content = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content)
        XCTAssertEqual(content.reference, actual.commit.reference)
        XCTAssertEqual(content.operationID, actual.commit.operationID)
        XCTAssertEqual(content.payload, actual.snapshot.payload)
    }

    func testAuthoritativeNativeRestoreRevokesOldAccessAndIssuesANewGeneration() async throws {
        let f = try fixture()
        try mount(f)
        let old = try XCTUnwrap(f.adapters.first)
        let before = try await old.readState()
        let mutation = HanlinMiniAppInstanceMutation(expected: before,
            replacementPayload: try changedPayload(before.payload, draft: "Before Undo"),
            fallbackSummary: "Before Undo", operationID: UUID())
        _ = try applied(await old.compareAndSwapState(mutation))
        XCTAssertTrue(f.editor.restore(text: f.original, actionName: "Original authoritative restore"))
        f.editor.updateEmbeddedContentViews()
        let current = try XCTUnwrap(f.adapters.last)
        XCTAssertFalse(current === old)
        XCTAssertThrowsError(try old.requireCurrent())
        guard case .notApplied = await old.compareAndSwapState(mutation) else {
            return XCTFail("A revoked generation cannot inherit the replacement writer")
        }
        let restored = try await current.readState()
        XCTAssertEqual(restored.payload, f.initial.payload)
        XCTAssertEqual(try JSONDecoder().decode(NotebookEmbeddedContentReference.self,
            from: restored.nativeReference), f.initial.reference)
        try current.requireSnapshot(restored)
        XCTAssertGreaterThan(f.revocations, 0)
    }

    func testOriginalDuplicateAndInstanceExportKeepOpaqueBytesAndActualNativeIdentity() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let exported = try await access.exportInstance()
        let text = try XCTUnwrap(String(data: exported, encoding: .utf8))
        let scan = NotebookEmbeddedContentFormat.scan(text)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.documentID, f.initial.reference.documentID)
        XCTAssertEqual(scan.blocks.count, 1)
        XCTAssertEqual(scan.blocks.first?.content, f.initial)
        XCTAssertFalse(text.contains("Before 👋"))
        XCTAssertFalse(text.contains("After unrelated note text"))
        let documentID = UUID()
        let copied = try NotebookEmbeddedContentFormat.duplicating(f.original, documentID: documentID) {
            original, _, _ in
            try NotebookTextStudioInstanceAccess.payloadForDuplicate(original)
        }
        let copy = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(copied).blocks.first?.content)
        XCTAssertEqual(copy.reference.documentID, documentID)
        XCTAssertNotEqual(copy.reference.instanceID, f.initial.reference.instanceID)
        XCTAssertEqual(copy.reference.appID, f.initial.reference.appID)
        XCTAssertEqual(copy.payloadFormat, .textStudioState)
        XCTAssertEqual(copy.payload, f.initial.payload)
        XCTAssertEqual(f.editor.text, f.original)
        let rich = try NotebookEmbeddedContent(documentID: UUID(), appID: "notebook",
            title: "Different original format", fallbackSummary: "", payload: Data("{}".utf8))
        XCTAssertThrowsError(try NotebookTextStudioInstanceAccess.payloadForDuplicate(rich))
    }

    func testActualAppKitEditRefusalAllowsOnlyTheOriginalNativeRetry() async throws {
        let f = try fixture()
        try mount(f)
        let access = try XCTUnwrap(f.adapters.first)
        let snapshot = try await access.readState()
        let mutation = HanlinMiniAppInstanceMutation(expected: snapshot,
            replacementPayload: try changedPayload(snapshot.payload, draft: "Retry exact owner"),
            fallbackSummary: "Retry", operationID: UUID())
        let originalDelegate = f.editor.textView.delegate
        let refusing = RefusingTextDelegate()
        f.editor.textView.delegate = refusing
        defer { f.editor.textView.delegate = originalDelegate }
        guard case .notApplied = await access.compareAndSwapState(mutation) else {
            return XCTFail("An original AppKit edit refusal must not return applied")
        }
        guard case let .notApplied(error)? = access.lastNativeResult else {
            return XCTFail("The original refusal must be retained")
        }
        XCTAssertEqual(error as? NotebookEmbeddedContentError, .readOnly)
        XCTAssertEqual(refusing.refusals, 1)
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
        f.editor.textView.delegate = originalDelegate
        let applied = try applied(await access.compareAndSwapState(mutation))
        XCTAssertEqual(applied.commit.operationID, mutation.operationID)
        XCTAssertEqual(applied.snapshot.payload, mutation.replacementPayload)
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], applied.commit)
    }

    private enum FixtureError: Error { case invalidState, missingOwner, nativeRefusal }

    @MainActor
    private final class Fixture: NSObject, EditorControllerDelegate {
        let editor = EditorController()
        let window: NSWindow
        let folder: URL
        let url: URL
        let note: NoteDocument
        let initial: NotebookEmbeddedContent
        let original: String
        var adapters: [NotebookTextStudioInstanceAccess] = []
        var nativeAccesses: [NotebookEmbeddedContentAccess] = []
        var operations: [Task<HanlinMiniAppInstanceMutationResult, Never>] = []
        var pendingMutation: HanlinMiniAppInstanceMutation?
        var frontierOutcome: HanlinMiniAppInstanceNativeOutcome?
        var frontierCalls = 0
        var revocations = 0
        var edits = 0
        var onTextChange: ((EditorController) -> Void)?
        var held = false

        init(initial: NotebookEmbeddedContent) throws {
            _ = NSApplication.shared
            self.initial = initial
            original = "Before 👋\n\n"
                + (try NotebookEmbeddedContentFormat.source(initial, syntax: .markdown))
                + "\n\nAfter unrelated note text\n\n"
                + NotebookEmbeddedContentFormat.documentMetadata(initial.reference.documentID, syntax: .markdown) + "\n"
            folder = FileManager.default.temporaryDirectory
                .appendingPathComponent("notebook-textstudio-access-\(UUID().uuidString)", isDirectory: true)
            url = folder.appendingPathComponent("Original.md")
            do {
                try FileManager.default.createDirectory(at: folder.appendingPathComponent(".assets"),
                                                         withIntermediateDirectories: true)
                try original.write(to: url, atomically: true, encoding: .utf8)
            } catch {
                try? FileManager.default.removeItem(at: folder)
                throw error
            }
            note = NoteDocument(url: url)
            window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 900, height: 900),
                styleMask: [.titled, .resizable], backing: .buffered, defer: false)
            window.isReleasedWhenClosed = false
            super.init()
            editor.delegate = self
            editor.scrollView.frame = NSRect(x: 0, y: 0, width: 900, height: 900)
            window.contentView = editor.scrollView
            editor.load(text: original, folder: folder, title: "Original", meta: "")
            window.makeFirstResponder(editor.textView)
            editor.layoutManager.ensureLayout(for: editor.container)
        }

        func editorTextDidChange(_ editor: EditorController) {
            edits += 1
            onTextChange?(editor)
        }
        func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
        func editor(_ editor: EditorController, quickLook url: URL) {}
        func editor(_ editor: EditorController, commitTitle title: String) {}
        func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
        func editor(_ editor: EditorController, resolve target: String) -> URL? { nil }
        func editorNoteName(_ editor: EditorController) -> String { "Original" }
        func editor(_ editor: EditorController, showTodoReminderOnLine line: Int, part: TodoPart) {}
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
