#if os(macOS) || os(iOS)
#if os(macOS)
import AppKit
#else
import UIKit
#endif
import Foundation
import SwiftUI
import XCTest
import HanlinPresentationKit
import HanlinRichUI
@testable import NotebookKit
@testable import NotebookInlineMiniApps
@testable import NotebookMiniAppsHost

/// Original native Workspace/NoteDocument/window capabilities, with an explicit
/// test-only action supplier. These cases do not activate a real provider,
/// qualify native text-consuming actions, or establish two UIWindowScenes.
@MainActor
final class NotebookMiniAppActionOwnershipTests: XCTestCase {
    private enum FixtureError: Error, Equatable { case timeout, denied, transport }
    private struct NativeFixture {
        let workspace: Workspace
        let first: URL
        let second: URL
        let scope: NotebookWorkspacePresentationScope
        let mount: UUID
    }
    private var folders: [URL] = []
    private var workspaces: [Workspace] = []
    private var roots: [AnyObject] = []
    private var hosts: [NotebookMiniAppsHost] = []
    private var gates: [ActionGate] = []
    #if os(macOS)
    private var windows: [NSWindow] = []
    #else
    private var windows: [UIWindow] = []
    private var previousKeyWindows: [UIWindow] = []
    private var nativeParents: [ObjectIdentifier: UIViewController] = [:]
    #endif

    override func setUp() async throws {
        #if os(macOS)
        XCTAssertTrue(NSApplication.shared.isRunning,
                      "The original native application must own the event loop")
        XCTAssertEqual(NSApplication.shared.activationPolicy(), .regular)
        #else
        try await until {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        #endif
    }

    override func tearDown() async throws {
        for host in hosts { host.installActionHandler(nil) }
        for gate in gates { gate.release() }
        await Task.yield()
        for workspace in workspaces { workspace.note?.close() }
        #if os(macOS)
        for window in windows { window.close() }
        #else
        for window in windows {
            window.isHidden = true
            window.rootViewController = nil
        }
        for window in previousKeyWindows where window.windowScene?.activationState == .foregroundActive {
            window.makeKeyAndVisible()
        }
        nativeParents.removeAll()
        #endif
        roots.removeAll()
        await NoteDocument.allWritten()
        for folder in folders { try? FileManager.default.removeItem(at: folder) }
    }

    private func until(_ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(5)
        while !condition() {
            guard Date() < deadline else {
                XCTFail("The original native host did not reach the expected state", file: file, line: line)
                throw FixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(10))
        }
    }

    private func makeHost() -> NotebookMiniAppsHost {
        let host = NotebookMiniAppsHost()
        hosts.append(host)
        return host
    }

    /// Uses the same actual-window fixture as the accepted Workspace14 host.
    /// The registration calls the exact method used by the product onAppear;
    /// the window witness is mounted through the actual public SwiftUI modifier.
    private func fixture(_ host: NotebookMiniAppsHost, mountWitness: Bool = true) async throws -> NativeFixture {
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("notebook-miniapp-action-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        folders.append(folder)
        let first = folder.appendingPathComponent("First.md")
        let second = folder.appendingPathComponent("Second.md")
        try "Private selected note text\n".write(to: first, atomically: true, encoding: .utf8)
        try "Replacement note\n".write(to: second, atomically: true, encoding: .utf8)
        let workspace = Workspace()
        workspaces.append(workspace)
        workspace.open(first)
        #if os(macOS)
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 800, height: 600),
                              styleMask: [.titled, .closable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView = workspace.editor.view
        windows.append(window)
        window.makeKeyAndOrderFront(nil)
        NSApplication.shared.activate(ignoringOtherApps: true)
        try await until { NSApplication.shared.isActive && window.isVisible }
        #else
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        if let previous = scene.windows.first(where: \.isKeyWindow) {
            previousKeyWindows.append(previous)
        }
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        let controller = UIViewController()
        controller.view = workspace.editor.view
        window.rootViewController = controller
        nativeParents[ObjectIdentifier(workspace)] = controller
        windows.append(window)
        window.makeKeyAndVisible()
        try await until {
            UIApplication.shared.applicationState == .active &&
                scene.activationState == .foregroundActive &&
                window.windowScene === scene && !window.isHidden && window.isKeyWindow
        }
        window.layoutIfNeeded()
        #endif
        try await until { workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText }
        XCTAssertEqual(workspace.currentURL, first)
        #if os(macOS)
        XCTAssertTrue(window.makeFirstResponder(workspace.editor.textView))
        workspace.editor.textView.setSelectedRange(NSRange(location: 0, length: 8))
        #else
        XCTAssertTrue(workspace.editor.textView.becomeFirstResponder())
        workspace.editor.textView.selectedRange = NSRange(location: 0, length: 8)
        #endif
        let binding = try workspace.captureNativeSelection()
        XCTAssertEqual(binding.selection.selectedText, "Private ")
        binding.invalidate()
        let result = NativeFixture(workspace: workspace, first: first, second: second,
                                   scope: NotebookWorkspacePresentationScope(), mount: UUID())
        host.attach(workspace, in: result.scope, mount: result.mount)
        if mountWitness { try await attachWitness(result) }
        return result
    }

    private func attachWitness(_ fixture: NativeFixture) async throws {
        let root = Color.clear.notebookWorkspacePresentationRoot(fixture.scope)
        #if os(macOS)
        let view = NSHostingView(rootView: root)
        view.frame = NSRect(x: 0, y: 0, width: 1, height: 1)
        fixture.workspace.editor.view.addSubview(view)
        view.layoutSubtreeIfNeeded()
        roots.append(view)
        #else
        let parent = try XCTUnwrap(nativeParents[ObjectIdentifier(fixture.workspace)])
        let controller = UIHostingController(rootView: root)
        parent.addChild(controller)
        controller.view.frame = CGRect(x: 0, y: 0, width: 1, height: 1)
        fixture.workspace.editor.view.addSubview(controller.view)
        controller.didMove(toParent: parent)
        controller.view.layoutIfNeeded()
        roots.append(controller)
        #endif
        try await until { fixture.scope.containsEditor(in: fixture.workspace) }
    }

    private func detachWitness(_ fixture: NativeFixture) async throws {
        // Remove only the real routing witness. The native editor remains in
        // its visible window, so its binding alone cannot prove root ownership.
        #if os(macOS)
        let view = try XCTUnwrap(roots.last as? NSView)
        view.removeFromSuperview()
        #else
        let controller = try XCTUnwrap(roots.last as? UIViewController)
        controller.willMove(toParent: nil)
        controller.view.removeFromSuperview()
        controller.removeFromParent()
        #endif
        try await until { !fixture.scope.containsEditor(in: fixture.workspace) }
    }

    private func content(_ fixture: NativeFixture) throws -> NotebookEmbeddedContent {
        let source = try HanlinRichDocumentAuthoring.source(.form,
            input: .init(title: "טופס", content: "שם\nתאריך"))
        return try NotebookInlineMiniApps.makeContent(
            // Match the original composer's not-yet-inserted document identity.
            documentID: fixture.workspace.editor.embeddedDocumentID ?? UUID(),
            title: "טופס", source: source, plainText: "שם ותאריך")
    }

    private func action(_ content: NotebookEmbeddedContent) throws -> PresentationAction {
        let document = try NotebookInlineMiniApps.validatedDocument(content)
        let part = try XCTUnwrap(document.parts.first {
            if case .openUI = $0.payload { return true }
            return false
        })
        return .init(identity: document.identity, partID: part.id, name: "submit", parameters: [:])
    }

    private func route(_ host: NotebookMiniAppsHost, _ fixture: NativeFixture,
                       _ action: PresentationAction) -> NotebookMiniAppActionRoute {
        // This is the same root selection and constructor used by presentation().
        NotebookMiniAppActionRoute(host: host, workspace: fixture.workspace,
            identity: action.identity, scope: host.actionScope(for: fixture.workspace))
    }

    func testDefaultDenialAndExplicitNonconsumingServiceForwardExactIdentity() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let action = try action(content(fixture))
        let route = route(host, fixture, action)
        do {
            _ = try await route.perform(action.identity, action)
            XCTFail("No installed service may not grant an action")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .actionNotAuthorized)
        }
        var validations: (@MainActor () throws -> Void)?
        var calls = 0
        host.installActionHandler { validate in
            validations = validate
            try validate()
            return { identity, received in
                try validate() // Original precommit boundary for this nonconsuming supplier.
                XCTAssertEqual(identity, action.identity)
                XCTAssertEqual(received.identity, action.identity)
                calls += 1
                return .string("accepted")
            }
        }
        let value = try await route.perform(action.identity, action)
        XCTAssertEqual(value, .string("accepted"))
        XCTAssertEqual(calls, 1)
        let retired = try XCTUnwrap(validations)
        XCTAssertThrowsError(try retired()) { XCTAssertEqual($0 as? NotebookWorkspaceEditError, .staleSelection) }
        let foreign = PresentationMessageIdentity(appID: action.identity.appID,
            conversationID: action.identity.conversationID, messageID: UUID())
        do {
            _ = try await route.perform(foreign, action)
            XCTFail("A different instance cannot reach the explicit provider")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .identityMismatch)
        }
        XCTAssertEqual(calls, 1)
        XCTAssertEqual(try String(contentsOf: fixture.first, encoding: .utf8), "Private selected note text\n")
    }

    func testLivePermissionAndProviderErrorsAreForwardedWithoutGrantingNativeEdits() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let action = try action(content(fixture))
        let route = route(host, fixture, action)
        for deniedAtFactory in [true, false] {
            var handlerCalls = 0
            host.installActionHandler { validate in
                try validate()
                if deniedAtFactory { throw FixtureError.denied }
                return { _, _ in
                    handlerCalls += 1
                    await Task.yield()
                    try validate()
                    throw FixtureError.transport
                }
            }
            do {
                _ = try await route.perform(action.identity, action)
                XCTFail("An explicit provider error cannot become success")
            } catch {
                XCTAssertEqual(error as? FixtureError, deniedAtFactory ? .denied : .transport)
            }
            XCTAssertEqual(handlerCalls, deniedAtFactory ? 0 : 1)
        }
        XCTAssertEqual(fixture.workspace.editor.text, "Private selected note text\n")
        XCTAssertEqual(try String(contentsOf: fixture.first, encoding: .utf8), "Private selected note text\n")
    }

    func testInFlightServiceRechecksOriginalPrecommitAfterDetachReconfigureUndoOrRevoke() async throws {
        for boundary in ["detach", "reconfigure", "undo", "revoke", "witness"] {
            let host = makeHost(), fixture = try await fixture(host)
            let content = try content(fixture), action = try action(content)
            let route = route(host, fixture, action)
            let gate = ActionGate()
            gates.append(gate)
            var nativeValidator: (@MainActor () throws -> Void)?
            var effects = 0
            host.installActionHandler { validate in
                nativeValidator = validate
                return { _, _ in
                    await gate.wait()
                    try validate() // The supplier, not a later result check, fences its effect.
                    effects += 1
                    return .null
                }
            }
            let presentation = try NotebookInlineMiniApps.factory(
                perform: route.perform, invalidateActions: route.invalidate)(content) { _, _ in }
            let pending = Task { @MainActor in try await route.perform(action.identity, action) }
            try await until { gate.isWaiting }
            switch boundary {
            case "detach": host.detach(fixture.workspace, in: fixture.scope, mount: fixture.mount)
            case "reconfigure": host.installActionHandler(nil)
            case "undo": try presentation.replaceDocument(content.payload) // Same-content authoritative generation.
            case "revoke": presentation.revoke()
            case "witness": try await detachWitness(fixture)
            default: XCTFail("Unknown fixture boundary")
            }
            let validate = try XCTUnwrap(nativeValidator)
            XCTAssertThrowsError(try validate()) {
                if boundary == "witness" {
                    XCTAssertEqual($0 as? NotebookWorkspaceEditError, .unavailableWindow)
                } else {
                    XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
                }
            }
            gate.release()
            do {
                _ = try await pending.value
                XCTFail("The retired service must not complete into its successor")
            } catch {
                XCTAssertTrue(error is NotebookInlineMiniAppError || error is NotebookWorkspaceEditError)
            }
            XCTAssertEqual(effects, 0, "The original precommit validator must reject before the supplier effect")
            XCTAssertEqual(try String(contentsOf: fixture.first, encoding: .utf8), "Private selected note text\n")
            presentation.revoke()
        }
    }

    func testDelayedWindowWitnessAndLateOldMountCannotBorrowAReplacementRoot() async throws {
        let host = makeHost(), fixture = try await fixture(host, mountWitness: false)
        let action = try action(content(fixture))
        XCTAssertFalse(fixture.scope.containsEditor(in: fixture.workspace))
        XCTAssertTrue(host.actionScope(for: fixture.workspace) === fixture.scope)
        let delayed = route(host, fixture, action)
        var calls = 0
        host.installActionHandler { validate in
            return { _, _ in try validate(); calls += 1; return .null }
        }
        do {
            _ = try await delayed.perform(action.identity, action)
            XCTFail("A registered root without an actual native window has no capability")
        } catch {
            XCTAssertEqual(error as? NotebookWorkspaceEditError, .unavailableWindow)
        }
        XCTAssertEqual(calls, 0)
        try await attachWitness(fixture)
        _ = try await delayed.perform(action.identity, action)
        XCTAssertEqual(calls, 1, "The same known root becomes usable after real native attachment")

        let replacementMount = UUID()
        host.attach(fixture.workspace, in: fixture.scope, mount: replacementMount)
        let current = route(host, fixture, action)
        host.detach(fixture.workspace, in: fixture.scope, mount: fixture.mount)
        _ = try await current.perform(action.identity, action)
        XCTAssertEqual(calls, 2, "An old onDisappear cannot detach the current mount")
        do {
            _ = try await delayed.perform(action.identity, action)
            XCTFail("A retired old mount cannot borrow the replacement registration")
        } catch {
            XCTAssertEqual(error as? NotebookWorkspaceEditError, .unavailableWindow)
        }
        let other = try await self.fixture(host)
        let foreign = NotebookMiniAppActionRoute(host: host, workspace: fixture.workspace,
            identity: action.identity, scope: other.scope)
        do {
            _ = try await foreign.perform(action.identity, action)
            XCTFail("A different native window cannot supply this editor's capability")
        } catch {
            XCTAssertEqual(error as? NotebookWorkspaceEditError, .unavailableWindow)
        }
        XCTAssertEqual(calls, 2)
    }

    func testNativeNoteReplacementAndSynchronousFactoryReconfigurationRemainStale() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let action = try action(content(fixture))
        let route = route(host, fixture, action)
        var handlerCalls = 0
        host.installActionHandler { validate in
            try validate()
            host.installActionHandler(nil)
            return { _, _ in handlerCalls += 1; return .null }
        }
        do {
            _ = try await route.perform(action.identity, action)
            XCTFail("Reconfiguration during factory creation must retire the captured invocation")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .revoked)
        }
        XCTAssertEqual(handlerCalls, 0)

        let gate = ActionGate()
        gates.append(gate)
        var effects = 0
        host.installActionHandler { validate in
            return { _, _ in
                await gate.wait()
                try validate()
                effects += 1
                return .null
            }
        }
        let pending = Task { @MainActor in try await route.perform(action.identity, action) }
        try await until { gate.isWaiting }
        fixture.workspace.open(fixture.second)
        try await until {
            fixture.workspace.currentURL == fixture.second &&
                fixture.workspace.note?.isLoaded == true &&
                !fixture.workspace.editor.isWaitingForText
        }
        gate.release()
        do {
            _ = try await pending.value
            XCTFail("An old native note cannot deliver its action into the new note")
        } catch {
            XCTAssertTrue(error is NotebookInlineMiniAppError || error is NotebookWorkspaceEditError)
        }
        XCTAssertEqual(effects, 0)
        XCTAssertEqual(fixture.workspace.editor.text, "Replacement note\n")
        XCTAssertEqual(try String(contentsOf: fixture.first, encoding: .utf8), "Private selected note text\n")
    }
}

@MainActor
private final class ActionGate {
    private var continuation: CheckedContinuation<Void, Never>?
    var isWaiting: Bool { continuation != nil }
    func wait() async { await withCheckedContinuation { continuation = $0 } }
    func release() {
        let current = continuation
        continuation = nil
        current?.resume()
    }
}
#endif
