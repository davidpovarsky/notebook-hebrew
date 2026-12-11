#if os(iOS)
import Observation
import SwiftUI
import UIKit
import XCTest
@testable import NotebookKit

/// Real foreground UIKit/SwiftUI hosts for the original Notebook editor.
/// Storage is an explicit in-memory boundary fixture, not a managed provider or device gate.
@MainActor
final class EditorSDKUIKitHostIdentityTests: XCTestCase {
    private var windows: [UIWindow] = []
    private var previousKeyWindows: [UIWindow] = []

    override func setUp() async throws {
        try await until("The original XCTest app must own a foreground scene") {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
    }

    override func tearDown() async throws {
        for window in windows {
            window.endEditing(true)
            window.isHidden = true
            window.rootViewController = nil
        }
        for window in previousKeyWindows where window.windowScene?.activationState == .foregroundActive {
            window.makeKeyAndVisible()
        }
        windows.removeAll()
        previousKeyWindows.removeAll()
    }

    private func session(_ store: SDKUIKitStore) async throws -> NotebookEditorSession {
        let value = NotebookEditorSession(storage: store)
        try await value.open(documentID: store.document.documentID)
        return value
    }

    private func mount(_ holder: SDKUIKitHolder) async throws -> UIWindow {
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        if let previous = scene.windows.first(where: \.isKeyWindow) {
            previousKeyWindows.append(previous)
        }
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        window.rootViewController = UIHostingController(rootView: SDKUIKitRoot(holder: holder))
        windows.append(window)
        window.makeKeyAndVisible()
        try await until("The original editor must mount in the actual foreground key window") {
            UIApplication.shared.applicationState == .active &&
                scene.activationState == .foregroundActive &&
                window.windowScene === scene && !window.isHidden && window.isKeyWindow &&
                holder.session.controller.textView.window === window
        }
        return window
    }

    private func until(_ message: String, _ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(5)
        repeat {
            windows.forEach { $0.layoutIfNeeded() }
            if condition() { return }
            try await Task.sleep(for: .milliseconds(10))
        } while Date() < deadline
        XCTFail(message, file: file, line: line)
        throw SDKUIKitFailure.timeout
    }

    private func assertForeground(_ window: UIWindow, session: NotebookEditorSession,
                                  file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertEqual(UIApplication.shared.applicationState, .active, file: file, line: line)
        XCTAssertEqual(window.windowScene?.activationState, .foregroundActive, file: file, line: line)
        XCTAssertTrue(window.isKeyWindow && !window.isHidden, file: file, line: line)
        XCTAssertTrue(session.controller.textView.window === window, file: file, line: line)
        XCTAssertTrue(session.controller.view.isDescendant(of: window), file: file, line: line)
    }

    private func appendNative(_ value: String, to session: NotebookEditorSession,
                              in window: UIWindow) throws {
        assertForeground(window, session: session)
        XCTAssertTrue(session.controller.textView.becomeFirstResponder())
        XCTAssertTrue(session.controller.textView.isFirstResponder)
        try session.select(NSRange(location: (session.source as NSString).length, length: 0))
        let manager = try XCTUnwrap(session.controller.textView.undoManager)
        manager.groupsByEvent = false
        manager.beginUndoGrouping()
        defer { manager.endUndoGrouping() }
        // This is the original UITextView insertion/delegate path, not a rewritten source value.
        session.controller.textView.insertText(value)
    }

    func testSamePositionReplacementMountsNewOriginalUIKitEditor() async throws {
        let firstStore = SDKUIKitStore(source: "# שלום\nFirst")
        let secondStore = SDKUIKitStore(source: "# English\nSecond")
        let first = try await session(firstStore)
        let second = try await session(secondStore)
        XCTAssertEqual(first.document?.documentID, second.document?.documentID)
        XCTAssertEqual(first.document?.projectionID, second.document?.projectionID)
        let holder = SDKUIKitHolder(first)
        let window = try await mount(holder)
        let firstView = first.controller.view
        let firstLoad = first.controller.loadCount
        try appendNative(" first draft", to: first, in: window)
        XCTAssertEqual(first.source, firstStore.document.source + " first draft")
        let retainedDraft = first.source
        let retainedSelection = first.selectedRange

        // The caller supplies no .id(), replacement root view or manually attached native editor.
        holder.session = second
        try await until("The same SwiftUI position must display the replacement controller") {
            second.controller.textView.window === window &&
                first.controller.textView.window == nil
        }
        assertForeground(window, session: second)
        XCTAssertTrue(first.controller.view === firstView)
        XCTAssertEqual(first.controller.loadCount, firstLoad)
        try appendNative(" second draft", to: second, in: window)
        XCTAssertEqual(second.source, secondStore.document.source + " second draft")
        XCTAssertEqual(first.source, retainedDraft)
        XCTAssertEqual(first.selectedRange, retainedSelection)
        XCTAssertFalse(first.isEditingAuthorityRevoked)
        XCTAssertTrue(first.hasUnsavedChanges)
        XCTAssertTrue(second.hasUnsavedChanges)
        XCTAssertEqual(firstStore.writes + secondStore.writes, 0)
    }

    func testRetainedUIKitSessionReturnsWithOwnDraftSelectionAndUndoRedo() async throws {
        let firstStore = SDKUIKitStore(source: "First שלום")
        let secondStore = SDKUIKitStore(source: "Second English")
        let first = try await session(firstStore)
        let second = try await session(secondStore)
        let holder = SDKUIKitHolder(first)
        let window = try await mount(holder)
        let firstView = first.controller.view
        let firstLoad = first.controller.loadCount
        try appendNative(" A", to: first, in: window)
        let firstDraft = first.source
        let firstSelection = first.selectedRange
        let firstUndo = try XCTUnwrap(first.controller.textView.undoManager)
        XCTAssertTrue(firstUndo.canUndo)

        holder.session = second
        try await until("The second original editor takes the same native position") {
            second.controller.textView.window === window &&
                first.controller.textView.window == nil
        }
        let secondUndo = try XCTUnwrap(second.controller.textView.undoManager)
        XCTAssertFalse(firstUndo === secondUndo)
        XCTAssertFalse(secondUndo.canUndo)
        try appendNative(" B", to: second, in: window)
        let secondDraft = second.source
        XCTAssertEqual(firstDraft, firstStore.document.source + " A")
        XCTAssertEqual(secondDraft, secondStore.document.source + " B")
        XCTAssertTrue(firstUndo.canUndo)
        XCTAssertTrue(secondUndo.canUndo)

        holder.session = first
        try await until("The retained original UIKit view returns without a reload") {
            first.controller.textView.window === window &&
                second.controller.textView.window == nil
        }
        assertForeground(window, session: first)
        XCTAssertTrue(first.controller.view === firstView)
        XCTAssertTrue(first.controller.textView.undoManager === firstUndo)
        XCTAssertEqual(first.controller.loadCount, firstLoad)
        XCTAssertEqual(first.source, firstDraft)
        XCTAssertEqual(first.selectedRange, firstSelection)
        XCTAssertTrue(first.controller.textView.becomeFirstResponder())
        firstUndo.undo()
        XCTAssertEqual(first.source, firstStore.document.source)
        XCTAssertEqual(second.source, secondDraft)
        firstUndo.redo()
        XCTAssertEqual(first.source, firstDraft)
        XCTAssertEqual(second.source, secondDraft)

        holder.session = second
        try await until("The other retained editor keeps its independent history") {
            second.controller.textView.window === window &&
                first.controller.textView.window == nil
        }
        assertForeground(window, session: second)
        XCTAssertTrue(second.controller.textView.undoManager === secondUndo)
        XCTAssertTrue(second.controller.textView.becomeFirstResponder())
        secondUndo.undo()
        XCTAssertEqual(second.source, secondStore.document.source)
        XCTAssertEqual(first.source, firstDraft)
        secondUndo.redo()
        XCTAssertEqual(second.source, secondDraft)
        XCTAssertEqual(first.source, firstDraft)
        XCTAssertEqual(firstStore.writes + secondStore.writes, 0)
    }

    func testSerializedRichDraftMountsWithExactBytesSelectionAndIndependentUIKitUndo() async throws {
        let embeddedID = UUID()
        let embedded = try NotebookEmbeddedContent(documentID: embeddedID, appID: "notebook",
            title: "טופס e\u{301}", fallbackSummary: "טופס מקורי",
            payload: Data([0, 255, 4, 128]))
        let body = "---\nunknown: [one, two]\n---\n|א|B|\n|---|---|\n|שָׁלוֹם|e\u{301}|\n"
            + "![scan](.assets/a.png)\n[PDF](.assets/a.pdf)\n"
            + NotebookEmbeddedContentFormat.documentMetadata(embeddedID, syntax: .markdown) + "\n"
            + (try NotebookEmbeddedContentFormat.source(embedded, syntax: .markdown)) + "\n"
        let document = NotebookEditorDocument(documentID: "document-e\u{301}", projectionID: "projection-e\u{301}",
            revision: "baseline-e\u{301}", title: "כותרת e\u{301}", source: body,
            assetBaseURL: URL(fileURLWithPath: NSTemporaryDirectory(), isDirectory: true)
                .appendingPathComponent("notebook-original-uikit-assets", isDirectory: true),
            opaqueState: Data([0, 255, 4, 3, 128, 17]),
            capabilities: [.editSource, .editTitle, .importAttachments])
        let sourceStore = SDKUIKitStore(document: document)
        let targetStore = SDKUIKitStore(document: document)
        let outgoing = try await session(sourceStore)
        let holder = SDKUIKitHolder(outgoing)
        let window = try await mount(holder)
        try appendNative("חדש 🧑🏽‍💻 e\u{301}", to: outgoing, in: window)
        try outgoing.select(NSRange(location: (outgoing.source as NSString).length - 2, length: 2))
        let outgoingUndo = try XCTUnwrap(outgoing.controller.textView.undoManager)
        XCTAssertTrue(outgoingUndo.canUndo)

        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let exported = try outgoing.exportDraftCheckpoint(checkpoint)
        let decoded = try NotebookEditorDraftExport(bytes: exported.bytes)
        XCTAssertEqual(decoded.bytes, exported.bytes)
        XCTAssertEqual(Data(decoded.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(Data(decoded.title.utf8), Data(document.title.utf8))
        XCTAssertEqual(decoded.selection, checkpoint.selection)
        let target = NotebookEditorSession(storage: targetStore)
        let receipt = try await target.retainDraftExport(decoded)
        try target.validateRetainedDraftExport(receipt, matching: exported)
        try outgoing.validateDraftExport(exported)
        XCTAssertTrue(target.isDraftCheckpointFrozen)
        XCTAssertFalse(target.canSave)

        // Mount the actual original retained UIKit controller while it is still frozen.
        // Native view attachment must not silently change the retained selection or bytes.
        holder.session = target
        try await until("The original retained draft target must mount in the same UIKit position") {
            target.controller.textView.window === window && outgoing.controller.textView.window == nil
        }
        assertForeground(window, session: target)
        try target.validateRetainedDraftExport(receipt, matching: exported)
        try outgoing.validateDraftExport(exported)
        XCTAssertEqual(Data(target.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(Data(target.draftTitle.utf8), Data(document.title.utf8))
        XCTAssertEqual(target.selectedRange, checkpoint.selection)
        XCTAssertEqual(target.document?.opaqueState, document.opaqueState)
        XCTAssertEqual(target.document?.assetBaseURL, document.assetBaseURL)
        XCTAssertEqual(target.document?.capabilities, document.capabilities)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(target.source, syntax: .markdown).blocks.first?.content, embedded)
        let targetUndo = try XCTUnwrap(target.controller.textView.undoManager)
        XCTAssertFalse(targetUndo === outgoingUndo)
        XCTAssertFalse(targetUndo.canUndo)
        XCTAssertTrue(outgoingUndo.canUndo)
        XCTAssertEqual(sourceStore.writes + targetStore.writes, 0)

        outgoing.revokeEditingAuthority()
        try target.activateRetainedDraftExport(receipt)
        XCTAssertTrue(outgoing.isEditingAuthorityRevoked)
        XCTAssertFalse(target.isDraftCheckpointFrozen)
        XCTAssertFalse(target.controller.isReadOnly)
        XCTAssertTrue(target.canSave)
        XCTAssertThrowsError(try target.activateRetainedDraftExport(receipt))
        try appendNative(" target", to: target, in: window)
        XCTAssertEqual(Data(target.source.utf8), Data((checkpoint.source + " target").utf8))
        targetUndo.undo()
        XCTAssertEqual(Data(target.source.utf8), Data(checkpoint.source.utf8))
        targetUndo.redo()
        XCTAssertEqual(Data(target.source.utf8), Data((checkpoint.source + " target").utf8))
        XCTAssertEqual(Data(outgoing.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(outgoing.selectedRange, checkpoint.selection)
        XCTAssertEqual(sourceStore.writes + targetStore.writes, 0)
    }

    func testSerializedPublicationRollbackKeepsMountedUIKitDraftSelectionAndUndoRedo() async throws {
        let store = SDKUIKitStore(source: "Original שלום 😀")
        let outgoing = try await session(store)
        let holder = SDKUIKitHolder(outgoing)
        let window = try await mount(holder)
        let originalView = outgoing.controller.view
        let originalLoad = outgoing.controller.loadCount
        try appendNative(" draft e\u{301}", to: outgoing, in: window)
        let undo = try XCTUnwrap(outgoing.controller.textView.undoManager)
        XCTAssertTrue(undo.canUndo)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let exported = try outgoing.exportDraftCheckpoint(checkpoint)
        let retainedBytes = exported.bytes
        let targetStore = SDKUIKitStore(document: store.document)
        let target = NotebookEditorSession(storage: targetStore)
        let receipt = try await target.retainDraftExport(NotebookEditorDraftExport(bytes: retainedBytes))
        try target.validateRetainedDraftExport(receipt, matching: exported)
        try outgoing.validateDraftExport(exported)

        // The host refuses publication. Discard only its exact unactivated target;
        // the original visible source and its native undo stack must survive.
        try target.discardRetainedDraftExport(receipt)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        assertForeground(window, session: outgoing)
        XCTAssertTrue(outgoing.controller.view === originalView)
        XCTAssertEqual(outgoing.controller.loadCount, originalLoad)
        XCTAssertTrue(outgoing.controller.textView.undoManager === undo)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertFalse(outgoing.controller.isReadOnly)
        XCTAssertEqual(Data(outgoing.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(outgoing.selectedRange, checkpoint.selection)
        XCTAssertEqual(exported.bytes, retainedBytes)
        XCTAssertNil(target.document)
        XCTAssertNil(target.draft)
        XCTAssertNil(target.retainedDraftExport)
        XCTAssertEqual(target.source, "")
        XCTAssertFalse(target.isDraftCheckpointFrozen)
        XCTAssertFalse(target.canSave)
        XCTAssertTrue(outgoing.controller.textView.becomeFirstResponder())
        undo.undo()
        XCTAssertEqual(Data(outgoing.source.utf8), Data(store.document.source.utf8))
        undo.redo()
        XCTAssertEqual(Data(outgoing.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(store.writes + targetStore.writes, 0)
    }

    func testSameTextUIKitReloadInvalidatesExportReceiptWithoutDiscardingEitherDraft() async throws {
        let store = SDKUIKitStore(source: "Original שלום")
        let outgoing = try await session(store)
        let holder = SDKUIKitHolder(outgoing)
        let window = try await mount(holder)
        let originalView = outgoing.controller.view
        let originalLoad = outgoing.controller.loadCount
        try appendNative(" retained 😀", to: outgoing, in: window)
        let undo = try XCTUnwrap(outgoing.controller.textView.undoManager)
        let checkpoint = try outgoing.prepareDraftCheckpoint()
        let exported = try outgoing.exportDraftCheckpoint(checkpoint)
        let targetStore = SDKUIKitStore(document: store.document)
        let target = NotebookEditorSession(storage: targetStore)
        let receipt = try await target.retainDraftExport(exported)
        holder.session = target
        try await until("The original retained target must attach before its native reload") {
            target.controller.textView.window === window && outgoing.controller.textView.window == nil
        }
        assertForeground(window, session: target)
        try target.validateRetainedDraftExport(receipt, matching: exported)
        let targetLoad = target.controller.loadCount
        target.controller.load(text: target.source, folder: store.document.assetBaseURL,
            title: exported.title, meta: "", syntax: exported.syntax)
        XCTAssertTrue(target.controller.selectSourceRange(exported.selection))
        XCTAssertGreaterThan(target.controller.loadCount, targetLoad)
        XCTAssertEqual(Data(target.source.utf8), Data(exported.source.utf8))
        XCTAssertThrowsError(try target.validateRetainedDraftExport(receipt, matching: exported)) {
            XCTAssertEqual($0 as? NotebookEditorCheckpointError, .invalidRetention)
        }
        XCTAssertThrowsError(try target.activateRetainedDraftExport(receipt))
        XCTAssertThrowsError(try target.discardRetainedDraftExport(receipt),
                             "A stale receipt must not clear an independently reloaded target")
        XCTAssertNotNil(target.document)
        XCTAssertEqual(Data(target.source.utf8), Data(checkpoint.source.utf8))
        try outgoing.validateDraftExport(exported)
        try outgoing.cancelDraftCheckpoint(checkpoint)
        holder.session = outgoing
        try await until("The unretired original UIKit source must return with its existing history") {
            outgoing.controller.textView.window === window && target.controller.textView.window == nil
        }
        assertForeground(window, session: outgoing)
        XCTAssertTrue(outgoing.controller.view === originalView)
        XCTAssertEqual(outgoing.controller.loadCount, originalLoad)
        XCTAssertTrue(outgoing.controller.textView.undoManager === undo)
        XCTAssertFalse(outgoing.isEditingAuthorityRevoked)
        XCTAssertFalse(outgoing.controller.isReadOnly)
        XCTAssertEqual(outgoing.selectedRange, checkpoint.selection)
        XCTAssertTrue(outgoing.controller.textView.becomeFirstResponder())
        undo.undo()
        XCTAssertEqual(Data(outgoing.source.utf8), Data(store.document.source.utf8))
        undo.redo()
        XCTAssertEqual(Data(outgoing.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(Data(target.source.utf8), Data(checkpoint.source.utf8))
        XCTAssertEqual(store.writes + targetStore.writes, 0)
    }

}

@MainActor @Observable
private final class SDKUIKitHolder {
    var session: NotebookEditorSession
    init(_ session: NotebookEditorSession) { self.session = session }
}

@MainActor
private struct SDKUIKitRoot: View {
    let holder: SDKUIKitHolder
    var body: some View {
        NotebookEditorView(session: holder.session, showsToolbar: false)
    }
}

private enum SDKUIKitFailure: Error { case timeout, unexpectedWrite }

@MainActor
private final class SDKUIKitStore: NotebookEditorStorage {
    let document: NotebookEditorDocument
    var writes = 0

    init(source: String) {
        document = .init(documentID: "same-logical-document", projectionID: "same-projection",
                         revision: "original", title: "Original title", source: source,
                         opaqueState: Data([0, 255, 7]))
    }

    init(document: NotebookEditorDocument) {
        self.document = document
    }

    func load(documentID: String) async throws -> NotebookEditorDocument {
        guard documentID.utf8.elementsEqual(document.documentID.utf8) else {
            throw NotebookEditorStorageError.notFound
        }
        return document
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        writes += 1
        throw SDKUIKitFailure.unexpectedWrite
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        writes += 1
        throw SDKUIKitFailure.unexpectedWrite
    }
}
#endif
