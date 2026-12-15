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

    // MARK: - Original Workspace navigation and deferred restoration

    // MARK: - Pending UIKit focus ownership

    /// Reclaim the original editor through the same EditorContainer move callbacks
    /// used by NoteEditorHost. No await occurs between queuing focus and the caller's
    /// competing load/request, so the main-queue barrier below has a real predecessor.
    private func queueOriginalContainerFocus(_ value: NotebookEditorSession,
                                             _ focus: EditorController.Focus,
                                             explicitRequest: Bool = true,
                                             in window: UIWindow) throws {
        assertForeground(window, session: value)
        let editor = value.controller
        let view = editor.textView
        if explicitRequest {
            if focus == .title { editor.focusTitle() } else { editor.focusText() }
            XCTAssertTrue(editor.requestedFocus?.0 == focus)
        } else {
            XCTAssertNil(editor.requestedFocus, "This branch covers the existing responder fallback")
            let accepted = focus == .title ? view.titleField.becomeFirstResponder() : view.becomeFirstResponder()
            XCTAssertTrue(accepted)
            XCTAssertNil(editor.requestedFocus)
        }
        XCTAssertTrue(focus == .title ? view.titleField.isFirstResponder : view.isFirstResponder)
        let previous = try XCTUnwrap(window.rootViewController)
        let replacement = UIViewController()
        replacement.loadViewIfNeeded()
        window.rootViewController = replacement
        XCTAssertNil(view.window)
        XCTAssertFalse(view.isFirstResponder || view.titleField.isFirstResponder)
        XCTAssertTrue(editor.isMoving)
        XCTAssertTrue(editor.pendingFocus == focus,
                      "The original departing EditorContainer must retain the actual focus")

        let container = EditorContainer(editor: editor)
        container.frame = replacement.view.bounds
        container.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        replacement.view.addSubview(container)
        window.layoutIfNeeded()
        XCTAssertTrue(view.superview === container)
        assertForeground(window, session: value)
        XCTAssertFalse(editor.isMoving)
        XCTAssertNil(editor.pendingFocus, "The original destination consumed and queued its focus")
        XCTAssertFalse(view.isFirstResponder || view.titleField.isFirstResponder,
                       "The queued main-queue focus has not run before the competing operation")
        withExtendedLifetime(previous) {}
    }

    private func pendingFocusQueueBarrier() async {
        await withCheckedContinuation { continuation in
            DispatchQueue.main.async { continuation.resume() }
        }
    }

    func testUIKitPendingFocusRestoresTitleAndTextInItsWindow() async throws {
        let source = "טקסט מקורי\nOriginal note"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        for explicit in [true, false] {
            for focus: EditorController.Focus in [.title, .text] {
                editor.load(text: source, folder: nil, title: "Original focus", meta: "")
                let load = editor.loadCount
                try queueOriginalContainerFocus(value, focus, explicitRequest: explicit, in: window)
                let requestDate = editor.requestedFocus?.1
                await pendingFocusQueueBarrier()
                XCTAssertEqual(editor.loadCount, load)
                XCTAssertEqual(editor.requestedFocus?.1, requestDate)
                XCTAssertTrue(focus == .title ? editor.textView.titleField.isFirstResponder : editor.textView.isFirstResponder)
                XCTAssertFalse(focus == .title ? editor.textView.isFirstResponder : editor.textView.titleField.isFirstResponder)
                XCTAssertNil(editor.pendingFocus)
                XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
                assertForeground(window, session: value)
                print("[pending-focus-current] focus=\(focus) explicit=\(explicit) load=\(load) restored=true sameWindow=true")
            }
        }
        XCTAssertEqual(store.writes, 0)
    }

    func testUIKitPendingFocusCannotRefocusALaterLoad() async throws {
        let original = "טקסט מקורי\nOriginal note"
        let store = SDKUIKitStore(source: original)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let replacements = [(original, false), ("מסמך אחר\nDifferent note", false),
                            ("כותרת חדשה\nExplicit title focus", true)]
        for (number, replacement) in replacements.enumerated() {
            try queueOriginalContainerFocus(value, .text, in: window)
            let queuedLoad = editor.loadCount
            let queuedBytes = Data(value.source.utf8)
            editor.load(text: replacement.0, folder: nil, title: "Replacement \(number)",
                        meta: "", focusTitle: replacement.1)
            XCTAssertEqual(editor.loadCount, queuedLoad + 1,
                           "The public load retired the queued request before the barrier")
            XCTAssertNil(editor.pendingFocus)
            XCTAssertFalse(editor.textView.isFirstResponder)
            XCTAssertEqual(editor.textView.titleField.isFirstResponder, replacement.1)
            if number == 0 { XCTAssertEqual(Data(value.source.utf8), queuedBytes) }
            await pendingFocusQueueBarrier()
            XCTAssertEqual(editor.loadCount, queuedLoad + 1)
            XCTAssertFalse(editor.textView.isFirstResponder,
                           "The earlier text callback cannot reopen the keyboard in the replacement note")
            XCTAssertEqual(editor.textView.titleField.isFirstResponder, replacement.1,
                           "A new load's explicit original title focus remains intact")
            if !replacement.1 { XCTAssertNil(editor.requestedFocus) }
            XCTAssertEqual(Data(value.source.utf8), Data(replacement.0.utf8))
            XCTAssertNil(editor.pendingFocus)
            assertForeground(window, session: value)
            print("[pending-focus-load] case=\(number) queued=\(queuedLoad) current=\(editor.loadCount) oldTextFocus=false requestedTitle=\(replacement.1)")
        }
        XCTAssertEqual(store.writes, 0)
    }

    func testUIKitPendingFocusCannotOverrideANewerFocusRequest() async throws {
        let source = "טקסט מקורי\nOriginal note"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        for queued: EditorController.Focus in [.text, .title] {
            try queueOriginalContainerFocus(value, queued, in: window)
            let load = editor.loadCount
            let prior = try XCTUnwrap(editor.requestedFocus)
            let newer: EditorController.Focus = queued == .text ? .title : .text
            if newer == .title { editor.focusTitle() } else { editor.focusText() }
            let request = try XCTUnwrap(editor.requestedFocus)
            XCTAssertTrue(prior.0 == queued && request.0 == newer && prior.0 != request.0)
            XCTAssertEqual(editor.loadCount, load,
                           "This is another real request in the same load and window")
            XCTAssertTrue(newer == .title ? editor.textView.titleField.isFirstResponder : editor.textView.isFirstResponder)
            await pendingFocusQueueBarrier()
            XCTAssertEqual(editor.loadCount, load)
            XCTAssertTrue(editor.requestedFocus?.0 == newer)
            XCTAssertEqual(editor.requestedFocus?.1, request.1)
            XCTAssertTrue(newer == .title ? editor.textView.titleField.isFirstResponder : editor.textView.isFirstResponder,
                          "An older queued callback must not steal the newer original focus")
            XCTAssertFalse(queued == .title ? editor.textView.titleField.isFirstResponder : editor.textView.isFirstResponder)
            XCTAssertNil(editor.pendingFocus)
            XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
            assertForeground(window, session: value)
            print("[pending-focus-request] queued=\(queued) newer=\(newer) load=\(load) newerPreserved=true sameWindow=true")
        }
        XCTAssertEqual(store.writes, 0)
    }

    // MARK: - Retained UIKit writing accessibility actions

    private func writingAction(_ value: NotebookEditorSession, at label: String,
                               in window: UIWindow) throws -> UIAccessibilityCustomAction {
        assertForeground(window, session: value)
        let editor = value.controller
        let view = editor.textView
        let range = (value.source as NSString).range(of: label)
        XCTAssertNotEqual(range.location, NSNotFound)
        XCTAssertTrue(view.becomeFirstResponder())
        XCTAssertTrue(view.isFirstResponder && view.isEditable)
        try value.select(NSRange(location: range.location, length: 0))
        XCTAssertEqual(editor.sourceSelection, NSRange(location: range.location, length: 0))
        let own = try XCTUnwrap(editor.writingAccessibilityActions)
        XCTAssertEqual(own.count, 1)
        let action = try XCTUnwrap(view.accessibilityCustomActions?.first)
        XCTAssertEqual(action.name, own[0].name,
                       "The actual text view exposes the original localized writing action")
        XCTAssertFalse(action.name.isEmpty)
        XCTAssertNotNil(action.actionHandler)
        return action
    }

    func testUIKitCurrentWritingAccessibilityActionUsesOriginalToggleAndUndo() async throws {
        let source = "- [ ] משימה ראשונה\n- [ ] Second task"
        let expected = "- [x] משימה ראשונה\n- [ ] Second task"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let action = try writingAction(value, at: "משימה ראשונה", in: window)
        let handler = try XCTUnwrap(action.actionHandler)
        let load = editor.loadCount
        let generation = editor.inspectionGeneration
        let undo = try XCTUnwrap(editor.textView.undoManager)
        undo.groupsByEvent = false
        undo.beginUndoGrouping()
        let handled = handler(action)
        undo.endUndoGrouping()
        XCTAssertTrue(handled)
        XCTAssertEqual(Data(value.source.utf8), Data(expected.utf8))
        XCTAssertEqual(editor.loadCount, load)
        XCTAssertGreaterThan(editor.inspectionGeneration, generation)
        XCTAssertTrue(undo.canUndo)
        XCTAssertFalse(handler(action), "A completed action does not regain the earlier editing context")
        XCTAssertEqual(Data(value.source.utf8), Data(expected.utf8))

        undo.undo()
        XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
        XCTAssertTrue(undo.canRedo)
        undo.redo()
        XCTAssertEqual(Data(value.source.utf8), Data(expected.utf8))
        let reverse = try writingAction(value, at: "משימה ראשונה", in: window)
        XCTAssertTrue(try XCTUnwrap(reverse.actionHandler)(reverse))
        XCTAssertEqual(Data(value.source.utf8), Data(source.utf8),
                       "A newly exposed original action can uncheck the same task")
        XCTAssertEqual(store.writes, 0)
        assertForeground(window, session: value)
        print("[writing-accessibility-current] load=\(load) generationBefore=\(generation) generationAfter=\(editor.inspectionGeneration) originalUndoRedo=true writes=\(store.writes)")
    }

    func testUIKitRetainedWritingAccessibilityActionRejectsAnotherSelection() async throws {
        let source = "- [ ] משימה ראשונה\n- [ ] Second task"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let action = try writingAction(value, at: "משימה ראשונה", in: window)
        let handler = try XCTUnwrap(action.actionHandler)
        let originalSelection = editor.sourceSelection
        let generation = editor.inspectionGeneration
        let load = editor.loadCount
        let second = (source as NSString).range(of: "Second task")
        XCTAssertNotEqual(second.location, NSNotFound)
        try value.select(NSRange(location: second.location, length: 0))
        XCTAssertNotEqual(editor.sourceSelection, originalSelection)
        XCTAssertGreaterThan(editor.inspectionGeneration, generation)
        XCTAssertTrue(editor.textView.isFirstResponder && editor.textView.isEditable)
        XCTAssertFalse(handler(action), "A retained action must not toggle the newly selected task")
        XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
        XCTAssertEqual(editor.sourceSelection, NSRange(location: second.location, length: 0))
        XCTAssertEqual(editor.loadCount, load)

        // Returning to the same range cannot resurrect a retired inspection generation.
        try value.select(originalSelection)
        XCTAssertEqual(editor.sourceSelection, originalSelection)
        XCTAssertFalse(handler(action))
        XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
        let current = try writingAction(value, at: "Second task", in: window)
        XCTAssertTrue(try XCTUnwrap(current.actionHandler)(current))
        XCTAssertEqual(Data(value.source.utf8),
                       Data("- [ ] משימה ראשונה\n- [x] Second task".utf8))
        XCTAssertEqual(store.writes, 0)
        assertForeground(window, session: value)
        print("[writing-accessibility-selection] load=\(load) generationBefore=\(generation) generationAfter=\(editor.inspectionGeneration) staleRejected=true returnToRangeRejected=true writes=\(store.writes)")
    }

    func testUIKitRetainedWritingAccessibilityActionRejectsLaterLoads() async throws {
        let original = "- [ ] משימה ראשונה\n- [ ] Second task"
        let store = SDKUIKitStore(source: original)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        var currentLabel = "משימה ראשונה"
        let replacements = [(original, "משימה ראשונה"),
                            ("- [ ] חלופה חדשה\n- [ ] Different task", "חלופה חדשה")]
        for (number, replacement) in replacements.enumerated() {
            let action = try writingAction(value, at: currentLabel, in: window)
            let handler = try XCTUnwrap(action.actionHandler)
            let oldSelection = editor.sourceSelection
            let oldLoad = editor.loadCount
            let oldGeneration = editor.inspectionGeneration
            let oldBytes = Data(value.source.utf8)
            editor.load(text: replacement.0, folder: nil, title: "Original load \(number)", meta: "")
            XCTAssertEqual(editor.loadCount, oldLoad + 1)
            XCTAssertGreaterThan(editor.inspectionGeneration, oldGeneration)
            if number == 0 { XCTAssertEqual(Data(value.source.utf8), oldBytes, "Even the same-byte load is a new lifetime") }

            // Restore focus and the identical UTF-16 caret through the original public SDK.
            // Refusal therefore cannot be explained solely by loss of focus or another range.
            let current = try writingAction(value, at: replacement.1, in: window)
            XCTAssertEqual(editor.sourceSelection, oldSelection)
            XCTAssertTrue(editor.textView.isFirstResponder && editor.textView.isEditable)
            let undo = try XCTUnwrap(editor.textView.undoManager)
            XCTAssertFalse(undo.canUndo)
            XCTAssertFalse(handler(action), "The old action cannot edit an independently reloaded note")
            XCTAssertEqual(Data(value.source.utf8), Data(replacement.0.utf8))
            XCTAssertEqual(editor.sourceSelection, oldSelection)
            XCTAssertEqual(editor.loadCount, oldLoad + 1)
            XCTAssertFalse(undo.canUndo)

            XCTAssertTrue(try XCTUnwrap(current.actionHandler)(current))
            let marker = try XCTUnwrap(replacement.0.range(of: "[ ]"))
            let expected = replacement.0.replacingCharacters(in: marker, with: "[x]")
            XCTAssertEqual(Data(value.source.utf8), Data(expected.utf8))
            XCTAssertEqual(store.writes, 0)
            assertForeground(window, session: value)
            print("[writing-accessibility-load] case=\(number) oldLoad=\(oldLoad) currentLoad=\(editor.loadCount) sameRange=true staleRejected=true currentAccepted=true writes=\(store.writes)")
            currentLabel = replacement.1
        }
    }

    // MARK: - End retained UIKit writing accessibility actions

    private enum WorkspaceRestorationChange: String {
        case current, navigate, reload, close
    }

    private enum WorkspaceRestorationFailure: Error {
        case editorDidNotDetach
    }

    private func checkWorkspaceRestoration(_ change: WorkspaceRestorationChange) async throws {
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("notebook-uikit-workspace-restore-\(UUID().uuidString)", isDirectory: true)
            .standardizedFileURL
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let urls = ["Original.md", "Elsewhere.md", "Replacement.md"].map {
            folder.appendingPathComponent($0)
        }
        let texts = [
            (1...140).map { "שורה \($0) במקור Hebrew and English" }.joined(separator: "\n"),
            (1...140).map { "Elsewhere line \($0) is independently loaded" }.joined(separator: "\n"),
            (1...140).map { "Replacement \($0) מסמך אחר" }.joined(separator: "\n")
        ]
        let defaults = UserDefaults.standard
        let keys = ["recents", "lastOpened"]
        let previous = keys.map { defaults.object(forKey: $0) }
        defer {
            for (key, value) in zip(keys, previous) {
                if let value { defaults.set(value, forKey: key) }
                else { defaults.removeObject(forKey: key) }
            }
            try? FileManager.default.removeItem(at: folder)
        }
        for (url, text) in zip(urls, texts) {
            try text.write(to: url, atomically: true, encoding: .utf8)
        }

        let workspace = Workspace()
        let editor = workspace.editor
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        if let previousWindow = scene.windows.first(where: \.isKeyWindow) {
            previousKeyWindows.append(previousWindow)
        }
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        let host = UIHostingController(rootView: NoteEditorHost(editor: editor))
        window.rootViewController = host
        windows.append(window)
        window.makeKeyAndVisible()
        defer {
            window.endEditing(true)
            window.isHidden = true
            window.rootViewController = nil
        }

        do {
            try await until("The original Workspace editor must mount in the owned native window") {
                UIApplication.shared.applicationState == .active &&
                    scene.activationState == .foregroundActive &&
                    window.isKeyWindow && !window.isHidden && editor.textView.window === window
            }
            workspace.open(urls[0])
            XCTAssertTrue(try XCTUnwrap(workspace.note).isLoaded)
            XCTAssertEqual(editor.text, texts[0])
            window.layoutIfNeeded()
            editor.textView.layoutManager.ensureLayout(for: editor.textView.textContainer)
            XCTAssertGreaterThan(editor.maxScrollTop, 1_000)
            let requested = EditorController.Place(top: 640,
                selection: NSRange(location: 64, length: 0), caretWasPlaced: true)
            editor.restore(requested)
            try await until("The remembered original note must have its actual selection and viewport") {
                editor.selection == requested.selection && abs(editor.visibleTop - requested.top) <= 0.5
            }
            let remembered = editor.place
            XCTAssertEqual(remembered.selection, requested.selection)
            XCTAssertEqual(remembered.top, requested.top, accuracy: 0.5)

            workspace.open(urls[1])
            XCTAssertEqual(workspace.currentURL, urls[1])
            XCTAssertEqual(editor.text, texts[1])
            XCTAssertEqual(editor.selection, NSRange(location: 0, length: 0))
            // Real UIKit detachment chooses Workspace's original deferred branch.
            // Keep this same original host alive for the subsequent native remount.
            window.rootViewController = UIViewController()
            window.layoutIfNeeded()
            guard !editor.isInWindow, editor.textView.window == nil else {
                XCTFail("The original editor must actually leave its window before Back")
                throw WorkspaceRestorationFailure.editorDidNotDetach
            }

            workspace.goBack()
            let queuedDocument = try XCTUnwrap(workspace.note)
            let queuedLoad = editor.loadCount
            XCTAssertEqual(workspace.currentURL, urls[0])
            XCTAssertEqual(editor.text, texts[0])
            XCTAssertTrue(queuedDocument.isLoaded)
            XCTAssertFalse(queuedDocument.isClosed)
            XCTAssertEqual(editor.selection, NSRange(location: 0, length: 0))
            XCTAssertNil(editor.pendingPlace, "The queued Workspace restore has not run yet")

            // No await occurs between Back and these public lifetime-changing actions.
            // Their pre-barrier assertions prove the change precedes the queued restore.
            switch change {
            case .current:
                XCTAssertTrue(workspace.note === queuedDocument)
                XCTAssertEqual(editor.loadCount, queuedLoad)
            case .navigate:
                workspace.open(urls[2])
                XCTAssertEqual(workspace.currentURL, urls[2])
                XCTAssertFalse(workspace.note === queuedDocument)
                XCTAssertTrue(queuedDocument.isClosed)
                XCTAssertEqual(editor.loadCount, queuedLoad + 1)
            case .reload:
                editor.load(text: texts[0], folder: urls[0].deletingLastPathComponent(),
                            title: "Reloaded original", meta: "")
                XCTAssertTrue(workspace.note === queuedDocument)
                XCTAssertFalse(queuedDocument.isClosed)
                XCTAssertEqual(editor.loadCount, queuedLoad + 1)
            case .close:
                workspace.closeFile()
                XCTAssertNil(workspace.currentURL)
                XCTAssertNil(workspace.note)
                XCTAssertTrue(queuedDocument.isClosed)
                XCTAssertEqual(editor.loadCount, queuedLoad,
                               "Closing the original note does not require another editor load")
            }
            XCTAssertEqual(editor.selection, NSRange(location: 0, length: 0))
            XCTAssertNil(editor.pendingPlace)
            XCTAssertFalse(editor.caretWasPlaced)
            XCTAssertEqual(editor.visibleTop, 0, accuracy: 0.5,
                           "The public transition reset the viewport before the queued block")

            if change != .close {
                window.rootViewController = host
                window.layoutIfNeeded()
            }
            await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
                DispatchQueue.main.async { continuation.resume() }
            }
            window.layoutIfNeeded()
            XCTAssertEqual(UIApplication.shared.applicationState, .active)
            XCTAssertEqual(scene.activationState, .foregroundActive)
            XCTAssertTrue(window.isKeyWindow && !window.isHidden)
            if change == .current {
                XCTAssertTrue(workspace.note === queuedDocument)
                XCTAssertEqual(editor.loadCount, queuedLoad)
                XCTAssertEqual(editor.selection, remembered.selection)
                XCTAssertEqual(editor.visibleTop, remembered.top, accuracy: 0.5)
                XCTAssertEqual(editor.caretWasPlaced, remembered.caretWasPlaced)
            } else {
                XCTAssertEqual(editor.selection, NSRange(location: 0, length: 0),
                               "The retired Workspace block must not restore its previous selection")
                XCTAssertNil(editor.pendingPlace,
                             "A retired Workspace block must not create a new inset restoration")
                XCTAssertFalse(editor.caretWasPlaced)
                XCTAssertEqual(editor.visibleTop, 0, accuracy: 0.5)
                if change == .close {
                    XCTAssertNil(workspace.note)
                    XCTAssertNil(workspace.currentURL)
                    XCTAssertTrue(queuedDocument.isClosed)
                    XCTAssertEqual(editor.loadCount, queuedLoad)
                } else {
                    XCTAssertTrue(editor.textView.window === window)
                    XCTAssertTrue(editor.view.isDescendant(of: window))
                    XCTAssertEqual(workspace.currentURL, change == .navigate ? urls[2] : urls[0])
                }
            }
            XCTAssertEqual(editor.text, change == .navigate ? texts[2] : texts[0])
            print("[workspace-restoration] change=\(change.rawValue) queuedLoad=\(queuedLoad) currentLoad=\(editor.loadCount) originalClosed=\(queuedDocument.isClosed) originalIsCurrent=\(workspace.note === queuedDocument) selection=\(editor.selection) visibleTop=\(editor.visibleTop) inWindow=\(editor.isInWindow)")
            for (url, text) in zip(urls, texts) {
                XCTAssertEqual(try Data(contentsOf: url), Data(text.utf8),
                               "Navigation and restoration must not rewrite any source document")
            }
        } catch {
            workspace.closeFile()
            await NoteDocument.allWritten()
            throw error
        }
        workspace.closeFile()
        await NoteDocument.allWritten()
    }

    func testUIKitWorkspaceBackRestoresOnlyItsCurrentDocument() async throws {
        try await checkWorkspaceRestoration(.current)
    }

    func testUIKitWorkspaceDeferredBackCannotRestoreAnotherDocument() async throws {
        try await checkWorkspaceRestoration(.navigate)
    }

    func testUIKitWorkspaceDeferredBackCannotRestoreAnotherLoadOfTheSameDocument() async throws {
        try await checkWorkspaceRestoration(.reload)
    }

    func testUIKitWorkspaceClosingBeforeDeferredBackRetiresRestorationWithoutAnotherLoad() async throws {
        try await checkWorkspaceRestoration(.close)
    }

    /// A delayed bar/inset adjustment must never reuse the place of a superseded load.
    func testUIKitNewLoadRetiresPendingScrollRestoration() async throws {
        let source = (1...140).map { "Original line \($0) שלום" }.joined(separator: "\n")
        let replacement = (1...140).map { "Replacement line \($0) hello" }.joined(separator: "\n")
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        let originalInsets = view.contentInset
        defer { view.contentInset = originalInsets }
        try await until("The original UIKit editor must lay out a genuinely scrollable note") {
            editor.layoutManager.ensureLayout(for: editor.container)
            return editor.maxScrollTop > 1000
        }
        let place = EditorController.Place(top: 640, selection: NSRange(location: 64, length: 0),
                                           caretWasPlaced: true)
        let firstLoad = editor.loadCount
        for (number, text) in [source, replacement].enumerated() {
            editor.restore(place)
            XCTAssertNotNil(editor.pendingPlace)
            XCTAssertEqual(editor.visibleTop, place.top, accuracy: 0.5)
            editor.load(text: text, folder: nil, title: "Loaded \(number)", meta: "")
            XCTAssertNil(editor.pendingPlace, "Even a same-byte native load retires the old restoration")
            XCTAssertEqual(editor.loadCount, firstLoad + number + 1)

            // Changing the actual UIScrollView inset invokes the original UIKit callback.
            // The new note starts at its top; an old pending place would instead scroll it to 640.
            let previousTop = view.adjustedContentInset.top
            view.contentInset.top += 24
            window.layoutIfNeeded()
            XCTAssertGreaterThan(view.adjustedContentInset.top, previousTop)
            XCTAssertEqual(editor.visibleTop, 0, accuracy: 0.5,
                           "The new load must stay at its own top after the later inset change")
            XCTAssertEqual(editor.sourceSelection, NSRange(location: 0, length: 0))
            XCTAssertFalse(editor.caretWasPlaced)
            XCTAssertEqual(Data(editor.text.utf8), Data(text.utf8))
            XCTAssertEqual(store.writes, 0)
            assertForeground(window, session: value)
            print("[scroll-restoration-load] case=\(number) load=\(editor.loadCount) visibleTop=\(editor.visibleTop) pending=\(editor.pendingPlace != nil)")
        }
    }

    /// The original 0.8-second expiry belongs to one request, not to every later restore.
    func testUIKitNewerScrollRestorationSurvivesEarlierTimeout() async throws {
        let source = (1...140).map { "Scroll line \($0) שלום hello" }.joined(separator: "\n")
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        let view = editor.textView
        let originalInsets = view.contentInset
        defer { view.contentInset = originalInsets }
        try await until("The original UIKit editor must lay out the complete scroll fixture") {
            editor.layoutManager.ensureLayout(for: editor.container)
            return editor.maxScrollTop > 1000
        }
        let first = EditorController.Place(top: 320, selection: NSRange(location: 16, length: 0))
        let different = EditorController.Place(top: 720, selection: NSRange(location: 48, length: 0),
                                               caretWasPlaced: true)
        let load = editor.loadCount
        // Repeating the same place is still a new request with its own full lifetime.
        for (number, second) in [different, first].enumerated() {
            let firstRequested = ProcessInfo.processInfo.systemUptime
            editor.restore(first)
            try await Task.sleep(for: .milliseconds(500))
            let secondRequested = ProcessInfo.processInfo.systemUptime
            guard secondRequested - firstRequested < 0.75 else {
                XCTFail("The actual main-actor scheduling missed the overlapping-request interval")
                throw SDKUIKitFailure.timeout
            }
            editor.restore(second)
            try await Task.sleep(for: .milliseconds(400))
            let sampled = ProcessInfo.processInfo.systemUptime
            print("[scroll-restoration-expiry] case=\(number) firstElapsed=\(sampled - firstRequested) secondElapsed=\(sampled - secondRequested)")
            guard sampled - firstRequested >= 0.8, sampled - secondRequested < 0.75 else {
                XCTFail("The actual sample must follow the first expiry and precede the second expiry")
                throw SDKUIKitFailure.timeout
            }
            XCTAssertNotNil(editor.pendingPlace, "The first timer must not retire the later request")
            XCTAssertEqual(editor.pendingPlace?.top, second.top)
            XCTAssertEqual(editor.sourceSelection, second.selection)

            // A navigation transition can move the view before its bars settle.
            // The real inset callback must still restore the later request.
            editor.setScrollTop(second.top - editor.topInset - 96)
            XCTAssertEqual(editor.visibleTop, second.top - 96, accuracy: 0.5)
            let previousTop = view.adjustedContentInset.top
            view.contentInset.top += 24
            window.layoutIfNeeded()
            XCTAssertGreaterThan(view.adjustedContentInset.top, previousTop)
            XCTAssertEqual(editor.visibleTop, second.top, accuracy: 0.5)
            XCTAssertEqual(editor.sourceSelection, second.selection)
            XCTAssertEqual(editor.caretWasPlaced, second.caretWasPlaced)
            XCTAssertEqual(editor.loadCount, load)
            XCTAssertEqual(Data(value.source.utf8), Data(source.utf8))
            XCTAssertEqual(store.writes, 0)
            assertForeground(window, session: value)
            try await until("The later request must still expire through the original timer") {
                editor.pendingPlace == nil
            }
            let expiredAfter = ProcessInfo.processInfo.systemUptime - secondRequested
            XCTAssertGreaterThanOrEqual(expiredAfter, 0.8,
                                        "The later request must keep its own full original lifetime")
            print("[scroll-restoration-expired] case=\(number) secondElapsed=\(expiredAfter)")
        }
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


    // Export copies use the original resolver and rendering path. The host callback
    // changes are deliberate public delegate seams, not a second export engine.
    private func exportContextAssets() throws -> (folder: URL, first: URL, second: URL) {
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("Notebook-export-context-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let first = folder.appendingPathComponent("original.md")
        let second = folder.appendingPathComponent("replacement.md")
        try Data("Original asset — מקור\n".utf8).write(to: first)
        try Data("Different asset — אחר\n".utf8).write(to: second)
        return (folder, first, second)
    }

    func testUIKitExportSnapshotKeepsExactTargetsAndUnresolvedResults() async throws {
        let assets = try exportContextAssets()
        defer { try? FileManager.default.removeItem(at: assets.folder) }
        let composed = "\u{00E9}"
        let decomposed = "e\u{0301}"
        let missing = "חסר"
        let source = "[[\(composed)]] [[\(decomposed)]] [[\(missing)]]\n"
        let store = SDKUIKitStore(source: source)
        let value = try await session(store)
        let window = try await mount(SDKUIKitHolder(value))
        let editor = value.controller
        var calls: [Data: Int] = [:]
        var replacement = false
        value.resolveLink = { target in
            let key = Data(target.utf8)
            calls[key, default: 0] += 1
            if replacement { return assets.second }
            if key == Data(composed.utf8) { return assets.first }
            if key == Data(decomposed.utf8) { return assets.second }
            return nil
        }
        let load = editor.loadCount
        let selected = editor.selection
        let copy = await NoteExporter.layOut(editor, width: 320)
        XCTAssertEqual(Data(copy.editor.text.utf8), Data(source.utf8))
        XCTAssertNotEqual(Data(composed.utf8), Data(decomposed.utf8))
        for target in [composed, decomposed, missing] {
            XCTAssertGreaterThan(calls[Data(target.utf8), default: 0], 0,
                                 "The original copy load must actually resolve each original target")
        }
        let capturedCalls = calls
        replacement = true
        copy.editor.restyle(lines: Array(copy.editor.document.lines.indices))
        XCTAssertEqual(copy.delegate.editor(copy.editor, resolve: composed), assets.first)
        XCTAssertEqual(copy.delegate.editor(copy.editor, resolve: decomposed), assets.second)
        XCTAssertNil(copy.delegate.editor(copy.editor, resolve: missing))
        XCTAssertEqual(calls, capturedCalls,
                       "A restyle of the copied note must not consult the mutable live resolver again")
        XCTAssertTrue(copy.delegate.isValid)

        // A separate valid export still reaches the real UIKit PDF renderer.
        replacement = false
        let pdfBytes = await NoteExporter.pdfData(for: editor, title: "ייצוא מקורי")
        let pdf = try XCTUnwrap(pdfBytes)
        XCTAssertTrue(pdf.starts(with: Data("%PDF-".utf8)))
        let provider = try XCTUnwrap(CGDataProvider(data: pdf as CFData))
        let document = try XCTUnwrap(CGPDFDocument(provider))
        XCTAssertGreaterThan(document.numberOfPages, 0)
        let renderedTop = await NoteExporter.top(of: editor, title: "ייצוא מקורי",
                                                  size: CGSize(width: 120, height: 160), scale: 1)
        let top = try XCTUnwrap(renderedTop)
        XCTAssertGreaterThan(top.image.width, 0)
        XCTAssertGreaterThan(top.image.height, 0)

        // Having no delegate initially is a legitimate unresolved export, not retirement.
        let standalone = EditorController()
        standalone.load(text: "[[originally unresolved]]\n", folder: nil, title: "", meta: "")
        let unresolved = await NoteExporter.pdfData(for: standalone, title: "Unresolved")
        XCTAssertNotNil(unresolved)
        assertForeground(window, session: value)
        XCTAssertEqual(Data(editor.text.utf8), Data(source.utf8))
        XCTAssertEqual(editor.loadCount, load)
        XCTAssertEqual(editor.selection, selected)
        XCTAssertEqual(store.writes, 0)
        print("NOTEBOOK_EXPORT_CONTEXT valid exact-targets=\(capturedCalls.count) pdf-pages=\(document.numberOfPages)")
    }

    func testUIKitExportCopyRetainsOldLinksAndRejectsRetiredMisses() async throws {
        let assets = try exportContextAssets()
        defer { try? FileManager.default.removeItem(at: assets.folder) }
        for retirement in ["load", "delegate", "folder"] {
            let source = "![[kept]]\n[[missing]]\n"
            let store = SDKUIKitStore(source: source)
            let value = try await session(store)
            let window = try await mount(SDKUIKitHolder(value))
            let editor = value.controller
            var calls = 0
            var replacement = false
            value.resolveLink = { target in
                calls += 1
                return target == "kept" ? (replacement ? assets.second : assets.first) : nil
            }
            let copy = await NoteExporter.layOut(editor, width: 320)
            XCTAssertEqual(copy.delegate.editor(copy.editor, resolve: "kept"), assets.first)
            XCTAssertNil(copy.delegate.editor(copy.editor, resolve: "missing"))
            XCTAssertTrue(copy.delegate.isValid)
            let load = editor.loadCount
            let originalFolder = editor.folder
            let originalObject = try XCTUnwrap(copy.editor.storage.attribute(
                .notebookObject, at: 0, effectiveRange: nil) as? EditorObject)
            XCTAssertEqual(originalObject.kind.shownFile?.url, assets.first)
            replacement = true
            switch retirement {
            case "load":
                editor.load(text: source, folder: originalFolder, title: "Same bytes, later load", meta: "")
                XCTAssertEqual(editor.loadCount, load + 1)
            case "delegate":
                editor.delegate = nil
                XCTAssertNil(editor.delegate)
                XCTAssertEqual(editor.loadCount, load)
            default:
                editor.updateAssetBaseURL(assets.folder)
                XCTAssertEqual(editor.folder, assets.folder)
                XCTAssertEqual(editor.loadCount, load)
            }
            let afterRetirement = calls
            copy.editor.restyle(lines: Array(copy.editor.document.lines.indices))
            let restoredObject = try XCTUnwrap(copy.editor.storage.attribute(
                .notebookObject, at: 0, effectiveRange: nil) as? EditorObject)
            XCTAssertEqual(restoredObject.kind.shownFile?.url, assets.first,
                           "The native copied embed must keep the old asset, not the replacement document asset")
            XCTAssertEqual(copy.delegate.editor(copy.editor, resolve: "kept"), assets.first)
            XCTAssertNil(copy.delegate.editor(copy.editor, resolve: "missing"))
            XCTAssertTrue(copy.delegate.isValid,
                          "Already resolved URL and nil values belong to the original copy")
            XCTAssertEqual(calls, afterRetirement)
            XCTAssertNil(copy.delegate.editor(copy.editor, resolve: "late target"))
            XCTAssertFalse(copy.delegate.isValid,
                           "A refused new lookup must be distinct from a captured unresolved target")
            XCTAssertEqual(calls, afterRetirement)

            // Returning the live delegate/folder cannot revive an invalidated export.
            if retirement == "delegate" { editor.delegate = value }
            if retirement == "folder" { editor.updateAssetBaseURL(originalFolder) }
            let afterReturn = calls
            XCTAssertNil(copy.delegate.editor(copy.editor, resolve: "another late target"))
            XCTAssertFalse(copy.delegate.isValid)
            XCTAssertEqual(calls, afterReturn)
            XCTAssertEqual(Data(copy.editor.text.utf8), Data(source.utf8))
            assertForeground(window, session: value)
            XCTAssertEqual(store.writes, 0)
            print("NOTEBOOK_EXPORT_CONTEXT retired=\(retirement) cached-preserved=true new-query-refused=true")
        }
    }

    func testUIKitExportRefusesReentrantResolverRetirement() async throws {
        let assets = try exportContextAssets()
        defer { try? FileManager.default.removeItem(at: assets.folder) }
        for output in ["pdfData", "pdfFile", "thumbnail"] {
            let source = "[[reference]]\n"
            let store = SDKUIKitStore(source: source)
            let value = try await session(store)
            let window = try await mount(SDKUIKitHolder(value))
            let editor = value.controller
            let load = editor.loadCount
            var armed = true
            var retiredInsideResolver = false
            value.resolveLink = { _ in
                if armed {
                    armed = false
                    editor.load(text: source, folder: nil, title: "Reentrant later load", meta: "")
                    retiredInsideResolver = true
                }
                return assets.first
            }
            switch output {
            case "pdfData":
                let data = await NoteExporter.pdfData(for: editor, title: "Retired")
                XCTAssertNil(data, "An invalidated original resolver must not publish a partial PDF")
            case "pdfFile":
                let file = await NoteExporter.pdfFile(for: editor, title: "Retired")
                XCTAssertNil(file, "The existing nil boundary must prevent publication of a stale PDF file")
            default:
                let top = await NoteExporter.top(of: editor, title: "Retired",
                                                 size: CGSize(width: 120, height: 160), scale: 1)
                XCTAssertNil(top, "The thumbnail must not publish a partially resolved copy")
            }
            XCTAssertFalse(armed)
            XCTAssertTrue(retiredInsideResolver,
                          "The real original host callback must retire the source before output completes")
            XCTAssertEqual(editor.loadCount, load + 1)
            XCTAssertEqual(Data(editor.text.utf8), Data(source.utf8))
            assertForeground(window, session: value)
            XCTAssertEqual(store.writes, 0)
            print("NOTEBOOK_EXPORT_CONTEXT output=\(output) reentrant-load=true published=false")
        }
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
        // Notebook enters a neighbour at the physical text-frame edge and the
        // current caret's y. Query that point in a separate native view, keeping
        // its logical position and caret affinity together. This is Notebook's
        // point-entry contract, not an assertion about UIKit keyboard navigation.
        @MainActor
        func nativeEntry(_ text: NSAttributedString, frame: CGRect, right: Bool,
                         y: CGFloat) throws -> (offset: Int, caret: CGRect) {
            let storage = NSTextStorage()
            let layout = NSLayoutManager()
            let container = NSTextContainer(size: CGSize(width: frame.width, height: 10_000))
            container.lineFragmentPadding = 0
            layout.usesFontLeading = true
            layout.addTextContainer(container)
            storage.addLayoutManager(layout)
            let native = UITextView(frame: CGRect(x: 0, y: 0, width: frame.width, height: 10_000),
                                    textContainer: container)
            native.textContainerInset = .zero
            native.contentInset = .zero
            native.isScrollEnabled = false
            storage.setAttributedString(text)
            native.layoutIfNeeded()
            container.size = CGSize(width: frame.width, height: 10_000)
            layout.ensureLayout(for: container)
            let point = CGPoint(x: right ? 0 : frame.width,
                                y: min(max(y - frame.minY, 0), max(0, layout.usedRect(for: container).height - 1)))
            let position = try XCTUnwrap(native.closestPosition(to: point))
            let offset = native.offset(from: native.beginningOfDocument, to: position)
            return (offset, native.caretRect(for: position).offsetBy(dx: frame.minX, dy: frame.minY))
        }
        func assertCaret(_ actual: CGRect, _ expected: CGRect, context: String,
                         file: StaticString = #filePath, line: UInt = #line) {
            XCTAssertEqual(actual.minX, expected.minX, accuracy: 0.5, context, file: file, line: line)
            XCTAssertEqual(actual.minY, expected.minY, accuracy: 0.5, context, file: file, line: line)
            XCTAssertEqual(actual.width, expected.width, accuracy: 0.5, context, file: file, line: line)
            XCTAssertEqual(actual.height, expected.height, accuracy: 0.5, context, file: file, line: line)
        }
        for (word, direction) in [("שלום", "auto"), ("שלום", "ltr"),
                                  ("hello", "auto"), ("hello", "rtl")] {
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
                let targetFrame = try XCTUnwrap(drawn.model.textFrame(row: 0, column: 1, in: drawn.rect))
                let entryY = try XCTUnwrap(editor.tableCaretRect(at: value.selectedRange.location)).midY
                let expected = try nativeEntry(drawn.model.rows[0][1], frame: targetFrame, right: right, y: entryY)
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
                let context = "Notebook physical entry: \(word), dir=\(direction), right=\(right)"
                XCTAssertEqual(map[sourceOffset], expected.offset, context)
                let caret = try XCTUnwrap(editor.tableCaretRect(at: selection.location))
                assertCaret(caret, expected.caret, context: context)
                selectionDiagnostic("native-caret-entry", [
                    "context": context, "expectedOffset": expected.offset, "actualOffset": map[sourceOffset],
                    "expectedCaret": selectionDiagnosticRect(expected.caret),
                    "actualCaret": selectionDiagnosticRect(caret)
                ])
                try assertNativeTableCaret(view, editor: editor, at: selection.location)
                XCTAssertEqual(value.source, converted.markdown)
                XCTAssertEqual(store.writes, 0)
            }

            // Preserve the original row boundary navigation as well as entry
            // into a rich cell within a row.
            let grid = try XCTUnwrap(editor.activeGrid)
            try value.select(NSRange(location: grid.contents[0][2].upperBound, length: 0))
            let beforeRow = try XCTUnwrap(editor.gridDrawing(grid))
            let nextFrame = try XCTUnwrap(beforeRow.model.textFrame(row: 1, column: 0, in: beforeRow.rect))
            let entryY = try XCTUnwrap(editor.tableCaretRect(at: value.selectedRange.location)).midY
            let expectedRow = try nativeEntry(beforeRow.model.rows[1][0], frame: nextFrame, right: true, y: entryY)
            try sendGridArrow(true, in: view)
            XCTAssertEqual(grid.cell(at: value.selectedRange.location).map { [$0.row, $0.column] }, [1, 0])
            let lower = try XCTUnwrap(editor.gridDrawing(grid))
            XCTAssertEqual(lower.model.rows[1][0].string, word)
            let map = lower.model.maps[1][0]
            let leftEdge = expectedRow.offset
            let landed = value.selectedRange.location - grid.contents[1][0].location
            XCTAssertTrue(map.indices.contains(landed))
            if map.indices.contains(landed) { XCTAssertEqual(map[landed], leftEdge) }
            let rowCaret = try XCTUnwrap(editor.tableCaretRect(at: value.selectedRange.location))
            let rowContext = "Notebook next-row physical entry: \(word), dir=\(direction), right=true"
            assertCaret(rowCaret, expectedRow.caret, context: rowContext)
            selectionDiagnostic("native-caret-entry", [
                "context": rowContext, "expectedOffset": expectedRow.offset,
                "actualOffset": map.indices.contains(landed) ? map[landed] : -1,
                "expectedCaret": selectionDiagnosticRect(expectedRow.caret),
                "actualCaret": selectionDiagnosticRect(rowCaret)
            ])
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


    /// Temporary read-only diagnostics for the actual Selection3 failures. Assertions stay unchanged.
    private func selectionDiagnosticRect(_ rect: CGRect) -> [Double] {
        [Double(rect.minX), Double(rect.minY), Double(rect.width), Double(rect.height)]
    }

    private func selectionDiagnosticRects(_ rects: [UITextSelectionRect]) -> [[String: Any]] {
        rects.map { rect in
            ["rect": selectionDiagnosticRect(rect.rect),
             "writingDirection": rect.writingDirection.rawValue,
             "containsStart": rect.containsStart, "containsEnd": rect.containsEnd,
             "vertical": rect.isVertical]
        }
    }

    private func selectionDiagnostic(_ kind: String, _ value: [String: Any]) {
        if let data = try? JSONSerialization.data(withJSONObject: value, options: [.sortedKeys]),
           let text = String(data: data, encoding: .utf8) {
            print("UIKIT_SELECTION_DIAGNOSTIC " + kind + " " + text)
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
        let rectangles = native.selectionRects(for: try XCTUnwrap(native.textRange(from: start, to: end)))
        let glyphs = layout.glyphRange(forCharacterRange: range, actualCharacterRange: nil)
        var lines: [[String: Any]] = []
        layout.enumerateLineFragments(forGlyphRange: glyphs) { fragment, used, _, lineGlyphs, _ in
            lines.append(["fragment": self.selectionDiagnosticRect(fragment),
                          "used": self.selectionDiagnosticRect(used),
                          "glyphRange": [lineGlyphs.location, lineGlyphs.length]])
        }
        var levels = [UInt8](repeating: 0, count: glyphs.length)
        let levelCount = layout.getGlyphs(in: glyphs, glyphs: nil, properties: nil,
                                         characterIndexes: nil, bidiLevels: &levels)
        let attributeIndex = min(range.location, max(0, text.length - 1))
        let paragraph = text.length > 0 ? text.attribute(.paragraphStyle, at: attributeIndex, effectiveRange: nil) as? NSParagraphStyle : nil
        selectionDiagnostic("native", [
            "text": text.string, "textLength": text.length,
            "range": [range.location, range.length], "width": Double(width),
            "selectedRange": [native.selectedRange.location, native.selectedRange.length],
            "inWindow": native.window != nil, "displayScale": Double(native.traitCollection.displayScale),
            "paragraphDirection": String(describing: paragraph?.baseWritingDirection),
            "alignment": String(describing: paragraph?.alignment),
            "rectangles": selectionDiagnosticRects(rectangles),
            "caretStart": selectionDiagnosticRect(native.caretRect(for: start)),
            "caretEnd": selectionDiagnosticRect(native.caretRect(for: end)),
            "glyphBounds": selectionDiagnosticRect(layout.boundingRect(forGlyphRange: glyphs, in: container)),
            "glyphRange": [glyphs.location, glyphs.length],
            "bidiLevels": levels, "bidiLevelCount": levelCount, "lines": lines
        ])
        return rectangles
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
        selectionDiagnostic("endpoint-comparison", [
            "start": start, "sourceLine": line,
            "origin": [Double(origin.x), Double(origin.y)],
            "actualCount": actual.count, "nativeCount": native.count,
            "actualEndpoints": selectionDiagnosticRects(actualEnds),
            "nativeEndpoints": selectionDiagnosticRects(nativeEnds)
        ])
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
            selectionDiagnostic("case", ["name": "single-cell", "word": word, "direction": direction])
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
            selectionDiagnostic("case", ["name": "mixed-single-cell", "column": column])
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
        selectionDiagnostic("case", ["name": "mixed-multiple-cells"])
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
        selectionDiagnostic("case", ["name": "wrapped-cell"])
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
