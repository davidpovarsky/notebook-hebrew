import AppKit
import XCTest
import SwiftUI
@testable import NotebookKit

/// Native adapter tests; opaque fixtures do not qualify the original Hanlin renderer/runtime.
@MainActor
final class NotebookEmbeddedContentTests: XCTestCase {
    private let payload = Data(#"{"schemaVersion":1,"future":{"עברית":"é","bytes":"e\u0301"},"state":{"count":1}}"#.utf8)

    private func content(_ id: UUID, instance: UUID = UUID(), summary: String = "ספירה 1") throws -> NotebookEmbeddedContent {
        try .init(documentID: id, instanceID: instance, appID: "notebook", title: "מחשבון",
                  fallbackSummary: summary, payload: payload)
    }

    private func source(_ values: [NotebookEmbeddedContent], syntax: NoteSyntax = .markdown) throws -> String {
        let id = try XCTUnwrap(values.first?.reference.documentID)
        return "לפני הפסקה 👋\n\n"
            + (try values.map { try NotebookEmbeddedContentFormat.source($0, syntax: syntax) })
                .joined(separator: "\n\nBetween paragraphs\n\n")
            + "\n\nAfter the last app\n\n"
            + NotebookEmbeddedContentFormat.documentMetadata(id, syntax: syntax) + "\n"
    }

    func testTwoIndependentInstancesPreserveUnknownOriginalBytesInBothSyntaxes() throws {
        let id = UUID()
        let first = try content(id), second = try content(id, summary: "Independent")
        for syntax in NoteSyntax.allCases {
            let text = try source([first, second], syntax: syntax)
            let scan = NotebookEmbeddedContentFormat.scan(text, syntax: syntax)
            XCTAssertEqual(scan.documentID, id)
            XCTAssertTrue(scan.issues.isEmpty, "\(syntax): \(scan.issues)")
            XCTAssertEqual(scan.blocks.map(\.content), [first, second])
            XCTAssertNotEqual(first.reference.instanceID, second.reference.instanceID)
            XCTAssertEqual(first.reference.appID, second.reference.appID)
            for block in scan.blocks {
                XCTAssertEqual(block.content.payload, payload)
                XCTAssertEqual(Data((text as NSString).substring(with: block.range).utf8),
                               Data(try NotebookEmbeddedContentFormat.source(block.content, syntax: syntax).utf8))
            }
            XCTAssertTrue(text.contains("לפני הפסקה 👋"))
            XCTAssertTrue(text.contains("Between paragraphs"))
            XCTAssertTrue(text.contains("After the last app"))
        }
    }

    func testForeignDuplicateAndAmbiguousIdentitiesFailClosed() throws {
        let id = UUID(), first = try content(UUID())
        let duplicate = NotebookEmbeddedContentFormat.scan(try source([first, first]))
        XCTAssertTrue(duplicate.blocks.isEmpty)
        XCTAssertTrue(duplicate.issues.contains(.duplicateInstance))
        let foreign = NotebookEmbeddedContentFormat.scan(try source([content(id), content(UUID())]))
        XCTAssertEqual(foreign.blocks.count, 1)
        XCTAssertTrue(foreign.issues.contains(.foreignDocument))
        let text = try source([first]) + NotebookEmbeddedContentFormat.documentMetadata(first.reference.documentID, syntax: .markdown)
        let ambiguous = NotebookEmbeddedContentFormat.scan(text)
        XCTAssertTrue(ambiguous.hasInvalidDocumentIdentity)
        XCTAssertNil(ambiguous.documentID)
        XCTAssertTrue(ambiguous.blocks.isEmpty)
    }

    func testLiteralCodeNeverExecutesMetadata() throws {
        let fence = "\u{60}\u{60}\u{60}"
        let text = fence + "text\n" + (try source([content(UUID())])) + "\n" + fence + "\n"
        let scan = NotebookEmbeddedContentFormat.scan(text)
        XCTAssertNil(scan.documentID)
        XCTAssertTrue(scan.blocks.isEmpty)
        XCTAssertTrue(scan.metadataLines.isEmpty)
    }

    func testFinitePayloadAndInstanceLimits() throws {
        XCTAssertThrowsError(try NotebookEmbeddedContent(documentID: UUID(), appID: "notebook",
            title: "Large", fallbackSummary: "", payload: Data(repeating: 65, count: NotebookEmbeddedContent.maximumPayloadBytes + 1))) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .payloadTooLarge)
        }
        let marker = "<!-- notebook-miniapp:v1 "
            + String(repeating: "A", count: NotebookEmbeddedContent.maximumEncodedBlockBytes + 1) + " -->"
        let large = NotebookEmbeddedContentFormat.scan(marker)
        XCTAssertTrue(large.blocks.isEmpty)
        XCTAssertTrue(large.issues.contains(.payloadTooLarge))
        let id = UUID()
        let many = try (0...NotebookEmbeddedContent.maximumInstances).map { _ in try content(id) }
        let scan = NotebookEmbeddedContentFormat.scan(try source(many))
        XCTAssertTrue(scan.blocks.isEmpty)
        XCTAssertTrue(scan.issues.contains(.tooManyInstances))
    }

    func testCASChangesOnlyItsOwnInstanceAndRejectsStaleRevision() throws {
        let id = UUID(), operation = UUID()
        let first = try content(id), second = try content(id)
        let before = try source([first, second])
        let next = Data(#"{"count":2,"unknown":["retained","עברית"]}"#.utf8)
        let changed = try NotebookEmbeddedContentFormat.replacing(in: before, expected: first.reference,
            payload: next, fallbackSummary: "ספירה 2", operationID: operation)
        let scan = NotebookEmbeddedContentFormat.scan(changed.text)
        XCTAssertEqual(scan.blocks[0].content.payload, next)
        XCTAssertEqual(scan.blocks[0].content.reference.revision, 1)
        XCTAssertEqual(scan.blocks[0].content.parentDigest, first.reference.payloadDigest)
        XCTAssertEqual(scan.blocks[1].content, second)
        XCTAssertTrue(changed.text.contains(try NotebookEmbeddedContentFormat.source(second, syntax: .markdown)))
        XCTAssertTrue(changed.text.hasPrefix("לפני הפסקה 👋\n\n"))
        XCTAssertTrue(changed.text.contains("Between paragraphs"))
        XCTAssertEqual(changed.commit.operationID, operation)
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.replacing(in: changed.text, expected: first.reference,
            payload: payload, fallbackSummary: "stale", operationID: UUID())) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .staleRevision)
        }
    }

    func testReplayIsIdempotentAndCannotChangeCommittedPayload() throws {
        let first = try content(UUID()), operation = UUID()
        let next = Data(#"{"count":2}"#.utf8)
        let changed = try NotebookEmbeddedContentFormat.replacing(in: source([first]), expected: first.reference,
            payload: next, fallbackSummary: "two", operationID: operation)
        let replay = try NotebookEmbeddedContentFormat.replacing(in: changed.text, expected: first.reference,
            payload: next, fallbackSummary: "two", operationID: operation)
        XCTAssertEqual(Data(replay.text.utf8), Data(changed.text.utf8))
        XCTAssertEqual(replay.commit, changed.commit)
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.replacing(in: changed.text, expected: first.reference,
            payload: payload, fallbackSummary: "two", operationID: operation)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .operationMismatch)
        }
    }

    func testUnknownEnvelopeKeepsReadableFallbackAndOpaqueBytes() throws {
        let first = try content(UUID()), encoded = try first.encodedEnvelope()
        var object = try XCTUnwrap(JSONSerialization.jsonObject(with: encoded) as? [String: Any])
        object["futureNativeEnvelope"] = ["preserve": "exact"]
        let future = try JSONSerialization.data(withJSONObject: object, options: [.sortedKeys]).base64EncodedString()
        let unsupported = try source([first]).replacingOccurrences(of: encoded.base64EncodedString(), with: future)
        XCTAssertTrue(NotebookEmbeddedContentFormat.scan(unsupported).blocks.isEmpty)
        XCTAssertTrue(unsupported.contains("מחשבון"))
        XCTAssertTrue(unsupported.contains(future))
        let malformed = try source([first]).replacingOccurrences(
            of: first.reference.documentID.uuidString.lowercased(), with: "not-a-document-id")
        XCTAssertTrue(NotebookEmbeddedContentFormat.scan(malformed).hasInvalidDocumentIdentity)
        XCTAssertTrue(NotebookEmbeddedContentFormat.scan(malformed).blocks.isEmpty)
    }

    func testUnicodeEquivalenceDoesNotWeakenByteIdentityCAS() throws {
        let id = UUID(), instance = UUID()
        let decomposed = try NotebookEmbeddedContent(documentID: id, instanceID: instance, appID: "notebook",
            title: "Title", fallbackSummary: "e\u{301}", payload: payload)
        let composed = try NotebookEmbeddedContent(documentID: id, instanceID: instance, appID: "notebook",
            title: "Title", fallbackSummary: "\u{e9}", payload: payload)
        XCTAssertNotEqual(decomposed.reference, composed.reference)
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.replacing(in: source([decomposed]), expected: composed.reference,
            payload: Data("{}".utf8), fallbackSummary: "changed", operationID: UUID()))
    }

    func testOriginalTextKitPositionsBothObjectsAndRetainsExactSource() throws {
        let id = UUID(), text = try source([content(id), content(id)])
        let h = EditorHarness(text)
        XCTAssertEqual(h.editor.embeddedContentScan.blocks.count, 2)
        var bottom: CGFloat = 0
        for block in h.editor.embeddedContentScan.blocks {
            let object = try XCTUnwrap(h.editor.layoutManager.object(at: block.range.location))
            guard case .interactive(let reference) = object.kind else { return XCTFail("Missing native object") }
            XCTAssertEqual(reference, block.content.reference)
            XCTAssertEqual(object.range(at: block.range.location), block.range)
            let rect = try XCTUnwrap(h.editor.layoutManager.blockObjectRect(at: block.range.location, origin: h.editor.textOrigin))
            XCTAssertGreaterThan(rect.width, 0)
            XCTAssertGreaterThan(rect.height, 0)
            XCTAssertGreaterThan(rect.minY, bottom)
            bottom = rect.maxY
        }
        XCTAssertEqual(Data(h.text.utf8), Data(text.utf8))
    }

    func testAtomicNativePersistenceAndReopenKeepIndependentSnapshots() async throws {
        let id = UUID(), first = try content(id), second = try content(id)
        let original = try source([first, second]), h = EditorHarness(original)
        let url = h.folder.appendingPathComponent("Embedded.md")
        try original.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { note.close() }
        try h.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, _ in
            throw NotebookEmbeddedContentError.rendererUnavailable
        }
        let changed = try NotebookEmbeddedContentFormat.replacing(in: original, expected: first.reference,
            payload: Data(#"{"count":9}"#.utf8), fallbackSummary: "nine", operationID: UUID())
        XCTAssertTrue(h.editor.restore(text: changed.text, actionName: "Adapter test"))
        h.editor.updateEmbeddedContentViews()
        try await note.persistEmbeddedContent([changed.commit], from: h.editor, generation: h.editor.loadCount)
        XCTAssertEqual(Data(try String(contentsOf: url, encoding: .utf8).utf8), Data(changed.text.utf8))
        try await h.editor.closeEmbeddedContent()
        note.close()
        let reopened = NoteDocument(url: url)
        defer { reopened.close() }
        let scan = NotebookEmbeddedContentFormat.scan(reopened.text)
        XCTAssertEqual(scan.blocks[0].content.payload, Data(#"{"count":9}"#.utf8))
        XCTAssertEqual(scan.blocks[1].content, second)
        XCTAssertEqual(scan.documentID, id)
    }

    func testHeldNativeSaveCannotPublishDurableReceipt() async throws {
        let initial = try content(UUID()), text = try source([initial]), h = EditorHarness(text)
        let url = h.folder.appendingPathComponent("Held.md")
        try text.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { note.close() }
        try h.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, _ in
            throw NotebookEmbeddedContentError.rendererUnavailable
        }
        note.beginMove()
        let changed = try NotebookEmbeddedContentFormat.replacing(in: text, expected: initial.reference,
            payload: Data(#"{"count":5}"#.utf8), fallbackSummary: "five", operationID: UUID())
        XCTAssertTrue(h.editor.restore(text: changed.text, actionName: "Held adapter test"))
        do {
            try await note.persistEmbeddedContent([changed.commit], from: h.editor, generation: h.editor.loadCount)
            XCTFail("A held note is not durable")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        XCTAssertEqual(try String(contentsOf: url, encoding: .utf8), text)
        note.endMove(to: nil)
        note.saveNow()
        await note.saved()
        h.editor.retireEmbeddedContent()
    }

    func testOldRendererCallbackIsRevokedAfterAuthoritativeUndoAndDocumentSwitch() throws {
        let initial = try content(UUID()), text = try source([initial]), h = EditorHarness(text)
        let url = h.folder.appendingPathComponent("Callback.md")
        try text.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { note.close() }
        var callbacks: [NotebookEmbeddedContentChangeHandler] = []
        try h.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, changed in
            callbacks.append(changed)
            return NotebookEmbeddedContentPresentation(view: AnyView(EmptyView()),
                commitPendingChanges: {}, replaceDocument: { _ in }, revoke: {})
        }
        let session = try XCTUnwrap(h.editor.embeddedContentBinding?.mounts[initial.reference.instanceID]?.session)
        try h.editor.activateEmbeddedContent(session)
        let old = try XCTUnwrap(callbacks.first)
        try old(Data(#"{"count":2}"#.utf8), "two")
        XCTAssertTrue(h.editor.restore(text: text, actionName: "Authoritative undo"))
        h.editor.updateEmbeddedContentViews()
        XCTAssertThrowsError(try old(Data(#"{"count":99}"#.utf8), "stale undo")) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
        XCTAssertEqual(h.editor.text, text)
        let latest = try XCTUnwrap(callbacks.last)
        h.editor.load(text: "Another note", folder: h.folder, title: "Other", meta: "")
        XCTAssertThrowsError(try latest(Data("{}".utf8), "cross document")) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
        XCTAssertEqual(h.editor.text, "Another note")
    }

    func testSynchronousFactoryReentryRevokesReturnedPresentation() throws {
        let initial = try content(UUID()), text = try source([initial]), h = EditorHarness(text)
        let url = h.folder.appendingPathComponent("Reentry.md")
        try text.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { note.close() }
        var returnedPresentationWasRevoked = false
        try h.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, _ in
            h.editor.load(text: "Replacement note", folder: h.folder, title: "Replacement", meta: "")
            return NotebookEmbeddedContentPresentation(view: AnyView(EmptyView()),
                commitPendingChanges: {}, replaceDocument: { _ in },
                revoke: { returnedPresentationWasRevoked = true })
        }
        let session = try XCTUnwrap(h.editor.embeddedContentBinding?.mounts[initial.reference.instanceID]?.session)
        XCTAssertThrowsError(try h.editor.activateEmbeddedContent(session)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .closed)
        }
        XCTAssertTrue(returnedPresentationWasRevoked)
        XCTAssertNil(session.presentation)
        XCTAssertFalse(session.active)
        XCTAssertNil(h.editor.embeddedContentBinding)
        XCTAssertEqual(h.editor.text, "Replacement note")
    }

    func testFirstInsertionPreservesFrontmatterAndAllocatesIdentityOnlyOnce() throws {
        let original = "---\ntitle: original\n---\n\nBody\n", h = EditorHarness(original)
        let url = h.folder.appendingPathComponent("Insert.md")
        try original.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { note.close() }
        try h.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, _ in
            throw NotebookEmbeddedContentError.rendererUnavailable
        }
        h.caret(1)
        let id = UUID()
        _ = try h.editor.insertEmbeddedContent(content(id))
        XCTAssertTrue(h.editor.text.hasPrefix("---\ntitle: original\n---\n"))
        XCTAssertEqual(h.editor.embeddedDocumentID, id)
        XCTAssertEqual(h.editor.embeddedContentScan.blocks.count, 1)
        h.caret(h.editor.storage.length)
        _ = try h.editor.insertEmbeddedContent(content(id))
        XCTAssertEqual(h.editor.embeddedContentScan.blocks.count, 2)
        XCTAssertEqual(h.editor.embeddedDocumentID, id)
        XCTAssertFalse(h.editor.embeddedContentScan.hasInvalidDocumentIdentity)
        h.editor.retireEmbeddedContent()
    }
}
