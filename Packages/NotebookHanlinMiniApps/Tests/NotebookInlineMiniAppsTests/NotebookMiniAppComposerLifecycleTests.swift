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

/// Original Workspace/NoteDocument/window and lifecycle queue. These regressions
/// keep the native writer and original Hanlin authoring/renderer intact; a gate
/// schedules an actual queued write, without supplying a replacement store.
@MainActor
final class NotebookMiniAppComposerLifecycleTests: XCTestCase {
    private enum FixtureError: Error, Equatable { case timeout }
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
    private var gates: [ComposerGate] = []
    private var composers: [NotebookMiniAppComposer] = []
    private var saves: [Task<Bool, Never>] = []
    private var barriers: [Task<Void, Error>] = []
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
        for save in saves { _ = await save.value }
        for barrier in barriers { _ = await barrier.result }
        for composer in composers { composer.retire() }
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
            .appendingPathComponent("notebook-miniapp-composer-\(UUID().uuidString)", isDirectory: true)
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

    private func composer(_ host: NotebookMiniAppsHost, _ fixture: NativeFixture) throws -> NotebookMiniAppComposer {
        let binding = try fixture.workspace.captureNativeSelection()
        let composer = try NotebookMiniAppComposer(workspace: fixture.workspace, binding: binding,
                                                    host: host, scope: fixture.scope)
        composer.title = "טיוטה מקורית"
        composer.document = try HanlinRichDocumentAuthoring.appending(.text,
            input: .init(content: "תוכן עשיר נשמר בפתק המקורי"), to: composer.document)
        composers.append(composer)
        return composer
    }

    private func persisted(_ fixture: NativeFixture, _ composer: NotebookMiniAppComposer) async throws -> Data {
        await NoteDocument.allWritten()
        let bytes = try Data(contentsOf: fixture.first)
        let text = try XCTUnwrap(String(data: bytes, encoding: .utf8))
        let blocks = NotebookEmbeddedContentFormat.scan(text).blocks
        XCTAssertEqual(blocks.count, 1, "A retry must never create a second MiniApp instance")
        let content = try XCTUnwrap(blocks.first?.content)
        XCTAssertEqual(content.reference.appID, NotebookInlineMiniApps.appID)
        XCTAssertEqual(content.reference.documentID, composer.document.identity.conversationID)
        XCTAssertEqual(content.reference.instanceID, composer.document.identity.messageID)
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(content), composer.document)
        XCTAssertTrue(fixture.workspace.editor.embeddedContentBinding?.staged.isEmpty == true)
        return bytes
    }

    func testRetiredInsertedComposerCannotAcknowledgeAnotherSave() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let composer = try composer(host, fixture)
        let originalLoad = fixture.workspace.editor.loadCount
        let first = await composer.save()
        XCTAssertTrue(first)
        XCTAssertTrue(composer.inserted)
        XCTAssertEqual(fixture.workspace.editor.loadCount, originalLoad,
                       "The original insertion is an edit within the same native load")
        let saved = try await persisted(fixture, composer)

        composer.retire()
        let retry = await composer.save()
        XCTAssertFalse(retry, "A retired presentation cannot acknowledge a native retry")
        XCTAssertFalse(composer.showsSaveError, "Retirement cannot publish a new error into the old presentation")
        XCTAssertFalse(composer.returnToNote())
        XCTAssertFalse(composer.discard())
        let after = try await persisted(fixture, composer)
        XCTAssertEqual(after, saved)
    }

    func testReloadingSameNoteRetiresTheInsertedComposersNativeLoad() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let composer = try composer(host, fixture)
        let first = await composer.save()
        XCTAssertTrue(first)
        let saved = try await persisted(fixture, composer)
        let workspace = fixture.workspace
        let note = try XCTUnwrap(workspace.note)
        let originalLoad = workspace.editor.loadCount
        let source = workspace.editor.text

        // The same native document can acquire a new editor load. Rebind the
        // original renderer as the Workspace does; do not change the native file.
        workspace.editor.load(text: source, folder: fixture.first.deletingLastPathComponent(),
                              title: "First", meta: "")
        workspace.bindEmbeddedContent(note, editor: workspace.editor)
        XCTAssertTrue(workspace.note === note)
        XCTAssertEqual(workspace.editor.loadCount, originalLoad + 1)
        XCTAssertEqual(workspace.editor.text, source)
        XCTAssertNotNil(workspace.editor.embeddedContentBinding)

        let retry = await composer.save()
        XCTAssertFalse(retry, "Note identity alone cannot authorize a different native editor load")
        XCTAssertTrue(composer.showsSaveError)
        let after = try await persisted(fixture, composer)
        XCTAssertEqual(after, saved)
    }

    func testRetirementDuringQueuedNativeFlushPreservesWriteWithoutPresentationAcknowledgement() async throws {
        let host = makeHost(), fixture = try await fixture(host)
        let composer = try composer(host, fixture)
        let lifecycle = fixture.workspace.embeddedContentLifecycle
        try await until { lifecycle.pending == 0 }
        let gate = ComposerGate()
        gates.append(gate)
        let barrier = lifecycle.enqueue { await gate.wait() }
        barriers.append(barrier)
        defer { gate.release() }
        try await until { gate.isWaiting }

        let pending = Task { @MainActor in await composer.save() }
        saves.append(pending)
        try await until { composer.inserted && composer.isSaving && lifecycle.pending == 2 }
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(fixture.workspace.editor.text).blocks.count, 1)
        composer.retire()
        gate.release()
        try await barrier.value
        let acknowledged = await pending.value

        XCTAssertFalse(acknowledged, "A completed write cannot acknowledge an already retired presentation")
        XCTAssertTrue(composer.inserted, "The applied native draft remains owned by the original note")
        XCTAssertFalse(composer.isSaving)
        XCTAssertFalse(composer.showsSaveError)
        XCTAssertFalse(composer.returnToNote())
        try await until { lifecycle.pending == 0 }
        _ = try await persisted(fixture, composer)
    }
}

@MainActor
private final class ComposerGate {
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
