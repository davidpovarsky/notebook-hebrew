#if canImport(UIKit)
import Foundation
import CryptoKit
import SwiftUI
import UIKit
import XCTest
import HanlinPresentationKit
import HanlinRichUI
@testable import NotebookKit
@testable import NotebookInlineMiniApps

/// Actual original editor, renderer, UIKit input and NoteDocument persistence.
/// The internal adapter is mounted only by this isolated test bundle. The public
/// factory remains closed. No renderer document/state is injected by these tests.
@MainActor
final class NotebookMountedEditorMiniAppsTests: XCTestCase {
    private enum FixtureError: Error { case timeout, prerequisite }
    private var folders: [URL] = []
    private var hosts: [MountedEditor] = []
    private var retainsFailedFixture = false
    private static var failedCloseHosts: [MountedEditor] = []

    @MainActor private final class Observation {
        var presentedInstances: [UUID] = []
        var stagingErrors: [String] = []
    }

    @MainActor private final class MountedEditor {
        let workspace: Workspace
        let window: UIWindow
        let root: UIHostingController<AnyView>
        let previousKeyWindow: UIWindow?
        let observation: Observation
        let url: URL
        var closed = false

        init(workspace: Workspace, window: UIWindow, root: UIHostingController<AnyView>,
             previousKeyWindow: UIWindow?, observation: Observation, url: URL) {
            self.workspace = workspace
            self.window = window
            self.root = root
            self.previousKeyWindow = previousKeyWindow
            self.observation = observation
            self.url = url
        }
    }

    override func setUp() async throws {
        try await until {
            UIApplication.shared.applicationState == .active &&
            UIApplication.shared.connectedScenes.contains {
                ($0 as? UIWindowScene)?.activationState == .foregroundActive
            }
        }
    }

    override func tearDown() async throws {
        if hasRecordedFailure {
            retainsFailedFixture = true
            captureDiskFixtures(phase: "before-native-cleanup")
            for host in hosts { captureFailureEvidence(host, phase: "before-native-cleanup") }
        }
        for host in hosts.reversed() where !host.closed {
            do { try await close(host) }
            catch {
                retainsFailedFixture = true
                // Preserve the actual authority and pending renderer after the
                // normal per-test owners are released. This is process-lifetime
                // retention, with explicit observations; no durability claim.
                Self.failedCloseHosts.append(host)
                captureFailureEvidence(host, phase: "failed-original-close")
                XCTFail("Original close failed; native host and fixture retained at \(host.url.path): \(error)")
            }
        }
        await NoteDocument.allWritten()
        if hasRecordedFailure { retainsFailedFixture = true }
        if retainsFailedFixture {
            captureDiskFixtures(phase: "after-native-cleanup")
        } else {
            for folder in folders { try FileManager.default.removeItem(at: folder) }
        }
        hosts.removeAll()
        folders.removeAll()
    }

    func testTwoOriginalInlineInputsPersistBetweenParagraphsAndReopenWithIndependentState() async throws {
        let url = try note(named: "עברית.md")
        let firstHost = try await mount(url, direction: .rightToLeft, locale: "he")
        let documentID = UUID()
        let first = try input(documentID: documentID, title: "ראשון", initial: "Initial one")
        let second = try input(documentID: documentID, title: "שני", initial: "Initial two")
        XCTAssertNotEqual(first.reference.instanceID, second.reference.instanceID)
        XCTAssertEqual(first.reference.appID, second.reference.appID)

        try insert(first, before: "Between the apps", in: firstHost)
        try insert(second, before: "After second", in: firstHost)
        try await firstHost.workspace.flushEmbeddedContent()
        let firstMount = try await activate(first.reference.instanceID, in: firstHost)
        let secondMount = try await activate(second.reference.instanceID, in: firstHost)
        XCTAssertTrue(firstMount.view !== secondMount.view)
        XCTAssertTrue(firstMount.session.presentation !== secondMount.session.presentation)
        let firstField = try await field(in: firstMount.view, host: firstHost)
        let initialSecondField = try await field(in: secondMount.view, host: firstHost)
        XCTAssertEqual(firstField.effectiveUserInterfaceLayoutDirection, .rightToLeft)
        XCTAssertEqual(initialSecondField.effectiveUserInterfaceLayoutDirection, .rightToLeft)
        XCTAssertEqual(firstField.text, "Initial one")
        XCTAssertEqual(initialSecondField.text, "Initial two")
        try await firstHost.workspace.flushEmbeddedContent()
        let before = try persisted(firstHost, documentID: documentID, expected: [first, second])
        let secondBefore = try NotebookInlineMiniApps.validatedDocument(XCTUnwrap(before.contents[second.reference.instanceID]))
        try assertParagraphPositions(before.source, first: first.reference.instanceID, second: second.reference.instanceID)

        let liveFirstField = try await field(in: firstMount.view, host: firstHost)
        try markedInput("שלום — first independent value", into: liveFirstField, in: firstHost)
        try await firstHost.workspace.flushEmbeddedContent()
        XCTAssertNil(liveFirstField.markedTextRange)
        XCTAssertFalse(liveFirstField.isFirstResponder)
        let firstSaved = try persisted(firstHost, documentID: documentID, expected: [first, second])
        try assertValue("שלום — first independent value", for: first.reference.instanceID, in: firstSaved.contents)
        let unchangedSecond = try NotebookInlineMiniApps.validatedDocument(XCTUnwrap(firstSaved.contents[second.reference.instanceID]))
        XCTAssertEqual(unchangedSecond.source, secondBefore.source)
        XCTAssertEqual(unchangedSecond.snapshot.values, secondBefore.snapshot.values)
        let liveSecondField = try await field(in: secondMount.view, host: firstHost)
        XCTAssertEqual(liveSecondField.text, "Initial two")

        try markedInput("Second value / ערך נפרד", into: liveSecondField, in: firstHost)
        try await firstHost.workspace.flushEmbeddedContent()
        XCTAssertNil(liveSecondField.markedTextRange)
        let saved = try persisted(firstHost, documentID: documentID, expected: [first, second])
        try assertValue("שלום — first independent value", for: first.reference.instanceID, in: saved.contents)
        try assertValue("Second value / ערך נפרד", for: second.reference.instanceID, in: saved.contents)
        XCTAssertGreaterThan(try XCTUnwrap(saved.contents[first.reference.instanceID]).reference.revision, 0)
        XCTAssertGreaterThan(try XCTUnwrap(saved.contents[second.reference.instanceID]).reference.revision, 0)
        try assertParagraphPositions(saved.source, first: first.reference.instanceID, second: second.reference.instanceID)
        try snapshot(firstHost, named: "Two original inline inputs — Hebrew RTL")
        let retiredNote = try XCTUnwrap(firstHost.workspace.note)
        let retiredEditor = firstHost.workspace.editor
        try await close(firstHost)
        XCTAssertTrue(retiredNote.isClosed)
        XCTAssertNil(firstMount.view.window)
        XCTAssertNil(secondMount.view.window)

        // New authority instances reconstruct their document from the real file.
        // This is editor teardown/reopen, not a full process-relaunch claim.
        let reopened = try await mount(url, direction: .rightToLeft, locale: "he")
        XCTAssertTrue(reopened.workspace.editor !== retiredEditor)
        XCTAssertTrue(try XCTUnwrap(reopened.workspace.note) !== retiredNote)
        let reopenedFirst = try await activate(first.reference.instanceID, in: reopened)
        let reopenedSecond = try await activate(second.reference.instanceID, in: reopened)
        let reopenedFirstField = try await field(in: reopenedFirst.view, host: reopened)
        let reopenedSecondField = try await field(in: reopenedSecond.view, host: reopened)
        XCTAssertEqual(reopenedFirstField.text, "שלום — first independent value")
        XCTAssertEqual(reopenedSecondField.text, "Second value / ערך נפרד")
        let restored = try persisted(reopened, documentID: documentID, expected: [first, second])
        XCTAssertEqual(restored.source, saved.source)
        try snapshot(reopened, named: "Original NoteDocument reopened from disk")
        XCTAssertTrue(firstHost.observation.stagingErrors.isEmpty)
        XCTAssertTrue(reopened.observation.stagingErrors.isEmpty)
    }

    func testOriginalMountedInputsRemainIsolatedAcrossNativeDocumentsAndWindows() async throws {
        let firstHost = try await mount(note(named: "First.md"), direction: .leftToRight, locale: "en")
        let first = try input(documentID: UUID(), title: "First document", initial: "First initial")
        try insert(first, before: "Between the apps", in: firstHost)
        let firstMount = try await activate(first.reference.instanceID, in: firstHost)
        let firstField = try await field(in: firstMount.view, host: firstHost)
        try markedInput("Only the first document", into: firstField, in: firstHost)
        try await firstHost.workspace.flushEmbeddedContent()

        let secondHost = try await mount(note(named: "Second.md"), direction: .leftToRight, locale: "en")
        let second = try input(documentID: UUID(), title: "Second document", initial: "Second initial")
        XCTAssertNotEqual(first.reference.documentID, second.reference.documentID)
        XCTAssertNotEqual(first.reference.instanceID, second.reference.instanceID)
        XCTAssertEqual(first.reference.appID, second.reference.appID)
        XCTAssertTrue(firstHost.window !== secondHost.window)
        XCTAssertTrue(firstHost.workspace.editor !== secondHost.workspace.editor)
        try insert(second, before: "Between the apps", in: secondHost)
        let secondMount = try await activate(second.reference.instanceID, in: secondHost)
        let secondField = try await field(in: secondMount.view, host: secondHost)
        XCTAssertEqual(secondField.effectiveUserInterfaceLayoutDirection, .leftToRight)
        XCTAssertEqual(secondField.text, "Second initial")

        try markedInput("Only the second document שלום", into: secondField, in: secondHost)
        try await firstHost.workspace.flushEmbeddedContent()
        XCTAssertTrue(secondField.isFirstResponder, "Another original window's drain cannot own this input")
        XCTAssertNotNil(secondField.markedTextRange)
        let unchanged = try persisted(firstHost, documentID: first.reference.documentID, expected: [first])
        try assertValue("Only the first document", for: first.reference.instanceID, in: unchanged.contents)
        try await secondHost.workspace.flushEmbeddedContent()
        XCTAssertFalse(secondField.isFirstResponder)
        let secondSaved = try persisted(secondHost, documentID: second.reference.documentID, expected: [second])
        try assertValue("Only the second document שלום", for: second.reference.instanceID, in: secondSaved.contents)
        XCTAssertFalse(secondSaved.source.contains(first.reference.documentID.uuidString))
        XCTAssertFalse(unchanged.source.contains(second.reference.documentID.uuidString))
        try snapshot(secondHost, named: "Separate native document — English LTR")

        try await close(secondHost)
        let reopened = try await mount(secondHost.url, direction: .leftToRight, locale: "en")
        let restoredMount = try await activate(second.reference.instanceID, in: reopened)
        let restoredField = try await field(in: restoredMount.view, host: reopened)
        XCTAssertEqual(restoredField.text, "Only the second document שלום")
        let firstStillSaved = try persisted(firstHost, documentID: first.reference.documentID, expected: [first])
        XCTAssertEqual(firstStillSaved.source, unchanged.source)
        XCTAssertTrue(firstHost.observation.stagingErrors.isEmpty)
        XCTAssertTrue(secondHost.observation.stagingErrors.isEmpty)
    }

    func testOriginalFullScreenRouteCommitsInputAndReturnsToTheSamePersistedInstance() async throws {
        let host = try await mount(note(named: "FullScreen.md"), direction: .leftToRight, locale: "en")
        let content = try input(documentID: UUID(), title: "Original full-screen route", initial: "Inline initial")
        try insert(content, before: "Between the apps", in: host)
        let originalMount = try await activate(content.reference.instanceID, in: host)
        let inlineField = try await field(in: originalMount.view, host: host)
        try markedInput("Value before full screen", into: inlineField, in: host)

        // Existing product actions must drive an actual UIKit sheet. The fixture
        // does not create a full-screen controller or a replacement navigation UI.
        originalMount.session.expand()
        try await until {
            originalMount.session.fullScreen && !originalMount.session.busy &&
            self.presentation(in: host) != nil && self.textFields(in: originalMount.view).isEmpty
        }
        XCTAssertNil(originalMount.session.error)
        let fullScreenController = try XCTUnwrap(presentation(in: host))
        let fullScreenField = try await field(in: fullScreenController.view, host: host)
        XCTAssertEqual(fullScreenField.text, "Value before full screen")
        XCTAssertFalse(fullScreenField.isDescendant(of: originalMount.view))
        XCTAssertEqual(originalMount.session.content.reference.instanceID, content.reference.instanceID)
        try snapshot(host, named: "Original native full-screen mini app")

        try markedInput("Full-screen native input שלום", into: fullScreenField, in: host)
        originalMount.session.returnToNote()
        try await until {
            !originalMount.session.fullScreen && !originalMount.session.busy &&
            self.presentation(in: host) == nil && self.textFields(in: originalMount.view).count == 1
        }
        XCTAssertNil(originalMount.session.error)
        let returnedField = try await field(in: originalMount.view, host: host)
        XCTAssertEqual(returnedField.text, "Full-screen native input שלום")
        XCTAssertEqual(originalMount.session.content.reference.instanceID, content.reference.instanceID)
        let saved = try persisted(host, documentID: content.reference.documentID, expected: [content])
        try assertValue("Full-screen native input שלום", for: content.reference.instanceID, in: saved.contents)
        XCTAssertGreaterThan(try XCTUnwrap(saved.contents[content.reference.instanceID]).reference.revision, 0)
        try snapshot(host, named: "Returned to the original inline note")
        try await close(host)
        let reopened = try await mount(host.url, direction: .leftToRight, locale: "en")
        let reopenedMount = try await activate(content.reference.instanceID, in: reopened)
        let reopenedField = try await field(in: reopenedMount.view, host: reopened)
        XCTAssertEqual(reopenedField.text, "Full-screen native input שלום")
        XCTAssertTrue(host.observation.stagingErrors.isEmpty)
    }

    private func note(named name: String) throws -> URL {
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("notebook-mounted-miniapps-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        folders.append(folder)
        let url = folder.appendingPathComponent(name)
        try "Before first / לפני\n\nBetween the apps / בין\n\nAfter second / אחרי\n"
            .write(to: url, atomically: true, encoding: .utf8)
        return url
    }

    private func input(documentID: UUID, title: String, initial: String) throws -> NotebookEmbeddedContent {
        let quoted = try XCTUnwrap(String(data: JSONSerialization.data(withJSONObject: initial, options: [.fragmentsAllowed]),
                                          encoding: .utf8))
        let source = """
        ```openui-lang renderTarget=swiftui
        $draft = \(quoted)
        root = Input("persistedDraft", "שדה / Draft", "text", null, $draft)
        ```
        """
        return try NotebookInlineMiniApps.makeContent(documentID: documentID, title: title,
            source: source, plainText: "Original interactive text field / שדה מקורי")
    }

    private func mount(_ url: URL, direction: LayoutDirection, locale: String) async throws -> MountedEditor {
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }.first { $0.activationState == .foregroundActive })
        let workspace = Workspace(), observation = Observation()
        workspace.installEmbeddedContent(allowedAppIDs: [NotebookInlineMiniApps.appID], factory: { content, changed in
            observation.presentedInstances.append(content.reference.instanceID)
            // Test-only access to the existing internal production adapter.
            // No public activation switch or state mutation is added.
            return try NotebookInlineMiniApps.presentation(content: content, changed: changed, perform: nil,
                onStagingError: { observation.stagingErrors.append(String(describing: $0)) })
        })
        workspace.open(url)
        let previous = scene.windows.first(where: \.isKeyWindow)
        let root = UIHostingController(rootView: AnyView(NoteEditorHost(editor: workspace.editor)
            .environment(\.layoutDirection, direction)
            .environment(\.locale, Locale(identifier: locale))))
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        window.rootViewController = root
        let host = MountedEditor(workspace: workspace, window: window, root: root,
                                 previousKeyWindow: previous, observation: observation, url: url)
        hosts.append(host)
        window.makeKeyAndVisible()
        root.view.layoutIfNeeded()
        try await until {
            UIApplication.shared.applicationState == .active && scene.activationState == .foregroundActive &&
            window.isKeyWindow && !window.isHidden &&
            workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText &&
            workspace.editor.textView.window === window &&
            self.nativeContainer(in: root.view)?.editor === workspace.editor
        }
        XCTAssertTrue(workspace.editor.delegate === workspace)
        XCTAssertEqual(workspace.currentURL, url)
        XCTAssertTrue(workspace.editor.view.isDescendant(of: root.view))
        XCTAssertTrue(workspace.editor.embeddedContentBinding?.document === workspace.note)
        return host
    }

    private func insert(_ content: NotebookEmbeddedContent, before marker: String, in host: MountedEditor) throws {
        let range = (host.workspace.editor.text as NSString).range(of: marker)
        try require(range.location != NSNotFound, "The original insertion paragraph is present")
        try require(host.workspace.editor.selectSourceRange(NSRange(location: range.location, length: 0)),
                    "The original editor accepts its native source selection")
        let receipt = try host.workspace.editor.insertEmbeddedContent(content)
        XCTAssertEqual(receipt.reference, content.reference)
    }

    private func activate(_ id: UUID, in host: MountedEditor) async throws -> NotebookEmbeddedContentMount {
        let mounted = try XCTUnwrap(host.workspace.editor.embeddedContentBinding?.mounts[id])
        XCTAssertTrue(mounted.session.editor === host.workspace.editor)
        try host.workspace.editor.activateEmbeddedContent(mounted.session)
        host.workspace.editor.textView.scrollRectToVisible(mounted.view.frame, animated: false)
        try await until {
            mounted.session.active && mounted.view.window === host.window &&
            mounted.view.isDescendant(of: host.workspace.editor.textView) &&
            !mounted.view.bounds.isEmpty && self.textFields(in: mounted.view).count == 1
        }
        XCTAssertNil(mounted.session.error)
        return mounted
    }

    private func field(in view: UIView, host: MountedEditor) async throws -> UITextField {
        try await until {
            self.textFields(in: view).count == 1 &&
            self.textFields(in: view).first?.window === host.window
        }
        let field = try XCTUnwrap(textFields(in: view).first)
        XCTAssertFalse(field.bounds.isEmpty)
        return field
    }

    private func markedInput(_ value: String, into field: UITextField, in host: MountedEditor) throws {
        try require(field.window === host.window && host.window.windowScene?.activationState == .foregroundActive,
                    "The real original input belongs to the foreground native window")
        try require(field.becomeFirstResponder(), "The actual Hanlin field becomes first responder")
        field.selectAll(nil)
        field.setMarkedText(value, selectedRange: NSRange(location: (value as NSString).length, length: 0))
        try require(field.isFirstResponder && field.markedTextRange != nil, "Actual marked input remains pending")
        XCTAssertEqual(field.text, value)
    }

    private func persisted(_ host: MountedEditor, documentID: UUID, expected: [NotebookEmbeddedContent]) throws
        -> (source: String, contents: [UUID: NotebookEmbeddedContent]) {
        let source = try String(contentsOf: host.url, encoding: .utf8)
        let scan = NotebookEmbeddedContentFormat.scan(source)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.documentID, documentID)
        XCTAssertEqual(scan.blocks.count, expected.count)
        XCTAssertEqual(source, host.workspace.editor.text)
        XCTAssertEqual(source, host.workspace.note?.savedText)
        XCTAssertFalse(host.workspace.editor.hasPendingEmbeddedContentInput)
        var contents: [UUID: NotebookEmbeddedContent] = [:]
        for block in scan.blocks {
            try require(contents.updateValue(block.content, forKey: block.content.reference.instanceID) == nil,
                        "Persisted instances have unique native identities")
        }
        for original in expected {
            let value = try XCTUnwrap(contents[original.reference.instanceID])
            XCTAssertEqual(value.reference.documentID, documentID)
            XCTAssertEqual(value.reference.appID, original.reference.appID)
            let document = try NotebookInlineMiniApps.validatedDocument(value)
            XCTAssertEqual(document.identity.conversationID, documentID)
            XCTAssertEqual(document.identity.messageID, original.reference.instanceID)
        }
        return (source, contents)
    }

    private func assertValue(_ expected: String, for id: UUID, in contents: [UUID: NotebookEmbeddedContent]) throws {
        let content = try XCTUnwrap(contents[id])
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(content).snapshot.values["$draft"], .string(expected))
    }

    private func assertParagraphPositions(_ source: String, first: UUID, second: UUID) throws {
        let scan = NotebookEmbeddedContentFormat.scan(source)
        let firstBlock = try XCTUnwrap(scan.blocks.first { $0.content.reference.instanceID == first })
        let secondBlock = try XCTUnwrap(scan.blocks.first { $0.content.reference.instanceID == second })
        let text = source as NSString
        let before = text.range(of: "Before first / לפני")
        let between = text.range(of: "Between the apps / בין")
        let after = text.range(of: "After second / אחרי")
        for range in [before, between, after] { try require(range.location != NSNotFound, "Untouched paragraphs are preserved") }
        XCTAssertLessThan(before.location, firstBlock.range.location)
        XCTAssertLessThan(firstBlock.range.location, between.location)
        XCTAssertLessThan(between.location, secondBlock.range.location)
        XCTAssertLessThan(secondBlock.range.location, after.location)
    }

    private func close(_ host: MountedEditor) async throws {
        guard !host.closed else { return }
        try await host.workspace.flushEmbeddedContent()
        host.workspace.closeFile()
        try await until {
            host.workspace.note == nil && host.workspace.editor.embeddedContentBinding == nil &&
            host.workspace.embeddedContentLifecycle.pending == 0
        }
        await NoteDocument.allWritten()
        host.window.endEditing(true)
        host.window.isHidden = true
        host.window.rootViewController = nil
        if let previous = host.previousKeyWindow, !previous.isHidden,
           previous.windowScene?.activationState == .foregroundActive { previous.makeKey() }
        host.closed = true
    }

    private var hasRecordedFailure: Bool {
        // A missing run record cannot justify deleting a synthetic fixture.
        testRun.map { $0.totalFailureCount > 0 } ?? true
    }

    private func captureDiskFixtures(phase: String) {
        for folder in folders {
            guard let files = try? FileManager.default.contentsOfDirectory(
                at: folder, includingPropertiesForKeys: nil) else {
                keepAttachment(XCTAttachment(string: "Could not enumerate retained fixture: \(folder.path)"),
                               named: "Fixture preservation diagnostic — \(phase)")
                continue
            }
            for file in files where file.pathExtension.lowercased() == "md" {
                do {
                    let bytes = try Data(contentsOf: file)
                    keepAttachment(XCTAttachment(data: bytes, uniformTypeIdentifier: "public.data"),
                                   named: "\(phase) — exact disk file — \(file.lastPathComponent)")
                    keepAttachment(XCTAttachment(string:
                        "\(file.path)\nbytes=\(bytes.count)\nsha256=\(digest(bytes))"),
                        named: "\(phase) — disk file identity")
                } catch {
                    keepAttachment(XCTAttachment(string: "\(file.path)\n\(error)"),
                                   named: "\(phase) — disk read failure")
                }
            }
        }
    }

    private func captureFailureEvidence(_ host: MountedEditor, phase: String) {
        // Diagnostics are read-only, best-effort and nonthrowing. They never
        // turn a failed assertion/close into a successful state or hide it.
        let draft = Data(host.workspace.editor.text.utf8)
        keepAttachment(XCTAttachment(data: draft, uniformTypeIdentifier: "public.utf8-plain-text"),
                       named: "\(phase) — original editor source — \(host.url.lastPathComponent)")
        let nativeFields: [[String: Any]] = textFields(in: host.window).map { field in
            var record: [String: Any] = [
                "text": field.text ?? "",
                "isFirstResponder": field.isFirstResponder,
                "hasMarkedInput": field.markedTextRange != nil,
                "attachedToOwnedWindow": field.window === host.window,
            ]
            if let marked = field.markedTextRange {
                record["markedStart"] = field.offset(from: field.beginningOfDocument, to: marked.start)
                record["markedEnd"] = field.offset(from: field.beginningOfDocument, to: marked.end)
            }
            return record
        }
        var details: [String: Any] = [
            "phase": phase, "path": host.url.path, "nativeClosed": host.closed,
            "editorSourceBytes": draft.count, "editorSourceSHA256": digest(draft),
            "pendingOriginalInput": host.workspace.editor.hasPendingEmbeddedContentInput,
            "nativeFieldObservations": nativeFields,
            "windowIsKey": host.window.isKeyWindow, "windowIsHidden": host.window.isHidden,
            "windowSceneState": host.window.windowScene?.activationState.rawValue ?? -1,
            "applicationState": UIApplication.shared.applicationState.rawValue,
            "rootAttached": host.root.view.window === host.window,
            "retention": "A failed-close host is retained until this isolated test process exits; these attachments are observations, not a durable renderer ACK.",
        ]
        if canCaptureSnapshot(host) {
            var rendered = false
            let image = UIGraphicsImageRenderer(bounds: host.window.bounds).image { _ in
                rendered = host.window.drawHierarchy(in: host.window.bounds, afterScreenUpdates: true)
            }
            details["nativeWindowImageRendered"] = rendered
            if rendered {
                keepAttachment(XCTAttachment(image: image), named: "\(phase) — actual native failure window")
            }
        } else {
            details["nativeWindowImageSkipped"] = "The original foreground/key/visible/attached-window requirements were not met."
        }
        if let bytes = try? JSONSerialization.data(withJSONObject: details, options: [.sortedKeys, .prettyPrinted]) {
            keepAttachment(XCTAttachment(data: bytes, uniformTypeIdentifier: "public.json"),
                           named: "\(phase) — original native failure observations")
        } else {
            keepAttachment(XCTAttachment(string: "Could not encode failure observations for \(host.url.path)"),
                           named: "\(phase) — evidence encoding diagnostic")
        }
    }

    private func keepAttachment(_ attachment: XCTAttachment, named name: String) {
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    private func digest(_ bytes: Data) -> String {
        SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
    }

    private func canCaptureSnapshot(_ host: MountedEditor) -> Bool {
        UIApplication.shared.applicationState == .active &&
        host.window.windowScene?.activationState == .foregroundActive &&
        host.window.isKeyWindow && !host.window.isHidden &&
        host.root.view.window === host.window && !host.window.bounds.isEmpty
    }

    private func snapshot(_ host: MountedEditor, named name: String) throws {
        try require(canCaptureSnapshot(host),
                    "Capture only the active app, foreground scene and key/visible/attached original window")
        var rendered = false
        let image = UIGraphicsImageRenderer(bounds: host.window.bounds).image { _ in
            rendered = host.window.drawHierarchy(in: host.window.bounds, afterScreenUpdates: true)
        }
        try require(rendered, "Capture the actual native window hierarchy")
        let attachment = XCTAttachment(image: image)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    private func textFields(in view: UIView) -> [UITextField] {
        if let field = view as? UITextField { return [field] }
        return view.subviews.flatMap { textFields(in: $0) }
    }

    private func nativeContainer(in view: UIView) -> EditorContainer? {
        if let container = view as? EditorContainer { return container }
        for child in view.subviews {
            if let found = nativeContainer(in: child) { return found }
        }
        return nil
    }

    private func presentation(in host: MountedEditor) -> UIViewController? {
        presentedController(from: host.root) ?? presentedController(from: host.workspace.editor)
    }

    private func presentedController(from controller: UIViewController) -> UIViewController? {
        if let presented = controller.presentedViewController, !presented.isBeingDismissed {
            return presentedController(from: presented) ?? presented
        }
        for child in controller.children {
            if let found = presentedController(from: child) { return found }
        }
        return nil
    }

    private func require(_ condition: Bool, _ message: String, file: StaticString = #filePath, line: UInt = #line) throws {
        guard condition else {
            XCTFail(message, file: file, line: line)
            throw FixtureError.prerequisite
        }
    }

    private func until(_ predicate: () -> Bool, file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while !predicate(), ContinuousClock.now < deadline { try await Task.sleep(for: .milliseconds(20)) }
        guard predicate() else {
            XCTFail("The original native editor/renderer did not reach its required state", file: file, line: line)
            throw FixtureError.timeout
        }
    }
}
#endif
