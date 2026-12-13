#if os(iOS)
import Observation
import SwiftUI
import UIKit
import XCTest
import NotesRichImport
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


    private let contentIdentifier = "notebook-sdk-original-reload-content"
    private var lastActivationLookup: [String: Any] = [:]

    private func mountContent(_ session: NotebookEditorSession,
                              reference: NotebookEditorEmbeddedContentReference,
                              lifetime: SDKUIKitContentLifetime) async throws -> UIWindow {
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        if let previous = scene.windows.first(where: \.isKeyWindow) {
            previousKeyWindows.append(previous)
        }
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        window.rootViewController = UIHostingController(rootView:
            SDKUIKitContentRoot(session: session, reference: reference,
                                lifetime: lifetime, identifier: contentIdentifier))
        windows.append(window)
        window.makeKeyAndVisible()
        try await until("The actual original editor and content host must own the foreground window") {
            UIApplication.shared.applicationState == .active &&
                scene.activationState == .foregroundActive && window.isKeyWindow &&
                !window.isHidden && session.controller.textView.window === window
        }
        assertForeground(window, session: session)
        return window
    }

    private func contentReference(_ session: NotebookEditorSession) throws
        -> NotebookEditorEmbeddedContentReference {
        let document = try XCTUnwrap(session.document)
        return .init(documentID: document.documentID, projectionID: document.projectionID,
                     instanceID: "original-reload-instance", title: "Original reload content",
                     fallbackSummary: "Explicit original host boundary")
    }

    private func activationElements(in window: UIWindow) -> [NSObject] {
        var pending: [NSObject] = [window]
        var visited = Set<ObjectIdentifier>()
        var matches: [NSObject] = []
        var identifierHitCount = 0
        var identifierHits: [[String: Any]] = []
        var containerPrefix: [[String: Any]] = []
        var accessibilityArrayDropCount = 0
        var automationArrayDropCount = 0
        var indexedElementDropCount = 0
        var skippedIndexedContainerCount = 0
        var unknownIndexedCountContainerCount = 0
        while let object = pending.popLast(), visited.count < 1024 {
            guard visited.insert(ObjectIdentifier(object)).inserted else { continue }
            if (object as? UIAccessibilityIdentification)?.accessibilityIdentifier == contentIdentifier,
               object.isAccessibilityElement, object.accessibilityTraits.contains(.button),
               !object.accessibilityTraits.contains(.notEnabled),
               !object.accessibilityFrame.isEmpty, !object.accessibilityFrame.isInfinite {
                matches.append(object)
            }
            // Observe only this owned window's existing public traversal. The exact
            // eligibility predicate above and the native action below are unchanged.
            if (object as? UIAccessibilityIdentification)?.accessibilityIdentifier == contentIdentifier {
                identifierHitCount += 1
                if identifierHits.count < 64 {
                    let frame = object.accessibilityFrame
                    identifierHits.append([
                        "class": String(reflecting: type(of: object)),
                        "isAccessibilityElement": object.isAccessibilityElement,
                        "isButton": object.accessibilityTraits.contains(.button),
                        "isEnabled": !object.accessibilityTraits.contains(.notEnabled),
                        "frameIsEmpty": frame.isEmpty, "frameIsInfinite": frame.isInfinite,
                        "frame": NSCoder.string(for: frame)
                    ])
                }
            }
            if let view = object as? UIView { pending.append(contentsOf: view.subviews) }
            let accessibilityValues = object.accessibilityElements ?? []
            let accessibilityNodes = accessibilityValues.compactMap { $0 as? NSObject }
            let accessibilityDrops = accessibilityValues.count - accessibilityNodes.count
            accessibilityArrayDropCount += accessibilityDrops
            pending.append(contentsOf: accessibilityNodes)

            // SwiftUI can expose existing test elements separately from accessibilityElements.
            // Read that public path without setting it or creating an activation proxy.
            let automationValues = object.automationElements ?? []
            let automationNodes = automationValues.compactMap { $0 as? NSObject }
            let automationDrops = automationValues.count - automationNodes.count
            automationArrayDropCount += automationDrops
            pending.append(contentsOf: automationNodes)

            let count = object.accessibilityElementCount()
            let indexedCountIsNotFound = count == NSNotFound
            let indexedCountIsNegative = count < 0
            let hasUnknownIndexedCount = indexedCountIsNotFound || indexedCountIsNegative
            let skipsIndexedElements = !hasUnknownIndexedCount && count > 1024
            var indexedDrops = 0
            if hasUnknownIndexedCount {
                // A non-count value is not proof that this path has no children.
                unknownIndexedCountContainerCount += 1
            } else if count > 0 && count <= 1024 {
                for index in 0..<count {
                    if let element = object.accessibilityElement(at: index) as? NSObject {
                        pending.append(element)
                    } else {
                        indexedDrops += 1
                    }
                }
            } else if skipsIndexedElements {
                skippedIndexedContainerCount += 1
            }
            indexedElementDropCount += indexedDrops
            if containerPrefix.count < 20 {
                containerPrefix.append([
                    "class": String(reflecting: type(of: object)),
                    "identifier": (object as? UIAccessibilityIdentification)?.accessibilityIdentifier ?? "<nil>",
                    "accessibilityArrayValueCount": accessibilityValues.count,
                    "accessibilityArrayNonNSObjectCount": accessibilityDrops,
                    "automationArrayValueCount": automationValues.count,
                    "automationArrayNonNSObjectCount": automationDrops,
                    "indexedReportedCount": count,
                    "indexedCountIsNotFound": indexedCountIsNotFound,
                    "indexedCountIsNegative": indexedCountIsNegative,
                    "indexedSkippedForLimit": skipsIndexedElements,
                    "indexedMissingOrNonNSObjectCount": indexedDrops
                ])
            }
        }
        let traversalMayBeIncomplete = visited.count >= 1024 || !pending.isEmpty ||
            accessibilityArrayDropCount > 0 || automationArrayDropCount > 0 ||
            indexedElementDropCount > 0 || skippedIndexedContainerCount > 0 ||
            unknownIndexedCountContainerCount > 0
        lastActivationLookup = [
            "expectedIdentifier": contentIdentifier, "visitedCount": visited.count,
            "pendingCount": pending.count, "traversalLimit": 1024,
            "traversalMayBeIncomplete": traversalMayBeIncomplete,
            "matchesRejectedForIncompleteTraversal": traversalMayBeIncomplete && !matches.isEmpty,
            "accessibilityArrayNonNSObjectCount": accessibilityArrayDropCount,
            "automationArrayNonNSObjectCount": automationArrayDropCount,
            "indexedMissingOrNonNSObjectCount": indexedElementDropCount,
            "indexedSkippedContainerCount": skippedIndexedContainerCount,
            "unknownIndexedCountContainerCount": unknownIndexedCountContainerCount,
            "identifierHitCount": identifierHitCount, "eligibleCount": matches.count,
            "identifierHits": identifierHits, "retainedIdentifierHitLimit": 64,
            "containerPrefix": containerPrefix, "retainedContainerLimit": 20
        ]
        // A known loss or unknown indexed count cannot establish a unique native match.
        return traversalMayBeIncomplete ? [] : matches
    }

    private func activateContent(in window: UIWindow,
                                 session: NotebookEditorSession) async throws {
        assertForeground(window, session: session)
        var candidate: NSObject?
        lastActivationLookup = [:]
        do {
            try await until("The actual original SwiftUI activation button must expose one native element") {
                let matches = self.activationElements(in: window)
                candidate = matches.count == 1 ? matches[0] : nil
                return candidate != nil
            }
        } catch {
            var facts = lastActivationLookup
            facts["applicationActive"] = UIApplication.shared.applicationState == .active
            facts["sceneForegroundActive"] = window.windowScene?.activationState == .foregroundActive
            facts["keyWindow"] = window.isKeyWindow
            facts["windowHidden"] = window.isHidden
            facts["editorAttachedToOwnedWindow"] = session.controller.textView.window === window
            facts["editorDescendsFromOwnedWindow"] = session.controller.view.isDescendant(of: window)
            facts["windowFrame"] = NSCoder.string(for: window.frame)
            if let data = try? JSONSerialization.data(withJSONObject: facts, options: [.sortedKeys]) {
                let attachment = XCTAttachment(data: data, uniformTypeIdentifier: "public.json")
                attachment.name = "original-owned-window-activation-lookup"
                attachment.lifetime = .keepAlways
                add(attachment)
            }
            throw error
        }
        let element = try XCTUnwrap(candidate)
        // The wait above can suspend; the exact owned native window must still be authoritative.
        guard UIApplication.shared.applicationState == .active,
              window.windowScene?.activationState == .foregroundActive,
              window.isKeyWindow, !window.isHidden,
              session.controller.textView.window === window,
              session.controller.view.isDescendant(of: window) else {
            XCTFail("The original activation window lost foreground ownership during the wait")
            throw SDKUIKitFailure.activationRefused
        }
        // Invoke the original native accessibility action, never the session callback directly.
        // A refused action remains a failure; there is no synthetic activation fallback.
        guard element.accessibilityActivate() else {
            XCTFail("The actual original native button refused activation")
            throw SDKUIKitFailure.activationRefused
        }
    }

    private func settleContent() async throws {
        for _ in 0..<8 {
            windows.forEach { $0.layoutIfNeeded() }
            try await Task.sleep(for: .milliseconds(20))
        }
    }


    func testSameDocumentUIKitReloadDismantlesContentUntilNewExplicitActivation() async throws {
        let store = SDKUIKitStore(source: "# Retained\nשלום English")
        let editor = try await session(store)
        let baseline = try XCTUnwrap(editor.document)
        let reference = try contentReference(editor)
        let lifetime = SDKUIKitContentLifetime()
        let window = try await mountContent(editor, reference: reference, lifetime: lifetime)
        try await activateContent(in: window, session: editor)
        try await until("The actual supplied UIKit content must attach to the owned window") {
            lifetime.created == 1 && lifetime.probes.count == 1 &&
                lifetime.probes.first?.view?.window === window
        }
        let firstProbe = try XCTUnwrap(lifetime.probes.first)
        let load = editor.controller.loadCount

        try await editor.open(documentID: baseline.documentID)
        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(editor.controller.loadCount, load + 1)
        XCTAssertEqual(editor.embeddedContentLoadCount, editor.controller.loadCount)
        try await until("A successful same-ID reload must retire the previous supplied UIView") {
            lifetime.dismantled == 1 && firstProbe.view?.window == nil
        }
        try await settleContent()
        XCTAssertEqual(lifetime.created, 1)
        XCTAssertFalse(editor.isEditingAuthorityRevoked)
        XCTAssertEqual(store.writes, 0)
        XCTAssertThrowsError(try editor.prepareDraftCheckpoint(),
                             "Unmounting alone does not attest to the external owner's drain")

        try await activateContent(in: window, session: editor)
        try await until("Only a new explicit activation may mount the reloaded projection") {
            lifetime.created == 2 && lifetime.probes.count == 2 &&
                lifetime.probes.last?.view?.window === window
        }
        XCTAssertNil(firstProbe.view?.window)
        XCTAssertEqual(lifetime.dismantled, 1)
        assertForeground(window, session: editor)
    }

    func testDirectSameByteUIKitLoadRetiresContentWithoutSessionEditedEvent() async throws {
        let store = SDKUIKitStore(source: "# Same native bytes\nשלום e\u{301}")
        let editor = try await session(store)
        let baseline = try XCTUnwrap(editor.document)
        let lifetime = SDKUIKitContentLifetime()
        var editedEvents = 0
        editor.onEvent = { if case .edited = $0 { editedEvents += 1 } }
        let window = try await mountContent(editor, reference: contentReference(editor),
                                            lifetime: lifetime)
        try await activateContent(in: window, session: editor)
        try await until("The actual supplied UIKit content must attach to the owned window") {
            lifetime.created == 1 && lifetime.probes.count == 1 &&
                lifetime.probes.first?.view?.window === window
        }
        let firstProbe = try XCTUnwrap(lifetime.probes.first)
        let load = editor.controller.loadCount

        editor.controller.load(text: baseline.source, folder: baseline.assetBaseURL,
                               title: baseline.title, meta: "", syntax: baseline.syntax)
        XCTAssertEqual(editor.controller.loadCount, load + 1)
        XCTAssertEqual(editor.embeddedContentLoadCount, editor.controller.loadCount)
        try await until("A public same-byte native load must retire the old supplied content") {
            lifetime.dismantled == 1 && firstProbe.view?.window == nil
        }
        try await settleContent()
        XCTAssertEqual(lifetime.created, 1)
        XCTAssertEqual(editedEvents, 0)
        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(Data(editor.source.utf8), Data(baseline.source.utf8))
        XCTAssertEqual(store.writes, 0)

        try await activateContent(in: window, session: editor)
        try await until("The completed native load still needs a new explicit activation") {
            lifetime.created == 2 && lifetime.probes.count == 2 &&
                lifetime.probes.last?.view?.window === window
        }
        XCTAssertNil(firstProbe.view?.window)
        XCTAssertEqual(lifetime.dismantled, 1)
        assertForeground(window, session: editor)
    }

    func testSynchronousUIKitActivationReloadNeverMountsRetiredContent() async throws {
        let store = SDKUIKitStore(source: "Original activation שלום")
        let editor = try await session(store)
        let baseline = try XCTUnwrap(editor.document)
        let load = editor.controller.loadCount
        let lifetime = SDKUIKitContentLifetime()
        var activations = 0
        var callbackError: Error?
        editor.onEvent = { [weak editor] event in
            if case .embeddedContentRequested = event {
                activations += 1
                do { try editor?.cancelEditing() }
                catch { callbackError = error }
            }
        }
        let window = try await mountContent(editor, reference: contentReference(editor),
                                            lifetime: lifetime)
        try await activateContent(in: window, session: editor)
        try await until("The original activation callback must actually run") { activations == 1 }
        try await settleContent()
        XCTAssertNil(callbackError)
        XCTAssertEqual(editor.document, baseline)
        XCTAssertEqual(editor.controller.loadCount, load + 1)
        XCTAssertEqual(editor.embeddedContentLoadCount, editor.controller.loadCount)
        XCTAssertFalse(editor.isEditingAuthorityRevoked)
        XCTAssertEqual(lifetime.created, 0)
        XCTAssertTrue(lifetime.probes.isEmpty)
        XCTAssertEqual(lifetime.dismantled, 0)
        XCTAssertEqual(store.writes, 0)

        editor.onEvent = nil
        try await activateContent(in: window, session: editor)
        try await until("A later explicit activation may attach the current content to the owned window") {
            lifetime.created == 1 && lifetime.probes.count == 1 &&
                lifetime.probes.first?.view?.window === window
        }
        assertForeground(window, session: editor)
    }

    func testReentrantUIKitLoadCompletionCannotRestoreSupersededScrollMapping() async throws {
        let store = SDKUIKitStore(source: String(repeating: "Original line\n", count: 80))
        let editor = try await session(store)
        let window = try await mount(SDKUIKitHolder(editor))
        let controller = editor.controller
        let load = controller.loadCount
        var reentered = false
        var staleMappingCalls = 0
        let delegate = SDKUIKitReentrantLoadDelegate { current in
            guard !reentered else { return }
            reentered = true
            current.load(text: "Newest original UIKit note", folder: nil,
                         title: "Newest", meta: "")
        }
        controller.delegate = delegate
        defer { controller.delegate = editor }
        withExtendedLifetime(delegate) {
            controller.load(text: String(repeating: "Intermediate line\n", count: 80),
                folder: nil, title: "Intermediate", meta: "", keepingPlace: { index in
                    staleMappingCalls += 1
                    return index
                })
        }
        XCTAssertTrue(reentered)
        XCTAssertEqual(controller.loadCount, load + 2)
        XCTAssertEqual(controller.text, "Newest original UIKit note")
        XCTAssertEqual(controller.titleText, "Newest")
        XCTAssertEqual(staleMappingCalls, 0,
                       "A superseded native load must not map the newly loaded note's scroll position")
        XCTAssertEqual(controller.sourceSelection, NSRange(location: 0, length: 0))
        XCTAssertEqual(store.writes, 0)
        assertForeground(window, session: editor)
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

    private func assertNativeTableCaret(_ view: MarkdownTextView, editor: EditorController,
                                        at index: Int, file: StaticString = #filePath,
                                        line: UInt = #line) throws {
        let position = try XCTUnwrap(view.position(from: view.beginningOfDocument, offset: index),
                                     file: file, line: line)
        let expected = try XCTUnwrap(editor.tableCaretRect(at: index), file: file, line: line)
        let actual = view.caretRect(for: position)
        XCTAssertEqual(actual.minX, expected.minX, accuracy: 0.01, file: file, line: line)
        XCTAssertEqual(actual.minY, expected.minY, accuracy: 0.01, file: file, line: line)
        XCTAssertEqual(actual.width, expected.width, accuracy: 0.01, file: file, line: line)
        XCTAssertEqual(actual.height, expected.height, accuracy: 0.01, file: file, line: line)
        XCTAssertGreaterThan(actual.height, 0, file: file, line: line)
    }

    func testUIKitTableCaretUsesRequestedPositionWithoutChangingSelection() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        let source = "| שלום | hello |\n| --- | --- |\n| אבגד | world |\n"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        XCTAssertTrue(view.becomeFirstResponder())
        let text = source as NSString
        let selected = NSRange(location: text.range(of: "שלום").location + 1, length: 0)
        try value.select(selected)
        try await until("The original grid must be laid out in its focused UIKit host") {
            editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
        }
        assertForeground(window, session: value)
        let current = try XCTUnwrap(editor.tableCaretRect(at: selected.location))
        let other = text.range(of: "world").location + 2
        let requested = try XCTUnwrap(editor.tableCaretRect(at: other))
        XCTAssertGreaterThan(abs(current.midY - requested.midY), 5,
                             "The requested cell must differ physically from the selected cell")
        let load = editor.loadCount
        for index in [text.range(of: "שלום").location, text.range(of: "שלום").upperBound,
                      text.range(of: "hello").location + 2, other] {
            try assertNativeTableCaret(view, editor: editor, at: index)
            XCTAssertEqual(view.selectedRange, selected)
            XCTAssertEqual(value.selectedRange, selected)
        }
        XCTAssertEqual(value.source, source)
        XCTAssertEqual(editor.loadCount, load)
        XCTAssertEqual(store.writes, 0)
        XCTAssertTrue(view.isFirstResponder)
    }

    func testUIKitTableCaretKeepsGridGeometryWhileTextIsSelected() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        let source = "| שלום | hello |\n| --- | --- |\n| בחירה | other |\n"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        XCTAssertTrue(view.becomeFirstResponder())
        let text = source as NSString
        let selected = NSRange(location: text.range(of: "שלום").location, length: 2)
        // A nonempty selection deliberately preserves the active block. Establish
        // the real collapsed caret first, as selecting text from a grid does.
        try value.select(NSRange(location: selected.location, length: 0))
        try await until("The original caret must activate the foreground grid before selection") {
            editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
        }
        try value.select(selected)
        try await until("The selected rich grid must retain its real foreground UIKit geometry") {
            editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
        }
        assertForeground(window, session: value)
        XCTAssertFalse(try XCTUnwrap(view.selectedTextRange).isEmpty)
        for index in [selected.location, selected.upperBound,
                      text.range(of: "hello").location + 1, text.range(of: "בחירה").upperBound] {
            try assertNativeTableCaret(view, editor: editor, at: index)
            XCTAssertEqual(view.selectedRange, selected)
            XCTAssertEqual(value.selectedRange, selected)
        }
        XCTAssertEqual(value.source, source)
        XCTAssertEqual(store.writes, 0)
        XCTAssertTrue(view.isFirstResponder)
    }

    private func sendGridArrow(_ right: Bool, in view: MarkdownTextView) throws {
        let input = right ? UIKeyCommand.inputRightArrow : UIKeyCommand.inputLeftArrow
        let key = try XCTUnwrap(view.keyCommands?.first {
            $0.input == input && $0.modifierFlags.isEmpty
        })
        let action = try XCTUnwrap(key.action)
        XCTAssertTrue(UIApplication.shared.sendAction(action, to: view, from: key, for: nil))
    }

    func testUIKitTableArrowsEnterTheVisibleRichCellEdge() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        // Read-only native affinity evidence. Original assertions below remain unchanged.
        func logArrowAffinity(_ text: NSAttributedString, width: CGFloat, requestedY: CGFloat,
                              label: String, word: String, direction: String, right: Bool,
                              actualShown: Int, expectedShown: Int, origin: CGPoint,
                              gridCaret: CGRect?) {
            guard text.length > 0, width > 0 else { return }
            func box(_ value: CGRect) -> [Double] {
                [Double(value.minX), Double(value.minY), Double(value.width), Double(value.height)]
            }
            let nativeStorage = NSTextStorage()
            let nativeLayout = NSLayoutManager()
            let nativeContainer = NSTextContainer(size: CGSize(width: width, height: 10_000))
            nativeContainer.lineFragmentPadding = 0
            nativeLayout.addTextContainer(nativeContainer)
            nativeStorage.addLayoutManager(nativeLayout)
            let native = UITextView(frame: CGRect(x: 0, y: 0, width: width, height: 10_000),
                                    textContainer: nativeContainer)
            native.textContainerInset = .zero
            native.contentInset = .zero
            native.isScrollEnabled = false
            nativeLayout.usesFontLeading = true
            nativeStorage.setAttributedString(text)
            native.layoutIfNeeded()
            nativeLayout.ensureLayout(for: nativeContainer)
            let used = nativeLayout.usedRect(for: nativeContainer)
            let y = min(max(requestedY, 0), max(0, used.height - 1))
            func points(_ alternate: Bool) -> [[String: Any]] {
                let count = nativeLayout.getLineFragmentInsertionPoints(forCharacterAt: 0,
                    alternatePositions: alternate, inDisplayOrder: false, positions: nil, characterIndexes: nil)
                guard count > 0 else { return [] }
                var positions = [CGFloat](repeating: 0, count: count)
                var indexes = [Int](repeating: 0, count: count)
                _ = nativeLayout.getLineFragmentInsertionPoints(forCharacterAt: 0,
                    alternatePositions: alternate, inDisplayOrder: false,
                    positions: &positions, characterIndexes: &indexes)
                return zip(indexes, positions).map { ["offset": $0.0, "x": Double($0.1)] }
            }
            var hits: [[String: Any]] = []
            for (side, x) in [("left", CGFloat.zero), ("right", width)] {
                let point = CGPoint(x: x, y: y)
                let closest = native.closestPosition(to: point)
                let offset = closest.map { native.offset(from: native.beginningOfDocument, to: $0) }
                var characterFraction: CGFloat = 0
                let character = nativeLayout.characterIndex(for: point, in: nativeContainer,
                    fractionOfDistanceBetweenInsertionPoints: &characterFraction)
                var glyphFraction: CGFloat = 0
                let glyph = nativeLayout.glyphIndex(for: point, in: nativeContainer,
                    fractionOfDistanceThroughGlyph: &glyphFraction)
                var hit: [String: Any] = [
                    "side": side, "point": [Double(x), Double(y)],
                    "closestOffset": offset.map { $0 as Any } ?? NSNull(),
                    "character": character, "characterFraction": Double(characterFraction),
                    "glyph": glyph, "glyphFraction": Double(glyphFraction)
                ]
                if let closest { hit["closestCaret"] = box(native.caretRect(for: closest)) }
                if glyph < nativeLayout.numberOfGlyphs {
                    hit["glyphBounds"] = box(nativeLayout.boundingRect(
                        forGlyphRange: NSRange(location: glyph, length: 1), in: nativeContainer))
                    hit["lineBounds"] = box(nativeLayout.lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil))
                }
                hits.append(hit)
            }
            var carets: [[String: Any]] = []
            for offset in [0, text.length] {
                if let position = native.position(from: native.beginningOfDocument, offset: offset) {
                    carets.append(["offset": offset, "rect": box(native.caretRect(for: position))])
                }
            }
            var glyphs: [[String: Any]] = []
            for glyph in 0..<nativeLayout.numberOfGlyphs {
                var level: UInt8 = 0
                let count = nativeLayout.getGlyphs(in: NSRange(location: glyph, length: 1),
                    glyphs: nil, properties: nil, characterIndexes: nil, bidiLevels: &level)
                glyphs.append(["glyph": glyph, "character": nativeLayout.characterIndexForGlyph(at: glyph),
                    "bidiLevel": Int(level), "readCount": count,
                    "bounds": box(nativeLayout.boundingRect(forGlyphRange: NSRange(location: glyph, length: 1),
                                                           in: nativeContainer))])
            }
            let paragraph = text.attribute(.paragraphStyle, at: 0, effectiveRange: nil) as? NSParagraphStyle
            var record: [String: Any] = [
                "label": label, "word": word, "direction": direction, "right": right,
                "actualShown": actualShown, "expectedShown": expectedShown,
                "origin": [Double(origin.x), Double(origin.y)], "requestedY": Double(requestedY),
                "clampedY": Double(y), "width": Double(width), "nativeFrame": box(native.frame),
                "containerSize": [Double(nativeContainer.size.width), Double(nativeContainer.size.height)],
                "usedRect": box(used), "primary": points(false), "alternate": points(true),
                "nativeHits": hits, "nativeCarets": carets, "nativeGlyphs": glyphs,
                "nativeInWindow": native.window != nil, "nativeFirstResponder": native.isFirstResponder,
                "nativeSelectedRange": [native.selectedRange.location, native.selectedRange.length],
                "nativeSelectionAffinity": native.selectionAffinity.rawValue,
                "paragraphDirection": paragraph.map { $0.baseWritingDirection.rawValue as Any } ?? NSNull()
            ]
            if let gridCaret { record["gridCaret"] = box(gridCaret) }
            if JSONSerialization.isValidJSONObject(record),
               let data = try? JSONSerialization.data(withJSONObject: record, options: [.sortedKeys]),
               let line = String(data: data, encoding: .utf8) {
                print("[NotebookArrowAffinity] " + line)
            } else {
                print("[NotebookArrowAffinity] diagnostic JSON unavailable")
            }
        }
        // A paragraph direction does not override the intrinsic direction of
        // the letters in a word. Both directions still use native TextKit.
        for (word, direction, hebrew) in [("שלום", "auto", true), ("שלום", "ltr", true),
                                          ("hello", "auto", false), ("hello", "rtl", false)] {
            let converted = try NotesRichArchive.convertHTML("""
            <table><tr><td>before</td>
            <td dir="\(direction)" style="text-align:start">\(word)</td>
            <td>after</td></tr>
            <tr><td dir="\(direction)" style="text-align:start">\(word)</td><td>second</td><td>last</td></tr>
            </table>
            """)
            let store = SDKUIKitStore(source: converted.markdown)
            let value = try await session(store)
            let window = try await mount(SDKUIKitHolder(value))
            let editor = value.controller
            let view = editor.textView
            XCTAssertTrue(view.becomeFirstResponder())
            let source = converted.markdown as NSString
            for right in [true, false] {
                let from = source.range(of: right ? "before" : "after")
                try value.select(NSRange(location: right ? from.upperBound : from.location, length: 0))
                try await until("The original UIKit key command must see an active native grid") {
                    editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
                }
                assertForeground(window, session: value)
                let grid = try XCTUnwrap(editor.activeGrid)
                let drawn = try XCTUnwrap(editor.gridDrawing(grid))
                XCTAssertEqual(drawn.model.rows[0][1].string, word)
                XCTAssertGreaterThan(grid.contents[0][1].length, word.utf16.count,
                                     "The original cell must contain hidden rich metadata")
                let diagnosticEntryCaret = editor.tableCaretRect(at: value.selectedRange.location)
                try sendGridArrow(right, in: view)
                let selection = value.selectedRange
                XCTAssertEqual(selection.length, 0)
                XCTAssertEqual(grid.cell(at: selection.location).map { [$0.row, $0.column] }, [0, 1])
                let current = try XCTUnwrap(editor.gridDrawing(grid))
                XCTAssertEqual(current.model.rows[0][1].string, word)
                let map = current.model.maps[0][1]
                let sourceOffset = selection.location - grid.contents[0][1].location
                XCTAssertTrue(map.indices.contains(sourceOffset))
                guard map.indices.contains(sourceOffset) else { continue }
                let expected = right == hebrew ? word.utf16.count : 0
                XCTAssertEqual(map[sourceOffset], expected,
                               "The native arrow must enter the physical edge, not the metadata's direction: \(word), dir=\(direction), right=\(right)")
                // A separate native UITextView supplies the visible run edge;
                // the original assertions above still require the same source offset.
                let frame = try XCTUnwrap(current.model.textFrame(row: 0, column: 1, in: current.rect))
                let native = try nativeCellSelection(current.model.rows[0][1], width: frame.width,
                    range: NSRange(location: 0, length: word.utf16.count))
                let start = expected == 0
                let endpoint = try XCTUnwrap(native.first { start ? $0.containsStart : $0.containsEnd })
                let physicalRight = start == (endpoint.writingDirection == .rightToLeft)
                let nativeX = physicalRight ? endpoint.rect.maxX : endpoint.rect.minX
                let caret = try XCTUnwrap(editor.tableCaretRect(at: selection.location))
                logArrowAffinity(current.model.rows[0][1], width: frame.width,
                    requestedY: (diagnosticEntryCaret?.midY ?? frame.midY) - frame.minY,
                    label: "within-row-entry", word: word, direction: direction, right: right,
                    actualShown: map[sourceOffset], expectedShown: expected, origin: frame.origin,
                    gridCaret: caret)
                XCTAssertEqual(caret.minX, frame.minX + nativeX, accuracy: 0.5,
                               "The cell caret must sit at the actual native run edge: \(word), dir=\(direction), right=\(right)")
                try assertNativeTableCaret(view, editor: editor, at: selection.location)
                XCTAssertEqual(value.source, converted.markdown)
                XCTAssertEqual(store.writes, 0)
            }

            // Preserve the original row boundary navigation as well as entry
            // into a rich cell within a row.
            let grid = try XCTUnwrap(editor.activeGrid)
            try value.select(NSRange(location: grid.contents[0][2].upperBound, length: 0))
            let diagnosticRowCaret = editor.tableCaretRect(at: value.selectedRange.location)
            try sendGridArrow(true, in: view)
            XCTAssertEqual(grid.cell(at: value.selectedRange.location).map { [$0.row, $0.column] }, [1, 0])
            let lower = try XCTUnwrap(editor.gridDrawing(grid))
            XCTAssertEqual(lower.model.rows[1][0].string, word)
            let map = lower.model.maps[1][0]
            let leftEdge = hebrew ? word.utf16.count : 0
            let landed = value.selectedRange.location - grid.contents[1][0].location
            XCTAssertTrue(map.indices.contains(landed))
            if let frame = lower.model.textFrame(row: 1, column: 0, in: lower.rect) {
                logArrowAffinity(lower.model.rows[1][0], width: frame.width,
                    requestedY: (diagnosticRowCaret?.midY ?? frame.midY) - frame.minY,
                    label: "next-row-entry", word: word, direction: direction, right: true,
                    actualShown: map.indices.contains(landed) ? map[landed] : -1,
                    expectedShown: leftEdge, origin: frame.origin,
                    gridCaret: editor.tableCaretRect(at: value.selectedRange.location))
            }
            if map.indices.contains(landed) { XCTAssertEqual(map[landed], leftEdge) }
            let leftSource = try XCTUnwrap(map.firstIndex(of: leftEdge))
            try value.select(NSRange(location: grid.contents[1][0].location + leftSource, length: 0))
            try sendGridArrow(false, in: view)
            XCTAssertEqual(grid.cell(at: value.selectedRange.location).map { [$0.row, $0.column] }, [0, 2])
            let upper = try XCTUnwrap(editor.gridDrawing(grid))
            let upperMap = upper.model.maps[0][2]
            let returned = value.selectedRange.location - grid.contents[0][2].location
            XCTAssertTrue(upperMap.indices.contains(returned))
            if upperMap.indices.contains(returned) {
                XCTAssertEqual(upperMap[returned], "after".utf16.count)
            }
            try assertNativeTableCaret(view, editor: editor, at: value.selectedRange.location)
            XCTAssertEqual(value.source, converted.markdown)
            XCTAssertEqual(store.writes, 0)
        }
    }


    /// A native UITextView backed explicitly by TextKit 1 is an independent selection oracle.
    /// It receives the original rendered cell attributes and width, never a second Markdown renderer.
    private func nativeCellSelection(_ text: NSAttributedString, width: CGFloat,
                                     range: NSRange) throws -> [UITextSelectionRect] {
        let storage = NSTextStorage()
        let layout = NSLayoutManager()
        let container = NSTextContainer(size: CGSize(width: width, height: 10_000))
        container.lineFragmentPadding = 0
        layout.addTextContainer(container)
        storage.addLayoutManager(layout)
        let native = UITextView(frame: CGRect(x: 0, y: 0, width: width, height: 10_000), textContainer: container)
        native.textContainerInset = .zero
        native.contentInset = .zero
        native.isScrollEnabled = false
        layout.usesFontLeading = true
        storage.setAttributedString(text)
        native.layoutIfNeeded()
        layout.ensureLayout(for: container)
        let start = try XCTUnwrap(native.position(from: native.beginningOfDocument, offset: range.location))
        let end = try XCTUnwrap(native.position(from: native.beginningOfDocument, offset: range.upperBound))
        return native.selectionRects(for: try XCTUnwrap(native.textRange(from: start, to: end)))
    }

    private func sourceSelection(_ shown: NSRange, row: Int, column: Int, model: TableModel) throws -> NSRange {
        let map = model.maps[row][column]
        let start = try XCTUnwrap(map.firstIndex(of: shown.location))
        let end = try XCTUnwrap(map.lastIndex(of: shown.upperBound))
        return NSRange(location: model.contents[row][column].location + start, length: end - start)
    }

    private func assertSelectionEndpoint(_ actual: [UITextSelectionRect], native: [UITextSelectionRect],
                                         start: Bool, origin: CGPoint, file: StaticString = #filePath,
                                         line: UInt = #line) throws {
        let actualEnds = actual.filter { start ? $0.containsStart : $0.containsEnd }
        let nativeEnds = native.filter { start ? $0.containsStart : $0.containsEnd }
        XCTAssertEqual(actualEnds.count, 1, file: file, line: line)
        XCTAssertEqual(nativeEnds.count, 1, file: file, line: line)
        let a = try XCTUnwrap(actualEnds.first, file: file, line: line)
        let n = try XCTUnwrap(nativeEnds.first, file: file, line: line)
        func edge(_ value: UITextSelectionRect) -> CGFloat {
            let right = start == (value.writingDirection == .rightToLeft)
            return right ? value.rect.maxX : value.rect.minX
        }
        XCTAssertEqual(a.writingDirection, n.writingDirection, file: file, line: line)
        XCTAssertNotEqual(a.writingDirection, .natural, file: file, line: line)
        XCTAssertEqual(edge(a), origin.x + edge(n), accuracy: 0.5, file: file, line: line)
        XCTAssertEqual(a.rect.minY, origin.y + n.rect.minY, accuracy: 0.5, file: file, line: line)
        XCTAssertEqual(a.rect.height, n.rect.height, accuracy: 0.5, file: file, line: line)
        XCTAssertFalse(a.isVertical, file: file, line: line)
    }

    private func tableSelection(_ value: NotebookEditorSession, range: NSRange) throws -> [UITextSelectionRect] {
        let view = value.controller.textView
        let start = try XCTUnwrap(view.position(from: view.beginningOfDocument, offset: range.location))
        let end = try XCTUnwrap(view.position(from: view.beginningOfDocument, offset: range.upperBound))
        return view.selectionRects(for: try XCTUnwrap(view.textRange(from: start, to: end)))
    }

    func testUIKitTableSelectionPreservesNativeWritingDirection() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        for (word, direction) in [("שלום", "auto"), ("שלום", "ltr"), ("hello", "auto"), ("hello", "rtl")] {
            let converted = try NotesRichArchive.convertHTML("""
            <table><tr><td dir="\(direction)" style="text-align:start;padding:5px 13px">\(word)</td>
            <td>reference text to give the native cell room</td></tr></table>
            """)
            let store = SDKUIKitStore(source: converted.markdown)
            let value = try await session(store)
            let window = try await mount(SDKUIKitHolder(value))
            let editor = value.controller
            let view = editor.textView
            XCTAssertTrue(view.becomeFirstResponder())
            try value.select(NSRange(location: (converted.markdown as NSString).range(of: word).location, length: 0))
            try await until("The selection must use the original foreground grid and its rendered cell") {
                editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
            }
            let grid = try XCTUnwrap(editor.activeGrid)
            let before = try XCTUnwrap(editor.gridDrawing(grid))
            let shown = NSRange(location: 0, length: before.model.rows[0][0].length)
            let selected = try sourceSelection(shown, row: 0, column: 0, model: before.model)
            XCTAssertGreaterThan(selected.length, shown.length, "Hidden rich metadata must not determine the writing direction")
            try value.select(selected)
            let drawn = try XCTUnwrap(editor.gridDrawing(grid))
            let frame = try XCTUnwrap(drawn.model.textFrame(row: 0, column: 0, in: drawn.rect))
            let oracle = try nativeCellSelection(drawn.model.rows[0][0], width: frame.width, range: shown)
            let load = editor.loadCount
            let actual = try tableSelection(value, range: selected)
            XCTAssertFalse(actual.isEmpty)
            try assertSelectionEndpoint(actual, native: oracle, start: true, origin: frame.origin)
            try assertSelectionEndpoint(actual, native: oracle, start: false, origin: frame.origin)
            assertForeground(window, session: value)
            XCTAssertEqual(value.selectedRange, selected)
            XCTAssertEqual(value.source, converted.markdown)
            XCTAssertEqual(editor.loadCount, load)
            XCTAssertEqual(store.writes, 0)
            XCTAssertTrue(view.isFirstResponder)
        }
    }

    func testUIKitTableSelectionKeepsLogicalHandlesAcrossMixedRunsAndCells() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        let converted = try NotesRichArchive.convertHTML("""
        <table><tr><td dir="rtl" style="padding:7px 17px">אבג abc דהו xyz</td>
        <td dir="ltr" style="padding:11px 19px">abc אבג def דהו</td>
        <td>reference</td></tr></table>
        """)
        let store = SDKUIKitStore(source: converted.markdown)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        XCTAssertTrue(view.becomeFirstResponder())
        try value.select(NSRange(location: (converted.markdown as NSString).range(of: "אבג abc").location, length: 0))
        try await until("Mixed text must use the native grid before its selection is queried") {
            editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
        }
        let grid = try XCTUnwrap(editor.activeGrid)
        var drawn = try XCTUnwrap(editor.gridDrawing(grid))
        for column in [0, 1] {
            let text = drawn.model.rows[0][column]
            let shown = NSRange(location: 1, length: text.length - 2)
            let selected = try sourceSelection(shown, row: 0, column: column, model: drawn.model)
            try value.select(selected)
            drawn = try XCTUnwrap(editor.gridDrawing(grid))
            let frame = try XCTUnwrap(drawn.model.textFrame(row: 0, column: column, in: drawn.rect))
            let oracle = try nativeCellSelection(drawn.model.rows[0][column], width: frame.width, range: shown)
            let actual = try tableSelection(value, range: selected)
            XCTAssertTrue(actual.contains { $0.writingDirection == .leftToRight })
            XCTAssertTrue(actual.contains { $0.writingDirection == .rightToLeft })
            try assertSelectionEndpoint(actual, native: oracle, start: true, origin: frame.origin)
            try assertSelectionEndpoint(actual, native: oracle, start: false, origin: frame.origin)
            XCTAssertEqual(value.selectedRange, selected)
        }
        let firstShown = NSRange(location: 1, length: drawn.model.rows[0][0].length - 1)
        let lastShown = NSRange(location: 0, length: drawn.model.rows[0][1].length - 1)
        let first = try sourceSelection(firstShown, row: 0, column: 0, model: drawn.model)
        let last = try sourceSelection(lastShown, row: 0, column: 1, model: drawn.model)
        let selected = NSRange(location: first.location, length: last.upperBound - first.location)
        try value.select(selected)
        drawn = try XCTUnwrap(editor.gridDrawing(grid))
        let actual = try tableSelection(value, range: selected)
        let originalBoxes = drawn.model.selectionBoxes(for: selected, in: drawn.rect)
        XCTAssertEqual(actual.filter { $0.rect.width > 0 }.map(\.rect), originalBoxes,
                       "The whole-cell selection highlight must preserve its exact original geometry")
        for (column, shown, start) in [(0, firstShown, true), (1, lastShown, false)] {
            let frame = try XCTUnwrap(drawn.model.textFrame(row: 0, column: column, in: drawn.rect))
            let oracle = try nativeCellSelection(drawn.model.rows[0][column], width: frame.width, range: shown)
            try assertSelectionEndpoint(actual, native: oracle, start: start, origin: frame.origin)
        }
        assertForeground(window, session: value)
        XCTAssertEqual(value.selectedRange, selected)
        XCTAssertEqual(value.source, converted.markdown)
        XCTAssertEqual(store.writes, 0)
        XCTAssertTrue(view.isFirstResponder)
    }

    func testUIKitTableSelectionTracksWrappedNativeLines() async throws {
        let previous = NotebookSettings.shared.editsTablesAsMarkdown
        NotebookSettings.shared.editsTablesAsMarkdown = false
        defer { NotebookSettings.shared.editsTablesAsMarkdown = previous }
        let words = String(repeating: "שלום abc עולם def ", count: 45)
        let converted = try NotesRichArchive.convertHTML("""
        <table><tr><td dir="rtl" style="padding:9px 21px">\(words)</td>
        <td>reference words to keep a second native column</td></tr></table>
        """)
        let store = SDKUIKitStore(source: converted.markdown)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        XCTAssertTrue(view.becomeFirstResponder())
        try value.select(NSRange(location: (converted.markdown as NSString).range(of: "שלום abc").location, length: 0))
        try await until("The long cell must wrap in its actual foreground table") {
            editor.activeGrid.flatMap { editor.gridDrawing($0) } != nil && view.isFirstResponder
        }
        let grid = try XCTUnwrap(editor.activeGrid)
        var drawn = try XCTUnwrap(editor.gridDrawing(grid))
        let shown = NSRange(location: 2, length: drawn.model.rows[0][0].length - 4)
        let selected = try sourceSelection(shown, row: 0, column: 0, model: drawn.model)
        try value.select(selected)
        drawn = try XCTUnwrap(editor.gridDrawing(grid))
        let frame = try XCTUnwrap(drawn.model.textFrame(row: 0, column: 0, in: drawn.rect))
        let oracle = try nativeCellSelection(drawn.model.rows[0][0], width: frame.width, range: shown)
        let nativeStart = try XCTUnwrap(oracle.first { $0.containsStart })
        let nativeEnd = try XCTUnwrap(oracle.first { $0.containsEnd })
        XCTAssertGreaterThan(nativeEnd.rect.minY - nativeStart.rect.minY, 30,
                             "The native oracle must prove the selected text spans separate wrapped lines")
        let load = editor.loadCount
        let actual = try tableSelection(value, range: selected)
        XCTAssertGreaterThan(actual.count, 2)
        try assertSelectionEndpoint(actual, native: oracle, start: true, origin: frame.origin)
        try assertSelectionEndpoint(actual, native: oracle, start: false, origin: frame.origin)
        assertForeground(window, session: value)
        XCTAssertEqual(value.selectedRange, selected)
        XCTAssertEqual(value.source, converted.markdown)
        XCTAssertEqual(editor.loadCount, load)
        XCTAssertEqual(store.writes, 0)
        XCTAssertTrue(view.isFirstResponder)
    }

}


@MainActor
private final class SDKUIKitWeakContentProbe {
    weak var view: UIView?
    init(_ view: UIView) { self.view = view }
}

@MainActor
private final class SDKUIKitContentLifetime {
    var created = 0
    var dismantled = 0
    var probes: [SDKUIKitWeakContentProbe] = []
}

@MainActor
private struct SDKUIKitContentRoot: View {
    let session: NotebookEditorSession
    let reference: NotebookEditorEmbeddedContentReference
    let lifetime: SDKUIKitContentLifetime
    let identifier: String

    var body: some View {
        VStack {
            NotebookEditorView(session: session, showsToolbar: false)
            NotebookEditorEmbeddedContentHost(session: session, reference: reference) { _ in
                SDKUIKitContentProbe(lifetime: lifetime)
            }
            .accessibilityIdentifier(identifier)
            .frame(height: 140)
        }
    }
}

@MainActor
private struct SDKUIKitContentProbe: UIViewRepresentable {
    let lifetime: SDKUIKitContentLifetime
    func makeCoordinator() -> SDKUIKitContentLifetime { lifetime }
    func makeUIView(context: Context) -> UIView {
        let view = UIView()
        lifetime.probes.append(SDKUIKitWeakContentProbe(view))
        lifetime.created += 1
        return view
    }
    func updateUIView(_ view: UIView, context: Context) {}
    static func dismantleUIView(_ view: UIView, coordinator: SDKUIKitContentLifetime) {
        coordinator.dismantled += 1
    }
}

/// Original public delegate seam; the controller, UIKit view and every load are real.
@MainActor
private final class SDKUIKitReentrantLoadDelegate: EditorControllerDelegate {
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

private enum SDKUIKitFailure: Error { case timeout, unexpectedWrite, activationRefused }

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
