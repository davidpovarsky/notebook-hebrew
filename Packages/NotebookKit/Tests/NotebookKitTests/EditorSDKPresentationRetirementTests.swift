import AppKit
import Observation
import SwiftUI
import XCTest
@testable import NotebookKit

/// Native SwiftUI mounting with an explicit content-lifetime boundary.
/// The probe observes make/dismantle of supplied content; it is not a Hanlin runtime.
@MainActor
final class EditorSDKPresentationRetirementTests: XCTestCase {
    private var windows: [NSWindow] = []

    override func tearDown() async throws {
        for window in windows {
            window.contentView = nil
            window.orderOut(nil)
            window.close()
        }
        windows.removeAll()
    }

    private func editor(_ store: PresentationRetirementStore) async throws -> NotebookEditorSession {
        _ = NSApplication.shared
        let session = NotebookEditorSession(storage: store)
        try await session.open(documentID: store.initial.documentID)
        return session
    }

    private func reference(_ session: NotebookEditorSession, instance: String = "instance-1")
        throws -> NotebookEditorEmbeddedContentReference {
        let document = try XCTUnwrap(session.document)
        return .init(documentID: document.documentID, projectionID: document.projectionID,
                     instanceID: instance, title: "Open original content")
    }

    private func mount<Content: View>(_ view: Content, width: CGFloat = 320,
                                     height: CGFloat = 160) -> NSWindow {
        let hosting = NSHostingView(rootView: view.frame(width: width, height: height))
        hosting.frame = NSRect(x: 0, y: 0, width: width, height: height)
        let window = NSWindow(contentRect: hosting.frame, styleMask: [.titled],
                              backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = hosting
        windows.append(window)
        window.orderFront(nil)
        hosting.layoutSubtreeIfNeeded()
        return window
    }

    /// Dispatch a real press/release through this test's owned AppKit window.
    /// The posted release also supports controls whose mouseDown enters native tracking.
    private func clickCenter(_ window: NSWindow) throws {
        // Focus only this owned native window; the first click must be activation,
        // not an incidental inactive-window focus transition.
        window.makeKeyAndOrderFront(nil)
        let view = try XCTUnwrap(window.contentView)
        view.layoutSubtreeIfNeeded()
        let location = view.convert(NSPoint(x: view.bounds.midX, y: view.bounds.midY), to: nil)
        func event(_ type: NSEvent.EventType) throws -> NSEvent {
            try XCTUnwrap(NSEvent.mouseEvent(with: type, location: location, modifierFlags: [],
                timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: window.windowNumber,
                context: nil, eventNumber: 0, clickCount: 1, pressure: type == .leftMouseUp ? 0 : 1))
        }
        NSApp.postEvent(try event(.leftMouseUp), atStart: false)
        window.sendEvent(try event(.leftMouseDown))
        while let release = NSApp.nextEvent(matching: .leftMouseUp, until: .distantPast,
                                           inMode: .default, dequeue: true) {
            window.sendEvent(release)
        }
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
        throw PresentationRetirementBoundaryError.timeout
    }

    private func settle() async throws {
        try await Task.sleep(for: .milliseconds(80))
        windows.forEach { $0.contentView?.layoutSubtreeIfNeeded() }
    }

    func testRevocationDismantlesActiveContentAndKeepsOriginalDraftAndUndo() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let editorWindow = mount(NotebookEditorView(session: session, showsToolbar: false),
                                 width: 620, height: 360)
        try await until("Original editor must be mounted") {
            session.controller.textView.window === editorWindow
        }
        try session.select(NSRange(location: (session.source as NSString).length, length: 0))
        try session.replaceSelection(with: " local draft")
        let source = session.source
        let baseline = session.document
        let selection = session.selectedRange
        let undo = try XCTUnwrap(session.controller.textView.undoManager)
        XCTAssertTrue(undo.canUndo, "The original native edit must create undo history")

        let reference = try reference(session)
        let lifetime = PresentationRetirementLifetime()
        var activations = 0
        session.onEvent = { if case .embeddedContentRequested = $0 { activations += 1 } }
        let contentWindow = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(contentWindow)
        try await until("Explicit activation must mount the supplied original content") {
            lifetime.created == 1
        }
        XCTAssertEqual(activations, 1)

        session.revokeEditingAuthority()
        try await until("Retirement must dismantle active content, not only cover its label") {
            lifetime.dismantled == 1
        }
        session.configuration.isReadOnly = false
        try clickCenter(contentWindow)
        try await settle()
        XCTAssertEqual(lifetime.created, 1, "Retirement cannot remount retained content")
        XCTAssertEqual(lifetime.dismantled, 1)
        XCTAssertEqual(activations, 1)
        XCTAssertEqual(session.document, baseline)
        XCTAssertEqual(session.source, source)
        XCTAssertEqual(session.selectedRange, selection)
        XCTAssertTrue(session.hasUnsavedChanges)
        XCTAssertTrue(undo.canUndo, "Presentation teardown must not erase native undo history")
        XCTAssertFalse(session.controller.textView.isEditable)
        XCTAssertEqual(store.loadCount, 1)
        XCTAssertEqual(store.writeCount, 0)
    }

    func testSynchronousActivationCallbackRetirementNeverMountsContent() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let lifetime = PresentationRetirementLifetime()
        var activations = 0
        session.onEvent = { [weak session] in
            if case .embeddedContentRequested = $0 {
                activations += 1
                session?.revokeEditingAuthority()
            }
        }
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("The original activation callback must have run") { activations == 1 }
        try await settle()
        XCTAssertTrue(session.isEditingAuthorityRevoked)
        XCTAssertEqual(lifetime.created, 0)
        XCTAssertEqual(lifetime.dismantled, 0)
        XCTAssertEqual(session.document, store.initial)
        XCTAssertEqual(session.source, store.initial.source)
        XCTAssertEqual(store.writeCount, 0)
    }

    func testRetiringOneSessionLeavesTheOtherOriginalInstanceMounted() async throws {
        let first = try await editor(PresentationRetirementStore())
        let second = try await editor(PresentationRetirementStore())
        let firstReference = try reference(first, instance: "separate-first")
        let secondReference = try reference(second, instance: "separate-second")
        let firstLifetime = PresentationRetirementLifetime()
        let secondLifetime = PresentationRetirementLifetime()
        let firstWindow = mount(NotebookEditorEmbeddedContentHost(session: first,
            reference: firstReference) { _ in PresentationRetirementProbe(lifetime: firstLifetime) })
        let secondWindow = mount(NotebookEditorEmbeddedContentHost(session: second,
            reference: secondReference) { _ in PresentationRetirementProbe(lifetime: secondLifetime) })
        try clickCenter(firstWindow)
        try clickCenter(secondWindow)
        try await until("Each authorized session must mount its own explicit instance") {
            firstLifetime.created == 1 && secondLifetime.created == 1
        }
        first.revokeEditingAuthority()
        try await until("Only the retired instance must dismantle") { firstLifetime.dismantled == 1 }
        XCTAssertEqual(secondLifetime.created, 1)
        XCTAssertEqual(secondLifetime.dismantled, 0)
        XCTAssertFalse(second.isEditingAuthorityRevoked)
        XCTAssertFalse(second.controller.isReadOnly)
        XCTAssertNotEqual(firstReference.instanceID, secondReference.instanceID)
    }

    func testReplacementSessionWithSameLogicalIdentityCannotInheritActivation() async throws {
        let first = try await editor(PresentationRetirementStore())
        let second = try await editor(PresentationRetirementStore())
        let reference = try reference(first)
        let holder = PresentationRetirementHolder(session: first)
        let lifetime = PresentationRetirementLifetime()
        let window = mount(PresentationRetirementReplacementRoot(holder: holder,
            reference: reference, lifetime: lifetime))
        try clickCenter(window)
        try await until("First owner must mount only after activation") { lifetime.created == 1 }
        holder.session = second
        try await until("Replacing the actual session must dismantle the prior owner's content") {
            lifetime.dismantled == 1
        }
        try await settle()
        XCTAssertEqual(lifetime.created, 1, "Logical identity alone does not transfer activation")
        XCTAssertFalse(first.isEditingAuthorityRevoked, "This view must not close a host-owned session")
        XCTAssertEqual(first.document, second.document)
        holder.session = first
        try await settle()
        XCTAssertEqual(lifetime.created, 1, "Returning to the earlier owner must not resurrect its local activation")
        holder.session = second
        try await settle()
        try clickCenter(window)
        try await until("The replacement session needs its own explicit activation") {
            lifetime.created == 2
        }
    }

    func testSameDocumentReloadDismantlesPriorContentAndRequiresNewActivation() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let baseline = session.document
        let lifetime = PresentationRetirementLifetime()
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("The initial original content must mount") { lifetime.created == 1 }
        let loadCount = session.controller.loadCount

        // The same provider bytes and IDs still produce a new original native load.
        try await session.open(documentID: store.initial.documentID)
        XCTAssertEqual(session.document, baseline)
        XCTAssertEqual(session.controller.loadCount, loadCount + 1)
        try await until("Same-identity reload must dismantle the old supplied content") {
            lifetime.dismantled == 1
        }
        try await settle()
        XCTAssertEqual(lifetime.created, 1, "Reload is not a fresh activation")
        XCTAssertFalse(session.isEditingAuthorityRevoked)
        XCTAssertEqual(store.loadCount, 2)
        XCTAssertEqual(store.writeCount, 0)
        XCTAssertThrowsError(try session.prepareDraftCheckpoint(),
                             "Unmounting does not prove the external renderer has drained")

        try clickCenter(window)
        try await until("The reloaded projection requires its own explicit activation") {
            lifetime.created == 2
        }
        XCTAssertEqual(lifetime.dismantled, 1)
    }

    func testSynchronousActivationCallbackSameDocumentReloadNeverMountsOldContent() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let baseline = session.document
        let loadCount = session.controller.loadCount
        let lifetime = PresentationRetirementLifetime()
        var activations = 0
        var callbackError: Error?
        session.onEvent = { [weak session] event in
            if case .embeddedContentRequested = event {
                activations += 1
                do { try session?.cancelEditing() }
                catch { callbackError = error }
            }
        }
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("The original activation callback must run") { activations == 1 }
        try await settle()
        XCTAssertNil(callbackError)
        XCTAssertEqual(session.controller.loadCount, loadCount + 1)
        XCTAssertEqual(session.document, baseline)
        XCTAssertFalse(session.isEditingAuthorityRevoked)
        XCTAssertEqual(lifetime.created, 0, "A same-ID reload inside the callback invalidates activation")
        XCTAssertEqual(lifetime.dismantled, 0)
        XCTAssertEqual(store.loadCount, 1, "Cancel uses the already retained original baseline")
        XCTAssertEqual(store.writeCount, 0)

        session.onEvent = nil
        try clickCenter(window)
        try await until("A later explicit activation may use the current original load") {
            lifetime.created == 1
        }
    }

    func testDirectNativeSameByteReloadDismantlesContentWithoutSessionEditEvent() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let baseline = try XCTUnwrap(session.document)
        let lifetime = PresentationRetirementLifetime()
        var editedEvents = 0
        session.onEvent = { if case .edited = $0 { editedEvents += 1 } }
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("The original content must mount") { lifetime.created == 1 }
        let loadCount = session.controller.loadCount

        // No provider/session install and no changed headings/stats: the actual native
        // load callback must publish its own epoch, not infer it from an edit event.
        session.controller.load(text: baseline.source, folder: baseline.assetBaseURL,
            title: baseline.title, meta: "", syntax: baseline.syntax)
        XCTAssertEqual(session.controller.loadCount, loadCount + 1)
        XCTAssertEqual(session.embeddedContentLoadCount, session.controller.loadCount)
        try await until("A direct original same-byte load must dismantle stale content") {
            lifetime.dismantled == 1
        }
        try await settle()
        XCTAssertEqual(lifetime.created, 1)
        XCTAssertEqual(editedEvents, 0)
        XCTAssertEqual(session.document, baseline)
        XCTAssertEqual(store.loadCount, 1)
        XCTAssertEqual(store.writeCount, 0)

        try clickCenter(window)
        try await until("The new native load still requires explicit activation") {
            lifetime.created == 2
        }
    }

    func testReentrantNativeLoadCompletionCannotRestorePreviousScrollMapping() async throws {
        let controller = EditorController()
        controller.load(text: String(repeating: "Original line\n", count: 80),
                        folder: nil, title: "Original", meta: "")
        let window = mount(NoteEditorView(editor: controller), width: 620, height: 360)
        try await until("The original native editor must be mounted") {
            controller.textView.window === window
        }
        let loadCount = controller.loadCount
        var replaced = false
        var staleMappingCalls = 0
        let delegate = PresentationReentrantLoadDelegate { current in
            guard !replaced else { return }
            replaced = true
            current.load(text: "Newest original note", folder: nil, title: "Newest", meta: "")
        }
        controller.delegate = delegate
        withExtendedLifetime(delegate) {
            controller.load(text: String(repeating: "Intermediate line\n", count: 80),
                folder: nil, title: "Intermediate", meta: "", keepingPlace: { index in
                    staleMappingCalls += 1
                    return index
                })
        }
        XCTAssertTrue(replaced, "The real original completion callback must re-enter loading")
        XCTAssertEqual(controller.loadCount, loadCount + 2)
        XCTAssertEqual(controller.text, "Newest original note")
        XCTAssertEqual(controller.titleText, "Newest")
        XCTAssertEqual(staleMappingCalls, 0,
                       "A previous note's mapping must not run after a newer load completed")
        XCTAssertEqual(controller.sourceSelection, NSRange(location: 0, length: 0))
        controller.delegate = nil
    }

    func testFailedSameDocumentReloadKeepsCurrentContentActivation() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let lifetime = PresentationRetirementLifetime()
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("The original content must be active") { lifetime.created == 1 }
        let loadCount = session.controller.loadCount
        let baseline = session.document
        store.rejectLoads = true

        do {
            try await session.open(documentID: store.initial.documentID)
            XCTFail("The original storage boundary must refuse the load")
        } catch {
            XCTAssertEqual(error as? PresentationRetirementBoundaryError, .loadRefused)
        }
        try await settle()
        XCTAssertEqual(session.controller.loadCount, loadCount)
        XCTAssertEqual(session.document, baseline)
        XCTAssertEqual(lifetime.created, 1)
        XCTAssertEqual(lifetime.dismantled, 0,
                       "A failed provider read does not replace the retained original load")
        XCTAssertEqual(store.loadCount, 2)
        XCTAssertEqual(store.writeCount, 0)
    }

    func testReturningToFormerProjectionRequiresExplicitActivationAgain() async throws {
        let store = PresentationRetirementStore()
        let session = try await editor(store)
        let reference = try reference(session)
        let lifetime = PresentationRetirementLifetime()
        let window = mount(NotebookEditorEmbeddedContentHost(session: session,
            reference: reference) { _ in PresentationRetirementProbe(lifetime: lifetime) })
        try clickCenter(window)
        try await until("First explicit activation") { lifetime.created == 1 }
        try await session.open(documentID: store.other.documentID)
        try await until("The previous projection must unmount") { lifetime.dismantled == 1 }
        try await session.open(documentID: store.initial.documentID)
        try await settle()
        XCTAssertEqual(lifetime.created, 1, "An old local activation is not a fresh host decision")
        try clickCenter(window)
        try await until("A new explicit activation may mount the still-authorized projection") {
            lifetime.created == 2
        }
        XCTAssertEqual(lifetime.dismantled, 1)
        XCTAssertEqual(store.loadCount, 3)
        XCTAssertEqual(store.writeCount, 0)
    }
}

@MainActor @Observable
private final class PresentationRetirementHolder {
    var session: NotebookEditorSession
    init(session: NotebookEditorSession) { self.session = session }
}

@MainActor
private struct PresentationRetirementReplacementRoot: View {
    let holder: PresentationRetirementHolder
    let reference: NotebookEditorEmbeddedContentReference
    let lifetime: PresentationRetirementLifetime
    var body: some View {
        NotebookEditorEmbeddedContentHost(session: holder.session, reference: reference) { _ in
            PresentationRetirementProbe(lifetime: lifetime)
        }
    }
}

@MainActor
private final class PresentationRetirementLifetime {
    var created = 0
    var dismantled = 0
}

@MainActor
private struct PresentationRetirementProbe: NSViewRepresentable {
    let lifetime: PresentationRetirementLifetime

    func makeCoordinator() -> PresentationRetirementLifetime { lifetime }

    func makeNSView(context: Context) -> NSView {
        lifetime.created += 1
        return NSView()
    }

    func updateNSView(_ view: NSView, context: Context) {}

    static func dismantleNSView(_ view: NSView, coordinator: PresentationRetirementLifetime) {
        coordinator.dismantled += 1
    }
}

private enum PresentationRetirementBoundaryError: Error, Equatable { case timeout, unexpectedWrite, loadRefused }

@MainActor
private final class PresentationRetirementStore: NotebookEditorStorage {
    let initial = NotebookEditorDocument(documentID: "presentation-original", projectionID: "block-original",
        revision: "v1", title: "Original", source: "# Retained\nשלום English")
    let other = NotebookEditorDocument(documentID: "presentation-other", projectionID: "block-other",
        revision: "v2", title: "Other", source: "Other original projection")
    var loadCount = 0
    var writeCount = 0
    var rejectLoads = false

    func load(documentID: String) async throws -> NotebookEditorDocument {
        loadCount += 1
        if rejectLoads { throw PresentationRetirementBoundaryError.loadRefused }
        if documentID == initial.documentID { return initial }
        if documentID == other.documentID { return other }
        throw NotebookEditorStorageError.notFound
    }

    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        writeCount += 1
        throw PresentationRetirementBoundaryError.unexpectedWrite
    }

    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        writeCount += 1
        throw PresentationRetirementBoundaryError.unexpectedWrite
    }
}

/// Explicit legacy delegate boundary; every rendered editor and load above is original.
@MainActor
private final class PresentationReentrantLoadDelegate: EditorControllerDelegate {
    let didLoad: (EditorController) -> Void
    init(didLoad: @escaping (EditorController) -> Void) { self.didLoad = didLoad }
    func editorDocumentDidLoad(_ editor: EditorController) { didLoad(editor) }
    func editorTextDidChange(_ editor: EditorController) {}
    func editorTitleDidChange(_ editor: EditorController) {}
    func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
    func editor(_ editor: EditorController, quickLook url: URL) {}
    func editor(_ editor: EditorController, commitTitle title: String) {}
    func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
    func editor(_ editor: EditorController, resolve target: String) -> URL? { nil }
    func editorNoteName(_ editor: EditorController) -> String { editor.titleText }
}
