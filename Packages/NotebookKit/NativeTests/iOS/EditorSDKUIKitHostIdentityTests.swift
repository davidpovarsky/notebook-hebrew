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
