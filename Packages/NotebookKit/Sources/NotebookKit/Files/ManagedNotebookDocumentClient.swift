import Foundation

/// A document consumer for Notebook's managed-workspace experiment. Every
/// request still belongs to the authenticated account/Space/runtime owner.
/// This is an in-memory projection, not another document store or transport.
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

    /// The native JSON value domain, retained without dropping unknown fields.
    /// Native signed integers do not pass through Double. Original query bytes
    /// are also retained in Snapshot; this value is never encoded into a write.
    public enum NativeJSON: Decodable, Equatable, Sendable {
        case null, bool(Bool), integer(Int64), unsigned(UInt64), number(Double)
        case string(String), array([NativeJSON]), object([String: NativeJSON])

        public init(from decoder: any Decoder) throws {
            guard decoder.codingPath.count <= 64 else { throw Failure.incompleteDocument }
            let value = try decoder.singleValueContainer()
            if value.decodeNil() { self = .null }
            else if let item = try? value.decode(Bool.self) { self = .bool(item) }
            else if let item = try? value.decode(Int64.self) { self = .integer(item) }
            else if let item = try? value.decode(UInt64.self) { self = .unsigned(item) }
            else if let item = try? value.decode(Double.self), item.isFinite { self = .number(item) }
            else if let item = try? value.decode(String.self) { self = .string(item) }
            else if let item = try? value.decode([NativeJSON].self) { self = .array(item) }
            else { self = .object(try value.decode([String: NativeJSON].self)) }
        }

        public subscript(_ key: String) -> NativeJSON? { object?[key] }
        public var string: String? { if case .string(let value) = self { value } else { nil } }
        public var object: [String: NativeJSON]? { if case .object(let value) = self { value } else { nil } }

        public static func == (lhs: NativeJSON, rhs: NativeJSON) -> Bool {
            switch (lhs, rhs) {
            case (.null, .null): true
            case (.bool(let a), .bool(let b)): a == b
            case (.integer(let a), .integer(let b)): a == b
            case (.unsigned(let a), .unsigned(let b)): a == b
            case (.number(let a), .number(let b)): a == b
            case (.string(let a), .string(let b)): a.utf8.elementsEqual(b.utf8)
            case (.array(let a), .array(let b)): a == b
            case (.object(let a), .object(let b)): a == b
            default: false
            }
        }
    }

    /// Native editor_blocks kinds whose existing text field can be edited.
    /// Type, style, navigation and every other field remain outside the write.
    public enum TextBlockKind: String, CaseIterable, Sendable {
        case paragraph, heading, quote, code
        case listItem = "list_item", checklistItem = "check_list_item"
        case table

        fileprivate var allowsTextChildren: Bool { self != .code && self != .table }
    }

    public struct Block: Decodable, Equatable, Sendable {
        public let id: String
        public let type: String
        public let text: String?
        public let nav: Navigation
        public let native: NativeJSON

        public struct Navigation: Decodable, Equatable, Sendable {
            public let parentId: String
            public let pos: String
        }

        public var textKind: TextBlockKind? { TextBlockKind(rawValue: type) }

        public init(from decoder: any Decoder) throws {
            let value = try NativeJSON(from: decoder)
            guard let id = value["id"]?.string, Self.validComponent(id),
                  let type = value["type"]?.string, !type.isEmpty, type.utf8.count <= 64,
                  let parent = value["nav"]?["parentId"]?.string,
                  parent.utf8.count <= 256, parent.isEmpty || Self.validComponent(parent),
                  let position = value["nav"]?["pos"]?.string,
                  !position.isEmpty, position.utf8.count <= 256,
                  value["style"] == nil || value["style"]?.object != nil else {
                throw Failure.incompleteDocument
            }
            if let text = value["text"], text != .null, text.string == nil {
                throw Failure.incompleteDocument
            }
            let text = value["text"]?.string
            guard (text?.utf8.count ?? 0) <= 65_536 else { throw Failure.incompleteDocument }
            self.id = id; self.type = type; self.text = text
            nav = .init(parentId: parent, pos: position)
            native = value
        }

        private static func validComponent(_ value: String) -> Bool {
            ManagedNotebookDocumentClient.validID(value)
        }

        fileprivate var contentFields: [String: NativeJSON] {
            // Exact SDK bookkeeping, not an underscore-prefix exception.
            // Keep these in the raw projection and preflight equality.
            let bookkeeping: Set<String> = ["_ver", "_addSeq", "_applySeq", "_traces"]
            return native.object?.filter { !bookkeeping.contains($0.key) } ?? [:]
        }
    }

    public struct Snapshot: Equatable, Sendable {
        public let scope: Scope
        public let objectID: String
        public let title: String
        /// Native rendering is a read projection, never an overwrite payload.
        public let markdown: String
        public let nativeVersion: String
        public let blocks: [Block]
        public let nativeRecord: NativeJSON
        /// Exact complete query response, including unknown fields and number
        /// spelling. Kept in memory only; no mutation serializes this response.
        public let rawBlockQuery: Data

        public init(scope: Scope, objectID: String, title: String, markdown: String,
                    nativeVersion: String, blocks: [Block],
                    nativeRecord: NativeJSON = .null, rawBlockQuery: Data = Data()) {
            self.scope = scope; self.objectID = objectID; self.title = title
            self.markdown = markdown; self.nativeVersion = nativeVersion; self.blocks = blocks
            self.nativeRecord = nativeRecord; self.rawBlockQuery = rawBlockQuery
        }

        /// A single native paragraph can carry a complete AsciiDoc source.
        /// Rendering the original text avoids a lossy Markdown conversion.
        public var singleParagraphSource: String? {
            guard blocks.count == 1, let block = blocks.first,
                  block.type == "paragraph", block.nav.parentId.isEmpty else { return nil }
            return block.text ?? ""
        }

        /// Unknown/opaque subtrees, orphans and cycles stay visible in the raw
        /// projection but are not editable. Traversal never repairs structure.
        public var editableTextBlocks: [Block] {
            let children = Dictionary(grouping: blocks, by: { $0.nav.parentId })
            var pending = Array((children[""] ?? []).reversed())
            var seen = Set<String>(), admitted: [Block] = []
            while let block = pending.popLast() {
                guard let kind = block.textKind, seen.insert(block.id).inserted else { continue }
                admitted.append(block)
                if kind.allowsTextChildren { pending.append(contentsOf: (children[block.id] ?? []).reversed()) }
            }
            return admitted
        }
    }

    private struct Capability: Decodable { let contract: String; let managedPlaintextDocuments: Int; let currentWriterObjectCreate: Int }
    private struct Storage: Decodable { let spaceId: String; let objectId: String; let managedPlaintext: Bool }
    private struct Rendering: Decodable, Equatable { let content: String; let version: String }
    private struct ObjectRecord: Decodable, Equatable {
        let id: String; let spaceId: String; let name: String; let type: String
        let native: NativeJSON

        init(from decoder: any Decoder) throws {
            let value = try NativeJSON(from: decoder)
            guard let id = value["id"]?.string, let space = value["spaceId"]?.string,
                  let type = value["any"]?["type"]?.string else { throw Failure.invalidIdentity }
            if let name = value["any"]?["name"], name != .null, name.string == nil {
                throw Failure.invalidIdentity
            }
            let name = value["any"]?["name"]?.string ?? ""
            guard name.utf8.count <= 16_384 else { throw Failure.incompleteDocument }
            self.id = id; spaceId = space; self.name = name; self.type = type; native = value
        }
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

    /// Reads the logical identity from the signed root through the current
    /// authenticated owner. Older roots without a logical ID remain readable.
    public func logicalID(for objectID: String) async throws -> UUID {
        struct Identity: Decodable {
            let contract: String
            let objectId: String
            let logicalId: String
            let fingerprint: String
        }
        guard Self.validID(objectID) else { throw Failure.invalidIdentity }
        let value: Identity = try await call("GET", spacePath + ["pinkha", "managed-documents", objectID, "identity"])
        guard value.contract == "pinkha-managed-document-creation-v2", value.objectId == objectID,
              let id = UUID(uuidString: value.logicalId), id.uuidString.lowercased() == value.logicalId,
              value.logicalId != "00000000-0000-0000-0000-000000000000",
              value.fingerprint.utf8.count == 64,
              value.fingerprint.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }) else {
            throw Failure.invalidIdentity
        }
        return id
    }

    public func read(objectID: String) async throws -> Snapshot {
        guard Self.validID(objectID) else { throw Failure.invalidIdentity }
        try await requireCapability()
        try await requireManaged(objectID)
        // Bracket the complete query with native rendering and full metadata
        // reads. Unknown metadata participates in consistency checks too.
        for _ in 0..<3 {
            let object = try await readObject(objectID)
            let first = try await rendering(objectID)
            let bytes = try await response("POST", spacePath + ["query"],
                body: JSONEncoder().encode(Query(objectId: objectID)))
            let blocks = try JSONDecoder().decode(Blocks.self, from: bytes)
            let second = try await rendering(objectID)
            let after = try await readObject(objectID)
            guard first == second, object == after else { continue }
            guard blocks.total == blocks.records.count, !blocks.hasNext,
                  blocks.records.count <= 10_000,
                  blocks.records.allSatisfy({ block in
                      guard let owner = block.native["_objectId"] else { return true }
                      return owner.string == objectID
                  }),
                  Set(blocks.records.map(\.id)).count == blocks.records.count else {
                throw Failure.incompleteDocument
            }
            try await requireManaged(objectID)
            return .init(scope: scope, objectID: objectID, title: object.name,
                markdown: second.content, nativeVersion: second.version, blocks: blocks.records,
                nativeRecord: object.native, rawBlockQuery: bytes)
        }
        throw Failure.changedDocument
    }

    /// Compatibility API retains its original top-level paragraph restriction.
    public func replaceParagraph(in snapshot: Snapshot, blockID: String,
                                 inlineMarkdown: String) async throws -> Snapshot {
        guard snapshot.scope == scope else { throw Failure.wrongSession }
        guard snapshot.blocks.contains(where: {
            $0.id == blockID && $0.type == "paragraph" && $0.nav.parentId.isEmpty
        }) else { throw Failure.unsupportedBlock }
        return try await replaceText(in: snapshot, blockID: blockID, text: inlineMarkdown)
    }

    /// Changes only text on an existing recognized block. Table text remains
    /// table Markdown; code remains literal code; list/checklist style stays
    /// native. No whole-Markdown conversion, insertion, deletion or retry.
    public func replaceText(in snapshot: Snapshot, blockID: String,
                            text: String) async throws -> Snapshot {
        guard snapshot.scope == scope else { throw Failure.wrongSession }
        guard text.utf8.count <= 65_536,
              snapshot.editableTextBlocks.contains(where: { $0.id == blockID }) else {
            throw Failure.unsupportedBlock
        }
        let current = try await read(objectID: snapshot.objectID)
        guard current.nativeVersion == snapshot.nativeVersion,
              current.blocks == snapshot.blocks, current.nativeRecord == snapshot.nativeRecord else {
            throw Failure.changedDocument
        }
        let receipt: WriteReceipt
        do {
            receipt = try await call("PATCH", editorPath(snapshot.objectID) + ["blocks", blockID],
                body: JSONEncoder().encode(TextEdit(set: ["text": text],
                    ifVersion: snapshot.nativeVersion, ifStartedAt: scope.engineStartedAt)))
        } catch {
            // A dispatched write may have succeeded. Retain the draft and
            // require a fresh explicit read; never issue another PATCH here.
            throw Failure.unverifiedWrite
        }
        guard receipt.recordIds == [blockID], !receipt.versionId.isEmpty,
              receipt.engineStartedAt == scope.engineStartedAt, let next = receipt.editorVersion,
              !next.isEmpty else { throw Failure.unverifiedWrite }
        do {
            let readback = try await read(objectID: snapshot.objectID)
            guard readback.nativeVersion == next,
                  readback.nativeRecord["metadata"] == current.nativeRecord["metadata"],
                  readback.blocks.count == current.blocks.count else { throw Failure.unverifiedWrite }
            let actual = Dictionary(uniqueKeysWithValues: readback.blocks.map { ($0.id, $0) })
            for block in current.blocks {
                guard let observed = actual[block.id] else { throw Failure.unverifiedWrite }
                var expected = block.contentFields
                if block.id == blockID { expected["text"] = .string(text) }
                // Native revision/sequence/trace bookkeeping can change.
                // Identity, style, nav and all unknown content must survive.
                guard observed.contentFields == expected else { throw Failure.unverifiedWrite }
            }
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
              value.record.type == "page" else { throw Failure.invalidIdentity }
        return value.record
    }

    private func rendering(_ id: String) async throws -> Rendering {
        let value: Rendering = try await call("GET", editorPath(id) + ["markdown"])
        guard !value.version.isEmpty, value.version.utf8.count <= 1024,
              value.content.utf8.count <= 16_777_216 else { throw Failure.incompleteDocument }
        return value
    }

    private func call<T: Decodable>(_ method: String, _ path: [String], body: Data? = nil) async throws -> T {
        let data = try await response(method, path, body: body)
        return try JSONDecoder().decode(T.self, from: data)
    }

    private func response(_ method: String, _ path: [String], body: Data? = nil) async throws -> Data {
        try await validateLease()
        let data = try await transport(.init(method: method, path: path, body: body))
        try await validateLease()
        guard data.count <= 32 * 1024 * 1024 else { throw Failure.incompleteDocument }
        return data
    }

    private var spacePath: [String] { ["v1", "spaces", scope.spaceID] }
    private func editorPath(_ id: String) -> [String] { spacePath + ["objects", id, "editor", "editor_blocks"] }
    private static func validID(_ value: String) -> Bool {
        !value.isEmpty && value != "." && value != ".." && value.utf8.count <= 1024
            && value.utf8.allSatisfy { $0 >= 0x21 && $0 <= 0x7e }
            && !value.contains(where: { "/\\?#%".contains($0) })
    }
}
