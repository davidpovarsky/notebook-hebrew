import Foundation
import NotebookKit
import TorahInspectorCore
import XCTest
@testable import NotebookTorahIntegration
#if os(macOS)
import AppKit
#endif

@MainActor
final class NotebookTorahSessionTests: XCTestCase {
    private static let quotedText = "בְּרֵאשִׁית בָּרָא אֱלֹהִים"
    private static var source: TorahTextDocument {
        .init(providerID: "otzaria", requestedRef: "book:1:0", canonicalRef: "book:1:0",
              hebrewRef: "בראשית א א", sectionRef: "book:1:0",
              segments: [.init(canonicalRef: "book:1:0", hebrewRef: "בראשית א א",
                               text: quotedText, ordinal: 0)],
              version: .init(language: "hebrew", versionTitle: "verified-edition", license: "fixture-license"),
              rawProviderPayload: "{\"bookID\":1,\"profile\":\"verified-fixture\"}")
    }
    private var selection: TorahInspectorSelection {
        .init(providerID: "otzaria", canonicalRef: "book:1:0", preferredSegmentRef: "book:1:0")
    }
    private var requested: TorahSourceTransfer {
        .init(segment: Self.source.segments[0], document: Self.source)
    }

    private func editor(_ storage: ConsumerStorage) async throws -> NotebookEditorSession {
        #if os(macOS)
        _ = NSApplication.shared
        #endif
        let editor = NotebookEditorSession(storage: storage)
        try await editor.open(documentID: storage.current.documentID)
        try editor.select((editor.source as NSString).range(of: "target"))
        return editor
    }
    private func repository() -> TorahInspectorRepository {
        let source = Self.source
        return .init(textFetcher: { _, _ in source }, linksFetcher: { _, _ in [] }, topicsFetcher: { _, _ in [] })
    }

    func testExactNativeInsertionRetainsIdentityUnknownStateAndCitation() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {}, authorizeInsertion: { _, _ in true })
        let context = try session.present(resolvedSource: selection)
        XCTAssertEqual(context.selectedText, "target")
        let result = try await session.insertVerifiedQuote(requested, contextID: context.id)
        XCTAssertEqual(Array(editor.source.utf8), Array(("שלום 😀 " + Self.quotedText + "\n(בראשית א א) end").utf8))
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0) // Draft edit is never a manufactured durable ACK.
        XCTAssertEqual(result.source.rawProviderPayload, Self.source.rawProviderPayload)
        XCTAssertEqual(result.source.license, "fixture-license")
        XCTAssertEqual(result.context.documentID, "logical-document-17")
        XCTAssertEqual(result.context.projectionID, "native-block-2")
        let committed = try await editor.save()
        XCTAssertEqual(storage.saves, 1)
        XCTAssertEqual(committed.source, editor.source)
        XCTAssertEqual(committed.opaqueState, Data([0, 255, 7, 42]))
        XCTAssertEqual(storage.baseline?.revision, "v1")
        XCTAssertEqual(storage.baseline?.projectionID, "native-block-2")
        do {
            _ = try await session.insertVerifiedQuote(requested, contextID: context.id)
            XCTFail("An old capture must not insert twice")
        } catch { XCTAssertEqual(error as? NotebookTorahFailure, .staleContext) }
    }

    func testDeniedConsentLeavesOriginalTextAndStorageUntouched() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let before = editor.source
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {}, authorizeInsertion: { _, _ in false })
        let context = try session.present(resolvedSource: selection)
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Denied") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .denied) }
        XCTAssertEqual(editor.source, before)
        XCTAssertFalse(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0)
    }

    func testSelectionMovedDuringConsentIsRejected() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(), validateHost: {},
            authorizeInsertion: { _, _ in
                try editor.select(NSRange(location: 0, length: 0))
                return true
            })
        let context = try session.present(resolvedSource: selection)
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Stale selection") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .staleContext) }
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertEqual(editor.selectedRange, NSRange(location: 0, length: 0))
    }

    func testOriginalRevisionChangedDuringConsentIsRejected() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let originalRange = editor.selectedRange
        let session = NotebookTorahSession(editor: editor, repository: repository(), validateHost: {},
            authorizeInsertion: { _, _ in
                storage.advanceRevision()
                try await editor.open(documentID: storage.current.documentID)
                try editor.select(originalRange)
                return true
            })
        let context = try session.present(resolvedSource: selection)
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Stale revision") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .staleContext) }
        XCTAssertEqual(editor.document?.revision, "external-v2")
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertEqual(storage.saves, 0)
    }

    func testSourceRoundTripDuringConsentDoesNotReviveOldCapture() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let original = editor.source
        let range = editor.selectedRange
        let session = NotebookTorahSession(editor: editor, repository: repository(), validateHost: {},
            authorizeInsertion: { _, _ in
                try editor.replaceSelection(with: "other")
                try editor.select(NSRange(location: range.location, length: 5))
                try editor.replaceSelection(with: "target")
                try editor.select(range)
                return true
            })
        let context = try session.present(resolvedSource: selection)
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Retired native intention") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .staleContext) }
        XCTAssertEqual(Array(editor.source.utf8), Array(original.utf8))
        XCTAssertEqual(editor.selectedRange, range)
        XCTAssertEqual(editor.document?.revision, "v1")
        XCTAssertEqual(storage.saves, 0)
    }

    func testProviderTextMismatchCannotEnterNativeEditor() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {}, authorizeInsertion: { _, _ in true })
        let context = try session.present(resolvedSource: selection)
        let invented = TorahSourceTransfer(providerID: "otzaria", canonicalRef: "book:1:0", hebrewRef: nil,
            text: "model invented words", versionTitle: "verified-edition")
        do { _ = try await session.insertVerifiedQuote(invented, contextID: context.id); XCTFail("Unverified quote") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .sourceMismatch) }
        XCTAssertEqual(editor.source, storage.current.source)
    }

    func testRevocationWhileOriginalProviderAwaitsPreventsInsertion() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let authority = HostAuthority()
        let source = Self.source
        let repository = TorahInspectorRepository(textFetcher: { _, _ in
            await MainActor.run { authority.isRevoked = true }
            await Task.yield()
            return source
        },
            linksFetcher: { _, _ in [] }, topicsFetcher: { _, _ in [] })
        let session = NotebookTorahSession(editor: editor, repository: repository,
            validateHost: { if authority.isRevoked { throw NotebookTorahFailure.denied } },
            authorizeInsertion: { _, _ in true })
        let context = try session.present(resolvedSource: selection)
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Revoked owner") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .denied) }
        XCTAssertTrue(authority.isRevoked)
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertEqual(storage.saves, 0)
    }

    func testCancellationWhileConsentAwaitsPreventsInsertion() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(), validateHost: {},
            authorizeInsertion: { _, _ in
                withUnsafeCurrentTask { $0?.cancel() }
                await Task.yield()
                return true
            })
        let context = try session.present(resolvedSource: selection)
        let request = requested
        let insertion = Task { try await session.insertVerifiedQuote(request, contextID: context.id) }
        do { _ = try await insertion.value; XCTFail("Cancelled") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertEqual(editor.source, storage.current.source)
    }

    func testRetiredHostCannotReopenOrReuseIdenticalEditor() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {}, authorizeInsertion: { _, _ in true })
        let context = try session.present(resolvedSource: selection)
        session.invalidate()
        XCTAssertThrowsError(try session.present(resolvedSource: selection)) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .staleContext)
        }
        do { _ = try await session.insertVerifiedQuote(requested, contextID: context.id); XCTFail("Retired") }
        catch { XCTAssertEqual(error as? NotebookTorahFailure, .staleContext) }
        XCTAssertEqual(editor.source, storage.current.source)
    }
}

/// Only the storage boundary is doubled. Every test uses the original real
/// NotebookEditorSession, EditorController and TextKit source mutation path.
@MainActor
private final class ConsumerStorage: NotebookEditorStorage {
    var current = NotebookEditorDocument(documentID: "logical-document-17", projectionID: "native-block-2",
        revision: "v1", title: "מסמך", source: "שלום 😀 target end", opaqueState: Data([0, 255, 7, 42]))
    var saves = 0
    var baseline: NotebookEditorDocument?
    func load(documentID: String) async throws -> NotebookEditorDocument {
        guard documentID == current.documentID else { throw NotebookEditorStorageError.notFound }
        return current
    }
    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        throw NotebookEditorStorageError.unsupportedProjection
    }
    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        guard basedOn.revision == current.revision else {
            throw NotebookEditorStorageError.conflict(currentRevision: current.revision)
        }
        saves += 1
        baseline = basedOn
        current = .init(documentID: current.documentID, projectionID: current.projectionID, revision: "v\(saves + 1)",
            title: changes.title ?? current.title, source: changes.source ?? current.source,
            syntax: current.syntax, opaqueState: current.opaqueState, capabilities: current.capabilities)
        return current
    }
    func advanceRevision() {
        current = .init(documentID: current.documentID, projectionID: current.projectionID, revision: "external-v2",
            title: current.title, source: current.source, opaqueState: current.opaqueState)
    }
}

@MainActor
private final class HostAuthority {
    var isRevoked = false
}
