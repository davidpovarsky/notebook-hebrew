import Foundation

enum NotesSyncExact {
    static func string(_ lhs: String, _ rhs: String) -> Bool { lhs.utf8.elementsEqual(rhs.utf8) }

    static func optionalString(_ lhs: String?, _ rhs: String?) -> Bool {
        switch (lhs, rhs) {
        case let (lhs?, rhs?): return string(lhs, rhs)
        case (nil, nil): return true
        default: return false
        }
    }
}

/// These levels describe different evidence. A local commit is not a remote acknowledgement.
public enum NotesSyncAcknowledgement: String, Codable, Sendable, CaseIterable {
    case localDurable, verifiedReadback, remoteReplicated

    var rank: Int { Self.allCases.firstIndex(of: self)! }
}

/// Identity of the native authority and the Apple Notes source library. Never include a transient
/// runtime generation here: an authenticated replacement session must recover the same operation.
public struct NotesSyncExternalBinding: Codable, Sendable, Equatable {
    public let providerID: String
    public let accountID: String
    public let workspaceID: String
    public let spaceID: String
    public let sourceNamespace: String
    public let requiredAcknowledgement: NotesSyncAcknowledgement

    public init(providerID: String, accountID: String, workspaceID: String, spaceID: String,
                sourceNamespace: String, requiredAcknowledgement: NotesSyncAcknowledgement = .verifiedReadback) {
        self.providerID = providerID; self.accountID = accountID; self.workspaceID = workspaceID
        self.spaceID = spaceID; self.sourceNamespace = sourceNamespace
        self.requiredAcknowledgement = requiredAcknowledgement
    }

    public static func == (lhs: Self, rhs: Self) -> Bool {
        NotesSyncExact.string(lhs.providerID, rhs.providerID) && NotesSyncExact.string(lhs.accountID, rhs.accountID)
            && NotesSyncExact.string(lhs.workspaceID, rhs.workspaceID) && NotesSyncExact.string(lhs.spaceID, rhs.spaceID)
            && NotesSyncExact.string(lhs.sourceNamespace, rhs.sourceNamespace)
            && lhs.requiredAcknowledgement == rhs.requiredAcknowledgement
    }

    func validate() throws {
        guard [providerID, accountID, workspaceID, spaceID, sourceNamespace].allSatisfy(Self.valid) else {
            throw NotesSyncExternalError.invalidBinding
        }
    }

    static func valid(_ value: String) -> Bool {
        !value.isEmpty && value.utf8.count <= 8_192 && !value.contains("\u{0}")
    }
}

/// A host must advertise only guarantees provided by its original native authority. In particular,
/// a process-local UUID dictionary is not atomicSourceBinding or durableIdempotentRecovery.
public struct NotesSyncExternalCapabilities: Sendable {
    public let atomicSourceBinding: Bool
    public let durableIdempotentRecovery: Bool
    public let compareAndSwap: Bool
    public let preservesOpaqueContent: Bool
    public let maximumAcknowledgement: NotesSyncAcknowledgement
    public let maximumAssetBytes: Int
    public let maximumBatchBytes: Int

    public init(atomicSourceBinding: Bool, durableIdempotentRecovery: Bool, compareAndSwap: Bool,
                preservesOpaqueContent: Bool, maximumAcknowledgement: NotesSyncAcknowledgement,
                maximumAssetBytes: Int, maximumBatchBytes: Int) {
        self.atomicSourceBinding = atomicSourceBinding; self.durableIdempotentRecovery = durableIdempotentRecovery
        self.compareAndSwap = compareAndSwap; self.preservesOpaqueContent = preservesOpaqueContent
        self.maximumAcknowledgement = maximumAcknowledgement
        self.maximumAssetBytes = maximumAssetBytes; self.maximumBatchBytes = maximumBatchBytes
    }
}

/// References belong to the scoped native provider; NotesSyncKit never allocates logical IDs or paths.
public struct NotesSyncExternalDocumentReference: Codable, Sendable, Equatable {
    public let documentID: String
    public let nativeObjectID: String
    public let revision: String
    public let projectionID: String

    public init(documentID: String, nativeObjectID: String, revision: String, projectionID: String) {
        self.documentID = documentID; self.nativeObjectID = nativeObjectID
        self.revision = revision; self.projectionID = projectionID
    }

    public static func == (lhs: Self, rhs: Self) -> Bool {
        NotesSyncExact.string(lhs.documentID, rhs.documentID) && NotesSyncExact.string(lhs.nativeObjectID, rhs.nativeObjectID)
            && NotesSyncExact.string(lhs.revision, rhs.revision) && NotesSyncExact.string(lhs.projectionID, rhs.projectionID)
    }

    var isValid: Bool { [documentID, nativeObjectID, revision, projectionID].allSatisfy(NotesSyncExternalBinding.valid) }
}

public struct NotesSyncExternalAsset: Codable, Sendable, Equatable {
    /// The alias in the exported Markdown, not a destination filesystem path.
    public let sourceAlias: String
    public let sha256: String
    public let byteCount: Int
}

public struct NotesSyncExternalItem: Codable, Sendable, Equatable {
    /// The NotesSyncManifestItem.identity ledger key used to match exports and receipts.
    public let sourceID: String
    /// The source-supplied opaque identifier, with original UTF-8 bytes. Absent for
    /// legacy claims without a genuine ID and for all contract-version-1 operations.
    public let originalSourceID: String?
    public let sourceHash: String
    /// A cache of the last verified native reference, never a second source of truth.
    public let previous: NotesSyncExternalDocumentReference?
    public let assets: [NotesSyncExternalAsset]

    init(sourceID: String, originalSourceID: String? = nil, sourceHash: String,
         previous: NotesSyncExternalDocumentReference?, assets: [NotesSyncExternalAsset]) {
        self.sourceID = sourceID
        self.originalSourceID = originalSourceID
        self.sourceHash = sourceHash
        self.previous = previous
        self.assets = assets
    }

    public static func == (lhs: Self, rhs: Self) -> Bool {
        lhs.sourceID == rhs.sourceID && NotesSyncExact.optionalString(lhs.originalSourceID, rhs.originalSourceID)
            && lhs.sourceHash == rhs.sourceHash && lhs.previous == rhs.previous && lhs.assets == rhs.assets
    }
}

/// Persisted intent metadata. Body and asset bytes remain owned by the source/provider, not a shadow
/// document store. Re-exporting a changed input cannot replace this operation's original hash or CAS base.
public struct NotesSyncExternalOperation: Codable, Sendable, Equatable {
    static let legacyContractVersion = 1
    static let originalSourceIDContractVersion = 2

    /// Version 2 binds any original source identifiers supplied by the manifest.
    public let contractVersion: Int
    var hasSupportedContractVersion: Bool {
        contractVersion == Self.legacyContractVersion || contractVersion == Self.originalSourceIDContractVersion
    }

    public let operationID: String
    public let binding: NotesSyncExternalBinding
    public let sessionID: String
    public let leaseEpoch: Int
    public let manifestRevision: String
    public let contentHash: String
    public let items: [NotesSyncExternalItem]
    public let byteCount: Int

    public var payloadHash: String {
        get throws {
            let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
            return NotesSyncEngine.hash(try encoder.encode(self))
        }
    }
}

public struct NotesSyncExternalMutation: Sendable {
    public let operation: NotesSyncExternalOperation
    public let notes: [NotesSyncEngine.Note]
}

public struct NotesSyncExternalAssetReceipt: Codable, Sendable, Equatable {
    public let sourceAlias: String
    public let sha256: String
    public let byteCount: Int
    public let nativeAssetID: String

    public init(sourceAlias: String, sha256: String, byteCount: Int, nativeAssetID: String) {
        self.sourceAlias = sourceAlias; self.sha256 = sha256; self.byteCount = byteCount
        self.nativeAssetID = nativeAssetID
    }
}

public struct NotesSyncExternalDocumentReceipt: Codable, Sendable, Equatable {
    public enum Outcome: String, Codable, Sendable { case created, updated, unchanged }
    public let sourceID: String
    public let sourceHash: String
    public let reference: NotesSyncExternalDocumentReference
    public let outcome: Outcome
    public let assets: [NotesSyncExternalAssetReceipt]

    public init(sourceID: String, sourceHash: String, reference: NotesSyncExternalDocumentReference,
                outcome: Outcome, assets: [NotesSyncExternalAssetReceipt] = []) {
        self.sourceID = sourceID; self.sourceHash = sourceHash; self.reference = reference
        self.outcome = outcome; self.assets = assets
    }
}

public struct NotesSyncExternalReceipt: Codable, Sendable, Equatable {
    public let operationID: String
    public let payloadHash: String
    public let binding: NotesSyncExternalBinding
    public let acknowledgement: NotesSyncAcknowledgement
    public let documents: [NotesSyncExternalDocumentReceipt]
    public let completedAt: Date

    public init(operationID: String, payloadHash: String, binding: NotesSyncExternalBinding,
                acknowledgement: NotesSyncAcknowledgement, documents: [NotesSyncExternalDocumentReceipt],
                completedAt: Date = Date()) {
        self.operationID = operationID; self.payloadHash = payloadHash; self.binding = binding
        self.acknowledgement = acknowledgement; self.documents = documents; self.completedAt = completedAt
    }
}

public enum NotesSyncExternalRecovery: Sendable {
    case committed(NotesSyncExternalReceipt)
    /// Authoritative lookup found no completed mutation. This alone does not prove an old sender ended.
    case notCommitted
    case unknown
}

/// An adapter to the host's existing document SDK, not an importer, scheduler, or storage engine.
///
/// The native authority atomically binds (binding, sourceNamespace, item.sourceID) to one logical
/// document and owns the mutation journal. Reusing operationID with another payload must fail.
/// commit must preserve unsupported blocks/metadata, apply CAS to the owned projection, verify all
/// assets, and return only the acknowledgement level actually proved. Partial work, CAS conflicts,
/// missing capabilities and uncertain writes must throw or recover as unknown, never fabricate ACK.
/// A nil previous reference means resolve the native binding, not overwrite an existing document.
///
/// binding/capabilities/sessionGeneration must be immutable for this adapter instance. validateSession
/// verifies that this authenticated generation is still current. commit must fence authorization at
/// the mutation itself; checking only before a network request is insufficient. Reopening a runtime
/// may use a new adapter generation to recover the original operation in the same durable authority.
public protocol NotesSyncExternalDestination: Sendable {
    var binding: NotesSyncExternalBinding { get }
    var capabilities: NotesSyncExternalCapabilities { get }
    var sessionGeneration: String { get }
    func validateSession() async throws
    func commit(_ mutation: NotesSyncExternalMutation) async throws -> NotesSyncExternalReceipt
    func recover(_ operation: NotesSyncExternalOperation) async throws -> NotesSyncExternalRecovery
}

public enum NotesSyncExternalError: Error, Equatable {
    case invalidBinding, wrongDestination, unsupportedCapabilities, invalidReceipt
    case unresolvedOperation, confirmationRequired, localOperationUnavailable, checkpointCapacity
}
