#if canImport(UIKit)
import Foundation
import HanlinMiniAppCore
import HanlinPlatformContracts
import HanlinTextStudioMiniApp
import XCTest
import NotebookInlineMiniApps
@testable import NotebookKit
@testable import NotebookMiniAppsHost

@MainActor
final class NotebookSavedMiniAppTests: XCTestCase {
    private enum Probe: Error { case reachedOpenInstance }

    private func unlistedTextStudio() throws -> (HanlinMiniAppCatalogItem, NotebookMiniAppsHost.NativeServicesFactory) {
        let data = try TextStudioCanonicalRegistration().descriptor.canonicalJSONData()
        var fields = try XCTUnwrap(JSONSerialization.jsonObject(with: data) as? [String: Any])
        fields.removeValue(forKey: "hosts")
        let descriptor = try HanlinAppDescriptor.decodeAndValidate(JSONSerialization.data(withJSONObject: fields))
        let saved = HanlinMiniAppCatalogItem(descriptor: descriptor, engine: .swift)
        XCTAssertNil(saved.hosts)
        let makeServices: NotebookMiniAppsHost.NativeServicesFactory = {
            .init(catalog: { [saved].filter { $0.hosts?.contains("notebook") == true } },
                  launch: { _ in throw CancellationError() },
                  packageManagement: { throw CancellationError() },
                  unfilteredCatalog: { [saved] },
                  openInstance: { item, _ in
                      XCTAssertEqual(item, saved)
                      throw Probe.reachedOpenInstance
                  })
        }
        return (saved, makeServices)
    }

    func testSavedTextStudioResolvesWithoutAHostDeclaration() async throws {
        let (saved, makeServices) = try unlistedTextStudio()
        let services = try makeServices()
        let listed = try await services.catalog()
        XCTAssertTrue(listed.isEmpty)
        let resolved = try await NotebookMiniAppsHost.savedCatalogItem(appID: saved.id, services: services)
        XCTAssertEqual(resolved, saved)
        let unknown = try HanlinAppID(validating: "nativeapp.unknown")
        let missing = try await NotebookMiniAppsHost.savedCatalogItem(appID: unknown, services: services)
        XCTAssertNil(missing)
    }

    func testEditorOpensSavedTextStudioOutsideTheListedCatalog() async throws {
        let (saved, makeServices) = try unlistedTextStudio()
        let content = try NotebookEmbeddedContent(documentID: UUID(), appID: saved.id.rawValue,
            title: "Text Studio", fallbackSummary: "", payload: NotebookTextStudioInstanceAccess.initialPayload(),
            payloadFormat: .textStudioState)
        let source = try NotebookEmbeddedContentFormat.source(content, syntax: .markdown) + "\n\n"
            + NotebookEmbeddedContentFormat.documentMetadata(content.reference.documentID, syntax: .markdown) + "\n"
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let url = folder.appendingPathComponent("Saved.md")
        try source.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url, history: nil)
        let workspace = Workspace()
        let host = NotebookMiniAppsHost(makeNativeServices: makeServices)
        let scope = NotebookWorkspacePresentationScope(), mount = UUID()
        host.attach(workspace, in: scope, mount: mount)
        let editor = workspace.editor
        defer {
            editor.retireEmbeddedContent()
            host.detach(workspace, in: scope, mount: mount)
            note.close()
        }
        editor.load(text: note.text, folder: folder, title: "Saved", meta: "")
        workspace.bindEmbeddedContent(note, editor: editor)
        let session = try XCTUnwrap(editor.embeddedContentBinding?.mounts[content.reference.instanceID]?.session)
        try editor.activateEmbeddedContent(session)
        let presentation = try XCTUnwrap(session.presentation)
        // Joining acquisition must reach the SDK's openInstance, even when the grid is empty.
        do {
            try await presentation.commitPendingChanges()
            XCTFail("Expected the openInstance probe")
        } catch Probe.reachedOpenInstance {}
    }
}
#elseif os(macOS)
import AppKit
import Foundation
import HanlinMiniAppCore
import SwiftUI
import XCTest
@testable import NotebookInlineMiniApps
@testable import NotebookMiniAppsHost
@testable import NotebookKit

/// Real native document/access and original Core mounted-handle lifecycle.
/// Controlled producer frontiers exercise this consumer's acquisition boundary;
/// these cases do not qualify the catalog, Text Studio UI or full app runtime.
@MainActor
final class NotebookTextStudioMountedPresentationTests: XCTestCase {
    private enum Failure: Error { case missingOwner, inputRejected, nativeRefused, timeout }
    private var fixtures: [Fixture] = []

    override func tearDown() async throws {
        for f in fixtures { f.releaseAcquisition() }
        for f in fixtures {
            for operation in f.operations { operation.cancel() }
            for operation in f.operations { _ = await operation.result }
            f.operations.removeAll()
            for owner in f.owners { await owner.retireAndDrain() }
            f.editor.retireEmbeddedContent()
            if f.held { f.note.endMove(to: nil); f.held = false }
            f.note.close()
            f.window.close()
        }
        await NoteDocument.allWritten()
        if testRun?.totalFailureCount == 0 {
            for f in fixtures { try FileManager.default.removeItem(at: f.folder) }
        }
        fixtures.removeAll()
    }

    private func fixture(initial: NotebookEmbeddedContent? = nil) throws -> Fixture {
        let content = try initial ?? NotebookEmbeddedContent(
            documentID: UUID(), instanceID: UUID(), appID: "nativeapp.textstudio",
            title: "Original text", fallbackSummary: "Native draft",
            payload: NotebookTextStudioInstanceAccess.initialPayload(draft: "שלום e\u{301}"),
            payloadFormat: .textStudioState)
        let f = try Fixture(initial: content)
        fixtures.append(f)
        return f
    }

    private func mount(_ f: Fixture) throws -> NotebookTextStudioMountedPresentation {
        let factory = f.editor.makeBoundEmbeddedContentFactory { [weak f] content, native in
            guard let f else { throw Failure.missingOwner }
            let owner = try NotebookTextStudioMountedPresentation(content: content, native: native) {
                [weak f] access in
                guard let f else { throw Failure.missingOwner }
                return try await f.acquire(access)
            }
            f.owners.append(owner)
            return owner.presentation()
        }
        try f.editor.configureEmbeddedContent(document: f.note,
            allowedAppIDs: ["nativeapp.textstudio"], factory: factory)
        let session = try XCTUnwrap(f.editor.embeddedContentBinding?
            .mounts[f.initial.reference.instanceID]?.session)
        try f.editor.activateEmbeddedContent(session)
        return try XCTUnwrap(f.owners.last)
    }

    private func until(_ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        // Same 30-second native wait budget; TestRun belongs to a different test target.
        let deadline = ContinuousClock.now.advanced(by: .seconds(30))
        while !condition(), ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(10))
        }
        guard condition() else {
            XCTFail("Original acquisition boundary did not settle", file: file, line: line)
            throw Failure.timeout
        }
    }

    func testOriginalOuterSaveWaitsForAcquisitionAndDrainsSameNativeHandle() async throws {
        let f = try fixture()
        f.holdAcquisition = true
        let owner = try mount(f)
        try await until { f.acquisitionGate != nil }
        XCTAssertNil(owner.mounted)
        XCTAssertTrue(owner.hasPendingChanges)
        XCTAssertEqual(f.acquisitions, 1)

        var flushStarted = false
        var flushFinished = false
        let firstFlush = Task { @MainActor in
            flushStarted = true
            defer { flushFinished = true }
            try await f.editor.flushEmbeddedContent()
        }
        f.operations.append(firstFlush)
        try await until { flushStarted }
        XCTAssertFalse(flushFinished)
        XCTAssertEqual(f.frontierCalls, 0)
        XCTAssertNil(owner.mounted)
        f.releaseAcquisition()
        try await firstFlush.value
        XCTAssertTrue(flushFinished)
        XCTAssertEqual(f.frontierCalls, 1)
        XCTAssertTrue(owner.mounted === f.handles.first)
        // Queue input only after publication; the real producer does not permit
        // user input in a view which has never been entered.
        f.pendingPayload = try NotebookTextStudioInstanceAccess.initialPayload(draft: "Held original save")
        f.held = true
        f.note.beginMove()
        do {
            try await f.editor.flushEmbeddedContent()
            XCTFail("The held native writer cannot acknowledge persistence")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        XCTAssertTrue(owner.mounted === f.handles.first)
        XCTAssertEqual(f.frontierCalls, 2)
        XCTAssertNil(f.pendingPayload)
        XCTAssertEqual(f.nativeOutcomes.count, 1)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        guard case .returned(.applied(_, let commit, .unconfirmed), .current) = f.nativeOutcomes[0].disposition else {
            return XCTFail("Original draft application must remain explicitly unconfirmed")
        }
        XCTAssertEqual(f.editor.embeddedContentBinding?.staged[f.initial.reference.instanceID]?.operationID,
                       commit.operationID)
        f.note.endMove(to: nil)
        f.held = false
        try await f.editor.flushEmbeddedContent()
        XCTAssertEqual(f.nativeOutcomes.count, 1)
        XCTAssertEqual(f.acquisitions, 1)
        XCTAssertTrue(owner.mounted === f.handles.first)
        XCTAssertTrue(f.editor.embeddedContentBinding?.staged.isEmpty == true)
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        let content = try XCTUnwrap(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content)
        XCTAssertEqual(content.payload, f.presentedSnapshots.last?.payload)
        XCTAssertEqual(content.operationID, commit.operationID)
    }

    func testRetirementReleasesLateHandleWithoutPublicationOrAnotherAcquisition() async throws {
        let f = try fixture()
        f.holdAcquisition = true
        let owner = try mount(f)
        try await until { f.acquisitionGate != nil }
        XCTAssertEqual(f.handles.count, 1)
        let nativeText = f.editor.text
        f.editor.retireEmbeddedContent()
        f.releaseAcquisition()
        await owner.retireAndDrain()
        XCTAssertNil(owner.mounted)
        XCTAssertEqual(f.revocations, 1)
        XCTAssertEqual(f.runtimeReleases, 1)
        XCTAssertEqual(f.acquisitions, 1)
        XCTAssertEqual(f.frontierCalls, 0)
        XCTAssertTrue(f.presentedSnapshots.isEmpty)
        XCTAssertEqual(f.editor.text, nativeText)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        owner.revoke()
        XCTAssertEqual(f.runtimeReleases, 1)
    }

    func testCurrentNativeSnapshotIsAdoptedBeforeTheDelayedHandleIsPublished() async throws {
        let f = try fixture()
        f.holdAcquisition = true
        let owner = try mount(f)
        try await until { f.acquisitionGate != nil }
        let access = try XCTUnwrap(f.accesses.first)
        let old = try access.currentSnapshot()
        let replacement = try NotebookTextStudioInstanceAccess.initialPayload(draft: "New authoritative draft")
        let operation = UUID()
        let outcome = await access.compareAndSwapState(.init(
            expected: old, replacementPayload: replacement,
            fallbackSummary: "Updated while opening", operationID: operation))
        guard case let .applied(applied, _, .unconfirmed) = outcome else {
            return XCTFail("The original native draft staging must have applied")
        }
        XCTAssertNil(owner.mounted)
        f.releaseAcquisition()
        try await owner.commitPendingChanges()
        let presented = try XCTUnwrap(f.presentedSnapshots.first)
        XCTAssertEqual(presented.identity, applied.identity)
        XCTAssertEqual(presented.nativeReference, applied.nativeReference)
        XCTAssertEqual(presented.payload, replacement)
        XCTAssertEqual(f.acquisitions, 1)
        XCTAssertTrue(owner.mounted === f.handles.first)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        try await f.editor.flushEmbeddedContent()
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        XCTAssertEqual(NotebookEmbeddedContentFormat.scan(saved).blocks.first?.content.payload, replacement)
    }

    func testOriginalInputFailureDoesNotAcknowledgeCloseAndCanRetry() async throws {
        let f = try fixture()
        let owner = try mount(f)
        try await owner.commitPendingChanges()
        let handle = try XCTUnwrap(owner.mounted)
        f.rejectInput = true
        f.pendingPayload = try NotebookTextStudioInstanceAccess.initialPayload(draft: "Keep this pending input")
        do {
            try await f.editor.closeEmbeddedContent()
            XCTFail("Original input refusal must leave the native editor and mounted handle open")
        } catch {
            XCTAssertTrue(error is Failure)
        }
        XCTAssertNotNil(f.editor.embeddedContentBinding)
        XCTAssertTrue(owner.mounted === handle)
        XCTAssertTrue(owner.hasPendingChanges)
        XCTAssertEqual(f.runtimeReleases, 0)
        XCTAssertEqual(try String(contentsOf: f.url, encoding: .utf8), f.original)
        f.rejectInput = false
        try await f.editor.closeEmbeddedContent()
        XCTAssertNil(f.editor.embeddedContentBinding)
        XCTAssertNil(owner.mounted)
        XCTAssertEqual(f.nativeOutcomes.count, 1)
        XCTAssertEqual(f.runtimeReleases, 1)
        let saved = try String(contentsOf: f.url, encoding: .utf8)
        XCTAssertNotEqual(saved, f.original)
    }

    func testMatchingEnvelopeIdentitiesInTwoNativeEditorsDoNotShareAHandleOrWriter() async throws {
        let first = try fixture()
        let second = try fixture(initial: first.initial)
        let a = try mount(first)
        let b = try mount(second)
        try await a.commitPendingChanges()
        try await b.commitPendingChanges()
        let aHandle = try XCTUnwrap(a.mounted)
        let bHandle = try XCTUnwrap(b.mounted)
        XCTAssertEqual(aHandle.identity, bHandle.identity)
        XCTAssertFalse(aHandle === bHandle)
        first.pendingPayload = try NotebookTextStudioInstanceAccess.initialPayload(draft: "First editor only")
        try await first.editor.flushEmbeddedContent()
        XCTAssertEqual(second.editor.text, second.original)
        XCTAssertEqual(try String(contentsOf: second.url, encoding: .utf8), second.original)
        XCTAssertTrue(second.nativeOutcomes.isEmpty)
        try await first.editor.closeEmbeddedContent()
        XCTAssertEqual(first.runtimeReleases, 1)
        XCTAssertEqual(second.runtimeReleases, 0)
        XCTAssertTrue(b.mounted === bHandle)
        try await b.commitPendingChanges()
        XCTAssertEqual(second.acquisitions, 1)
    }

    func testFailedAcquisitionRetriesSameAccessOnlyAfterThePreviousAttemptFinished() async throws {
        let f = try fixture()
        f.failAcquisition = true
        let owner = try mount(f)
        do {
            try await owner.commitPendingChanges()
            XCTFail("Failed original acquisition cannot acknowledge an input frontier")
        } catch {
            XCTAssertTrue(error is Failure)
        }
        XCTAssertTrue(owner.canRetry)
        XCTAssertTrue(owner.hasPendingChanges)
        XCTAssertEqual(f.acquisitions, 1)
        XCTAssertTrue(f.handles.isEmpty)
        XCTAssertEqual(f.frontierCalls, 0)

        f.failAcquisition = false
        f.holdAcquisition = true
        owner.retry()
        owner.retry()
        try await until { f.acquisitionGate != nil }
        XCTAssertFalse(owner.canRetry)
        XCTAssertTrue(owner.hasPendingChanges)
        XCTAssertNil(owner.mounted)
        XCTAssertEqual(f.acquisitions, 2)
        XCTAssertTrue(f.accesses[0] === f.accesses[1])
        XCTAssertEqual(f.handles.count, 1)
        f.releaseAcquisition()
        try await owner.commitPendingChanges()
        XCTAssertTrue(owner.mounted === f.handles.first)
        XCTAssertNil(owner.failure)
        XCTAssertFalse(owner.canRetry)
        XCTAssertFalse(owner.hasPendingChanges)
        XCTAssertEqual(f.acquisitions, 2)
    }

    func testRetiredFailedAcquisitionCannotRetryAgainstTheReplacementNativeOwner() async throws {
        let f = try fixture()
        f.failAcquisition = true
        let old = try mount(f)
        do { try await old.commitPendingChanges(); XCTFail("The original attempt must fail") }
        catch { XCTAssertTrue(error is Failure) }
        XCTAssertTrue(old.canRetry)
        f.editor.retireEmbeddedContent()
        f.failAcquisition = false
        let replacement = try mount(f)
        try await replacement.commitPendingChanges()
        let replacementHandle = try XCTUnwrap(replacement.mounted)
        old.retry()
        XCTAssertFalse(old.canRetry)
        XCTAssertNil(old.mounted)
        XCTAssertEqual(f.acquisitions, 2)
        XCTAssertTrue(replacement.mounted === replacementHandle)
        XCTAssertEqual(f.runtimeReleases, 0)
        XCTAssertThrowsError(try f.accesses[0].requireCurrent())
        try f.accesses[1].requireCurrent()
    }

    @MainActor
    private final class Fixture: NSObject, EditorControllerDelegate {
        let editor = EditorController()
        let window: NSWindow
        let folder: URL
        let url: URL
        let note: NoteDocument
        let initial: NotebookEmbeddedContent
        let original: String
        var operations: [Task<Void, Error>] = []
        var owners: [NotebookTextStudioMountedPresentation] = []
        var accesses: [NotebookTextStudioInstanceAccess] = []
        var handles: [HanlinMiniAppMountedInstance] = []
        var presentedSnapshots: [HanlinMiniAppInstanceSnapshot] = []
        var nativeOutcomes: [HanlinMiniAppInstanceMutationResult] = []
        var acquisitionGate: CheckedContinuation<Void, Never>?
        var holdAcquisition = false
        var failAcquisition = false
        var acquisitions = 0
        var frontierCalls = 0
        var revocations = 0
        var runtimeReleases = 0
        var pendingPayload: Data?
        var rejectInput = false
        var held = false

        init(initial: NotebookEmbeddedContent) throws {
            _ = NSApplication.shared
            self.initial = initial
            original = "Before unrelated text\n\n"
                + (try NotebookEmbeddedContentFormat.source(initial, syntax: .markdown))
                + "\n\nAfter unrelated text\n\n"
                + NotebookEmbeddedContentFormat.documentMetadata(
                    initial.reference.documentID, syntax: .markdown) + "\n"
            folder = FileManager.default.temporaryDirectory.appendingPathComponent(
                "notebook-mounted-owner-\(UUID().uuidString)", isDirectory: true)
            url = folder.appendingPathComponent("Original.md")
            do {
                try FileManager.default.createDirectory(at: folder.appendingPathComponent(".assets"),
                                                        withIntermediateDirectories: true)
                try original.write(to: url, atomically: true, encoding: .utf8)
            } catch {
                try? FileManager.default.removeItem(at: folder)
                throw error
            }
            note = NoteDocument(url: url)
            window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 900, height: 900),
                styleMask: [.titled, .resizable], backing: .buffered, defer: false)
            window.isReleasedWhenClosed = false
            super.init()
            editor.delegate = self
            editor.scrollView.frame = NSRect(x: 0, y: 0, width: 900, height: 900)
            window.contentView = editor.scrollView
            editor.load(text: original, folder: folder, title: "Original", meta: "")
            window.makeFirstResponder(editor.textView)
            editor.layoutManager.ensureLayout(for: editor.container)
        }

        func acquire(_ access: NotebookTextStudioInstanceAccess) async throws -> HanlinMiniAppMountedInstance {
            acquisitions += 1
            accesses.append(access)
            if failAcquisition { throw Failure.inputRejected }
            let context = try HanlinMiniAppInstanceContext(access: access)
            _ = try await context.readState()
            let presentation = HanlinMiniAppInstancePresentation(
                view: AnyView(Text("Controlled original Core lifecycle boundary")),
                commitPendingChanges: { [weak self] in
                    guard let self else { throw Failure.missingOwner }
                    self.frontierCalls += 1
                    guard !self.rejectInput else { throw Failure.inputRejected }
                    guard let payload = self.pendingPayload else { return }
                    let before = try await context.readState()
                    let result = await context.compareAndSwapState(.init(
                        expected: before, replacementPayload: payload,
                        fallbackSummary: "Actual native input", operationID: UUID()))
                    self.nativeOutcomes.append(result)
                    guard case let .returned(.applied(snapshot, _, .unconfirmed), .current) = result.disposition else {
                        throw Failure.nativeRefused
                    }
                    self.pendingPayload = nil
                    self.presentedSnapshots.append(snapshot)
                },
                replaceSnapshot: { [weak self] snapshot in
                    guard let self else { throw Failure.missingOwner }
                    try context.requireSnapshot(snapshot)
                    self.presentedSnapshots.append(snapshot)
                },
                revoke: { [weak self] in self?.revocations += 1 },
                hasPendingChanges: { [weak self] in self?.pendingPayload != nil })
            let handle = HanlinMiniAppMountedInstance(instance: context, presentation: presentation) { [weak self] in
                self?.runtimeReleases += 1
            }
            handles.append(handle)
            if holdAcquisition {
                await withCheckedContinuation { acquisitionGate = $0 }
            }
            return handle
        }

        func releaseAcquisition() {
            holdAcquisition = false
            let gate = acquisitionGate
            acquisitionGate = nil
            gate?.resume()
        }

        func editorTextDidChange(_ editor: EditorController) {}
        func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
        func editor(_ editor: EditorController, quickLook url: URL) {}
        func editor(_ editor: EditorController, commitTitle title: String) {}
        func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
        func editor(_ editor: EditorController, resolve target: String) -> URL? { nil }
        func editorNoteName(_ editor: EditorController) -> String { "Original" }
        func editor(_ editor: EditorController, showTodoReminderOnLine line: Int, part: TodoPart) {}
    }
}
#endif
