#if os(macOS)
import AppKit
import SwiftUI
import XCTest
@testable import NotebookKit
import HanlinPresentationKit
import HanlinRichUI
@testable import NotebookInlineMiniApps

/// Initial insertion through the original TextKit editor, native capability and NoteDocument writer.
/// These receipts describe an applied draft; only the original outer flush confirms disk persistence.
@MainActor
final class NotebookInlineNativeInsertionTests: XCTestCase {
    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for fixture in fixtures {
            fixture.onTextChange = nil
            fixture.editor.retireEmbeddedContent()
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
        let source = try HanlinRichDocumentAuthoring.source(.text,
            input: .init(content: "תוכן מקורי 👋"))
        let content = try NotebookInlineMiniApps.makeContent(documentID: UUID(), title: "הכנסה מקורית",
            source: source, plainText: "תוכן מקורי 👋")
        let fixture = try Fixture(content: content)
        fixtures.append(fixture)
        let originalFactory = NotebookInlineMiniApps.boundFactory()
        let factory = fixture.editor.makeBoundEmbeddedContentFactory { [weak fixture] content, access in
            guard let fixture else { throw FixtureError.missingOwner }
            fixture.accesses.append(access)
            return try originalFactory(content, access)
        }
        try fixture.editor.configureEmbeddedContent(document: fixture.note,
            allowedAppIDs: [NotebookInlineMiniApps.appID], factory: factory)
        return fixture
    }

    func testRefusedInitialInsertionRetainsExactOwnerRetryAndOnlyFlushPersists() async throws {
        let f = try fixture()
        let binding = try XCTUnwrap(f.editor.embeddedContentBinding)
        let generation = f.editor.loadCount
        let originalDelegate = f.editor.textView.delegate
        let refusing = RefusingTextDelegate()
        f.editor.textView.delegate = refusing
        defer { f.editor.textView.delegate = originalDelegate }

        XCTAssertThrowsError(try f.editor.insertEmbeddedContent(f.content)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .readOnly)
        }
        XCTAssertEqual(refusing.refusals, 1)
        XCTAssertTrue(f.editor.embeddedContentBinding === binding)
        XCTAssertEqual(f.editor.loadCount, generation)
        XCTAssertEqual(f.editor.text, f.original)
        XCTAssertTrue(binding.staged.isEmpty)
        XCTAssertTrue(NotebookEmbeddedContentFormat.scan(f.editor.text).blocks.isEmpty)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        f.editor.textView.delegate = originalDelegate
        let receipt = try f.editor.insertEmbeddedContent(f.content)
        XCTAssertEqual(receipt.reference, f.content.reference)
        XCTAssertEqual(receipt.operationID, f.content.operationID)
        XCTAssertEqual(binding.staged[f.content.reference.instanceID], receipt)
        XCTAssertEqual(binding.staged.count, 1)
        XCTAssertTrue(f.editor.embeddedContentBinding === binding)
        XCTAssertEqual(f.editor.loadCount, generation)
        let draft = NotebookEmbeddedContentFormat.scan(f.editor.text)
        XCTAssertEqual(draft.documentID, f.content.reference.documentID)
        XCTAssertEqual(draft.blocks.count, 1)
        XCTAssertEqual(draft.blocks.first?.content, f.content)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        try await f.editor.flushEmbeddedContent()
        XCTAssertTrue(binding.staged.isEmpty)
        let saved = NotebookEmbeddedContentFormat.scan(try String(contentsOf: f.url, encoding: .utf8))
        XCTAssertEqual(saved.documentID, f.content.reference.documentID)
        XCTAssertEqual(saved.blocks.count, 1)
        let persisted = try XCTUnwrap(saved.blocks.first?.content)
        XCTAssertEqual(persisted, f.content)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(persisted),
                       try NotebookInlineMiniApps.validatedDocument(f.content))
    }

    func testAppliedInitialInsertionKeepsItsReceiptAcrossSynchronousOwnerRetirement() throws {
        let f = try fixture()
        let binding = try XCTUnwrap(f.editor.embeddedContentBinding)
        var callbackCount = 0
        f.onTextChange = { editor in
            f.onTextChange = nil
            callbackCount += 1
            editor.retireEmbeddedContent()
        }

        let receipt = try f.editor.insertEmbeddedContent(f.content)
        XCTAssertEqual(callbackCount, 1)
        XCTAssertNil(f.editor.embeddedContentBinding)
        XCTAssertEqual(receipt.reference, f.content.reference)
        XCTAssertEqual(receipt.operationID, f.content.operationID)
        XCTAssertEqual(binding.staged[f.content.reference.instanceID], receipt)
        let draft = NotebookEmbeddedContentFormat.scan(f.editor.text)
        XCTAssertEqual(draft.blocks.count, 1)
        XCTAssertEqual(draft.blocks.first?.content, f.content)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original,
                       "An applied draft surviving retirement is not a durable save ACK")
    }

    func testInitialInsertionDoesNotOverwriteAReentrantNewerNativeReceipt() async throws {
        let f = try fixture()
        let binding = try XCTUnwrap(f.editor.embeddedContentBinding)
        var updatedDocument = try NotebookInlineMiniApps.validatedDocument(f.content)
        updatedDocument.snapshot.values["answer"] = .string("פעולה מקורית חדשה בזמן callback")
        let updatedPayload = Data(try updatedDocument.encodedJSON().utf8)
        let updatedOperation = UUID()
        var newerContent: NotebookEmbeddedContent?
        var newerReceipt: NotebookEmbeddedContentCommit?
        var callbackError: (any Error)?
        var callbackCount = 0
        f.onTextChange = { editor in
            f.onTextChange = nil
            callbackCount += 1
            do {
                editor.updateEmbeddedContentViews()
                let native = try XCTUnwrap(binding.mounts[f.content.reference.instanceID]?.session)
                try editor.activateEmbeddedContent(native)
                let access = try XCTUnwrap(f.accesses.last)
                switch access.stage(expected: f.content.reference, payload: updatedPayload,
                                    fallbackSummary: "פעולה חדשה", operationID: updatedOperation) {
                case .applied(let content, let receipt):
                    newerContent = content
                    newerReceipt = receipt
                case .notApplied(let error), .unresolved(let error):
                    callbackError = error
                }
            } catch { callbackError = error }
        }

        let inserted = try f.editor.insertEmbeddedContent(f.content)
        XCTAssertEqual(callbackCount, 1)
        XCTAssertNil(callbackError)
        let current = try XCTUnwrap(newerContent)
        let currentReceipt = try XCTUnwrap(newerReceipt)
        XCTAssertEqual(inserted.reference, f.content.reference)
        XCTAssertEqual(inserted.operationID, f.content.operationID)
        XCTAssertEqual(current.reference.revision, f.content.reference.revision + 1)
        XCTAssertEqual(current.parentDigest, f.content.reference.payloadDigest)
        XCTAssertEqual(current.operationID, updatedOperation)
        XCTAssertEqual(currentReceipt.reference, current.reference)
        XCTAssertEqual(binding.staged[f.content.reference.instanceID], currentReceipt)
        XCTAssertNotEqual(currentReceipt, inserted)
        let draft = NotebookEmbeddedContentFormat.scan(f.editor.text)
        XCTAssertEqual(draft.blocks.count, 1)
        XCTAssertEqual(draft.blocks.first?.content, current)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(current), updatedDocument)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)

        try await f.editor.flushEmbeddedContent()
        XCTAssertTrue(binding.staged.isEmpty)
        let saved = NotebookEmbeddedContentFormat.scan(try String(contentsOf: f.url, encoding: .utf8))
        XCTAssertEqual(saved.blocks.count, 1)
        XCTAssertEqual(saved.blocks.first?.content, current)
    }

    private enum FixtureError: Error { case missingOwner }

    @MainActor
    private final class Fixture: NSObject, EditorControllerDelegate {
        let editor = EditorController()
        let window: NSWindow
        let folder: URL
        let url: URL
        let note: NoteDocument
        let content: NotebookEmbeddedContent
        let original = "Before 👋\n\nAfter\n"
        var accesses: [NotebookEmbeddedContentAccess] = []
        var onTextChange: ((EditorController) -> Void)?

        init(content: NotebookEmbeddedContent) throws {
            _ = NSApplication.shared
            self.content = content
            folder = FileManager.default.temporaryDirectory
                .appendingPathComponent("notebook-inline-insertion-\(UUID().uuidString)", isDirectory: true)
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
