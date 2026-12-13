import Foundation
import CryptoKit
import HanlinMiniAppsBridge

public enum NotebookMiniAppError: Error, Equatable, Sendable {
    case invalidContext, invalidSelection, wrongContext, missingResult
    case unsupportedOperation, operationInProgress, unverifiedCommit
}

/// What the user deliberately sends to the original MiniApps runtime. The full
/// draft stays local for a selection invocation; only its digest travels back.
public enum NotebookMiniAppInputScope: String, Sendable {
    case selection, document
}

/// A transient binding to a host-owned projection, not a persistent widget format.
/// The shared storage provider owns account/Space authorization and all instance
/// state. Changing account, document, projection or instance invalidates a result.
public struct NotebookMiniAppDocumentContext: Sendable {
    public let scopeID: String
    public let documentID: String
    public let projectionID: String
    public let revision: String
    public let instanceID: UUID
    public let sourceAppID: String
    public let sourceDisplayName: String
    public let title: String
    public let source: String
    public let selection: MiniAppTextSelection?

    public init(scopeID: String, documentID: String, projectionID: String,
                revision: String, instanceID: UUID,
                sourceAppID: String, sourceDisplayName: String,
                title: String, source: String,
                selection: MiniAppTextSelection? = nil) throws {
        guard [scopeID, documentID, projectionID, revision, sourceAppID, sourceDisplayName]
            .allSatisfy({ !$0.isEmpty }) else { throw NotebookMiniAppError.invalidContext }
        if let selection {
            let range = NSRange(location: selection.location, length: selection.length)
            guard selection.location >= 0, selection.length >= 0,
                  selection.location <= source.utf16.count,
                  selection.length <= source.utf16.count - selection.location,
                  let swiftRange = Range(range, in: source),
                  source[swiftRange].utf8.elementsEqual(selection.text.utf8),
                  selection.blockIDs.allSatisfy({ exactMiniAppString($0, projectionID) }) else {
                throw NotebookMiniAppError.invalidSelection
            }
        }
        self.scopeID = scopeID; self.documentID = documentID
        self.projectionID = projectionID; self.revision = revision
        self.instanceID = instanceID; self.sourceAppID = sourceAppID
        self.sourceDisplayName = sourceDisplayName; self.title = title
        self.source = source; self.selection = selection
    }

    public func sourceContext(inputScope: NotebookMiniAppInputScope = .selection) -> MiniAppSourceContext {
        .init(appID: sourceAppID, displayName: sourceDisplayName,
              documentID: documentID, documentTitle: title, revision: revision,
              selection: selection, documentText: inputScope == .document ? source : nil,
              kind: "notebook.editor-projection",
              metadata: [
                "notebook.scopeID": scopeID,
                "notebook.projectionID": projectionID,
                "notebook.instanceID": instanceID.uuidString.lowercased(),
                "notebook.inputScope": inputScope.rawValue,
                "notebook.draftSHA256": Self.digest(source),
              ])
    }

    public func inputs(inputScope: NotebookMiniAppInputScope = .selection) -> [MiniAppContent] {
        let text = inputScope == .document ? source : (selection?.text ?? "")
        return [.init(kind: .text, text: text, typeIdentifier: "public.text", name: title)]
    }

    public func invocation(appID: String, actionID: String? = nil,
                           operation: MiniAppOperation = .display,
                           inputScope: NotebookMiniAppInputScope = .selection,
                           callbacks: MiniAppCallbacks = .init(),
                           opensInNewWindow: Bool = true,
                           requestID: UUID = UUID()) throws -> MiniAppInvocation {
        guard !appID.isEmpty else { throw NotebookMiniAppError.invalidContext }
        guard operation != .custom else { throw NotebookMiniAppError.unsupportedOperation }
        if operation == .replaceSelection, selection == nil {
            throw NotebookMiniAppError.invalidSelection
        }
        return .init(id: requestID, appID: appID, actionID: actionID,
                     source: sourceContext(inputScope: inputScope),
                     inputs: inputs(inputScope: inputScope), operation: operation,
                     callbacks: callbacks, opensInNewWindow: opensInNewWindow)
    }

    fileprivate func validatesIdentity(_ request: MiniAppInvocation) -> Bool {
        let context = request.source
        let metadata = context.metadata
        return exactMiniAppString(context.appID, sourceAppID)
            && exactMiniAppString(context.documentID, documentID)
            && exactMiniAppString(context.kind, "notebook.editor-projection")
            && exactMiniAppString(metadata["notebook.scopeID"], scopeID)
            && exactMiniAppString(metadata["notebook.projectionID"], projectionID)
            && exactMiniAppString(metadata["notebook.instanceID"], instanceID.uuidString.lowercased())
            && NotebookMiniAppInputScope(rawValue: metadata["notebook.inputScope"] ?? "") != nil
    }

    fileprivate func validates(_ request: MiniAppInvocation) -> Bool {
        validatesIdentity(request)
            && exactMiniAppString(request.source.revision, revision)
            && exactMiniAppString(request.source.metadata["notebook.draftSHA256"], Self.digest(source))
            && exactMiniAppSelection(request.source.selection, selection)
    }

    private static func digest(_ source: String) -> String {
        SHA256.hash(data: Data(source.utf8)).map { String(format: "%02x", $0) }.joined()
    }
}

/// Evidence from the host's existing transaction. The host must save the edit
/// AND requestID receipt atomically, or recover that same receipt on a retry.
/// Merely applying a draft, queueing a write or opening a URL is not a commit.
public struct NotebookMiniAppCommitReceipt: Sendable {
    public enum Disposition: Sendable { case applied, alreadyApplied }
    public let requestID: UUID
    public let scopeID: String
    public let documentID: String
    public let projectionID: String
    public let revision: String
    public let disposition: Disposition

    public init(requestID: UUID, scopeID: String, documentID: String,
                projectionID: String, revision: String, disposition: Disposition) {
        self.requestID = requestID; self.scopeID = scopeID
        self.documentID = documentID; self.projectionID = projectionID
        self.revision = revision; self.disposition = disposition
    }
}

/// Reuses the original Hanlin durable bridge. This adapter never executes an
/// engine, writes a document, invents a result, or stores a parallel receipt.
public actor NotebookMiniAppConsumer {
    private let bridge: MiniAppBridgeStore
    private let sourceAppID: String
    private var processing = Set<UUID>()

    public init(bridge: MiniAppBridgeStore, sourceAppID: String) throws {
        guard !sourceAppID.isEmpty else { throw NotebookMiniAppError.invalidContext }
        self.bridge = bridge; self.sourceAppID = sourceAppID
    }

    public func pendingResults() throws -> [MiniAppResult] {
        try bridge.pendingResults(sourceAppID: sourceAppID)
    }

    /// The commit closure belongs to the authenticated shared/local document
    /// authority. It must enforce CAS, preserve unsupported fields and make
    /// requestID idempotent across restarts and independent consumer processes.
    @discardableResult
    public func commitResult(
        requestID: UUID,
        current: NotebookMiniAppDocumentContext,
        commit: @Sendable (MiniAppInvocation, MiniAppResult) async throws -> NotebookMiniAppCommitReceipt
    ) async throws -> NotebookMiniAppCommitReceipt {
        guard processing.insert(requestID).inserted else { throw NotebookMiniAppError.operationInProgress }
        defer { processing.remove(requestID) }
        let (request, result) = try read(requestID, current: current)
        guard result.status == .success,
              [.insert, .replaceSelection, .replaceDocument].contains(result.operation),
              result.operation == request.operation else { throw NotebookMiniAppError.unsupportedOperation }
        // Cancellation before dispatch means no write. Once dispatched, the host
        // must finish/recover its receipt; we do not infer whether a write happened.
        try Task.checkCancellation()
        let receipt = try await commit(request, result)
        guard receipt.requestID == requestID,
              exactMiniAppString(receipt.scopeID, current.scopeID),
              exactMiniAppString(receipt.documentID, current.documentID),
              exactMiniAppString(receipt.projectionID, current.projectionID),
              !receipt.revision.isEmpty else { throw NotebookMiniAppError.unverifiedCommit }
        _ = try bridge.acknowledgeResult(id: requestID, sourceAppID: sourceAppID)
        return receipt
    }

    /// Recover an already committed request after relaunch or later edits. The
    /// host callback is read-only: no new mutation, identity, or revision is made.
    /// Current revision may differ because the original edit already committed.
    /// Without a matching durable host receipt, the transport remains pending.
    @discardableResult
    public func recoverCommittedResult(
        requestID: UUID,
        current: NotebookMiniAppDocumentContext,
        recover: @Sendable (MiniAppInvocation, MiniAppResult) async throws -> NotebookMiniAppCommitReceipt?
    ) async throws -> NotebookMiniAppCommitReceipt {
        guard processing.insert(requestID).inserted else { throw NotebookMiniAppError.operationInProgress }
        defer { processing.remove(requestID) }
        guard exactMiniAppString(current.sourceAppID, sourceAppID),
              let request = try bridge.request(id: requestID),
              current.validatesIdentity(request) else { throw NotebookMiniAppError.wrongContext }
        guard let result = try bridge.result(id: requestID),
              result.status == .success, result.operation == request.operation,
              [.insert, .replaceSelection, .replaceDocument].contains(result.operation) else {
            throw NotebookMiniAppError.unsupportedOperation
        }
        guard let receipt = try await recover(request, result),
              receipt.requestID == requestID,
              exactMiniAppString(receipt.scopeID, current.scopeID),
              exactMiniAppString(receipt.documentID, current.documentID),
              exactMiniAppString(receipt.projectionID, current.projectionID),
              !receipt.revision.isEmpty,
              case .alreadyApplied = receipt.disposition else {
            throw NotebookMiniAppError.unverifiedCommit
        }
        _ = try bridge.acknowledgeResult(id: requestID, sourceAppID: sourceAppID)
        return receipt
    }

    /// Display/error/cancel results carry no document mutation. A failed presenter
    /// leaves the original result pending so the user can see it after reopening.
    public func presentResult(
        requestID: UUID,
        current: NotebookMiniAppDocumentContext,
        present: @Sendable (MiniAppResult) async throws -> Void
    ) async throws {
        guard processing.insert(requestID).inserted else { throw NotebookMiniAppError.operationInProgress }
        defer { processing.remove(requestID) }
        let (request, result) = try read(requestID, current: current)
        guard result.status != .success ||
                (request.operation == .display && result.operation == .display) else {
            throw NotebookMiniAppError.unsupportedOperation
        }
        try Task.checkCancellation()
        try await present(result)
        _ = try bridge.acknowledgeResult(id: requestID, sourceAppID: sourceAppID)
    }

    private func read(_ id: UUID, current: NotebookMiniAppDocumentContext)
        throws -> (MiniAppInvocation, MiniAppResult) {
        guard exactMiniAppString(current.sourceAppID, sourceAppID),
              let request = try bridge.request(id: id), current.validates(request) else {
            throw NotebookMiniAppError.wrongContext
        }
        guard let result = try bridge.result(id: id), result.requestID == id else {
            throw NotebookMiniAppError.missingResult
        }
        return (request, result)
    }
}

private func exactMiniAppString(_ lhs: String?, _ rhs: String?) -> Bool {
    switch (lhs, rhs) {
    case (nil, nil): return true
    case let (lhs?, rhs?): return lhs.utf8.elementsEqual(rhs.utf8)
    default: return false
    }
}

private func exactMiniAppSelection(_ lhs: MiniAppTextSelection?, _ rhs: MiniAppTextSelection?) -> Bool {
    switch (lhs, rhs) {
    case (nil, nil): return true
    case let (lhs?, rhs?):
        return lhs.location == rhs.location && lhs.length == rhs.length
            && exactMiniAppString(lhs.text, rhs.text)
            && lhs.blockIDs.count == rhs.blockIDs.count
            && zip(lhs.blockIDs, rhs.blockIDs).allSatisfy { exactMiniAppString($0.0, $0.1) }
    default: return false
    }
}
