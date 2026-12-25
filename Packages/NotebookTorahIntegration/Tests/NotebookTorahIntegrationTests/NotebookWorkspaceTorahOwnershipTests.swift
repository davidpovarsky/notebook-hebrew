#if os(macOS) || os(iOS)
#if os(macOS)
import AppKit
#else
import UIKit
#endif
import Foundation
import SwiftUI
import XCTest
import TorahInspectorCore
@testable import NotebookKit
@testable import NotebookTorahIntegration

/// Real native Workspace/NoteDocument/window ownership. Provider data is a
/// fixture; these cases do not qualify a live corpus, online API or Inspector UI.
@MainActor
final class NotebookWorkspaceTorahOwnershipTests: XCTestCase {
    private var folders: [URL] = []
    private var workspaces: [Workspace] = []
    private var presentationScopes: [ObjectIdentifier: NotebookWorkspacePresentationScope] = [:]
    private var presentationRoots: [AnyObject] = []
    #if os(macOS)
    private var windows: [NSWindow] = []
    #else
    private var windows: [UIWindow] = []
    private var previousKeyWindows: [UIWindow] = []
    #endif
    private var hosts: [NotebookWorkspaceTorahHost] = []
    override func setUp() async throws {
        #if os(macOS)
        let application = NSApplication.shared
        // XCTest is injected into the dedicated native macOS application.
        // Its real NSApplication.run loop must own activation and event delivery.
        XCTAssertTrue(application.isRunning, "Run the NotebookTorahNativeHost scheme in the GUI session")
        XCTAssertEqual(application.activationPolicy(), .regular)
        print("Notebook Torah native app host: running=\(application.isRunning), policy=\(application.activationPolicy().rawValue)")
        #else
        // The application host must supply a genuine foreground scene.
        // Never synthesize activation state or bypass native binding checks.
        try await until {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        #endif
    }

    override func tearDown() async throws {
        for host in hosts { host.install(nil) }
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
        #endif
        presentationRoots.removeAll()
        presentationScopes.removeAll()
        await NoteDocument.allWritten()
        for folder in folders { try? FileManager.default.removeItem(at: folder) }
    }

    private func until(_ condition: () -> Bool, file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(5)
        while !condition() {
            guard Date() < deadline else {
                XCTFail("The original native host did not reach the expected state", file: file, line: line)
                throw OwnershipFixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(10))
        }
    }

    private func fixture() async throws -> (Workspace, URL, URL) {
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("notebook-torah-ownership-\(UUID().uuidString)", isDirectory: true)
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
        do {
            try await until { NSApplication.shared.isActive && window.isVisible }
        } catch {
            print("Notebook Torah XCTest foreground failure: active=\(NSApplication.shared.isActive), visible=\(window.isVisible), policy=\(NSApplication.shared.activationPolicy().rawValue), running=\(NSApplication.shared.isRunning)")
            throw error
        }
        print("Notebook Torah XCTest foreground: \(NSApplication.shared.isActive), visible: \(window.isVisible)")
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
        windows.append(window)
        window.makeKeyAndVisible()
        do {
            try await until {
                UIApplication.shared.applicationState == .active &&
                    scene.activationState == .foregroundActive &&
                    window.windowScene === scene && !window.isHidden && window.isKeyWindow
            }
        } catch {
            print("Notebook Torah UIKit foreground failure: app=\(UIApplication.shared.applicationState.rawValue), scene=\(scene.activationState.rawValue), hidden=\(window.isHidden), key=\(window.isKeyWindow)")
            throw error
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
        XCTAssertEqual(try workspace.captureNativeSelection().selection.selectedText, "Private ")

        // Mount the same public window witness used by the real root modifier.
        // The original native editor/window, activation checks and binding are
        // unchanged; no synthetic window or foreground state is injected.
        let scope = NotebookWorkspacePresentationScope()
        let root = Color.clear.notebookWorkspacePresentationRoot(scope)
        #if os(macOS)
        let presentationRoot = NSHostingView(rootView: root)
        presentationRoot.frame = NSRect(x: 0, y: 0, width: 1, height: 1)
        workspace.editor.view.addSubview(presentationRoot)
        presentationRoot.layoutSubtreeIfNeeded()
        #else
        let presentationRoot = UIHostingController(rootView: root)
        controller.addChild(presentationRoot)
        presentationRoot.view.frame = CGRect(x: 0, y: 0, width: 1, height: 1)
        workspace.editor.view.addSubview(presentationRoot.view)
        presentationRoot.didMove(toParent: controller)
        presentationRoot.view.layoutIfNeeded()
        #endif
        presentationRoots.append(presentationRoot)
        presentationScopes[ObjectIdentifier(workspace)] = scope
        try await until { scope.containsEditor(in: workspace) }
        return (workspace, first, second)
    }

    private func invoke(_ host: NotebookWorkspaceTorahHost, in workspace: Workspace,
                        file: StaticString = #filePath, line: UInt = #line) {
        guard let scope = presentationScopes[ObjectIdentifier(workspace)] else {
            XCTFail("The real native fixture root was not mounted", file: file, line: line)
            return
        }
        host.workspaceExtension.scoped(to: scope).perform(in: workspace)
    }

    private func host() -> NotebookWorkspaceTorahHost {
        let host = NotebookWorkspaceTorahHost()
        hosts.append(host)
        return host
    }

    private static var resolved: TorahInspectorSelection {
        .init(providerID: "fixture", canonicalRef: "Genesis 1:1", preferredSegmentRef: "Genesis 1:1")
    }

    private func repository() -> TorahInspectorRepository {
        let document = TorahTextDocument(providerID: "fixture", requestedRef: "Genesis 1:1",
            canonicalRef: "Genesis 1:1", hebrewRef: "בראשית א א", sectionRef: "Genesis 1",
            segments: [.init(canonicalRef: "Genesis 1:1", hebrewRef: "בראשית א א", text: "בראשית", ordinal: 0)],
            version: .init(language: "hebrew", versionTitle: "original fixture", license: "fixture"),
            rawProviderPayload: "{}")
        return .init(textFetcher: { _, _ in document }, linksFetcher: { _, _ in [] }, topicsFetcher: { _, _ in [] })
    }

    // MARK: - Notes about a source

    private func runtime(library: NotebookTorahLibrary?) -> NotebookWorkspaceTorahRuntime {
        .init(repository: repository(), resolveSource: { _ in Self.resolved }, validateHost: {}, library: library)
    }

    func testNoteActionsComeOnlyWithTheirLibraryAndNoTabIsOffered() async throws {
        let (workspace, _, _) = try await fixture()
        let host = host()
        let without = runtime(library: nil)
        host.install(without)
        try await presentInspector(host, in: workspace)
        XCTAssertNil(host.actions.onAddNote)
        XCTAssertNil(host.actions.onOpenRelatedDocument)
        XCTAssertFalse(host.configuration(of: without).availableTools.contains(.relatedDocuments))

        let with = runtime(library: NotebookTorahLibrary())
        host.install(with)
        try await presentInspector(host, in: workspace)
        let actions = host.actions
        XCTAssertNotNil(actions.onAddNote)
        XCTAssertNotNil(actions.onOpenNote)
        XCTAssertNotNil(actions.onDeleteNote)
        XCTAssertTrue(actions.noteActionUnlinksSource)
        XCTAssertNotNil(actions.onOpenRelatedDocument)
        XCTAssertNotNil(actions.onUnlinkRelatedDocument)
        XCTAssertNil(actions.onOpenInNewTab)
        XCTAssertTrue(host.configuration(of: with).availableTools.contains(.relatedDocuments))
    }

    func testAddingANoteMakesAFileWithTheLinkAndLeavesTheOpenNoteAlone() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host()
        host.install(runtime(library: NotebookTorahLibrary()))
        try await presentInspector(host, in: workspace)
        // Without a folder of its own the note would go to this machine's default library.
        workspace.selectedFolder = first.deletingLastPathComponent()
        let folder = try XCTUnwrap(workspace.folderForNewNote)
        guard folder.path == first.deletingLastPathComponent().path else { return XCTFail("Not the fixture's folder") }
        try XCTUnwrap(host.actions.onAddNote)(Self.resolved, { XCTFail("The panel is closed before the note is made") })
        try await until { workspace.currentURL != first && workspace.note?.isLoaded == true }
        XCTAssertNil(host.selection)
        let made = try XCTUnwrap(workspace.currentURL)
        XCTAssertEqual(made.lastPathComponent, "בראשית א א.md")
        XCTAssertEqual(try String(contentsOf: made, encoding: .utf8),
                       "[בראשית א א](torah-source://fixture/Genesis%201%3A1)\n\n")
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")
    }

    /// The panel can be on a source whose text the repository doesn't keep; its name is only in that text.
    func testRelatedDocumentsIncludeAQuotationOfASourceNotReadYet() async throws {
        let (workspace, _, _) = try await fixture()
        workspace.editor.insert("בראשית\n(בראשית א א)\n")
        let library = NotebookTorahLibrary()
        let original = repository()
        let unread = TorahInspectorRepository(textFetcher: { reference, provider in
            try await original.document(for: reference, providerID: provider)
        }, notesFetcher: library.notesFetcher, relatedDocumentsFetcher: library.relatedDocumentsFetcher)
        library.connect(unread)
        library.attach(workspace)
        XCTAssertNil(unread.cachedDocument(for: "Genesis 1:1", providerID: "fixture"))
        let found = try await unread.relatedDocuments(for: Self.resolved)
        XCTAssertEqual(found.documents.map(\.sourceReference), ["בראשית א א"])
        XCTAssertEqual(found.documents.map(\.canUnlink), [false])
    }

    // MARK: - Links in a note

    private func follow(_ address: String, with host: NotebookWorkspaceTorahHost, in workspace: Workspace) throws {
        let scope = try XCTUnwrap(presentationScopes[ObjectIdentifier(workspace)])
        workspace.linkOpeners = [ObjectIdentifier(scope): [host.workspaceExtension.scoped(to: scope)]]
        workspace.editor(workspace.editor, open: .url(address))
    }

    private final class Asked { var references: [String] = [] }

    private func linkedRuntime(_ asked: Asked) -> NotebookWorkspaceTorahRuntime {
        let source = TorahInspectorSelection(source: .init(providerID: "fixture", stableBookID: "genesis.txt",
            editionID: "fixture", canonicalRef: "Genesis 1:1"))
        let resolve: NotebookWorkspaceTorahRuntime.ResolveSource = { asked.references.append($0); return source }
        return .init(repository: repository(), resolveSource: resolve, validateHost: {}, sourceOptions: [
            .init(id: "fixture", title: "On device", isOnline: false, resolve: resolve),
            .init(id: "online", title: "Online", isOnline: true, resolve: resolve)
        ])
    }

    func testALinkToALocalSourceOpensItInThePanel() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host()
        let asked = Asked()
        host.install(linkedRuntime(asked))
        try follow("torah-source://fixture/Genesis%201%3A1?book=genesis.txt", with: host, in: workspace)
        try await until { host.selection != nil }
        XCTAssertEqual(asked.references, ["Genesis 1:1"])
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.notice)
        XCTAssertEqual(workspace.currentURL, first)

        // The number leads to another book in the library installed now.
        try follow("torah-source://fixture/Genesis%201%3A1?book=exodus.txt", with: host, in: workspace)
        try await until { host.notice != nil }
        XCTAssertNil(host.selection)
        XCTAssertEqual(host.notice, NotebookTorahCorpusError.anotherBook.localizedDescription)
    }

    func testMalformedAndOnlineLinksAreRefusedWithoutAsking() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host()
        let asked = Asked()
        host.install(linkedRuntime(asked))
        for address in ["torah-source://", "torah-source://fixture/a/b", "torah-source://fixture/a%00b",
                        "torah-source://online/Genesis%201", "torah-source://unknown/Genesis%201"] {
            host.notice = nil
            try follow(address, with: host, in: workspace)
            XCTAssertEqual(host.notice, NotebookTorahCorpusError.badLink.localizedDescription, address)
            XCTAssertNil(host.selection, address)
            XCTAssertFalse(host.isResolving, address)
        }
        XCTAssertEqual(asked.references, [])
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertFalse(workspace.openInExtension("https://www.sefaria.org/Genesis.1.1"))
    }

    func testNoteActionsOfARetiredPanelDoNothing() async throws {
        let (workspace, first, second) = try await fixture()
        let host = host()
        host.install(runtime(library: NotebookTorahLibrary()))
        try await presentInspector(host, in: workspace)
        let retired = host.actions
        host.dismiss()
        retired.onAddNote?(Self.resolved, {})
        retired.onOpenNote?(.init(id: second.path, selectedText: "", note: ""), Self.resolved, {})
        retired.onDeleteNote?(.init(id: first.path, selectedText: "", note: ""), Self.resolved, {})
        try await Task.sleep(for: .milliseconds(100))
        XCTAssertEqual(workspace.currentURL, first)
        XCTAssertNil(host.notice)
        let folder = first.deletingLastPathComponent()
        XCTAssertEqual(Set(try FileManager.default.contentsOfDirectory(atPath: folder.path)), ["First.md", "Second.md"])
    }

    func testCurrentOriginalWorkspaceResolvesTypedReferenceAndKeepsNativeDraft() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host(), repository = repository()
        let original = workspace.editor.text
        var queries: [String] = []
        var validations = 0
        host.install(.init(repository: repository, resolveSource: { query in
            queries.append(query)
            await Task.yield()
            return Self.resolved
        }, validateHost: {
            validations += 1
            XCTAssertEqual(workspace.currentURL, first)
        }))
        self.invoke(host, in: workspace)
        let presentation = try XCTUnwrap(host.makeLookupPresentation())
        XCTAssertTrue(host.lookupPresented)
        XCTAssertEqual(host.lookupQuery, "", "The selected native note text is not an online query")
        host.lookupQuery = "Genesis 1:1"
        host.resolve()
        try await until { queries.count == 1 && !host.isResolving }
        XCTAssertFalse(host.lookupPresented)
        presentation.didDismiss()
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(queries, ["Genesis 1:1"])
        XCTAssertGreaterThanOrEqual(validations, 4)
        XCTAssertNil(host.notice)
        XCTAssertEqual(workspace.editor.text, original)
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), original)
    }

    func testSynchronousReplacementDuringOpenKeepsNewNativeBindingAndLookup() async throws {
        let (workspace, first, second) = try await fixture()
        let host = host(), repository = repository()
        var oldValidations = 0
        var replacementQueries: [String] = []
        let replacement = NotebookWorkspaceTorahRuntime(repository: repository, resolveSource: { query in
            replacementQueries.append(query)
            return Self.resolved
        }, validateHost: { XCTAssertEqual(workspace.currentURL, second) })
        host.install(.init(repository: repository, resolveSource: { _ in
            XCTFail("The retired original resolver cannot run")
            return Self.resolved
        }, validateHost: {
            oldValidations += 1
            XCTAssertEqual(workspace.currentURL, first)
            workspace.open(second)
            host.install(replacement)
            self.invoke(host, in: workspace)
            host.lookupQuery = "Replacement reference"
            host.notice = "Replacement status"
        }))
        self.invoke(host, in: workspace)
        let presentation = try XCTUnwrap(host.makeLookupPresentation())
        XCTAssertEqual(oldValidations, 1)
        XCTAssertEqual(workspace.currentURL, second)
        XCTAssertTrue(host.lookupPresented)
        XCTAssertEqual(host.lookupQuery, "Replacement reference")
        XCTAssertEqual(host.notice, "Replacement status")
        XCTAssertTrue(host.runtime?.repository === repository, "Both installations intentionally share the same original repository")
        host.resolve()
        try await until { !replacementQueries.isEmpty && !host.isResolving }
        presentation.didDismiss()
        XCTAssertEqual(replacementQueries, ["Replacement reference"])
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1", "The replacement owns a usable original native binding")
    }

    func testSynchronousDismissalDuringOpenPreservesRetirementNotice() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host(), repository = repository()
        var validations = 0
        host.install(.init(repository: repository, resolveSource: { _ in
            XCTFail("A dismissed authority cannot resolve a source")
            return Self.resolved
        }, validateHost: {
            validations += 1
            host.dismiss()
            host.notice = "Retired by the original authority"
        }))
        self.invoke(host, in: workspace)
        XCTAssertEqual(validations, 1)
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.selection)
        XCTAssertEqual(host.notice, "Retired by the original authority")
        XCTAssertEqual(workspace.currentURL, first)
    }

    func testNativeDocumentChangedInsideAuthorityCannotPublishOldCapture() async throws {
        let (workspace, _, second) = try await fixture()
        let host = host(), repository = repository()
        host.install(.init(repository: repository, resolveSource: { _ in
            XCTFail("The old native document capture cannot resolve a source")
            return Self.resolved
        }, validateHost: { workspace.open(second) }))
        self.invoke(host, in: workspace)
        XCTAssertEqual(workspace.currentURL, second)
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.selection)
        XCTAssertNotNil(host.notice)
        XCTAssertEqual(workspace.editor.text, "Replacement note\n")
    }

    func testReplacementDuringLookupDismissalCannotPublishOldInspectorOrError() async throws {
        let (workspace, _, _) = try await fixture()
        let host = host(), repository = repository()
        var validations = 0
        var queries: [String] = []
        var replaceOnValidation = false
        let replacement = NotebookWorkspaceTorahRuntime(repository: repository, resolveSource: { _ in
            Self.resolved
        }, validateHost: {})
        host.install(.init(repository: repository, resolveSource: { query in
            queries.append(query)
            await Task.yield()
            return Self.resolved
        }, validateHost: {
            validations += 1
            if replaceOnValidation {
                host.install(replacement)
                self.invoke(host, in: workspace)
                host.lookupQuery = "New original source intention"
                host.notice = "New owner status"
            }
        }))
        self.invoke(host, in: workspace)
        let presentation = try XCTUnwrap(host.makeLookupPresentation())
        host.lookupQuery = "Genesis 1:1"
        host.resolve()
        try await until { queries.count == 1 && !host.isResolving }
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.selection)
        replaceOnValidation = true
        presentation.didDismiss()
        XCTAssertGreaterThanOrEqual(validations, 4)
        XCTAssertTrue(host.lookupPresented)
        XCTAssertNil(host.selection, "The old lookup result cannot open an Inspector over the replacement")
        XCTAssertEqual(host.lookupQuery, "New original source intention")
        XCTAssertEqual(host.notice, "New owner status", "A stale validation error must not dismiss the new owner")
    }

    func testRetiredLookupCompletionAndCancelCannotDismissReplacement() async throws {
        let (workspace, _, second) = try await fixture()
        let host = host(), repository = repository()
        var queries: [String] = []
        let runtime = NotebookWorkspaceTorahRuntime(repository: repository, resolveSource: { query in
            queries.append(query)
            return Self.resolved
        }, validateHost: {})
        host.install(runtime)
        self.invoke(host, in: workspace)
        let retired = try XCTUnwrap(host.makeLookupPresentation())

        workspace.open(second)
        host.install(runtime) // Same original repository, different installation and native binding.
        self.invoke(host, in: workspace)
        let current = try XCTUnwrap(host.makeLookupPresentation())
        XCTAssertNotEqual(retired.id, current.id)
        current.setQuery("Replacement typed reference")
        current.setSourceID("fixture")
        XCTAssertEqual(current.query(), "Replacement typed reference")
        XCTAssertEqual(current.sourceID(), "fixture")
        host.notice = "Replacement lookup status"
        retired.setQuery("Retired text-field event")
        retired.setSourceID("retired-provider")
        retired.resolve()
        XCTAssertEqual(retired.query(), "", "A retired view cannot read the replacement query")
        XCTAssertEqual(retired.sourceID(), "")
        XCTAssertFalse(host.isResolving)
        XCTAssertTrue(queries.isEmpty, "A queued old Open action cannot dispatch the new query")
        retired.didDismiss() // Real original sheet completion, delivered after replacement.
        retired.cancel() // A late interactive binding callback belongs to the same retired presentation.
        XCTAssertTrue(host.lookupPresented)
        XCTAssertEqual(host.lookupPresentationID, current.id)
        XCTAssertEqual(host.lookupQuery, "Replacement typed reference")
        XCTAssertEqual(host.selectedSourceID, "fixture")
        XCTAssertEqual(host.notice, "Replacement lookup status")
        XCTAssertEqual(workspace.currentURL, second)

        current.resolve()
        try await until { queries.count == 1 && !host.isResolving }
        current.didDismiss()
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertNil(host.lookupPresentationID)
        retired.didDismiss()
        current.didDismiss() // Native completion is one-use even after successful Inspector presentation.
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(queries, ["Replacement typed reference"])

        self.invoke(host, in: workspace)
        let canceled = try XCTUnwrap(host.makeLookupPresentation())
        XCTAssertTrue(host.lookupPresented)
        canceled.cancel()
        canceled.didDismiss()
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.lookupPresentationID)
        XCTAssertNil(host.selection, "Cancel still retires the current original presentation")
    }

    func testRetiredInspectorCloseAndSheetSetterCannotDismissReplacement() async throws {
        let (workspace, first, second) = try await fixture()
        let host = host(), repository = repository()
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {}))
        try await presentInspector(host, in: workspace)
        let retiredActions = host.actions
        let retiredSelection = host.inspectorSelection
        XCTAssertNotNil(retiredActions.onClose)
        XCTAssertEqual(retiredSelection.wrappedValue?.canonicalRef, "Genesis 1:1")

        try await moveToReplacement(workspace, second)
        try await presentInspector(host, in: workspace)
        let currentActions = host.actions
        let currentSelection = host.inspectorSelection
        host.notice = "Replacement Inspector status"
        // The original Kit close button writes this Binding, then its native
        // onDismiss invokes the retained host action. Neither belongs to the new note.
        retiredSelection.wrappedValue = nil
        retiredActions.onClose?()
        XCTAssertNil(retiredSelection.wrappedValue, "A retired sheet cannot read its replacement")
        XCTAssertEqual(currentSelection.wrappedValue?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(host.notice, "Replacement Inspector status")
        XCTAssertEqual(workspace.currentURL, second)
        XCTAssertEqual(workspace.editor.text, "Replacement note\n")
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")

        currentSelection.wrappedValue = nil
        currentActions.onClose?()
        XCTAssertNil(host.selection, "The genuine current sheet close still retires its intention")
        XCTAssertFalse(host.lookupPresented)
        try await presentInspector(host, in: workspace)
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1", "The original host remains usable")
    }

    func testRetiredInspectorInsertCannotBorrowReplacementNativeSelection() async throws {
        let (workspace, first, second) = try await fixture()
        let host = host()
        let (repository, oldQuote, currentQuote) = actionRepository()
        var authorized: [(URL, String)] = []
        var drafts: [(URL, String, NSRange)] = []
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {},
            authorizeInsertion: { selection, quote in
                authorized.append((selection.fileURL, quote.canonicalRef))
                return true
            }, onDraftInsertion: { selection, quote, range in
                drafts.append((selection.fileURL, quote.canonicalRef, range))
            }))
        try await presentInspector(host, in: workspace)
        let retiredActions = host.actions
        XCTAssertNotNil(retiredActions.onInsertSegment)
        try await moveToReplacement(workspace, second)
        try await presentInspector(host, in: workspace)
        let currentActions = host.actions
        XCTAssertNotNil(currentActions.onInsertSegment)

        // The late action precedes the legitimate action without yielding.
        // It must not occupy pending, authorize against, or edit the replacement.
        retiredActions.onInsertSegment?(oldQuote)
        currentActions.onInsertSegment?(currentQuote)
        try await until { host.selection == nil }
        XCTAssertEqual(authorized.count, 1)
        XCTAssertEqual(authorized.first?.0, second)
        XCTAssertEqual(authorized.first?.1, "Genesis 1:2")
        XCTAssertEqual(drafts.count, 1)
        XCTAssertEqual(drafts.first?.0, second)
        XCTAssertEqual(drafts.first?.1, "Genesis 1:2")
        XCTAssertEqual(drafts.first?.2, NSRange(location: 0, length: ("והארץ\n(בראשית א ב)" as NSString).length))
        XCTAssertEqual(workspace.editor.text, "והארץ\n(בראשית א ב) note\n")
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")
        XCTAssertNil(host.notice)
    }

    func testDraftReceiptReopeningInspectorCannotBeDismissedByCompletedInsertion() async throws {
        let (workspace, _, second) = try await fixture()
        let host = host()
        let (repository, quote, _) = actionRepository()
        var receipts = 0
        let replacement = NotebookWorkspaceTorahRuntime(repository: repository,
            resolveSource: { _ in Self.resolved }, validateHost: {})
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {},
            authorizeInsertion: { _, _ in true }, onDraftInsertion: { _, verified, _ in
                XCTAssertEqual(verified.canonicalRef, "Genesis 1:1")
                receipts += 1
                workspace.open(second)
                host.install(replacement)
                self.invoke(host, in: workspace)
                host.lookupQuery = "Replacement original source"
                host.notice = "Replacement draft receipt status"
            }))
        try await presentInspector(host, in: workspace)
        let actions = host.actions
        actions.onInsertSegment?(quote)
        try await until { receipts == 1 }
        XCTAssertEqual(workspace.currentURL, second)
        XCTAssertTrue(host.lookupPresented)
        XCTAssertNil(host.selection)
        XCTAssertEqual(host.lookupQuery, "Replacement original source")
        XCTAssertEqual(host.notice, "Replacement draft receipt status")
        let replacementPresentation = try XCTUnwrap(host.makeLookupPresentation())
        replacementPresentation.resolve()
        try await until { !host.isResolving }
        replacementPresentation.didDismiss()
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(workspace.editor.text, "Replacement note\n")
    }

    func testCurrentInspectorDeniedInsertionReportsFailureWithoutEditingDraft() async throws {
        let (workspace, first, _) = try await fixture()
        let host = host()
        let (repository, quote, _) = actionRepository()
        var authorizations = 0
        var receipts = 0
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {},
            authorizeInsertion: { selection, _ in
                authorizations += 1
                XCTAssertEqual(selection.fileURL, first)
                return false
            }, onDraftInsertion: { _, _, _ in receipts += 1 }))
        try await presentInspector(host, in: workspace)
        let actions = host.actions
        XCTAssertNotNil(actions.onInsertSegment)
        actions.onInsertSegment?(quote)
        try await until { host.notice != nil }
        XCTAssertEqual(authorizations, 1)
        XCTAssertEqual(receipts, 0)
        XCTAssertFalse(try XCTUnwrap(host.notice).isEmpty)
        XCTAssertNil(host.selection)
        XCTAssertEqual(workspace.editor.text, "Private selected note text\n")
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")
    }


    func testQueuedWorkspaceObservationsPreserveCurrentBindingButRetireStaleBinding() async throws {
        let (workspace, first, second) = try await fixture()
        let host = host(), repository = repository()
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {}))
        try await presentInspector(host, in: workspace)
        try await moveToReplacement(workspace, second)
        try await presentInspector(host, in: workspace)
        host.notice = "Current original Inspector status"

        // Both native observations may be queued before the successor captures
        // the already loaded second note. They do not own that valid binding.
        host.nativeWorkspaceDidChange()
        host.nativeWorkspaceDidChange()
        let retiredObservation = Task { @MainActor in
            withUnsafeCurrentTask { $0?.cancel() }
            host.nativeWorkspaceDidChange()
        }
        await retiredObservation.value
        XCTAssertEqual(host.selection?.canonicalRef, "Genesis 1:1")
        XCTAssertEqual(host.notice, "Current original Inspector status")
        XCTAssertEqual(workspace.currentURL, second)
        XCTAssertEqual(try workspace.captureNativeSelection().selection.selectedText, "Replacement")

        // A real note change without a fresh capture still retires the old UI.
        workspace.open(first)
        host.nativeWorkspaceDidChange()
        host.nativeWorkspaceDidChange()
        XCTAssertNil(host.selection)
        XCTAssertFalse(host.lookupPresented)
        XCTAssertNil(host.lookupPresentationID)
        XCTAssertEqual(workspace.currentURL, first)
    }

    // These cases exercise routing through actual native windows and the
    // original captured capabilities. They do not qualify two UIWindowScenes.
    func testUnboundAndOtherWindowRootsCannotBorrowTheNativeEditor() async throws {
        let (workspace, first, _) = try await fixture()
        let (otherWorkspace, otherFile, _) = try await fixture()
        let scope = try XCTUnwrap(presentationScopes[ObjectIdentifier(workspace)])
        let otherScope = try XCTUnwrap(presentationScopes[ObjectIdentifier(otherWorkspace)])
        let host = host(), repository = repository()
        var validations = 0
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved },
                           validateHost: { validations += 1 }))
        XCTAssertTrue(scope.containsEditor(in: workspace))
        XCTAssertFalse(otherScope.containsEditor(in: workspace))

        var capturedWorkspace: Workspace?
        var capturedScope: NotebookWorkspacePresentationScope?
        let invocation = NotebookWorkspaceExtension(title: "Route witness", systemImage: "doc",
            onScopedInvoke: { result, owner, origin in
                guard case .success(let binding) = result else {
                    XCTFail("The mounted native root must capture its own editor")
                    return
                }
                do {
                    try binding.validate()
                } catch {
                    XCTFail("The mounted native root binding must validate: \(error)")
                }
                capturedWorkspace = owner
                capturedScope = origin
                binding.invalidate()
            }) { content, _, _ in content }
        invocation.scoped(to: scope).perform(in: workspace)
        XCTAssertTrue(capturedWorkspace === workspace)
        XCTAssertTrue(capturedScope === scope)

        // The raw app-level extension has no originating root and fails closed.
        host.workspaceExtension.perform(in: workspace)
        XCTAssertNil(host.lookupPresentationID)
        XCTAssertNil(host.selection)
        XCTAssertEqual(validations, 0)

        host.workspaceExtension.scoped(to: otherScope).perform(in: workspace)
        XCTAssertNil(host.lookupPresentationID)
        XCTAssertNil(host.selection)
        XCTAssertEqual(validations, 0, "A different mounted window cannot reach the source authority")
        XCTAssertNotNil(host.notice)

        // The Hanlin decoratingRoot composition must preserve the same route.
        host.workspaceExtension.scoped(to: scope).decoratingRoot { content, _ in content }
            .perform(in: workspace)
        XCTAssertNotNil(host.makeLookupPresentation(in: scope))
        XCTAssertNil(host.makeLookupPresentation(in: otherScope))
        XCTAssertGreaterThan(validations, 0)
        let owner = try XCTUnwrap(host.makeLookupPresentation(in: scope))
        let ownerValidations = validations
        host.workspaceExtension.scoped(to: otherScope).perform(in: workspace)
        XCTAssertEqual(host.lookupPresentationID, owner.id, "A rejected foreign root cannot retire the active owner")
        XCTAssertTrue(host.lookupPresented)
        XCTAssertEqual(validations, ownerValidations)
        XCTAssertNotNil(host.makeLookupPresentation(in: scope))
        XCTAssertFalse(host.noticeBinding(in: scope).wrappedValue)
        XCTAssertTrue(host.noticeBinding(in: otherScope).wrappedValue)
        owner.resolve() // The original empty-query notice belongs to the still-active owner.
        XCTAssertEqual(host.lookupPresentationID, owner.id)
        XCTAssertTrue(host.noticeBinding(in: scope).wrappedValue)
        XCTAssertFalse(host.noticeBinding(in: otherScope).wrappedValue)
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")
        XCTAssertEqual(try String(contentsOf: otherFile, encoding: .utf8), "Private selected note text\n")
    }

    func testOtherRootLifecycleCannotRetireTheOriginatingLookup() async throws {
        let (workspace, _, _) = try await fixture()
        let (otherWorkspace, _, _) = try await fixture()
        let scope = try XCTUnwrap(presentationScopes[ObjectIdentifier(workspace)])
        let otherScope = try XCTUnwrap(presentationScopes[ObjectIdentifier(otherWorkspace)])
        let host = host(), repository = repository()
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {}))
        invoke(host, in: workspace)
        let original = try XCTUnwrap(host.makeLookupPresentation(in: scope))
        let originalDismissal = host.dismissal(in: scope)
        XCTAssertNil(host.makeLookupPresentation(in: otherScope))
        XCTAssertNil(host.inspectorSelection(in: otherScope).wrappedValue)
        host.dismissal(in: otherScope)()
        XCTAssertEqual(host.lookupPresentationID, original.id)
        XCTAssertTrue(host.lookupPresented)

        invoke(host, in: otherWorkspace)
        let replacement = try XCTUnwrap(host.makeLookupPresentation(in: otherScope))
        XCTAssertNotEqual(original.id, replacement.id)
        originalDismissal()
        original.cancel()
        original.didDismiss()
        XCTAssertEqual(host.lookupPresentationID, replacement.id)
        XCTAssertTrue(host.lookupPresented)
        XCTAssertNil(host.makeLookupPresentation(in: scope))

        host.dismissal(in: otherScope)()
        XCTAssertFalse(host.lookupPresented, "The current owning root can still retire its own lookup")
        XCTAssertNil(host.lookupPresentationID)
    }

    func testLateSameRootDismissalAndNonownerInspectorSettersCannotRetireReplacement() async throws {
        let (workspace, first, _) = try await fixture()
        let (otherWorkspace, _, _) = try await fixture()
        let scope = try XCTUnwrap(presentationScopes[ObjectIdentifier(workspace)])
        let otherScope = try XCTUnwrap(presentationScopes[ObjectIdentifier(otherWorkspace)])
        let host = host(), repository = repository()
        host.install(.init(repository: repository, resolveSource: { _ in Self.resolved }, validateHost: {}))
        invoke(host, in: workspace)
        let retiredLookup = try XCTUnwrap(host.makeLookupPresentation(in: scope))
        let retiredDismissal = host.dismissal(in: scope)
        try await presentInspector(host, in: workspace)
        let inspector = host.inspectorSelection(in: scope)
        let inspectorActions = host.actions(in: scope)
        let inspectorDismissal = host.dismissal(in: scope)
        XCTAssertEqual(inspector.wrappedValue?.canonicalRef, "Genesis 1:1")
        XCTAssertNil(host.inspectorSelection(in: otherScope).wrappedValue)
        host.inspectorSelection(in: otherScope).wrappedValue = nil
        host.actions(in: otherScope).onClose?()
        host.dismissal(in: otherScope)()
        retiredDismissal()
        retiredLookup.cancel()
        retiredLookup.didDismiss()
        XCTAssertEqual(inspector.wrappedValue?.canonicalRef, "Genesis 1:1")

        invoke(host, in: workspace)
        let replacement = try XCTUnwrap(host.makeLookupPresentation(in: scope))
        inspector.wrappedValue = nil
        inspectorActions.onClose?()
        inspectorDismissal()
        XCTAssertEqual(host.lookupPresentationID, replacement.id)
        XCTAssertTrue(host.lookupPresented)
        XCTAssertEqual(try String(contentsOf: first, encoding: .utf8), "Private selected note text\n")
    }

    private func presentInspector(_ host: NotebookWorkspaceTorahHost, in workspace: Workspace) async throws {
        self.invoke(host, in: workspace)
        let presentation = try XCTUnwrap(host.makeLookupPresentation())
        presentation.setQuery("Genesis 1:1")
        presentation.resolve()
        try await until { !host.isResolving }
        XCTAssertFalse(host.lookupPresented)
        presentation.didDismiss()
        XCTAssertEqual(try XCTUnwrap(host.selection).canonicalRef, "Genesis 1:1")
    }

    private func moveToReplacement(_ workspace: Workspace, _ url: URL) async throws {
        workspace.open(url)
        try await until { workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText }
        #if os(macOS)
        workspace.editor.textView.setSelectedRange(NSRange(location: 0, length: 11))
        #else
        workspace.editor.textView.selectedRange = NSRange(location: 0, length: 11)
        #endif
        XCTAssertEqual(try workspace.captureNativeSelection().selection.selectedText, "Replacement")
    }

    private func actionRepository() -> (TorahInspectorRepository, TorahSourceTransfer, TorahSourceTransfer) {
        let first = TorahTextSegment(canonicalRef: "Genesis 1:1", hebrewRef: "בראשית א א", text: "בראשית", ordinal: 0)
        let second = TorahTextSegment(canonicalRef: "Genesis 1:2", hebrewRef: "בראשית א ב", text: "והארץ", ordinal: 1)
        let document = TorahTextDocument(providerID: "fixture", requestedRef: "Genesis 1",
            canonicalRef: "Genesis 1", hebrewRef: "בראשית א", sectionRef: "Genesis 1",
            segments: [first, second],
            version: .init(language: "hebrew", versionTitle: "original fixture", license: "fixture"),
            rawProviderPayload: "{}")
        let repository = TorahInspectorRepository(textFetcher: { _, _ in document },
            linksFetcher: { _, _ in [] }, topicsFetcher: { _, _ in [] })
        return (repository, .init(segment: first, document: document), .init(segment: second, document: document))
    }

}

private enum OwnershipFixtureError: Error { case timeout }
#endif
