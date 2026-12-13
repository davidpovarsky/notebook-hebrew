#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Native envelope/CAS/atomic-save coverage. Opaque fixtures do not qualify the
/// registered TextStudio provider, its payload decoder or its mounted runtime.
@MainActor
final class NotebookEmbeddedContentPayloadFormatTests: XCTestCase {
    private var nativeFixtures: [NativeFixture] = []

    override func tearDown() async throws {
        for fixture in nativeFixtures {
            fixture.harness.onTextChange = nil
            fixture.harness.editor.retireEmbeddedContent()
            if let held = fixture.held {
                held.endMove(to: nil)
                fixture.held = nil
            }
            for note in fixture.notes { note.close() }
            fixture.harness.window.close()
        }
        await NoteDocument.allWritten()
        // Preserve failed native fixtures for diagnosis; remove only our own
        // successful fixture directories after every native write has completed.
        if testRun?.totalFailureCount == 0 {
            for fixture in nativeFixtures {
                try FileManager.default.removeItem(at: fixture.harness.folder)
            }
        }
        nativeFixtures.removeAll()
    }

    private final class NativeFixture {
        let harness: EditorHarness
        var notes: [NoteDocument] = []
        var held: NoteDocument?

        init(harness: EditorHarness) { self.harness = harness }
    }

    private let bytes = Data(#"{"future":{"עברית":"é","decomposed":"e\u0301"},"opaque":[1,2,3]}"#.utf8)

    private func rich(_ documentID: UUID) throws -> NotebookEmbeddedContent {
        try .init(documentID: documentID, appID: "notebook", title: "Original",
                  fallbackSummary: "Rich document", payload: Data("{}".utf8))
    }

    private func studio(_ documentID: UUID) throws -> NotebookEmbeddedContent {
        try .init(documentID: documentID, appID: "nativeapp.textstudio", title: "Text Studio",
                  fallbackSummary: "טקסט מקורי", payload: bytes, payloadFormat: .textStudioState)
    }

    private func source(_ values: [NotebookEmbeddedContent], syntax: NoteSyntax = .markdown) throws -> String {
        let id = try XCTUnwrap(values.first?.reference.documentID)
        return "Before 👋\n\n"
            + (try values.map { try NotebookEmbeddedContentFormat.source($0, syntax: syntax) })
                .joined(separator: "\n\nUnrelated text\n\n")
            + "\n\nAfter\n\n" + NotebookEmbeddedContentFormat.documentMetadata(id, syntax: syntax) + "\n"
    }

    func testLegacyRichEnvelopeRetainsItsExactSerializedContract() throws {
        let content = try NotebookEmbeddedContent(
            documentID: XCTUnwrap(UUID(uuidString: "00000000-0000-0000-0000-000000000001")),
            instanceID: XCTUnwrap(UUID(uuidString: "00000000-0000-0000-0000-000000000002")),
            appID: "notebook", title: "Original", fallbackSummary: "Body", payload: Data("{}".utf8))
        let original = Data(#"{"formatVersion":1,"payload":"e30=","payloadFormat":"hanlin.rich-document","reference":{"appID":"notebook","documentID":"00000000-0000-0000-0000-000000000001","fallbackSummary":"Body","instanceID":"00000000-0000-0000-0000-000000000002","payloadDigest":"44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a","revision":0,"title":"Original"}}"#.utf8)
        XCTAssertEqual(try content.encodedEnvelope(), original)
        XCTAssertEqual(try NotebookEmbeddedContent.decodeEnvelope(original), content)
        XCTAssertEqual(content.payloadFormat, .hanlinRichDocument)
    }

    func testMixedOriginalFormatsRoundTripWithoutReencodingTheirPayloads() throws {
        let id = UUID(), first = try rich(id), second = try studio(id)
        for syntax in NoteSyntax.allCases {
            let text = try source([first, second], syntax: syntax)
            let scan = NotebookEmbeddedContentFormat.scan(text, syntax: syntax)
            XCTAssertTrue(scan.issues.isEmpty)
            XCTAssertEqual(scan.blocks.map(\.content), [first, second])
            XCTAssertEqual(scan.blocks[1].content.payload, bytes)
            XCTAssertEqual(scan.blocks[1].content.payloadFormat, .textStudioState)
            XCTAssertTrue(text.hasPrefix("Before 👋\n\n"))
            XCTAssertTrue(text.contains("Unrelated text"))
            for block in scan.blocks {
                XCTAssertEqual(Data((text as NSString).substring(with: block.range).utf8),
                               Data(try NotebookEmbeddedContentFormat.source(block.content, syntax: syntax).utf8))
            }
        }
    }

    func testCanonicalAppAndPayloadFormatCannotBeRelabelled() throws {
        XCTAssertThrowsError(try NotebookEmbeddedContent(
            documentID: UUID(), appID: "notebook", title: "Foreign",
            fallbackSummary: "", payload: bytes, payloadFormat: .textStudioState)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .unsupportedFormat)
        }
        XCTAssertThrowsError(try NotebookEmbeddedContent(
            documentID: UUID(), appID: "nativeapp.textstudio", title: "Wrong format",
            fallbackSummary: "", payload: bytes)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .unsupportedFormat)
        }

        let item = try studio(UUID())
        let envelope = try item.encodedEnvelope()
        for format in ["hanlin.rich-document", "nativeapp.textstudio.state.v2", "unknown.app.state"] {
            var object = try XCTUnwrap(JSONSerialization.jsonObject(with: envelope) as? [String: Any])
            object["payloadFormat"] = format
            let altered = try JSONSerialization.data(withJSONObject: object, options: [.sortedKeys])
            let text = try source([item]).replacingOccurrences(
                of: envelope.base64EncodedString(), with: altered.base64EncodedString())
            let scan = NotebookEmbeddedContentFormat.scan(text)
            XCTAssertTrue(scan.blocks.isEmpty)
            XCTAssertTrue(scan.issues.contains(.unsupportedFormat))
            XCTAssertTrue(text.contains("Text Studio"))
            XCTAssertTrue(text.contains(altered.base64EncodedString()))
        }
    }

    func testNativeCASReplayAndOriginalCommitPreserveTheChosenFormat() throws {
        let id = UUID(), first = try rich(id), second = try studio(id), operation = UUID()
        let original = try source([first, second])
        let replacement = Data(#"{"future":{"bytes":"unchanged"},"opaque":[9,8,7]}"#.utf8)
        let changed = try NotebookEmbeddedContentFormat.replacing(
            in: original, expected: second.reference, payload: replacement,
            fallbackSummary: "Updated", operationID: operation)
        let replay = try NotebookEmbeddedContentFormat.replacing(
            in: changed.text, expected: second.reference, payload: replacement,
            fallbackSummary: "Updated", operationID: operation)
        let scan = NotebookEmbeddedContentFormat.scan(changed.text)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.blocks[0].content, first)
        XCTAssertEqual(scan.blocks[1].content.payloadFormat, .textStudioState)
        XCTAssertEqual(scan.blocks[1].content.payload, replacement)
        XCTAssertEqual(scan.blocks[1].content.parentDigest, second.reference.payloadDigest)
        XCTAssertEqual(scan.blocks[1].content.reference.revision, second.reference.revision + 1)
        XCTAssertEqual(Data(replay.text.utf8), Data(changed.text.utf8))
        XCTAssertEqual(replay.commit, changed.commit)
        XCTAssertEqual(changed.commit.operationID, operation)
        // Encode the actual native commit, including the entire original reference.
        let encoded = try JSONEncoder().encode(changed.commit)
        XCTAssertEqual(try JSONDecoder().decode(NotebookEmbeddedContentCommit.self, from: encoded),
                       changed.commit)
        XCTAssertThrowsError(try NotebookEmbeddedContentFormat.replacing(
            in: changed.text, expected: second.reference, payload: bytes,
            fallbackSummary: "Different", operationID: operation)) {
            XCTAssertEqual($0 as? NotebookEmbeddedContentError, .operationMismatch)
        }
    }

    func testNativeDuplicatePreservesBothFormatsAndCreatesIndependentIdentities() throws {
        let id = UUID(), copyID = UUID(), first = try rich(id), second = try studio(id)
        let operation = UUID()
        let changed = try NotebookEmbeddedContentFormat.replacing(
            in: source([first, second]), expected: second.reference, payload: bytes,
            fallbackSummary: "Changed summary", operationID: operation)
        var admittedFormats: [NotebookEmbeddedContentPayloadFormat] = []
        let copied = try NotebookEmbeddedContentFormat.duplicating(changed.text, documentID: copyID) {
            original, newDocumentID, newInstanceID in
            admittedFormats.append(original.payloadFormat)
            XCTAssertEqual(newDocumentID, copyID)
            XCTAssertNotEqual(newInstanceID, original.reference.instanceID)
            // These opaque native-format fixtures have no inner native identities.
            // Real app payload reidentification remains the original owner's job.
            return original.payload
        }
        let scan = NotebookEmbeddedContentFormat.scan(copied)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.documentID, copyID)
        XCTAssertEqual(admittedFormats, [.hanlinRichDocument, .textStudioState])
        XCTAssertEqual(scan.blocks.map(\.content.payloadFormat), admittedFormats)
        XCTAssertEqual(scan.blocks.map(\.content.payload), [first.payload, bytes])
        XCTAssertEqual(Set(scan.blocks.map(\.content.reference.instanceID)).count, 2)
        for block in scan.blocks {
            XCTAssertEqual(block.content.reference.documentID, copyID)
            XCTAssertEqual(block.content.reference.revision, 0)
            XCTAssertNil(block.content.operationID)
            XCTAssertNil(block.content.parentDigest)
        }
        XCTAssertTrue(copied.hasPrefix("Before 👋\n\n"))
        XCTAssertTrue(copied.contains("Unrelated text"))
    }

    func testHeldOriginalAtomicSaveAndReopenRetainMixedFormats() async throws {
        let id = UUID(), first = try rich(id), second = try studio(id)
        let original = try source([first, second])
        let fixture = NativeFixture(harness: EditorHarness(original))
        nativeFixtures.append(fixture)
        let harness = fixture.harness
        let url = harness.folder.appendingPathComponent("MixedFormats.md")
        try original.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        fixture.notes.append(note)
        try harness.editor.configureEmbeddedContent(
            document: note, allowedAppIDs: ["notebook", "nativeapp.textstudio"]) { _, _ in
            throw NotebookEmbeddedContentError.rendererUnavailable
        }
        let changed = try NotebookEmbeddedContentFormat.replacing(
            in: original, expected: second.reference, payload: Data(#"{"opaque":["saved","שלום"]}"#.utf8),
            fallbackSummary: "Saved", operationID: UUID())
        fixture.held = note
        note.beginMove()
        XCTAssertTrue(harness.editor.restore(text: changed.text, actionName: "Native payload format"))
        do {
            try await note.persistEmbeddedContent([changed.commit], from: harness.editor,
                                                  generation: harness.editor.loadCount)
            XCTFail("A held native save must not report durability")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        XCTAssertEqual(Data(try String(contentsOf: url, encoding: .utf8).utf8), Data(original.utf8))
        note.endMove(to: nil)
        fixture.held = nil
        note.saveNow()
        await note.saved()
        try await note.persistEmbeddedContent([changed.commit], from: harness.editor,
                                              generation: harness.editor.loadCount)
        try await harness.editor.closeEmbeddedContent()
        note.close()
        let reopened = NoteDocument(url: url)
        fixture.notes.append(reopened)
        XCTAssertEqual(Data(reopened.text.utf8), Data(changed.text.utf8))
        let scan = NotebookEmbeddedContentFormat.scan(reopened.text)
        XCTAssertTrue(scan.issues.isEmpty)
        XCTAssertEqual(scan.blocks[0].content, first)
        XCTAssertEqual(scan.blocks[1].content.payloadFormat, .textStudioState)
        XCTAssertEqual(scan.blocks[1].content.reference, changed.commit.reference)
    }
}

#endif
