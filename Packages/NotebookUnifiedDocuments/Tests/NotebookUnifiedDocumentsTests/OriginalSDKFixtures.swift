import Foundation
import NotebookKit
import PinkhaAnyEngine
import PinkhaAnyHost
@testable import UnifiedDocumentsSDK
@testable import NotebookUnifiedDocuments

/// Deterministic value fixtures for the consumer boundary. They do not implement or
/// claim native durability, ACL, signing, peer convergence or a replacement runtime.
@MainActor
final class OriginalSDKFixtures {
    let scope: UnifiedDocumentScope
    let reference: UnifiedDocumentReference
    let generation = UUID(uuidString: "1fffeeee-2222-4444-8888-000000000001")!
    let capabilities: UnifiedDocumentCapabilities
    var snapshots: [String: UnifiedDocumentSnapshot] = [:]
    var readable: UnifiedDocumentSnapshot!
    var applyResult: UnifiedEditResult?
    var reconcileResult: UnifiedEditResult?
    var createResult: UnifiedCreationResult?
    var resultForEdit: ((UnifiedTextEdit) throws -> UnifiedEditResult)?
    var retained: [UnifiedQueuedTextEdit] = []
    var recoveredCalls: [(UUID, UnifiedDocumentReference)] = []
    var applyFailure: (any Error)?
    var readFailure: (any Error)?
    var registryFailures = 0
    var readCalls = 0
    var projectCalls = 0
    var applyCalls: [UnifiedTextEdit] = []
    var reconcileCalls: [UnifiedTextEdit] = []
    var creationCalls: [UnifiedDocumentCreationIntent] = []
    var registrationCalls: [UnifiedDocumentReference] = []
    var prepareProjections: [UnifiedEditorProjection] = []
    var registry: [UUID: UnifiedDocumentReference] = [:]

    init() throws {
        scope = try .init(accountID: "account", workspaceID: "workspace", spaceID: "space")
        reference = try .init(scope: scope,
            logicalID: UUID(uuidString: "2fffeeee-2222-4444-8888-000000000002")!,
            nativeObjectID: "object-original")
        capabilities = .init(contractVersion: UnifiedDocumentsContract.version,
            operations: [.read, .create, .editText, .opaquePreservation, .uncertainWriteReconciliation, .durableOfflineQueue],
            editableTextBlockKinds: ["paragraph", "heading"],
            maximumAssetBytes: 4 * 1024 * 1024, contentIsServerReadable: true,
            preservedFormats: ["native-blocks", "markdown", "asciidoc-source"], limitations: [])
        registry[reference.logicalID] = reference
        readable = try snapshot(version: "version-1", text: "בראשית e\u{0301}", unknown: true)
    }

    func snapshot(version: String, text: String, title: String = "שלום",
                  reference: UnifiedDocumentReference? = nil, blockID: String = "paragraph",
                  unknown: Bool = false, unknownOnly: Bool = false) throws -> UnifiedDocumentSnapshot {
        let reference = reference ?? self.reference
        var rows: [AnyJSON] = []
        if !unknownOnly {
            rows.append(Self.block(blockID, type: "paragraph", text: text, position: "a", version: version))
        }
        if unknown || unknownOnly {
            rows.append(Self.block("future", type: "future-canvas", text: "opaque", position: "b",
                version: "untouched",
                extra: ["futurePayload": .object(["hanlin": .array([.string("original")]),
                    "integer": .integer(9_007_199_254_740_993),
                    "unicode": .string("א\u{05b8}")])]))
            rows.append(Self.block("hidden-child", type: "paragraph", text: "keep original",
                                   parent: "future", position: "a", version: "untouched"))
        }
        let query: AnyJSON = .object(["records": .array(rows), "total": .integer(Int64(rows.count)), "hasNext": .bool(false)])
        let object: AnyJSON = .object(["id": .string(reference.nativeObjectID), "spaceId": .string(scope.spaceID),
            "any": .object(["name": .string(title), "type": .string("page")]),
            "unknownMetadata": .object(["integer": .integer(9_007_199_254_740_993),
                "uncomposed": .string("e\u{0301}"), "attachment": .string("existing-pdf-id")])])
        let identity: AnyJSON = .object(["logicalId": .string(reference.logicalID.uuidString.lowercased()),
            "objectId": .string(reference.nativeObjectID)])
        let markdown = unknownOnly ? "[unsupported native content]" : text + (unknown ? "\n[opaque native block]" : "")
        let encoder = JSONEncoder()
        let result = UnifiedDocumentSnapshot(reference: reference, nativeVersion: version,
            engineStartedAt: "run-original", ownerGeneration: generation,
            native: try .init(spaceID: scope.spaceID, objectID: reference.nativeObjectID, title: title, response: query),
            nativeObject: object, markdown: markdown,
            responses: .init(identity: try encoder.encode(identity), object: try encoder.encode(object),
                blockQuery: try encoder.encode(query),
                markdown: try encoder.encode(AnyJSON.object(["content": .string(markdown), "version": .string(version)]))))
        if snapshots[version] == nil { snapshots[version] = result }
        return result
    }

    static func block(_ id: String, type: String, text: String, parent: String = "",
                      position: String, version: String, extra: [String: AnyJSON] = [:]) -> AnyJSON {
        var value: [String: AnyJSON] = ["id": .string(id), "type": .string(type), "text": .string(text),
            "nav": .object(["parentId": .string(parent), "pos": .string(position)]),
            "_ver": .object(["*": .string(version)]),
            "style": .object(["pinkhaWritingDirection": .string("rtl"), "unknownStyle": .string("retain")])]
        value.merge(extra) { _, new in new }
        return .object(value)
    }

    func opaqueState(_ snapshot: UnifiedDocumentSnapshot, blockID: String) -> Data {
        // Deliberately includes non-JSON bytes: the consumer must never decode,
        // normalize or serialize the owner's opaque archive.
        Data([0x00, 0xff, 0xc3]) + Data((snapshot.nativeVersion + ":" + blockID).utf8)
            + snapshot.responses.identity + snapshot.responses.object + snapshot.responses.blockQuery
    }

    func result(_ snapshot: UnifiedDocumentSnapshot, operationID: UUID,
                strength: UnifiedAcknowledgementStrength = .nativeReadbackVerified,
                document: UnifiedDocumentReference? = nil, observedVersion: String? = nil,
                includeSnapshot: Bool = true) -> UnifiedEditResult {
        .init(acknowledgement: .init(operationID: operationID, document: document ?? snapshot.reference,
            strength: strength, nativeVersionID: "signed-native-change",
            observedEditorVersion: observedVersion ?? snapshot.nativeVersion,
            nativeResponse: Data("authored-native-receipt-fixture".utf8)),
            currentSnapshot: includeSnapshot ? snapshot : nil)
    }

    func creation(_ snapshot: UnifiedDocumentSnapshot, operationID: UUID) -> UnifiedCreationResult {
        .init(acknowledgement: .init(operationID: operationID, document: snapshot.reference,
            strength: .historicalCreation, nativeVersionID: nil,
            observedEditorVersion: snapshot.nativeVersion,
            nativeResponse: snapshot.responses.identity), snapshot: snapshot)
    }

    func storage(selection: NotebookUnifiedProjectionSelection = .block("paragraph"),
                 syntax: NoteSyntax = .markdown, reconciliation: Bool = true) -> NotebookUnifiedEditorStorage {
        let recovery: ((UnifiedTextEdit) async throws -> NotebookUnifiedClient.SaveResult)? = reconciliation ? { edit in
            self.reconcileCalls.append(edit)
            guard let result = self.reconcileResult else { throw UnifiedDocumentFailure.unresolvedWrite(edit.operationID) }
            return (result.acknowledgement, result.currentSnapshot)
        } : nil
        let client = NotebookUnifiedClient(scope: scope,
            capabilities: { self.capabilities },
            read: { reference in
                self.readCalls += 1
                if let failure = self.readFailure { throw failure }
                guard reference == self.readable.reference else { throw UnifiedDocumentFailure.invalidReference }
                return self.readable
            },
            create: { intent in
                self.creationCalls.append(intent)
                guard let result = self.createResult else { throw UnifiedDocumentFailure.unresolvedWrite(intent.logicalID) }
                return result
            },
            project: { snapshot, blockID in
                self.projectCalls += 1
                guard let block = snapshot.editableTextBlocks.first(where: { $0.id == blockID }) else {
                    throw UnifiedDocumentFailure.readOnlyBlock(blockID)
                }
                return .init(document: snapshot.reference, projectionID: blockID, revision: snapshot.nativeVersion,
                    title: snapshot.title, source: block.text, syntax: "markdown",
                    opaqueState: self.opaqueState(snapshot, blockID: blockID))
            },
            prepare: { projection, source, operationID in
                self.prepareProjections.append(projection)
                guard let original = self.snapshots[projection.revision] else { throw UnifiedDocumentFailure.invalidReference }
                return .init(operationID: operationID, original: original, blockID: projection.projectionID, text: source)
            },
            apply: { edit in
                self.applyCalls.append(edit)
                if let resultForEdit = self.resultForEdit {
                    let value = try resultForEdit(edit)
                    return (value.acknowledgement, value.currentSnapshot)
                }
                if let failure = self.applyFailure { throw failure }
                guard let result = self.applyResult else { throw UnifiedDocumentFailure.unresolvedWrite(edit.operationID) }
                return (result.acknowledgement, result.currentSnapshot)
            },
            reconcile: recovery,
            retainedEdits: { reference in self.retained.filter { $0.document == reference } },
            recoverQueued: { operationID, reference in
                self.recoveredCalls.append((operationID, reference))
                guard let result = self.reconcileResult else { throw UnifiedDocumentFailure.unresolvedWrite(operationID) }
                return (result.acknowledgement, result.currentSnapshot)
            })
        return .init(client: client,
            resolveReference: { id in
                guard let value = self.registry[id] else { throw UnifiedDocumentFailure.invalidReference }
                return value
            },
            registerReference: { value in
                self.registrationCalls.append(value)
                if self.registryFailures > 0 { self.registryFailures -= 1; throw FixtureError.registryUnavailable }
                self.registry[value.logicalID] = value
            }, selection: selection, syntax: syntax)
    }

    func queued(operationID: UUID, state: AnyManagedDocumentOutboxState, text: String) -> UnifiedQueuedTextEdit {
        .init(operationID: operationID, document: reference, blockID: "paragraph", text: text,
              originalNativeVersion: readable.nativeVersion, originalResponses: readable.responses,
              state: state, attemptedNativeRequest: state == .captured ? nil : Data("original retained request".utf8),
              nativeReceipt: state == .nativeAccepted ? Data("original retained receipt".utf8) : nil)
    }

    enum FixtureError: Error { case registryUnavailable, transportUnavailable }
}
