import XCTest
import Foundation
import HanlinMiniAppsBridge
@testable import NotebookHanlinMiniApps

final class NotebookMiniAppTests: XCTestCase, @unchecked Sendable {
    private func context(scope: String = "account/workspace/space",
                         revision: String = "native-v1", source: String = "שלום 🙂\nopaque data",
                         instance: UUID = UUID()) throws -> NotebookMiniAppDocumentContext {
        try .init(scopeID: scope, documentID: "logical-document",
                  projectionID: "native-block", revision: revision, instanceID: instance,
                  sourceAppID: "org.example.notebook", sourceDisplayName: "Notebook",
                  title: "מסמך", source: source,
                  selection: .init(location: 0, length: 4,
                                   text: String(source.prefix(4)), blockIDs: ["native-block"]))
    }

    private func fixture(operation: MiniAppOperation = .replaceSelection)
        throws -> (URL, MiniAppBridgeStore, NotebookMiniAppDocumentContext, MiniAppInvocation) {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let bridge = try MiniAppBridgeStore(containerURL: folder)
        let current = try context()
        let request = try current.invocation(appID: "original.hanlin.app", operation: operation)
        _ = try bridge.enqueue(request)
        return (folder, bridge, current, request)
    }

    func testOriginalTransportKeepsInstancesSeparateAndSelectionPrivate() throws {
        let a = try context(), b = try context()
        let first = try a.invocation(appID: "same.template")
        let second = try b.invocation(appID: "same.template")
        XCTAssertNil(first.source.documentText)
        XCTAssertEqual(first.inputs.first?.text, "שלום")
        XCTAssertEqual(first.appID, second.appID)
        XCTAssertNotEqual(first.source.metadata["notebook.instanceID"],
                          second.source.metadata["notebook.instanceID"])
        XCTAssertEqual(first.source.documentID, second.source.documentID)
        let full = try a.invocation(appID: "same.template", inputScope: .document)
        XCTAssertEqual(full.source.documentText, a.source)
        XCTAssertEqual(full.inputs.first?.text, a.source)
    }


    func testCanonicallyEquivalentIdentitiesCannotCrossResultFence() async throws {
        let nfc = "caf\u{00e9}", nfd = "cafe\u{0301}"
        XCTAssertEqual(nfc, nfd, "Swift canonical equality is too broad for opaque identity")
        XCTAssertFalse(nfc.utf8.elementsEqual(nfd.utf8))
        let instance = UUID()
        func make(scope: String = "caf\u{00e9}", document: String = "caf\u{00e9}", projection: String = "caf\u{00e9}",
                  revision: String = "caf\u{00e9}", sourceApp: String = "caf\u{00e9}") throws -> NotebookMiniAppDocumentContext {
            try .init(scopeID: scope, documentID: document, projectionID: projection,
                      revision: revision, instanceID: instance, sourceAppID: sourceApp,
                      sourceDisplayName: "Notebook", title: "Title", source: "שלום",
                      selection: .init(location: 0, length: 4, text: "שלום", blockIDs: [projection]))
        }
        let current = try make()
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: folder) }
        let bridge = try MiniAppBridgeStore(containerURL: folder)
        let request = try current.invocation(appID: "original.hanlin.app", operation: .replaceSelection)
        _ = try bridge.enqueue(request)
        try bridge.complete(.init(requestID: request.id, operation: .replaceSelection,
                                  items: [.init(kind: .text, text: "updated")]))
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        for changed in [try make(scope: nfd), try make(document: nfd), try make(projection: nfd),
                        try make(revision: nfd), try make(sourceApp: nfd)] {
            do {
                _ = try await consumer.commitResult(requestID: request.id, current: changed) { _, _ in
                    XCTFail("byte-different identity must be refused before the host mutation")
                    throw NotebookMiniAppError.unverifiedCommit
                }
                XCTFail("expected a context mismatch")
            } catch NotebookMiniAppError.wrongContext {}
        }
        for identity in [(nfd, nfc, nfc), (nfc, nfd, nfc), (nfc, nfc, nfd)] {
            do {
                _ = try await consumer.commitResult(requestID: request.id, current: current) { _, _ in
                    .init(requestID: request.id, scopeID: identity.0, documentID: identity.1,
                          projectionID: identity.2, revision: "next", disposition: .applied)
                }
                XCTFail("a normalized receipt must not acknowledge the original request")
            } catch NotebookMiniAppError.unverifiedCommit {}
        }
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
        XCTAssertThrowsError(try NotebookMiniAppDocumentContext(
            scopeID: nfc, documentID: nfc, projectionID: nfc, revision: nfc, instanceID: instance,
            sourceAppID: nfc, sourceDisplayName: "Notebook", title: "Title", source: "שלום",
            selection: .init(location: 0, length: 4, text: "שלום", blockIDs: [nfd])))
        _ = try await consumer.commitResult(requestID: request.id, current: current) { _, _ in
            .init(requestID: request.id, scopeID: nfc, documentID: nfc, projectionID: nfc,
                  revision: "next", disposition: .applied)
        }
        XCTAssertTrue(try bridge.pendingResults(sourceAppID: current.sourceAppID).isEmpty)
    }

    func testUTF16SurrogateSplitIsRejected() throws {
        XCTAssertThrowsError(try NotebookMiniAppDocumentContext(
            scopeID: "scope", documentID: "doc", projectionID: "block", revision: "v",
            instanceID: UUID(), sourceAppID: "app", sourceDisplayName: "App",
            title: "Title", source: "A🙂ב",
            selection: .init(location: 2, length: 1, text: "?", blockIDs: ["block"])))
    }

    func testCommitPreservesOriginalRichResultsAndAcknowledgesOnlyDurability() async throws {
        let (folder, bridge, current, request) = try fixture()
        defer { try? FileManager.default.removeItem(at: folder) }
        let file = try bridge.writeAttachment(Data([1, 2, 3, 4]), name: "image.png", typeIdentifier: "public.png")
        let result = MiniAppResult(requestID: request.id, operation: .replaceSelection,
                                   items: [.init(kind: .json, text: "{\"future\":{\"a\":1}}"), file],
                                   metadata: ["unknown": "preserved"])
        try bridge.complete(result)
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        let receipt = try await consumer.commitResult(requestID: request.id, current: current) { invocation, output in
            XCTAssertEqual(invocation, request)
            XCTAssertEqual(output, result)
            return .init(requestID: request.id, scopeID: current.scopeID,
                         documentID: current.documentID, projectionID: current.projectionID,
                         revision: "native-v2", disposition: .applied)
        }
        XCTAssertEqual(receipt.revision, "native-v2")
        XCTAssertTrue(try bridge.pendingResults(sourceAppID: current.sourceAppID).isEmpty)
        XCTAssertEqual(try Data(contentsOf: bridge.attachmentURL(id: try XCTUnwrap(file.attachmentID))),
                       Data([1, 2, 3, 4]))
    }

    func testLostHostAcknowledgementReusesOriginalRequestAndRetainsResult() async throws {
        let (folder, bridge, current, request) = try fixture()
        defer { try? FileManager.default.removeItem(at: folder) }
        try bridge.complete(.init(requestID: request.id, operation: .replaceSelection,
                                  items: [.init(kind: .text, text: "updated")]))
        let authority = TestAuthority(current: current)
        let first = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        do {
            _ = try await first.commitResult(requestID: request.id, current: current) { request, result in
                try await authority.commit(request, result, loseFirstAcknowledgement: true)
            }
            XCTFail("Expected lost acknowledgement")
        } catch TestFailure.lostAcknowledgement {}
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
        // A new adapter has no local journal. The original host recovers its own
        // atomic request-ID receipt, then the existing bridge is acknowledged.
        let reopened = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        let changed = try context(revision: "native-v3", source: "שלום 🙂\nlater changes", instance: current.instanceID)
        let receipt = try await reopened.recoverCommittedResult(requestID: request.id, current: changed) { request, result in
            await authority.recover(request)
        }
        if case .alreadyApplied = receipt.disposition {} else { XCTFail("Expected recovery") }
        let count = await authority.writes
        XCTAssertEqual(count, 1)
        XCTAssertTrue(try bridge.pendingResults(sourceAppID: current.sourceAppID).isEmpty)
    }

    func testUnknownRecoveryCannotAcknowledgeOrRetryAWrite() async throws {
        let (folder, bridge, current, request) = try fixture()
        defer { try? FileManager.default.removeItem(at: folder) }
        try bridge.complete(.init(requestID: request.id, operation: .replaceSelection))
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        do {
            _ = try await consumer.recoverCommittedResult(requestID: request.id, current: current) { _, _ in nil }
            XCTFail("No durable receipt")
        } catch NotebookMiniAppError.unverifiedCommit {}
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
    }

    func testAccountRevisionAndUnsavedDraftChangesRefuseBeforeCommit() async throws {
        let (folder, bridge, current, request) = try fixture()
        defer { try? FileManager.default.removeItem(at: folder) }
        try bridge.complete(.init(requestID: request.id, operation: .replaceSelection))
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        let candidates = [
            try context(scope: "another-account", instance: current.instanceID),
            try context(revision: "native-v2", instance: current.instanceID),
            try context(source: "שלום 🙂\nnew unsaved text", instance: current.instanceID),
            try context(instance: UUID()),
        ]
        for value in candidates {
            do {
                _ = try await consumer.commitResult(requestID: request.id, current: value) { _, _ in
                    XCTFail("Wrong context must not reach storage")
                    throw TestFailure.unexpectedCommit
                }
                XCTFail("Expected context refusal")
            } catch NotebookMiniAppError.wrongContext {}
        }
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
    }

    func testWrongReceiptDoesNotAcknowledge() async throws {
        let (folder, bridge, current, request) = try fixture()
        defer { try? FileManager.default.removeItem(at: folder) }
        try bridge.complete(.init(requestID: request.id, operation: .replaceSelection))
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        do {
            _ = try await consumer.commitResult(requestID: request.id, current: current) { _, _ in
                .init(requestID: UUID(), scopeID: current.scopeID,
                      documentID: current.documentID, projectionID: current.projectionID,
                      revision: "v2", disposition: .applied)
            }
            XCTFail("Wrong host receipt")
        } catch NotebookMiniAppError.unverifiedCommit {}
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
    }

    func testDisplayFailureRetainsThenDisplaysOriginalResult() async throws {
        let (folder, bridge, current, request) = try fixture(operation: .display)
        defer { try? FileManager.default.removeItem(at: folder) }
        let result = MiniAppResult(requestID: request.id, operation: .display,
                                   items: [.init(kind: .text, text: "תוצאה")])
        try bridge.complete(result)
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        do {
            try await consumer.presentResult(requestID: request.id, current: current) { _ in
                throw TestFailure.lostAcknowledgement
            }
            XCTFail("Presenter failed")
        } catch TestFailure.lostAcknowledgement {}
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
        try await consumer.presentResult(requestID: request.id, current: current) { output in
            XCTAssertEqual(output, result)
        }
        XCTAssertTrue(try bridge.pendingResults(sourceAppID: current.sourceAppID).isEmpty)
    }

    func testDisplayResultCannotEscalateToDocumentReplacement() async throws {
        let (folder, bridge, current, request) = try fixture(operation: .display)
        defer { try? FileManager.default.removeItem(at: folder) }
        try bridge.complete(.init(requestID: request.id, operation: .replaceDocument,
                                  items: [.init(kind: .text, text: "replacement")]))
        let consumer = try NotebookMiniAppConsumer(bridge: bridge, sourceAppID: current.sourceAppID)
        do {
            _ = try await consumer.commitResult(requestID: request.id, current: current) { _, _ in
                XCTFail("Operation must not escalate")
                throw TestFailure.unexpectedCommit
            }
            XCTFail("Expected operation refusal")
        } catch NotebookMiniAppError.unsupportedOperation {}
        XCTAssertEqual(try bridge.pendingResults(sourceAppID: current.sourceAppID).count, 1)
    }
}

private enum TestFailure: Error { case lostAcknowledgement, unexpectedCommit }

private actor TestAuthority {
    let current: NotebookMiniAppDocumentContext
    private var committed = Set<UUID>()
    private(set) var writes = 0
    init(current: NotebookMiniAppDocumentContext) { self.current = current }
    func recover(_ request: MiniAppInvocation) -> NotebookMiniAppCommitReceipt? {
        guard committed.contains(request.id) else { return nil }
        return .init(requestID: request.id, scopeID: current.scopeID,
                     documentID: current.documentID, projectionID: current.projectionID,
                     revision: "native-v2", disposition: .alreadyApplied)
    }
    func commit(_ request: MiniAppInvocation, _ result: MiniAppResult,
                loseFirstAcknowledgement: Bool) throws -> NotebookMiniAppCommitReceipt {
        let inserted = committed.insert(request.id).inserted
        if inserted { writes += 1 }
        if inserted && loseFirstAcknowledgement { throw TestFailure.lostAcknowledgement }
        return .init(requestID: request.id, scopeID: current.scopeID,
                     documentID: current.documentID, projectionID: current.projectionID,
                     revision: "native-v2", disposition: inserted ? .applied : .alreadyApplied)
    }
}
