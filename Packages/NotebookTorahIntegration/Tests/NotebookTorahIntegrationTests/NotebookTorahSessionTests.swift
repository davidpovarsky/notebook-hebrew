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
    func testRetiredHostCloseAndOriginalSheetBindingCannotDismissNewContext() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {}, authorizeInsertion: { _, _ in true })
        let retired = try session.present(resolvedSource: selection)
        let retiredActions = session.hostActions()
        let retiredSelection = session.inspectorSelection
        let current = try session.present(resolvedSource: selection)
        let currentActions = session.hostActions()
        let currentSelection = session.inspectorSelection
        XCTAssertNotEqual(retired.id, current.id)
        XCTAssertNotNil(retiredActions.onClose)

        retiredSelection.wrappedValue = nil
        retiredActions.onClose?()
        XCTAssertNil(retiredSelection.wrappedValue, "The old Sheet cannot read the replacement")
        XCTAssertEqual(try session.currentContext().id, current.id)
        XCTAssertEqual(currentSelection.wrappedValue, selection)
        XCTAssertEqual(editor.source, storage.current.source)

        // The genuine Kit close writes nil, then invokes its retained onDismiss.
        currentSelection.wrappedValue = nil
        currentActions.onClose?()
        XCTAssertNil(session.selection)
        XCTAssertThrowsError(try session.currentContext()) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .unavailable)
        }
        XCTAssertEqual(storage.saves, 0)
    }

    func testRetiredHostInsertCannotBorrowNewContextOrBlockCurrentInsertion() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let (repository, retiredQuote, currentQuote) = callbackRepository()
        var authorizations: [(UUID, String)] = []
        let session = NotebookTorahSession(editor: editor, repository: repository,
            validateHost: {}, authorizeInsertion: { context, quote in
                authorizations.append((context.id, quote.canonicalRef))
                return true
            })
        let retired = try session.present(resolvedSource: selection)
        let retiredActions = session.hostActions()
        let current = try session.present(resolvedSource: selection)
        let currentActions = session.hostActions()
        XCTAssertNotEqual(retired.id, current.id)
        XCTAssertNotNil(retiredActions.onInsertSegment)
        XCTAssertNotNil(currentActions.onInsertSegment)

        // Both are valid original-provider quotations. Only the new action
        // may authorize and enter the actual TextKit replacement.
        retiredActions.onInsertSegment?(retiredQuote)
        currentActions.onInsertSegment?(currentQuote)
        try await untilCallback { session.lastInsertion != nil || session.lastFailure != nil }
        XCTAssertEqual(authorizations.count, 1)
        XCTAssertEqual(authorizations.first?.0, current.id)
        XCTAssertEqual(authorizations.first?.1, "book:1:1")
        XCTAssertEqual(session.lastInsertion?.context.id, current.id)
        XCTAssertEqual(session.lastInsertion?.source.canonicalRef, "book:1:1")
        XCTAssertEqual(Array(editor.source.utf8), Array("שלום 😀 והארץ\n(בראשית א ב) end".utf8))
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0, "The original host action reports a draft, never a manufactured durable save")
        XCTAssertNil(session.lastFailure)
    }

    func testCurrentHostActionReportsRevocationAndStillClosesItsOwnContext() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let authority = HostAuthority()
        var authorizations = 0
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: { if authority.isRevoked { throw NotebookTorahFailure.denied } },
            authorizeInsertion: { _, _ in authorizations += 1; return true })
        _ = try session.present(resolvedSource: selection)
        let actions = session.hostActions()
        XCTAssertNotNil(actions.onInsertSegment)
        authority.isRevoked = true
        actions.onInsertSegment?(requested)
        try await untilCallback { session.lastFailure != nil }
        XCTAssertEqual(session.lastFailure, .denied)
        XCTAssertEqual(authorizations, 0, "Original current authority is rechecked before consent or native mutation")
        XCTAssertNil(session.lastInsertion)
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertFalse(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0)
        actions.onClose?()
        XCTAssertNil(session.selection, "Revoked current authority can still close its own original presentation")
    }


    func testSynchronousAuthorityInvalidationCannotReopenRetiredSession() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        var validations = 0
        weak var original: NotebookTorahSession?
        let session = NotebookTorahSession(editor: editor, repository: repository(),
            validateHost: {
                validations += 1
                original?.invalidate()
            }, authorizeInsertion: { _, _ in
                XCTFail("Retired authority cannot authorize a quotation")
                return true
            })
        original = session
        XCTAssertThrowsError(try session.present(resolvedSource: selection)) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .staleContext)
        }
        XCTAssertEqual(validations, 1)
        XCTAssertNil(session.selection)
        XCTAssertThrowsError(try session.currentContext()) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .unavailable)
        }
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertFalse(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0)
    }

    func testSefariaRuntimeRevalidatesAfterAuthorityInvalidatesOriginalOwner() throws {
        let owner = try NotebookSefariaSourceOwner()
        var validations = 0
        var invalidateDuringAuthority = false
        let runtime = owner.runtime(additionalAuthority: {
            validations += 1
            if invalidateDuringAuthority { owner.invalidate() }
        })
        XCTAssertNoThrow(try runtime.validateHost(), "A current original authority remains valid")
        XCTAssertEqual(validations, 1)
        invalidateDuringAuthority = true
        XCTAssertThrowsError(try runtime.validateHost()) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .unavailable)
        }
        XCTAssertEqual(validations, 2)
        XCTAssertThrowsError(try runtime.validateHost()) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .unavailable)
        }
        XCTAssertEqual(validations, 2, "A retired owner cannot invoke its authority callback again")
    }

    func testQueuedOldHostActionCannotBlockReplacementBeforeTaskStarts() async throws {
        let storage = ConsumerStorage()
        let editor = try await editor(storage)
        let (repository, retiredQuote, currentQuote) = callbackRepository()
        var authorizations: [(UUID, String)] = []
        var resumeConsent: CheckedContinuation<Void, Never>?
        defer { resumeConsent?.resume() }
        let session = NotebookTorahSession(editor: editor, repository: repository,
            validateHost: {}, authorizeInsertion: { context, quote in
                authorizations.append((context.id, quote.canonicalRef))
                await withCheckedContinuation { resumeConsent = $0 }
                return true
            })
        let retired = try session.present(resolvedSource: selection)
        let retiredActions = session.hostActions()
        XCTAssertNotNil(retiredActions.onInsertSegment)
        retiredActions.onInsertSegment?(retiredQuote)

        // No suspension occurs between A's real callback and B's admission.
        // A owns a pending task but has not entered the native write.
        let current = try session.present(resolvedSource: selection)
        let currentActions = session.hostActions()
        XCTAssertNotEqual(retired.id, current.id)
        XCTAssertNotNil(currentActions.onInsertSegment)
        currentActions.onInsertSegment?(currentQuote)
        currentActions.onInsertSegment?(retiredQuote)
        XCTAssertTrue(authorizations.isEmpty)
        try await untilCallback { resumeConsent != nil }
        XCTAssertEqual(authorizations.count, 1)
        XCTAssertEqual(authorizations.first?.0, current.id)
        XCTAssertEqual(authorizations.first?.1, "book:1:1")
        XCTAssertEqual(editor.source, storage.current.source)
        XCTAssertNil(session.lastInsertion)

        // Once the genuine current write awaits consent, its original guard
        // must exclude presentation replacement and repeated callbacks.
        XCTAssertThrowsError(try session.present(resolvedSource: selection)) {
            XCTAssertEqual($0 as? NotebookTorahFailure, .busy)
        }
        currentActions.onInsertSegment?(retiredQuote)
        retiredActions.onInsertSegment?(retiredQuote)
        let consent = resumeConsent
        resumeConsent = nil
        consent?.resume()
        try await untilCallback { session.lastInsertion != nil || session.lastFailure != nil }

        XCTAssertEqual(authorizations.count, 1)
        XCTAssertEqual(session.lastInsertion?.context.id, current.id)
        XCTAssertEqual(session.lastInsertion?.source.canonicalRef, "book:1:1")
        XCTAssertEqual(Array(editor.source.utf8), Array("שלום 😀 והארץ\n(בראשית א ב) end".utf8))
        XCTAssertTrue(editor.hasUnsavedChanges)
        XCTAssertEqual(storage.saves, 0, "The original action returns one native draft, not a durable receipt")
        XCTAssertNil(session.lastFailure)
        XCTAssertNil(session.selection)
    }

    private func untilCallback(_ condition: () -> Bool,
                               file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(5)
        while !condition() {
            guard Date() < deadline else {
                XCTFail("The original Session callback did not reach its expected result", file: file, line: line)
                throw CallbackFixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(10))
        }
    }

    private func callbackRepository() -> (TorahInspectorRepository, TorahSourceTransfer, TorahSourceTransfer) {
        let first = Self.source.segments[0]
        let second = TorahTextSegment(canonicalRef: "book:1:1", hebrewRef: "בראשית א ב", text: "והארץ", ordinal: 1)
        let document = TorahTextDocument(providerID: "otzaria", requestedRef: "book:1:0",
            canonicalRef: "book:1:0", hebrewRef: "בראשית א א", sectionRef: "book:1:0",
            segments: [first, second],
            version: .init(language: "hebrew", versionTitle: "verified-edition", license: "fixture-license"),
            rawProviderPayload: Self.source.rawProviderPayload)
        let repository = TorahInspectorRepository(textFetcher: { _, _ in document },
            linksFetcher: { _, _ in [] }, topicsFetcher: { _, _ in [] })
        return (repository, .init(segment: first, document: document), .init(segment: second, document: document))
    }

    private enum CallbackFixtureError: Error { case timeout }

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
