import AppKit
import Observation
import SwiftUI
import XCTest
@testable import NotebookKit

/// These are real original SwiftUI/AppKit hosts. Storage is an explicit in-memory
/// boundary fixture; these cases do not claim a live shared provider or iOS runtime.
@MainActor
final class EditorSDKHostIdentityTests: XCTestCase {
    private var windows: [NSWindow] = []

    override func tearDown() async throws {
        for window in windows {
            window.makeFirstResponder(nil)
            window.contentView = nil
            window.orderOut(nil)
            window.close()
        }
        windows.removeAll()
    }

    private func session(_ store: HostIdentityStore) async throws -> NotebookEditorSession {
        _ = NSApplication.shared
        let session = NotebookEditorSession(storage: store)
        try await session.open(documentID: store.initial.documentID)
        return session
    }

    private func window<Content: View>(_ content: Content) -> NSWindow {
        let hosting = NSHostingView(rootView: content.frame(width: 840, height: 420))
        hosting.frame = NSRect(x: 0, y: 0, width: 840, height: 420)
        let window = NSWindow(contentRect: hosting.frame, styleMask: [.titled],
                              backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = hosting
        windows.append(window)
        window.makeKeyAndOrderFront(nil)
        hosting.layoutSubtreeIfNeeded()
        return window
    }

    private func until(_ message: String, _ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(3)
        repeat {
            windows.forEach { $0.contentView?.layoutSubtreeIfNeeded() }
            if condition() { return }
            try await Task.sleep(for: .milliseconds(10))
        } while Date() < deadline
        XCTFail(message, file: file, line: line)
        throw HostIdentityFailure.timeout
    }

    private func undo(_ session: NotebookEditorSession) throws -> UndoManager {
        let manager = try XCTUnwrap(session.controller.textView.undoManager)
        // Explicit original native groups make each edit one deterministic step.
        manager.groupsByEvent = false
        return manager
    }

    private func append(_ value: String, to session: NotebookEditorSession) throws {
        try session.select(NSRange(location: (session.source as NSString).length, length: 0))
        let manager = try undo(session)
        manager.beginUndoGrouping()
        defer { manager.endUndoGrouping() }
        try session.replaceSelection(with: value)
    }

    private func windowHistory(_ window: NSWindow) throws -> HostIdentityWindowHistory {
        let manager = try XCTUnwrap(window.undoManager)
        manager.groupsByEvent = false
        let marker = HostIdentityWindowHistory()
        manager.beginUndoGrouping()
        marker.value = 1
        manager.registerUndo(withTarget: marker) { $0.value = 0 }
        manager.endUndoGrouping()
        return marker
    }

    func testReplacementAtSameSwiftUIPositionUsesNewOriginalController() async throws {
        let firstStore = HostIdentityStore(source: "# שלום\nFirst")
        let secondStore = HostIdentityStore(source: "# English\nSecond")
        let first = try await session(firstStore)
        let second = try await session(secondStore)
        XCTAssertEqual(first.document?.documentID, second.document?.documentID)
        XCTAssertEqual(first.document?.projectionID, second.document?.projectionID)
        let holder = HostIdentityHolder(first)
        let window = window(HostIdentityRoot(holder: holder))
        try await until("First original controller is visibly mounted") {
            first.controller.textView.window === window
        }
        try append(" first draft", to: first)
        let retained = first.source
        let selection = first.selectedRange

        // No caller .id(), wrapper replacement or hand-installed native view.
        holder.session = second
        try await until("The same SwiftUI position must show the replacement controller") {
            second.controller.textView.window === window
                && first.controller.textView.window == nil
        }
        try append(" second draft", to: second)
        XCTAssertEqual(first.source, retained)
        XCTAssertEqual(first.selectedRange, selection)
        XCTAssertEqual(second.source, secondStore.initial.source + " second draft")
        XCTAssertFalse(first.isEditingAuthorityRevoked, "The host still owns the retained session")
        XCTAssertEqual(firstStore.writes + secondStore.writes, 0)
    }

    func testMountedCheckpointTargetStartsFreshHistoryAndRetainsRetiredDraft() async throws {
        let store = HostIdentityStore(source: "Original שלום")
        let source = try await session(store)
        let holder = HostIdentityHolder(source)
        let window = window(HostIdentityRoot(holder: holder))
        try await until("Original source is mounted") { source.controller.textView.window === window }
        try append(" retained draft", to: source)
        let originalUndo = try undo(source)
        let draft = source.source
        let selected = source.selectedRange
        XCTAssertTrue(originalUndo.canUndo)

        let checkpoint = try source.prepareDraftCheckpoint()
        let target = NotebookEditorSession(storage: store)
        let receipt = try await target.retainDraftCheckpoint(checkpoint, from: source)
        try source.completeDraftCheckpointTransfer(checkpoint, retainedBy: target, receipt: receipt)
        holder.session = target
        try await until("Accepted original target replaces the source presentation") {
            target.controller.textView.window === window
                && source.controller.textView.window == nil
        }
        let targetUndo = try undo(target)
        XCTAssertFalse(targetUndo.canUndo, "A new target must not borrow the retired editor's actions")
        XCTAssertTrue(originalUndo.canUndo, "Retirement retains the original owner's history")
        XCTAssertEqual(source.source, draft)
        XCTAssertEqual(target.source, draft)
        XCTAssertEqual(target.selectedRange, selected)
        XCTAssertTrue(source.isEditingAuthorityRevoked)
        XCTAssertFalse(target.isEditingAuthorityRevoked)
        XCTAssertEqual(store.writes, 0)

        try append(" target edit", to: target)
        targetUndo.undo()
        XCTAssertEqual(target.source, draft)
        XCTAssertEqual(source.source, draft)
        targetUndo.redo()
        XCTAssertEqual(target.source, draft + " target edit")
        try await target.save()
        XCTAssertEqual(store.writes, 1)
        XCTAssertEqual(store.current.source, target.source)
        XCTAssertFalse(target.hasUnsavedChanges)
        XCTAssertEqual(source.source, draft)
    }

    func testReplacingOnePaneKeepsPeerAndWindowUndoWhileRetainedSessionCanReturn() async throws {
        let firstStore = HostIdentityStore(source: "First")
        let peerStore = HostIdentityStore(source: "Peer")
        let targetStore = HostIdentityStore(source: "Target")
        let first = try await session(firstStore)
        let peer = try await session(peerStore)
        let target = try await session(targetStore)
        let firstHolder = HostIdentityHolder(first)
        let peerHolder = HostIdentityHolder(peer)
        let window = window(HStack {
            HostIdentityRoot(holder: firstHolder)
            HostIdentityRoot(holder: peerHolder)
        })
        try await until("Two independent original SDK editors share one real window") {
            first.controller.textView.window === window && peer.controller.textView.window === window
        }
        let unrelatedHistory = try windowHistory(window)
        try append(" A", to: first)
        try append(" B", to: peer)
        let firstUndo = try undo(first)
        let peerUndo = try undo(peer)
        let firstSelection = first.selectedRange

        firstHolder.session = target
        try await until("Only the replaced pane changes native ownership") {
            target.controller.textView.window === window && first.controller.textView.window == nil
        }
        XCTAssertTrue(peer.controller.textView.window === window)
        XCTAssertFalse(try undo(target).canUndo)
        XCTAssertTrue(peerUndo.canUndo, "Replacing one pane must not clear the other pane")
        XCTAssertTrue(firstUndo.canUndo, "A retained source keeps its native history")
        XCTAssertTrue(try XCTUnwrap(window.undoManager).canUndo,
                      "Unrelated native window history must not be cleared")

        peerUndo.undo()
        XCTAssertEqual(peer.source, peerStore.initial.source)
        XCTAssertEqual(first.source, firstStore.initial.source + " A")
        XCTAssertEqual(target.source, targetStore.initial.source)
        firstHolder.session = first
        try await until("The retained original controller returns without a reload") {
            first.controller.textView.window === window && target.controller.textView.window == nil
        }
        XCTAssertEqual(first.selectedRange, firstSelection)
        firstUndo.undo()
        XCTAssertEqual(first.source, firstStore.initial.source)
        XCTAssertEqual(peer.source, peerStore.initial.source)
        firstUndo.redo()
        peerUndo.redo()
        XCTAssertEqual(first.source, firstStore.initial.source + " A")
        XCTAssertEqual(peer.source, peerStore.initial.source + " B")

        try XCTUnwrap(window.undoManager).undo()
        XCTAssertEqual(unrelatedHistory.value, 0)
        XCTAssertEqual(first.source, firstStore.initial.source + " A")
        XCTAssertEqual(peer.source, peerStore.initial.source + " B")
        XCTAssertEqual(firstStore.writes + peerStore.writes + targetStore.writes, 0)
    }

    func testOpeningAnotherDocumentClearsOnlyCurrentSessionNativeHistory() async throws {
        let store = HostIdentityStore(source: "Opening")
        let peerStore = HostIdentityStore(source: "Peer")
        let current = try await session(store)
        let peer = try await session(peerStore)
        let holder = HostIdentityHolder(current)
        let peerHolder = HostIdentityHolder(peer)
        let window = window(HStack {
            HostIdentityRoot(holder: holder)
            HostIdentityRoot(holder: peerHolder)
        })
        try await until("Both source controllers are mounted") {
            current.controller.textView.window === window && peer.controller.textView.window === window
        }
        let unrelatedHistory = try windowHistory(window)
        let originalView = current.controller.view
        try append(" current draft", to: current)
        try append(" peer draft", to: peer)
        let currentUndo = try undo(current)
        let peerUndo = try undo(peer)
        try await current.open(documentID: store.other.documentID, discardingUnsavedChanges: true)
        XCTAssertTrue(current.controller.view === originalView)
        XCTAssertTrue(current.controller.textView.window === window)
        XCTAssertFalse(currentUndo.canUndo, "An explicit document replacement resets only this owner")
        XCTAssertTrue(peerUndo.canUndo)
        XCTAssertEqual(current.source, store.other.source)
        peerUndo.undo()
        XCTAssertEqual(peer.source, peerStore.initial.source)
        try XCTUnwrap(window.undoManager).undo()
        XCTAssertEqual(unrelatedHistory.value, 0)
        XCTAssertEqual(current.source, store.other.source)
        XCTAssertEqual(store.writes + peerStore.writes, 0)
    }

    func testOriginalTitleFieldEditorUsesTheCurrentSessionUndoOwner() async throws {
        let firstStore = HostIdentityStore(source: "First")
        let secondStore = HostIdentityStore(source: "Second")
        let first = try await session(firstStore)
        let second = try await session(secondStore)
        let firstHolder = HostIdentityHolder(first)
        let secondHolder = HostIdentityHolder(second)
        let window = window(HStack {
            HostIdentityRoot(holder: firstHolder)
            HostIdentityRoot(holder: secondHolder)
        })
        try await until("Both original title owners are mounted") {
            first.controller.textView.window === window && second.controller.textView.window === window
        }
        let unrelatedHistory = try windowHistory(window)
        try append(" body A", to: first)
        try append(" body B", to: second)
        let firstBody = first.source
        let secondBody = second.source
        first.controller.focusTitle()
        try await until("Original AppKit field editor is active") {
            first.controller.textView.titleField.currentEditor() is TitleFieldEditor
        }
        let firstTitle = try XCTUnwrap(first.controller.textView.titleField.currentEditor() as? TitleFieldEditor)
        let firstUndo = try undo(first)
        XCTAssertTrue(firstTitle.undoManager === firstUndo)
        XCTAssertFalse(firstTitle.undoManager === second.controller.textView.undoManager)
        let initialTitle = firstTitle.string
        firstUndo.beginUndoGrouping()
        firstTitle.insertText("כותרת ראשונה", replacementRange: NSRange(location: 0, length: (firstTitle.string as NSString).length))
        firstTitle.breakUndoCoalescing()
        firstUndo.endUndoGrouping()
        XCTAssertEqual(firstTitle.string, "כותרת ראשונה")
        firstUndo.undo()
        XCTAssertEqual(firstTitle.string, initialTitle)
        firstUndo.redo()
        XCTAssertEqual(firstTitle.string, "כותרת ראשונה")
        XCTAssertEqual(first.source, firstBody)
        XCTAssertEqual(second.source, secondBody)

        window.makeFirstResponder(nil)
        second.controller.focusTitle()
        try await until("The peer uses its own original field editor") {
            second.controller.textView.titleField.currentEditor() is TitleFieldEditor
        }
        let secondTitle = try XCTUnwrap(second.controller.textView.titleField.currentEditor() as? TitleFieldEditor)
        let secondUndo = try undo(second)
        XCTAssertTrue(secondTitle.undoManager === secondUndo)
        XCTAssertFalse(secondTitle.undoManager === firstUndo)
        secondUndo.beginUndoGrouping()
        secondTitle.insertText("Second title", replacementRange: NSRange(location: 0, length: (secondTitle.string as NSString).length))
        secondTitle.breakUndoCoalescing()
        secondUndo.endUndoGrouping()
        secondUndo.undo()
        XCTAssertEqual(secondTitle.string, initialTitle)
        secondUndo.redo()
        XCTAssertEqual(secondTitle.string, "Second title")
        XCTAssertEqual(first.controller.titleText, "כותרת ראשונה")
        XCTAssertEqual(first.source, firstBody)
        XCTAssertEqual(second.source, secondBody)
        window.makeFirstResponder(nil)
        try XCTUnwrap(window.undoManager).undo()
        XCTAssertEqual(unrelatedHistory.value, 0)
        XCTAssertEqual(first.controller.titleText, "כותרת ראשונה")
        XCTAssertEqual(second.controller.titleText, "Second title")
        XCTAssertEqual(first.source, firstBody)
        XCTAssertEqual(second.source, secondBody)
        XCTAssertEqual(firstStore.writes + secondStore.writes, 0)
    }

    func testLegacyNativeEditorKeepsWindowUndoAuthority() throws {
        _ = NSApplication.shared
        let controller = EditorController()
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 620, height: 360),
                              styleMask: [.titled], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = controller.view
        windows.append(window)
        window.makeKeyAndOrderFront(nil)
        XCTAssertTrue(controller.textView.window === window)
        XCTAssertTrue(controller.textView.undoManager === window.undoManager,
                      "The ordinary Notebook editor must retain its original window/file history")
        let marker = try windowHistory(window)
        try XCTUnwrap(controller.textView.undoManager).undo()
        XCTAssertEqual(marker.value, 0)
    }
}

@MainActor @Observable
private final class HostIdentityHolder {
    var session: NotebookEditorSession
    init(_ session: NotebookEditorSession) { self.session = session }
}

@MainActor
private struct HostIdentityRoot: View {
    let holder: HostIdentityHolder
    var body: some View {
        NotebookEditorView(session: holder.session, showsToolbar: false)
    }
}

@MainActor
private final class HostIdentityWindowHistory: NSObject {
    var value = 0
}

private enum HostIdentityFailure: Error { case timeout, unexpectedCreate }

@MainActor
private final class HostIdentityStore: NotebookEditorStorage {
    let initial: NotebookEditorDocument
    let other: NotebookEditorDocument
    var current: NotebookEditorDocument
    var writes = 0

    init(source: String) {
        initial = .init(documentID: "same-logical-document", projectionID: "same-projection",
                        revision: "original", title: "Original title", source: source,
                        opaqueState: Data([0, 255, 7]))
        current = initial
        other = .init(documentID: "other-logical-document", projectionID: "other-projection",
                      revision: "other-original", title: "Other title", source: "Another document")
    }

    func load(documentID: String) async throws -> NotebookEditorDocument {
        if documentID.utf8.elementsEqual(initial.documentID.utf8) { return current }
        if documentID.utf8.elementsEqual(other.documentID.utf8) { return other }
        throw NotebookEditorStorageError.notFound
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        writes += 1
        throw HostIdentityFailure.unexpectedCreate
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        guard basedOn.documentID.utf8.elementsEqual(current.documentID.utf8),
              basedOn.projectionID.utf8.elementsEqual(current.projectionID.utf8),
              basedOn.revision.utf8.elementsEqual(current.revision.utf8) else {
            throw NotebookEditorStorageError.conflict(currentRevision: current.revision)
        }
        writes += 1
        current = .init(documentID: current.documentID, projectionID: current.projectionID,
                        revision: changes.operationID.uuidString,
                        title: changes.title ?? current.title, source: changes.source ?? current.source,
                        syntax: current.syntax, assetBaseURL: current.assetBaseURL,
                        opaqueState: current.opaqueState, capabilities: current.capabilities)
        return current
    }
}
