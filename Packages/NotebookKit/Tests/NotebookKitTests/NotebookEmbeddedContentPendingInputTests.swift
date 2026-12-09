import SwiftUI
import XCTest
@testable import NotebookKit

/// The native host must distinguish a completed snapshot from newer input still
/// owned by the original renderer. This fixture tests that host contract.
@MainActor
final class NotebookEmbeddedContentPendingInputTests: XCTestCase {
    func testInputAfterAcknowledgedFrontierPreventsCloseUntilItsOwnSave() async throws {
        let content = try NotebookEmbeddedContent(documentID: UUID(), appID: "notebook",
            title: "Pending input", fallbackSummary: "one", payload: Data(#"{"value":1}"#.utf8))
        let text = "Before\n\n" + (try NotebookEmbeddedContentFormat.source(content, syntax: .markdown))
            + "\n\nAfter\n\n" + NotebookEmbeddedContentFormat.documentMetadata(content.reference.documentID, syntax: .markdown) + "\n"
        let harness = EditorHarness(text)
        let url = harness.folder.appendingPathComponent("Pending.md")
        try text.write(to: url, atomically: true, encoding: .utf8)
        let note = NoteDocument(url: url)
        defer { harness.editor.retireEmbeddedContent(); note.close() }
        var pending = false
        var drains = 0
        var revoked = 0
        try harness.editor.configureEmbeddedContent(document: note, allowedAppIDs: ["notebook"]) { _, changed in
            NotebookEmbeddedContentPresentation(
                view: AnyView(EmptyView()),
                commitPendingChanges: {
                    drains += 1
                    // The first frontier has emitted value2, while a newer field
                    // value3 remains in the renderer until the next frontier.
                    try changed(Data((drains == 1 ? #"{"value":2}"# : #"{"value":3}"#).utf8), drains == 1 ? "two" : "three")
                    pending = drains == 1
                },
                replaceDocument: { _ in },
                revoke: { revoked += 1 },
                hasPendingChanges: { pending })
        }
        let session = try XCTUnwrap(harness.editor.embeddedContentBinding?.mounts[content.reference.instanceID]?.session)
        try harness.editor.activateEmbeddedContent(session)
        do {
            try await harness.editor.closeEmbeddedContent()
            XCTFail("A durable older snapshot must not discard newer renderer input")
        } catch {
            XCTAssertEqual(error as? NotebookEmbeddedContentError, .notDurable)
        }
        XCTAssertTrue(session.active)
        XCTAssertEqual(revoked, 0)
        XCTAssertTrue(harness.editor.hasPendingEmbeddedContentInput)
        XCTAssertTrue(note.hasPendingEmbeddedInput?() == true)
        XCTAssertNotNil(harness.editor.embeddedContentBinding?.staged[content.reference.instanceID])
        let first = NotebookEmbeddedContentFormat.scan(try String(contentsOf: url, encoding: .utf8))
        XCTAssertEqual(first.blocks.first?.content.payload, Data(#"{"value":2}"#.utf8))

        try await harness.editor.closeEmbeddedContent()
        XCTAssertEqual(drains, 2)
        XCTAssertEqual(revoked, 1)
        XCTAssertNil(harness.editor.embeddedContentBinding)
        XCTAssertFalse(note.hasPendingEmbeddedInput?() ?? true)
        let saved = NotebookEmbeddedContentFormat.scan(try String(contentsOf: url, encoding: .utf8))
        XCTAssertEqual(saved.blocks.first?.content.payload, Data(#"{"value":3}"#.utf8))
        XCTAssertEqual(saved.documentID, content.reference.documentID)
    }
}
