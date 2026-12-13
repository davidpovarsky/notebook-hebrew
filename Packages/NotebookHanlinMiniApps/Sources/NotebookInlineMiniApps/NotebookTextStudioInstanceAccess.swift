import CryptoKit
import Foundation
import HanlinMiniAppCore
import HanlinPlatformContracts
import HanlinTextStudioMiniApp
import NotebookKit

/// The registered Text Studio's document port, issued only from the original
/// native activation factory. It owns no document, runtime, store or writer.
@MainActor
public final class NotebookTextStudioInstanceAccess: HanlinMiniAppInstanceAccess {
    public let identity: HanlinMiniAppInstanceIdentity

    /// The last result actually returned by the original native writer. This
    /// transient diagnostic retains an applied effect if transport encoding
    /// fails; it is not authority, a replay journal or a durable receipt.
    public private(set) var lastNativeResult: NotebookEmbeddedContentStagingResult?

    private let native: NotebookEmbeddedContentAccess

    public init(native: NotebookEmbeddedContentAccess) throws {
        let content = try native.readContent()
        try Self.validatePayload(content)
        identity = try Self.identity(content.reference)
        self.native = native
    }

    /// Only the original producer creates or interprets its state schema.
    /// The native insertion owner supplies document/instance identities.
    public static func initialPayload(draft: String = "") throws -> Data {
        try NativeAppTextStudioInstancePayload.initialState(draft: draft)
    }

    /// Version 1 has no native identities inside its state. The original native
    /// duplicate transaction supplies new envelope identities; opaque app bytes,
    /// including unknown fields, remain exact. This is not an asset-retention ACK.
    public static func payloadForDuplicate(_ content: NotebookEmbeddedContent) throws -> Data {
        try validatePayload(content)
        return content.payload
    }

    public func requireCurrent() throws {
        try native.requireCurrent()
    }

    /// Synchronous authoritative presentation replacement uses the same native
    /// snapshot encoding as the asynchronous producer port.
    public func currentSnapshot() throws -> HanlinMiniAppInstanceSnapshot {
        try snapshot(native.readContent())
    }

    public func readState() async throws -> HanlinMiniAppInstanceSnapshot {
        try currentSnapshot()
    }

    public func requireSnapshot(_ snapshot: HanlinMiniAppInstanceSnapshot) throws {
        let reference = try reference(from: snapshot)
        try native.requireSnapshot(reference: reference, payload: snapshot.payload)
    }

    public func compareAndSwapState(_ mutation: HanlinMiniAppInstanceMutation) async
        -> HanlinMiniAppInstanceNativeOutcome {
        let expected: NotebookEmbeddedContentReference
        do {
            try requireCurrent()
            expected = try reference(from: mutation.expected)
            try NativeAppTextStudioInstancePayload.validate(mutation.replacementPayload)
        } catch {
            return .notApplied(nativeReason: String(describing: error))
        }

        // Mount/replacement checks require the CURRENT full snapshot. A writer
        // must instead retain the original current-operation replay rule, which
        // accepts the old expected reference for that one already-applied call.
        let result = native.stage(expected: expected, payload: mutation.replacementPayload,
            fallbackSummary: mutation.fallbackSummary, operationID: mutation.operationID)
        lastNativeResult = result
        switch result {
        case .notApplied(let error):
            return .notApplied(nativeReason: String(describing: error))
        case .unresolved(let error):
            return .unresolved(lastKnownCommit: nil, nativeReason: String(describing: error))
        case let .applied(content, commit):
            // Preserve the real native result before any fallible encoding.
            // Do not reread an editor which may have retired or changed again
            // in its synchronous original text-change callback.
            var deliveredCommit: HanlinMiniAppInstanceCommit?
            do {
                guard let actualOperation = commit.operationID else {
                    throw NotebookTextStudioInstanceAccessError.inconsistentNativeReceipt
                }
                deliveredCommit = try .init(identity: Self.identity(commit.reference),
                    operationID: actualOperation, nativeCommit: Self.encode(commit))
                guard actualOperation == mutation.operationID,
                      commit.reference == content.reference,
                      content.operationID == actualOperation,
                      content.payload == mutation.replacementPayload else {
                    throw NotebookTextStudioInstanceAccessError.inconsistentNativeReceipt
                }
                let applied = try snapshot(content)
                guard let deliveredCommit, deliveredCommit.identity == identity else {
                    throw NotebookTextStudioInstanceAccessError.inconsistentNativeReceipt
                }
                return .applied(snapshot: applied, commit: deliveredCommit,
                    durability: .unconfirmed(nativeReason:
                        "Staged in the original native editor; only its outer flush can confirm persistence."))
            } catch {
                return .unresolved(lastKnownCommit: deliveredCommit, nativeReason:
                    "The native edit was applied. Its original result is retained in lastNativeResult; delivery could not be encoded or reconciled: "
                    + String(describing: error))
            }
        }
    }

    /// An instance export is the ORIGINAL native Markdown fragment plus its
    /// existing document marker. It includes no unrelated note text and makes
    /// no disk-durability or asset-retention claim.
    public func exportInstance() async throws -> Data {
        let content = try native.readContent()
        try Self.validatePayload(content)
        guard try Self.identity(content.reference) == identity else {
            throw HanlinMiniAppInstanceError.foreignInstance
        }
        let source = try NotebookEmbeddedContentFormat.source(content, syntax: .markdown)
        let marker = NotebookEmbeddedContentFormat.documentMetadata(
            content.reference.documentID, syntax: .markdown)
        return Data((source + "\n\n" + marker + "\n").utf8)
    }

    private func snapshot(_ content: NotebookEmbeddedContent) throws -> HanlinMiniAppInstanceSnapshot {
        try Self.validatePayload(content)
        guard try Self.identity(content.reference) == identity else {
            throw HanlinMiniAppInstanceError.foreignInstance
        }
        return try .init(identity: identity, nativeReference: Self.encode(content.reference),
                         payload: content.payload)
    }

    private func reference(from snapshot: HanlinMiniAppInstanceSnapshot) throws
        -> NotebookEmbeddedContentReference {
        guard snapshot.identity == identity else {
            throw HanlinMiniAppInstanceError.foreignInstance
        }
        guard !snapshot.nativeReference.isEmpty,
              snapshot.nativeReference.count <= NotebookEmbeddedContent.maximumEncodedBlockBytes else {
            throw NotebookTextStudioInstanceAccessError.invalidNativeReference
        }
        let reference = try JSONDecoder().decode(
            NotebookEmbeddedContentReference.self, from: snapshot.nativeReference)
        // Only our complete owner encoding is accepted. Unknown reference keys,
        // omitted metadata and alternate encodings cannot silently be discarded.
        guard try Self.encode(reference) == snapshot.nativeReference,
              try Self.identity(reference) == identity else {
            throw NotebookTextStudioInstanceAccessError.invalidNativeReference
        }
        try NativeAppTextStudioInstancePayload.validate(snapshot.payload)
        let digest = SHA256.hash(data: snapshot.payload).map { String(format: "%02x", $0) }.joined()
        guard reference.payloadDigest.utf8.elementsEqual(digest.utf8) else {
            throw NotebookTextStudioInstanceAccessError.invalidNativeReference
        }
        return reference
    }

    private static func identity(_ reference: NotebookEmbeddedContentReference) throws
        -> HanlinMiniAppInstanceIdentity {
        .init(documentID: reference.documentID, instanceID: reference.instanceID,
              appID: try HanlinAppID(validating: reference.appID))
    }

    private static func validatePayload(_ content: NotebookEmbeddedContent) throws {
        guard content.payloadFormat == .textStudioState else {
            throw NotebookTextStudioInstanceAccessError.unsupportedPayloadFormat
        }
        try NativeAppTextStudioInstancePayload.validate(content.payload)
    }

    private static func encode<Value: Encodable>(_ value: Value) throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(value)
    }
}

public enum NotebookTextStudioInstanceAccessError: Error {
    case unsupportedPayloadFormat
    case invalidNativeReference
    case inconsistentNativeReceipt
}
