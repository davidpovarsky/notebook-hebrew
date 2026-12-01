import Foundation

/// Narrow native-document adapter for Notebook's managed-document experiment.
/// The transport must be supplied by an authenticated, account/Space-bound
/// Any runtime owner. It must reject stale leases, foreign accounts and
/// unauthorized requests at dispatch, not merely in this UI adapter.
/// No parallel file or database is created. Until a runtime owner is wired,
/// this adapter does not enable cloud storage in the application.
public struct ManagedNotebookDocumentClient: Sendable {
    public enum Failure: Error, Equatable, Sendable {
        case invalidIdentity, notManaged, incompleteDocument, changedDocument
        case wrongSession, unsupportedBlock, unverifiedWrite
    }

    public struct Scope: Equatable, Sendable {
        public let accountID: String
        public let spaceID: String
        public let engineStartedAt: String
        public let generation: UUID
        public init(accountID: String, spaceID: String, engineStartedAt: String, generation: UUID) {
            self.accountID = accountID; self.spaceID = spaceID
            self.engineStartedAt = engineStartedAt; self.generation = generation
        }
    }

    public struct Request: Sendable {
        public let method: String
        public let path: [String]
        public let body: Data?
    }

    public struct Block: Decodable, Equatable, Sendable {
        public let id: String
        public let type: String
        public let text: String?
        public let nav: Navigation
        public struct Navigation: Decodable, Equatable, Sendable {
            public let parentId: String
            public let pos: String
        }
    }

    public struct Snapshot: Equatable, Sendable {
        public let scope: Scope
        public let objectID: String
        public let title: String
        /// Native Markdown rendering. Unsupported rich blocks are not rewritten.
        public let markdown: String
        public let nativeVersion: String
        public let blocks: [Block]
    }

    private struct Capability: Decodable { let contract: String; let managedPlaintextDocuments: Int; let currentWriterObjectCreate: Int }
    private struct Storage: Decodable { let spaceId: String; let objectId: String; let managedPlaintext: Bool }
    private struct Rendering: Decodable, Equatable { let content: String; let version: String }
    private struct ObjectRecord: Decodable, Equatable {
        let id: String; let spaceId: String; let any: Properties
        struct Properties: Decodable, Equatable { let name: String?; let type: String }
    }
    private struct ObjectEnvelope: Decodable { let objectId: String; let record: ObjectRecord }
    private struct Blocks: Decodable { let records: [Block]; let total: Int; let hasNext: Bool }
    private struct Query: Encodable {
        let objectId: String; let dataset = "editor_blocks"
        let limit = 10_001; let includeTotal = true; let sort = ["nav.pos", "id"]
    }
    private struct TextEdit: Encodable {
        let set: [String: String]; let unset: [String] = []
        let ifVersion: String; let ifStartedAt: String
    }
    private struct WriteReceipt: Decodable {
        let recordIds: [String]; let versionId: String
        let engineStartedAt: String; let editorVersion: String?
    }

    public let scope: Scope
    private let validateLease: @Sendable () async throws -> Void
    private let transport: @Sendable (Request) async throws -> Data

    public init(scope: Scope,
                validateLease: @escaping @Sendable () async throws -> Void,
                transport: @escaping @Sendable (Request) async throws -> Data) throws {
        guard Self.validID(scope.accountID), Self.validID(scope.spaceID),
              !scope.engineStartedAt.isEmpty else { throw Failure.invalidIdentity }
        self.scope = scope; self.validateLease = validateLease; self.transport = transport
    }

    public func read(objectID: String) async throws -> Snapshot {
        guard Self.validID(objectID) else { throw Failure.invalidIdentity }
        try await requireCapability()
        try await requireManaged(objectID)
        // The native document version must bracket the block query. Metadata is
        // also re-read, so an observed rename cannot mix old title with new text.
        for _ in 0..<3 {
            let object = try await readObject(objectID)
            let first = try await rendering(objectID)
            let blocks: Blocks = try await call("POST", spacePath + ["query"],
                body: JSONEncoder().encode(Query(objectId: objectID)))
            let second = try await rendering(objectID)
            let after = try await readObject(objectID)
            guard first == second, object == after else { continue }
            guard blocks.total == blocks.records.count, !blocks.hasNext,
                  blocks.records.count <= 10_000,
                  Set(blocks.records.map(\.id)).count == blocks.records.count,
                  blocks.records.allSatisfy({ Self.validID($0.id) && !$0.nav.pos.isEmpty
                    && ($0.nav.parentId.isEmpty || Self.validID($0.nav.parentId))
                    && ($0.text?.utf8.count ?? 0) <= 65_536 }) else { throw Failure.incompleteDocument }
            try await requireManaged(objectID)
            return .init(scope: scope, objectID: objectID, title: object.any.name ?? "",
                markdown: second.content, nativeVersion: second.version, blocks: blocks.records)
        }
        throw Failure.changedDocument
    }

    /// Only one existing top-level paragraph is edited. No whole-document
    /// Markdown replacement, implicit import, insertion or deletion is allowed.
    /// On conflict/uncertain ACK the caller must re-read; never auto-retry.
    public func replaceParagraph(in snapshot: Snapshot, blockID: String,
                                 inlineMarkdown: String) async throws -> Snapshot {
        guard snapshot.scope == scope else { throw Failure.wrongSession }
        guard snapshot.blocks.contains(where: { $0.id == blockID && $0.type == "paragraph"
                    && $0.nav.parentId.isEmpty }), inlineMarkdown.utf8.count <= 65_536 else {
            throw Failure.unsupportedBlock
        }
        let current = try await read(objectID: snapshot.objectID)
        guard current.nativeVersion == snapshot.nativeVersion,
              current.blocks == snapshot.blocks, current.title == snapshot.title else {
            throw Failure.changedDocument
        }
        let receipt: WriteReceipt
        do {
            receipt = try await call("PATCH", editorPath(snapshot.objectID) + ["blocks", blockID],
                body: JSONEncoder().encode(TextEdit(set: ["text": inlineMarkdown],
                    ifVersion: snapshot.nativeVersion, ifStartedAt: scope.engineStartedAt)))
        } catch {
            // Dispatch may already have succeeded. Do not claim an ordinary
            // failure or create a second write with a fresh version.
            throw Failure.unverifiedWrite
        }
        guard receipt.recordIds == [blockID], !receipt.versionId.isEmpty,
              receipt.engineStartedAt == scope.engineStartedAt, let next = receipt.editorVersion,
              !next.isEmpty else { throw Failure.unverifiedWrite }
        do {
            let readback = try await read(objectID: snapshot.objectID)
            guard readback.nativeVersion == next,
                  let text = readback.blocks.first(where: { $0.id == blockID })?.text,
                  text.utf8.elementsEqual(inlineMarkdown.utf8) else { throw Failure.unverifiedWrite }
            return readback
        } catch { throw Failure.unverifiedWrite }
    }

    private func requireCapability() async throws {
        let c: Capability = try await call("GET", ["v1", "pinkha", "capabilities"])
        guard c.contract == "pinkha-torah-native-v1", c.managedPlaintextDocuments == 1,
              c.currentWriterObjectCreate == 1 else { throw Failure.notManaged }
    }

    private func requireManaged(_ id: String) async throws {
        let value: Storage = try await call("GET", spacePath + ["pinkha", "managed-documents", id])
        guard value.spaceId == scope.spaceID, value.objectId == id,
              value.managedPlaintext else { throw Failure.notManaged }
    }

    private func readObject(_ id: String) async throws -> ObjectRecord {
        let value: ObjectEnvelope = try await call("GET", spacePath + ["objects", id])
        guard value.objectId == id, value.record.id == id, value.record.spaceId == scope.spaceID,
              value.record.any.type == "page" else { throw Failure.invalidIdentity }
        return value.record
    }

    private func rendering(_ id: String) async throws -> Rendering {
        let value: Rendering = try await call("GET", editorPath(id) + ["markdown"])
        guard !value.version.isEmpty, value.version.utf8.count <= 1024,
              value.content.utf8.count <= 16_777_216 else { throw Failure.incompleteDocument }
        return value
    }

    private func call<T: Decodable>(_ method: String, _ path: [String], body: Data? = nil) async throws -> T {
        try await validateLease()
        let data = try await transport(.init(method: method, path: path, body: body))
        try await validateLease()
        guard data.count <= 32 * 1024 * 1024 else { throw Failure.incompleteDocument }
        return try JSONDecoder().decode(T.self, from: data)
    }
    private var spacePath: [String] { ["v1", "spaces", scope.spaceID] }
    private func editorPath(_ id: String) -> [String] { spacePath + ["objects", id, "editor", "editor_blocks"] }
    private static func validID(_ value: String) -> Bool {
        !value.isEmpty && value.utf8.count <= 1024 && value.utf8.allSatisfy { $0 >= 0x21 && $0 <= 0x7e }
    }
}
