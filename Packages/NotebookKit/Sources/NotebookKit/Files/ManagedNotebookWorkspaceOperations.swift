import Foundation

/// Presentation projections supplied by the authenticated native owner. These
/// values grant no authority and contain no endpoint, token or credential.
public struct ManagedNotebookWorkspaceOperations: Sendable {
    public typealias Scope = ManagedNotebookDocumentClient.Scope

    public struct Document: Identifiable, Equatable, Sendable {
        public let objectID: String
        public let title: String
        public var id: String { objectID }
        public init(objectID: String, title: String) {
            self.objectID = objectID
            self.title = title
        }
    }

    public struct Page: Sendable {
        public let scope: Scope
        public let documents: [Document]
        /// Opaque owner cursor. Notebook does not construct native queries.
        public let nextCursor: String?
        public init(scope: Scope, documents: [Document], nextCursor: String?) {
            self.scope = scope
            self.documents = documents
            self.nextCursor = nextCursor
        }
    }

    /// A user intent. Native v2 binds this UUID to signed logical identity in one
    /// retained account/Space store; it is not a global cross-device identity.
    public struct Creation: Codable, Equatable, Sendable {
        public let id: UUID
        public let title: String
        public let initialParagraph: String
        public init(id: UUID, title: String, initialParagraph: String) {
            self.id = id
            self.title = title
            self.initialParagraph = initialParagraph
        }
    }

    public enum CreationRecoveryState: String, Sendable, Equatable {
        case legacyUnresolved = "legacy-unresolved"
        case absent
        case rootPrepared = "root-prepared"
        case rootStored = "root-stored"
        case bootstrapPrepared = "bootstrap-prepared"
        case bootstrapStored = "bootstrap-stored"
        case paragraphPrepared = "paragraph-prepared"
        case complete
        case completeModified = "complete-modified"
        case completeDeleted = "complete-deleted"
        case deleted
        case obsolete

        public var canResumeOriginal: Bool {
            switch self {
            case .rootPrepared, .rootStored, .bootstrapPrepared, .bootstrapStored, .paragraphPrepared: true
            default: false
            }
        }
        public var isComplete: Bool { self == .complete || self == .completeModified }
    }

    /// Already checked by the bound native/protected metadata owner. Display
    /// state does not authorize a write; explicit resume revalidates it natively.
    public struct CreationRecovery: Sendable, Equatable {
        public let scope: Scope
        public let creationID: UUID
        public let state: CreationRecoveryState
        public let objectID: String?
        public let firstParagraphID: String?
        public var canResumeOriginal: Bool { state.canResumeOriginal }

        public init(scope: Scope, creationID: UUID, state: CreationRecoveryState,
                    objectID: String?, firstParagraphID: String?) {
            self.scope = scope; self.creationID = creationID; self.state = state
            self.objectID = objectID; self.firstParagraphID = firstParagraphID
        }
    }

    public struct Receipt: Sendable {
        public let scope: Scope
        public let creationID: UUID
        public let document: Document
        public let firstParagraphID: String
        public let state: CreationRecoveryState
        public init(scope: Scope, creationID: UUID, document: Document, firstParagraphID: String,
                    state: CreationRecoveryState = .complete) {
            self.scope = scope
            self.creationID = creationID
            self.document = document
            self.firstParagraphID = firstParagraphID
            self.state = state
        }
    }

    /// Restart-visible workflow metadata from the same protected native journal.
    /// No title/body is reconstructed from a fingerprint.
    public struct PendingCreation: Identifiable, Sendable {
        public let id: UUID
        public let objectID: String?
        public let contract: String
        public var supportsMetadataRecovery: Bool { contract == "pinkha-managed-document-creation-v2" }
        public init(id: UUID, objectID: String?,
                    contract: String = "pinkha-managed-document-workflow/v1") {
            self.id = id
            self.objectID = objectID
            self.contract = contract
        }
    }

    public enum Reconciliation: Sendable {
        case verified(Receipt)
        case unresolved
    }

    public let documentClient: ManagedNotebookDocumentClient
    public let displayName: String
    public let validateLease: @Sendable () async throws -> Void
    public let isCurrent: @MainActor @Sendable () -> Bool
    public let list: @Sendable (_ cursor: String?) async throws -> Page
    public let pendingCreations: @Sendable () async throws -> [PendingCreation]
    /// Local recovery barriers only; they grant no native authority.
    public let prepareCreation: @Sendable (Creation) async throws -> Void
    public let abortPreparedCreation: @Sendable (Creation) async -> Void
    public let create: @Sendable (Creation) async throws -> Receipt
    /// Read/reconcile the SAME journal intent. This closure must not allocate a
    /// replacement intent or silently issue a new mutation.
    public let reconcile: @Sendable (Creation) async throws -> Reconciliation
    /// Metadata-only read. No body reconstruction, fresh reservation or POST.
    public let creationRecovery: (@Sendable (UUID) async throws -> CreationRecovery)?
    /// Separate explicit existing-intent operation. The owner checks the saved
    /// contract/fingerprint and native partial state before any append.
    public let resumeOriginalCreation: (@Sendable (Creation) async throws -> Receipt)?

    public init(documentClient: ManagedNotebookDocumentClient, displayName: String,
                validateLease: @escaping @Sendable () async throws -> Void,
                isCurrent: @escaping @MainActor @Sendable () -> Bool,
                list: @escaping @Sendable (String?) async throws -> Page,
                pendingCreations: @escaping @Sendable () async throws -> [PendingCreation],
                prepareCreation: @escaping @Sendable (Creation) async throws -> Void = { _ in },
                abortPreparedCreation: @escaping @Sendable (Creation) async -> Void = { _ in },
                create: @escaping @Sendable (Creation) async throws -> Receipt,
                reconcile: @escaping @Sendable (Creation) async throws -> Reconciliation,
                creationRecovery: (@Sendable (UUID) async throws -> CreationRecovery)? = nil,
                resumeOriginalCreation: (@Sendable (Creation) async throws -> Receipt)? = nil) {
        self.documentClient = documentClient
        self.displayName = displayName
        self.validateLease = validateLease
        self.isCurrent = isCurrent
        self.list = list
        self.pendingCreations = pendingCreations
        self.prepareCreation = prepareCreation
        self.abortPreparedCreation = abortPreparedCreation
        self.create = create
        self.reconcile = reconcile
        self.creationRecovery = creationRecovery
        self.resumeOriginalCreation = resumeOriginalCreation
    }

    public var scope: Scope { documentClient.scope }
}
