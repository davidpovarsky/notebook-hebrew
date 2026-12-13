#if os(macOS)
import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit
import HanlinPresentationKit
import HanlinRichUI
@testable import NotebookInlineMiniApps

/// Real NoteDocument/TextKit integration for the existing original RichDocument consumer.
/// These cases do not qualify a mounted web runtime, fullscreen retention or durable media.
@MainActor
final class NotebookInlineNativeStagingTests: XCTestCase {
    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for fixture in fixtures {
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
        for fixture in fixtures {
            try FileManager.default.removeItem(at: fixture.folder)
        }
        fixtures.removeAll()
    }

    private func fixture() throws -> Fixture {
        let source = try HanlinRichDocumentAuthoring.source(.form,
            input: .init(title: "טופס", content: "שם\nתאריך"))
        let initial = try NotebookInlineMiniApps.makeContent(documentID: UUID(), title: "טופס",
            source: source, plainText: "שם ותאריך")
        let fixture = try Fixture(initial: initial)
        fixtures.append(fixture)
        return fixture
    }

    private func mount(_ fixture: Fixture, publicFactory: Bool = false) throws {
        let originalFactory = NotebookInlineMiniApps.boundFactory()
        let factory = fixture.editor.makeBoundEmbeddedContentFactory { [weak fixture] content, access in
            guard let fixture else { throw FixtureError.missingOwner }
            fixture.accesses.append(access)
            if publicFactory { return try originalFactory(content, access) }
            let session = try NotebookInlineMiniAppSession(content: content, access: access, handler: nil,
                onStagingError: { [weak fixture] in fixture?.reported.append($0) })
            fixture.sessions.append(session)
            // The same original controller/view/lifecycle helper used by both product factories.
            return NotebookInlineMiniApps.presentation(session: session)
        }
        try fixture.editor.configureEmbeddedContent(document: fixture.note,
            allowedAppIDs: [NotebookInlineMiniApps.appID], factory: factory)
        let session = try XCTUnwrap(fixture.editor.embeddedContentBinding?
            .mounts[fixture.initial.reference.instanceID]?.session)
        try fixture.editor.activateEmbeddedContent(session)
    }

    func testOriginalAuthoringStagesConsecutiveRevisionsAndOnlyOuterFlushPersists() async throws {
        let f = try fixture()
        try mount(f)
        let session = try XCTUnwrap(f.sessions.first)
        let access = try XCTUnwrap(f.accesses.first)
        let authoring = session.authoringBinding()
        let next = try HanlinRichDocumentAuthoring.appending(.text,
            input: .init(content: "תוספת בתוך הפתק"), to: session.document)
        try authoring.apply(next)
        let first = try access.readContent()
        XCTAssertEqual(first.reference.revision, 1)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(first), next)
        XCTAssertEqual(session.document, next)

        var second = next
        second.snapshot.values["answer"] = .string("נשמר בעורך המקורי")
        try authoring.apply(second)
        let current = try access.readContent()
        let receipt = try XCTUnwrap(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID])
        XCTAssertEqual(current.reference.revision, 2)
        XCTAssertEqual(current.parentDigest, first.reference.payloadDigest)
        XCTAssertEqual(receipt.reference, current.reference)
        XCTAssertEqual(receipt.operationID, current.operationID)
        XCTAssertNotEqual(first.operationID, current.operationID)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(current), second)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        f.note.beginMove()
        f.held = true
        do {
            try await f.editor.flushEmbeddedContent()
            XCTFail("A held original disk save must not acknowledge the staged RichDocument")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        XCTAssertEqual(session.document, second)
        XCTAssertNil(session.stagingError)
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID], receipt)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        f.note.endMove(to: nil)
        f.held = false
        try await f.editor.flushEmbeddedContent()
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        let savedContent = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content)
        XCTAssertEqual(savedContent, current)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(savedContent), second)
    }

    func testAuthoritativeNativeRestoreRetiresOriginalAuthoringAndMountsCurrentSnapshot() throws {
        let f = try fixture()
        try mount(f)
        let old = try XCTUnwrap(f.sessions.first)
        let authoring = old.authoringBinding()
        var next = old.document
        next.snapshot.values["answer"] = .string("old draft")
        try authoring.apply(next)
        XCTAssertTrue(f.editor.restore(text: f.original, actionName: "Authoritative native restore"))
        f.editor.updateEmbeddedContentViews()

        let current = try XCTUnwrap(f.sessions.last)
        XCTAssertEqual(f.sessions.count, 2)
        XCTAssertFalse(current === old)
        XCTAssertTrue(old.isRevoked)
        XCTAssertEqual(current.document, try NotebookInlineMiniApps.validatedDocument(f.initial))
        XCTAssertThrowsError(try authoring.apply(next)) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
        }
        XCTAssertNil(current.stagingError)
        XCTAssertEqual(f.editor.text, f.original)
        var successor = current.document
        successor.snapshot.values["answer"] = .string("new native generation")
        try current.authoringBinding().apply(successor)
        let actual = try XCTUnwrap(f.accesses.last).readContent()
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(actual), successor)
        XCTAssertEqual(actual.reference.revision, 1)
    }

    func testAppliedNativeEffectSurvivesSynchronousCloseAndTaskCancellation() async throws {
        let f = try fixture()
        try mount(f)
        let session = try XCTUnwrap(f.sessions.first)
        let binding = try XCTUnwrap(f.editor.embeddedContentBinding)
        let authoring = session.authoringBinding()
        let original = session.document
        var next = original
        next.snapshot.values["answer"] = .string("applied before close")

        let task = Task { @MainActor () -> (any Error)? in
            f.onTextChange = { editor in
                f.onTextChange = nil
                editor.retireEmbeddedContent()
                withUnsafeCurrentTask { $0?.cancel() }
            }
            do {
                try authoring.apply(next)
                return nil
            } catch { return error }
        }
        let returnedError = await task.value
        let failure = try XCTUnwrap(returnedError as? NotebookInlineMiniAppNativeStagingError)
        guard case let .applied(content, commit) = failure.nativeResult else {
            return XCTFail("A delivery failure must preserve the actual applied native effect")
        }
        XCTAssertTrue(task.isCancelled)
        XCTAssertEqual(failure.deliveryError as? NotebookInlineMiniAppError, .revoked)
        XCTAssertEqual(commit.reference, content.reference)
        XCTAssertEqual(commit.operationID, content.operationID)
        XCTAssertEqual(binding.staged[f.initial.reference.instanceID], commit)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(f.editor.text).blocks.first?.content, content)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(content), next)
        XCTAssertTrue(session.isRevoked)
        XCTAssertEqual(session.document, original)
        XCTAssertNil(session.stagingError, "A retired generation does not retain a successor's error")
        XCTAssertNil(f.editor.embeddedContentBinding)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        XCTAssertEqual(f.reported.count, 1)
        XCTAssertNotNil(f.reported.first as? NotebookInlineMiniAppNativeStagingError)
    }

    func testActualAppKitRefusalRetainsDraftAndAllowsExactOwnerRetry() async throws {
        let f = try fixture()
        try mount(f)
        let session = try XCTUnwrap(f.sessions.first)
        let authoring = session.authoringBinding()
        let original = session.document
        var next = original
        next.snapshot.values["answer"] = .string("retained original input")
        let originalDelegate = f.editor.textView.delegate
        let refusing = RefusingTextDelegate()
        f.editor.textView.delegate = refusing
        defer { f.editor.textView.delegate = originalDelegate }
        XCTAssertThrowsError(try authoring.apply(next)) { error in
            guard let failure = error as? NotebookInlineMiniAppNativeStagingError,
                  case let .notApplied(cause) = failure.nativeResult else {
                return XCTFail("An actually refused native edit must remain not-applied")
            }
            XCTAssertEqual(cause as? NotebookEmbeddedContentError, .readOnly)
        }
        XCTAssertEqual(refusing.refusals, 1)
        XCTAssertEqual(session.document, original)
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
        do {
            try await session.commitPendingChanges()
            XCTFail("Retained native refusal must not become a successful original input frontier")
        } catch {
            XCTAssertNotNil(error as? NotebookInlineMiniAppNativeStagingError)
        }
        f.editor.textView.delegate = originalDelegate
        try authoring.apply(next)
        XCTAssertEqual(session.document, next)
        XCTAssertNil(session.stagingError)
        let actual = try XCTUnwrap(f.accesses.first).readContent()
        XCTAssertEqual(actual.reference.revision, 1)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(actual), next)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
    }

    func testPublicBoundFactoryRequiresActualNativeSnapshotAndRevokesWithItsOwner() async throws {
        let f = try fixture()
        try mount(f, publicFactory: true)
        let access = try XCTUnwrap(f.accesses.first)
        let native = try XCTUnwrap(f.editor.embeddedContentBinding?.mounts[f.initial.reference.instanceID]?.session)
        let presentation = try XCTUnwrap(native.presentation)
        XCTAssertTrue(f.sessions.isEmpty, "This case uses the real public bound factory")
        XCTAssertFalse(presentation.hasPendingChanges())
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)

        let foreign = try NotebookInlineMiniApps.duplicate(f.initial, documentID: f.initial.reference.documentID)
        XCTAssertThrowsError(try NotebookInlineMiniAppSession(content: foreign, access: access, handler: nil)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .staleRevision)
        }
        var inventedReplacement = try NotebookInlineMiniApps.validatedDocument(f.initial)
        inventedReplacement.snapshot.values["answer"] = .string("not present in the native note")
        XCTAssertThrowsError(try presentation.replaceDocument(Data(try inventedReplacement.encodedJSON().utf8))) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .staleRevision)
        }
        try await presentation.commitPendingChanges()
        XCTAssertEqual(try access.readContent(), f.initial)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        f.editor.retireEmbeddedContent()
        XCTAssertThrowsError(try access.readContent())
        do {
            try await presentation.commitPendingChanges()
            XCTFail("The public original presentation must not outlive its native owner")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .revoked)
        }
    }

    private enum FixtureError: Error { case missingOwner }

    @MainActor
    private final class Fixture: NSObject, EditorControllerDelegate {
        let editor = EditorController()
        let window: NSWindow
        let folder: URL
        let url: URL
        let note: NoteDocument
        let initial: NotebookEmbeddedContent
        let original: String
        var sessions: [NotebookInlineMiniAppSession] = []
        var accesses: [NotebookEmbeddedContentAccess] = []
        var reported: [any Error] = []
        var onTextChange: ((EditorController) -> Void)?
        var held = false

        init(initial: NotebookEmbeddedContent) throws {
            _ = NSApplication.shared
            self.initial = initial
            original = "Before 👋\n\n"
                + (try NotebookEmbeddedContentFormat.source(initial, syntax: .markdown))
                + "\n\nAfter\n\n"
                + NotebookEmbeddedContentFormat.documentMetadata(initial.reference.documentID, syntax: .markdown) + "\n"
            folder = FileManager.default.temporaryDirectory
                .appendingPathComponent("notebook-inline-native-\(UUID().uuidString)", isDirectory: true)
            try FileManager.default.createDirectory(at: folder.appendingPathComponent(".assets"),
                                                     withIntermediateDirectories: true)
            url = folder.appendingPathComponent("Original.md")
            do { try original.write(to: url, atomically: true, encoding: .utf8) }
            catch { try? FileManager.default.removeItem(at: folder); throw error }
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

        func editorTextDidChange(_ editor: EditorController) { onTextChange?(editor) }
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
