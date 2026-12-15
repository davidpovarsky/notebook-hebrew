import Foundation
import XCTest
@testable import NotebookKit
import HanlinPresentationKit
import HanlinRichUI
@testable import NotebookInlineMiniApps

@MainActor
final class NotebookInlineMiniAppsTests: XCTestCase {
    private enum FixtureError: Error { case heldWrite }

    private func form() throws -> NotebookEmbeddedContent {
        let source = try HanlinRichDocumentAuthoring.source(.form,
            input: .init(title: "טופס", content: "שם\nתאריך"))
        return try NotebookInlineMiniApps.makeContent(documentID: UUID(), title: "טופס",
                                                      source: source, plainText: "שם ותאריך")
    }

    private func rewritingJSON(_ content: NotebookEmbeddedContent,
                               _ edit: (inout [String: Any]) -> Void) throws -> NotebookEmbeddedContent {
        var object = try XCTUnwrap(JSONSerialization.jsonObject(with: content.payload) as? [String: Any])
        edit(&object)
        return try .init(documentID: content.reference.documentID, instanceID: content.reference.instanceID,
                         appID: content.reference.appID, title: content.reference.title,
                         fallbackSummary: content.reference.fallbackSummary,
                         payload: JSONSerialization.data(withJSONObject: object, options: [.prettyPrinted]))
    }

    func testOriginalAuthoringAndIdentityProduceIndependentDocuments() throws {
        let first = try form()
        let document = try NotebookInlineMiniApps.validatedDocument(first)
        XCTAssertEqual(document.identity.appID, NotebookInlineMiniApps.appID)
        XCTAssertEqual(document.identity.conversationID, first.reference.documentID)
        XCTAssertEqual(document.identity.messageID, first.reference.instanceID)
        XCTAssertTrue(document.parts.contains { if case .openUI = $0.payload { return true }; return false })
        let copy = try NotebookInlineMiniApps.duplicate(first, documentID: first.reference.documentID)
        let copied = try NotebookInlineMiniApps.validatedDocument(copy)
        XCTAssertEqual(copied.source, document.source)
        XCTAssertEqual(copied.snapshot.values, document.snapshot.values)
        XCTAssertEqual(copy.reference.appID, first.reference.appID)
        XCTAssertNotEqual(copy.reference.instanceID, first.reference.instanceID)
        XCTAssertEqual(copy.reference.revision, 0)
    }

    func testForeignNativeDocumentOrInstanceNeverRebindsOriginalPayload() throws {
        let valid = try form()
        for ids in [(UUID(), valid.reference.instanceID), (valid.reference.documentID, UUID())] {
            let foreign = try NotebookEmbeddedContent(documentID: ids.0, instanceID: ids.1,
                appID: valid.reference.appID, title: valid.reference.title,
                fallbackSummary: valid.reference.fallbackSummary, payload: valid.payload)
            XCTAssertThrowsError(try NotebookInlineMiniApps.validatedDocument(foreign)) {
                XCTAssertEqual($0 as? HanlinRichDocument.ValidationError, .identityMismatch)
            }
            XCTAssertEqual(foreign.payload, valid.payload)
        }
    }

    func testUnknownTopLevelAndNestedOriginalFieldsStayOpaque() throws {
        let original = try form()
        let top = try rewritingJSON(original) { $0["futureHanlinField"] = ["keep": "exact"] }
        let nested = try rewritingJSON(original) {
            var snapshot = $0["snapshot"] as! [String: Any]
            snapshot["futureSnapshotField"] = [1, 2, 3]
            $0["snapshot"] = snapshot
        }
        for value in [top, nested] {
            let bytes = value.payload
            XCTAssertThrowsError(try NotebookInlineMiniApps.validatedDocument(value)) {
                XCTAssertEqual($0 as? NotebookInlineMiniAppError, .unsupportedOriginalFields)
            }
            XCTAssertEqual(value.payload, bytes)
        }
    }

    func testSetOrderIsSemanticButStateArrayOrderAndDuplicateSetMembersArePreserved() throws {
        let original = try form()
        let reordered = try rewritingJSON(original) {
            var snapshot = $0["snapshot"] as! [String: Any]
            snapshot["values"] = ["ordered": ["z", "a", "z"]]
            var profile = snapshot["profile"] as! [String: Any]
            profile["renderTargets"] = (profile["renderTargets"] as! [String]).reversed().map { $0 }
            snapshot["profile"] = profile
            $0["snapshot"] = snapshot
        }
        let document = try NotebookInlineMiniApps.validatedDocument(reordered)
        XCTAssertEqual(document.snapshot.values["ordered"], .array([.string("z"), .string("a"), .string("z")]))
        let duplicate = try rewritingJSON(original) {
            var snapshot = $0["snapshot"] as! [String: Any]
            snapshot["expandedActivityIDs"] = ["duplicate", "duplicate"]
            $0["snapshot"] = snapshot
        }
        XCTAssertThrowsError(try NotebookInlineMiniApps.validatedDocument(duplicate)) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .unsupportedOriginalFields)
        }
    }

    func testImportedProfileCannotGrantItselfCapabilitiesOrCatalogs() throws {
        let base = try NotebookInlineMiniApps.validatedDocument(form())
        let elevatedHost = try OpenUICatalogs.host(appID: NotebookInlineMiniApps.appID,
                                                  capabilities: ["filesystem.read", "network"])
        let elevated = try ProfileResolver.resolve(host: elevatedHost, conversationID: base.identity.conversationID)
        let document = HanlinRichDocument(source: base.source,
            snapshot: .init(identity: base.identity, profile: elevated), plainText: base.plainText)
        let imported = try NotebookEmbeddedContent(documentID: base.identity.conversationID,
            instanceID: base.identity.messageID, appID: base.identity.appID, title: "Imported",
            fallbackSummary: base.plainText, payload: Data(try document.encodedJSON().utf8))
        XCTAssertThrowsError(try NotebookInlineMiniApps.validatedDocument(imported)) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .unapprovedProfile)
        }
    }

    func testSummaryIsBoundedWhileOriginalPlainTextAndStateRemainComplete() throws {
        let plain = String(repeating: "🙂עברית\n", count: 1200)
        let value = try NotebookInlineMiniApps.makeContent(documentID: UUID(), title: "Study",
                                                          source: "Study", plainText: plain)
        XCTAssertLessThanOrEqual(value.reference.fallbackSummary.utf8.count, 4096)
        XCTAssertTrue(value.reference.fallbackSummary.hasSuffix("…"))
        XCTAssertEqual(try NotebookInlineMiniApps.validatedDocument(value).plainText, plain)
    }

    func testNativeStagingErrorRemainsUntilSuccessfulStageOrAuthoritativeReplacement() throws {
        let initial = try form()
        var held = true
        var staged: Data?
        var reported = 0
        let session = try NotebookInlineMiniAppSession(content: initial, changed: { bytes, _ in
            if held { throw FixtureError.heldWrite }
            staged = bytes
        }, handler: nil, onStagingError: { _ in reported += 1 })
        var next = session.document
        next.snapshot.values["name"] = .string("ישראל")
        session.receive(next)
        XCTAssertNotNil(session.stagingError)
        XCTAssertNil(staged)
        XCTAssertEqual(reported, 1)
        held = false
        session.receive(next)
        XCTAssertNil(session.stagingError)
        let encoded = try XCTUnwrap(staged)
        XCTAssertEqual(try HanlinRichDocument.decodeJSON(String(decoding: encoded, as: UTF8.self))
            .snapshot.values["name"], .string("ישראל"))
        session.revoke()
        session.receive(next)
        XCTAssertEqual(session.stagingError as? NotebookInlineMiniAppError, .revoked)
        XCTAssertThrowsError(try session.replaceDocument(initial.payload)) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
        }
    }

    func testSynchronousNativeReplacementCannotBeOverwrittenByRetiredEmission() async throws {
        let initial = try form()
        let original = try NotebookInlineMiniApps.validatedDocument(initial)
        var replacement = original
        replacement.snapshot.values["name"] = .string("Authoritative Undo")
        let replacementPayload = Data(try replacement.encodedJSON().utf8)
        weak var session: NotebookInlineMiniAppSession?
        var reported: [NotebookInlineMiniAppError] = []
        let active = try NotebookInlineMiniAppSession(content: initial, changed: { _, _ in
            try session?.replaceDocument(replacementPayload)
        }, handler: nil, onStagingError: {
            if let error = $0 as? NotebookInlineMiniAppError { reported.append(error) }
        })
        session = active
        var retiredEmission = original
        retiredEmission.snapshot.values["name"] = .string("Retired native input")
        active.receive(retiredEmission)
        XCTAssertEqual(active.document.snapshot.values["name"], .string("Authoritative Undo"))
        XCTAssertNil(active.stagingError, "A retired emission may not poison the new authoritative generation")
        XCTAssertEqual(reported, [.revoked])
        try await active.commitPendingChanges()
        XCTAssertEqual(active.document.snapshot.values["name"], .string("Authoritative Undo"))
    }

    func testSynchronousNativeRevocationCannotPublishTheRetiredDocument() async throws {
        let initial = try form()
        weak var session: NotebookInlineMiniAppSession?
        let active = try NotebookInlineMiniAppSession(content: initial, changed: { _, _ in
            session?.revoke()
        }, handler: nil)
        session = active
        let original = active.document
        var retiredEmission = original
        retiredEmission.snapshot.values["name"] = .string("Closed native input")
        active.receive(retiredEmission)
        XCTAssertTrue(active.isRevoked)
        XCTAssertEqual(active.document, original)
        do {
            try await active.commitPendingChanges()
            XCTFail("A synchronous native close cannot become a successful input commit")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .revoked)
        }
    }

    func testDefaultActionsAreDeniedAndSuspendedExplicitActionIsFencedOnRevoke() async throws {
        let content = try form()
        let original = try NotebookInlineMiniApps.validatedDocument(content)
        let part = try XCTUnwrap(original.parts.first { if case .openUI = $0.payload { return true }; return false })
        let action = PresentationAction(identity: original.identity, partID: part.id, name: "submit", parameters: [:])
        let denied = try NotebookInlineMiniAppSession(content: content, changed: { _, _ in }, handler: nil)
        do {
            _ = try await denied.perform(action)
            XCTFail("Absent explicit instance handler must deny")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .actionNotAuthorized)
        }

        var resume: CheckedContinuation<PresentationValue, Never>?
        let granted = try NotebookInlineMiniAppSession(content: content, changed: { _, _ in }, handler: { identity, received in
            XCTAssertEqual(identity, original.identity)
            XCTAssertEqual(received.identity, identity)
            return await withCheckedContinuation { resume = $0 }
        })
        let pending = Task { @MainActor in try await granted.perform(action) }
        let deadline = ContinuousClock().now.advanced(by: .seconds(2))
        while resume == nil, ContinuousClock().now < deadline { await Task.yield() }
        let continuation = try XCTUnwrap(resume)
        granted.revoke()
        continuation.resume(returning: .null)
        do {
            _ = try await pending.value
            XCTFail("An old suspended action cannot complete into a revoked instance")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .revoked)
        }
    }

    func testPublicFactoryCreatesOriginalPresentationsAndFencesOnlyTheRevokedInstance() async throws {
        let first = try form()
        let second = try NotebookInlineMiniApps.duplicate(first,
            documentID: first.reference.documentID)
        var staged = 0
        let factory = NotebookInlineMiniApps.factory()
        let firstPresentation = try factory(first) { _, _ in staged += 1 }
        let secondPresentation = try factory(second) { _, _ in staged += 1 }
        XCTAssertTrue(firstPresentation !== secondPresentation)
        XCTAssertFalse(firstPresentation.hasPendingChanges())
        XCTAssertFalse(secondPresentation.hasPendingChanges())
        XCTAssertEqual(staged, 0, "Constructing a renderer is not a native edit or a save")

        XCTAssertThrowsError(try firstPresentation.replaceDocument(second.payload)) {
            XCTAssertEqual($0 as? HanlinRichDocument.ValidationError, .identityMismatch)
        }
        firstPresentation.revoke()
        XCTAssertThrowsError(try firstPresentation.replaceDocument(first.payload)) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
        }
        do {
            try await firstPresentation.commitPendingChanges()
            XCTFail("The public presentation must retain the original revocation barrier")
        } catch {
            XCTAssertEqual(error as? NotebookInlineMiniAppError, .revoked)
        }
        try secondPresentation.replaceDocument(second.payload)
        try await secondPresentation.commitPendingChanges()
        XCTAssertEqual(staged, 0, "An unmounted input frontier cannot synthesize a native change")
        secondPresentation.revoke()
    }
    func testAuthoringBindingStagesOriginalContentAndRetiresAcrossUndoAndRedo() throws {
        let initial = try form()
        var staged: [Data] = []
        let session = try NotebookInlineMiniAppSession(content: initial,
            changed: { bytes, _ in staged.append(bytes) }, handler: nil)
        let original = session.document
        let authoring = session.authoringBinding()
        let next = try HanlinRichDocumentAuthoring.appending(.text,
            input: .init(content: "תוספת עריכה"), to: original)
        try authoring.validate()
        try authoring.apply(next)
        XCTAssertEqual(staged.count, 1)
        XCTAssertEqual(session.document.source.utf8.map { $0 }, next.source.utf8.map { $0 })
        XCTAssertEqual(session.document.identity, original.identity)
        let redo = try XCTUnwrap(staged.first)

        try session.replaceDocument(initial.payload)
        XCTAssertThrowsError(try authoring.validate()) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
        }
        authoring.document.wrappedValue = next
        XCTAssertEqual(staged.count, 1, "A retained pre-Undo binding must not stage an old edit")
        XCTAssertEqual(session.document, original)
        XCTAssertNil(session.stagingError)

        let afterUndo = session.authoringBinding()
        try afterUndo.validate()
        try session.replaceDocument(redo)
        XCTAssertThrowsError(try afterUndo.validate()) {
            XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
        }
        afterUndo.document.wrappedValue = original
        XCTAssertEqual(staged.count, 1, "A retained pre-Redo binding must not undo the authoritative replacement")
        XCTAssertEqual(session.document, next)
        XCTAssertNil(session.stagingError)
        try session.authoringBinding().validate()
    }

    func testAuthoringBindingRetiresDuringSynchronousSameValueReplacementOrClose() throws {
        for close in [false, true] {
            let initial = try form()
            weak var captured: NotebookInlineMiniAppSession?
            var staged = 0
            let session = try NotebookInlineMiniAppSession(content: initial, changed: { bytes, _ in
                staged += 1
                if close { captured?.revoke() }
                else { try captured?.replaceDocument(bytes) }
            }, handler: nil)
            captured = session
            let original = session.document
            let next = try HanlinRichDocumentAuthoring.appending(.text,
                input: .init(content: "Reentrant authoring"), to: original)
            let authoring = session.authoringBinding()
            XCTAssertThrowsError(try authoring.apply(next)) {
                XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
            }
            XCTAssertEqual(staged, 1)
            XCTAssertThrowsError(try authoring.validate()) {
                XCTAssertEqual($0 as? NotebookInlineMiniAppError, .revoked)
            }
            XCTAssertEqual(session.document, close ? original : next)
            XCTAssertNil(session.stagingError, "An old authoring callback must not poison a successor generation")
            authoring.document.wrappedValue = next
            XCTAssertEqual(staged, 1)
        }
    }

    func testAuthoringBindingKeepsNativeRejectionUntilTheExactRetryStages() async throws {
        for unchanged in [false, true] {
            let initial = try form()
            var held = true
            var staged: Data?
            let session = try NotebookInlineMiniAppSession(content: initial, changed: { bytes, _ in
                if held { throw FixtureError.heldWrite }
                staged = bytes
            }, handler: nil)
            let original = session.document
            let next = unchanged ? original : try HanlinRichDocumentAuthoring.appending(.text,
                input: .init(content: "Retained draft"), to: original)
            let authoring = session.authoringBinding()
            XCTAssertThrowsError(try authoring.apply(next)) {
                XCTAssertNotNil($0 as? FixtureError)
            }
            XCTAssertEqual(session.document, original)
            XCTAssertNil(staged)
            do {
                try await session.commitPendingChanges()
                XCTFail("Rejected native staging cannot become a successful save frontier")
            } catch {
                XCTAssertNotNil(error as? FixtureError)
            }
            held = false
            try authoring.apply(next)
            XCTAssertEqual(session.document, next)
            XCTAssertNil(session.stagingError)
            let encoded = String(decoding: try XCTUnwrap(staged), as: UTF8.self)
            XCTAssertEqual(try HanlinRichDocument.decodeJSON(encoded).identity, original.identity)
            try await session.commitPendingChanges()
        }
    }

}
