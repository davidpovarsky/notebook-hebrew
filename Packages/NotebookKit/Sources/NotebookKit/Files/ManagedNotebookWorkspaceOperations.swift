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

    /// A user intent, not a document UUID. The native creator owns the durable
    /// reservation, object identity and first-paragraph journal operation.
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

    public struct Receipt: Sendable {
        public let scope: Scope
        public let creationID: UUID
        public let document: Document
        public let firstParagraphID: String
        public init(scope: Scope, creationID: UUID, document: Document, firstParagraphID: String) {
            self.scope = scope
            self.creationID = creationID
            self.document = document
            self.firstParagraphID = firstParagraphID
        }
    }

    /// Restart-visible workflow metadata from the same protected native journal.
    /// No title/body is reconstructed from a fingerprint.
    public struct PendingCreation: Identifiable, Sendable {
        public let id: UUID
        public let objectID: String?
        public init(id: UUID, objectID: String?) {
            self.id = id
            self.objectID = objectID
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

    public init(documentClient: ManagedNotebookDocumentClient, displayName: String,
                validateLease: @escaping @Sendable () async throws -> Void,
                isCurrent: @escaping @MainActor @Sendable () -> Bool,
                list: @escaping @Sendable (String?) async throws -> Page,
                pendingCreations: @escaping @Sendable () async throws -> [PendingCreation],
                prepareCreation: @escaping @Sendable (Creation) async throws -> Void = { _ in },
                abortPreparedCreation: @escaping @Sendable (Creation) async -> Void = { _ in },
                create: @escaping @Sendable (Creation) async throws -> Receipt,
                reconcile: @escaping @Sendable (Creation) async throws -> Reconciliation) {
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
    }

    public var scope: Scope { documentClient.scope }
}
