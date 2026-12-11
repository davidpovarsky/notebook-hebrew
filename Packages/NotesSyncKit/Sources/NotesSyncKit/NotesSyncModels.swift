import Foundation

public enum SyncPhase: String, Codable, Sendable {
    case idle, discovering, exporting, committing, acknowledged, waitingNext, completed
    case paused, stale, blocked, retryableFailure, cancelled
}

public struct NotesSyncProgress: Codable, Sendable {
    public var sessionID: String
    public var batchID: String?
    public var leaseEpoch: Int
    public var status: SyncPhase
    public var committedCount: Int
    public var totalCount: Int?
    public var batchNumber: Int
    public var updatedAt: Date
    public var canResume: Bool
    public var errorCode: String?
    public var deferredCount: Int
    /// Optional for schema-2 receipts written before cancellation was supported.
    public var cancelRequested: Bool?
    /// A cooperative pause keeps an active writer until its durable ACK.
    /// Optional so older saved receipts and clients remain compatible.
    public var pauseRequested: Bool? = nil
}

/// Metadata only. Native IDs may be supplied only if the source actually exposes one.
/// The fallback matches the legacy importer and never treats a timestamp alone as an identity.
public struct NotesSyncManifestItem: Codable, Sendable, Equatable {
    public var sourceID: String?
    public var title: String
    public var folder: String
    public var createdAt: String
    public var modifiedAt: String?
    public var estimatedBytes: Int?

    public init(sourceID: String? = nil, title: String, folder: String = "", createdAt: String,
                modifiedAt: String? = nil, estimatedBytes: Int? = nil) {
        self.sourceID = sourceID; self.title = title; self.folder = folder
        self.createdAt = NotesSyncEngine.canonicalCreationDate(createdAt) ?? createdAt
        self.modifiedAt = modifiedAt; self.estimatedBytes = estimatedBytes
    }

    public var identity: String {
        if let sourceID, !sourceID.isEmpty {
            return "native:" + NotesSyncEngine.hash(Data(sourceID.utf8))
        }
        let date = createdAt // Canonicalized once at init/validation; never parse dates inside a sort comparator.
        return "legacy:" + NotesSyncEngine.hash(Data((date + "\u{0}" + folder + "\u{0}" + title).utf8))
    }

    var revision: String {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        return NotesSyncEngine.hash((try? encoder.encode(self)) ?? Data())
    }

    func validated() throws -> Self {
        guard title.utf8.count <= 8192, folder.utf8.count <= 8192,
              (sourceID?.utf8.count ?? 0) <= 8192,
              !title.contains("\u{0}"), !folder.contains("\u{0}"),
              let canonical = NotesSyncEngine.canonicalCreationDate(createdAt),
              estimatedBytes == nil || (estimatedBytes! >= 0 && estimatedBytes! <= 128 * 1024 * 1024),
              modifiedAt == nil || modifiedAt == "" || NotesSyncEngine.canonicalCreationDate(modifiedAt!) != nil else {
            throw NotesSyncBatchError.invalidManifest
        }
        var value = self
        value.createdAt = canonical
        if let modifiedAt, !modifiedAt.isEmpty { value.modifiedAt = NotesSyncEngine.canonicalCreationDate(modifiedAt) }
        else { value.modifiedAt = nil }
        if value.sourceID == "" { value.sourceID = nil }
        return value
    }
}

public struct NotesSyncCheckpoint: Codable, Sendable, Equatable {
    public var schemaVersion = 2
    public var sessionID: String
    public var manifestRevision: String
    /// The count is diagnostic; selection is always by the persisted identity set.
    public var cursor: Int
    public var leaseEpoch: Int
    public var receiptID: String?

    public init(sessionID: String, manifestRevision: String, cursor: Int, leaseEpoch: Int, receiptID: String? = nil) {
        self.sessionID = sessionID; self.manifestRevision = manifestRevision
        self.cursor = cursor; self.leaseEpoch = leaseEpoch; self.receiptID = receiptID
    }

    public func canonicalJSON() throws -> String {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        return String(decoding: try encoder.encode(self), as: UTF8.self)
    }
}

public struct NotesSyncTrigger: Codable, Sendable {
    public var schemaVersion = 2
    public var purpose: String
    public var sessionID: String
    public var leaseEpoch: Int
    public var requestID: String
    public init(purpose: String, sessionID: String, leaseEpoch: Int, requestID: String) {
        self.purpose = purpose; self.sessionID = sessionID; self.leaseEpoch = leaseEpoch; self.requestID = requestID
    }

    /// A delayed trigger cannot reserve a current writer. Only the same session
    /// and a strictly older, valid epoch qualify for benign retirement.
    public func isObsolete(sessionID currentSessionID: String, leaseEpoch currentEpoch: Int) -> Bool {
        schemaVersion == 2 && ["resume", "nextBatch"].contains(purpose) &&
        UUID(uuidString: requestID) != nil && UUID(uuidString: sessionID) != nil &&
        sessionID == currentSessionID && leaseEpoch >= 0 && leaseEpoch < currentEpoch
    }
}

public struct NotesSyncStartRequest: Codable, Sendable {
    public var schemaVersion = 2
    public var purpose = "start"
    public var destinationID: String
    public var requestID: String
    public var expiresAtUnix: Double
    public init(destinationID: String, requestID: String, expiresAtUnix: Double) {
        self.destinationID = destinationID; self.requestID = requestID; self.expiresAtUnix = expiresAtUnix
    }
    public func isValid(now: Date) -> Bool {
        schemaVersion == 2 && purpose == "start" && UUID(uuidString: requestID) != nil &&
        !destinationID.isEmpty && destinationID.utf8.count <= 256 &&
        expiresAtUnix.isFinite && expiresAtUnix >= now.timeIntervalSince1970 &&
        expiresAtUnix <= now.timeIntervalSince1970 + 15 * 60
    }
}

public struct NotesSyncPrepareRequest: Decodable, Sendable {
    public var schemaVersion: Int
    public var manifest: [NotesSyncManifestItem]
    public var checkpoint: NotesSyncCheckpoint?
    public var trigger: NotesSyncTrigger?
    public var captureFormat: String?
    public var start: NotesSyncStartRequest?

    public init(manifest: [NotesSyncManifestItem], checkpoint: NotesSyncCheckpoint? = nil, trigger: NotesSyncTrigger? = nil, captureFormat: String? = nil, start: NotesSyncStartRequest? = nil) {
        schemaVersion = 2; self.manifest = manifest; self.checkpoint = checkpoint; self.trigger = trigger; self.captureFormat = captureFormat; self.start = start
    }

    enum CodingKeys: String, CodingKey { case schemaVersion, manifest, checkpoint, trigger, manifestJSON, checkpointJSON, triggerJSON, captureFormat }
    public init(from decoder: Decoder) throws {
        let values = try decoder.container(keyedBy: CodingKeys.self)
        schemaVersion = try values.decode(Int.self, forKey: .schemaVersion)
        captureFormat = try values.decodeIfPresent(String.self, forKey: .captureFormat)
        if let text = try values.decodeIfPresent(String.self, forKey: .manifestJSON) {
            guard text.utf8.count <= 8 * 1024 * 1024 else { throw NotesSyncBatchError.invalidManifest }
            manifest = try JSONDecoder().decode([NotesSyncManifestItem].self, from: Data(text.utf8))
        } else { manifest = try values.decode([NotesSyncManifestItem].self, forKey: .manifest) }
        if let text = try values.decodeIfPresent(String.self, forKey: .checkpointJSON), !text.isEmpty {
            guard text.utf8.count <= 64 * 1024 else { throw NotesSyncBatchError.invalidCheckpoint }
            do { checkpoint = try JSONDecoder().decode(NotesSyncCheckpoint.self, from: Data(text.utf8)) }
            catch { throw NotesSyncBatchError.invalidCheckpoint }
        }
        if let text = try values.decodeIfPresent(String.self, forKey: .triggerJSON), !text.isEmpty {
            guard text.utf8.count <= 64 * 1024 else { throw NotesSyncBatchError.unknownSession }
            let data = Data(text.utf8)
            if let initial = try? JSONDecoder().decode(NotesSyncStartRequest.self, from: data), initial.purpose == "start" {
                start = initial
            } else {
                trigger = try JSONDecoder().decode(NotesSyncTrigger.self, from: data)
            }
        }
        if values.contains(.checkpoint), try !values.decodeNil(forKey: .checkpoint) {
            if let text = try? values.decode(String.self, forKey: .checkpoint) {
                guard !text.isEmpty, text.utf8.count <= 64 * 1024 else { throw NotesSyncBatchError.invalidCheckpoint }
                do { checkpoint = try JSONDecoder().decode(NotesSyncCheckpoint.self, from: Data(text.utf8)) }
                catch { throw NotesSyncBatchError.invalidCheckpoint }
            } else { checkpoint = try values.decode(NotesSyncCheckpoint.self, forKey: .checkpoint) }
        }
        if values.contains(.trigger), try !values.decodeNil(forKey: .trigger) {
            let container = try values.nestedContainer(keyedBy: TriggerKeys.self, forKey: .trigger)
            if !container.allKeys.isEmpty { trigger = try values.decode(NotesSyncTrigger.self, forKey: .trigger) }
        }
        guard start == nil || trigger == nil else { throw NotesSyncBatchError.unknownSession }
    }
    enum TriggerKeys: String, CodingKey { case schemaVersion, purpose, sessionID, leaseEpoch, requestID }
}

public struct NotesSyncSelectedEntry: Codable, Sendable, Equatable {
    /// Only valid for the metadata snapshot passed in this specific prepare call.
    public var index: Int
    public var exportBasename: String
    public init(index: Int, exportBasename: String) { self.index = index; self.exportBasename = exportBasename }
}

public struct NotesSyncBatchEnvelope: Codable, Sendable {
    public var schemaVersion = 2
    public var sessionID: String
    public var batchID: String?
    public var leaseEpoch: Int
    public var manifestRevision: String
    public var selectedEntries: [NotesSyncSelectedEntry]
    public var selectedIndices: [Int]
    public var status: SyncPhase
    /// export, wait, nextBatch or finish. A notification delivery is never an acknowledgement.
    public var nextAction: String
    public var checkpoint: NotesSyncCheckpoint
    public var receipt: NotesSyncEngine.Receipt?
    public var progress: NotesSyncProgress
    /// Optional on old schema-2 envelopes. Bound to the reserved claim, not caller preference.
    public var captureFormat: String? = nil
    /// Present only for an external native destination; carries the actual acknowledgement level.
    public var externalReceipt: NotesSyncExternalReceipt? = nil
}

public enum NotesSyncBatchError: Error, LocalizedError {
    case invalidManifest, ambiguousIdentity, invalidCheckpoint, unknownSession, staleLease
    case invalidBatch, changedReplay, missingExport, sourceChanged, confirmationRequired, restartConfirmationRequired, blocked
    public var errorDescription: String? {
        switch self {
        case .invalidManifest: return "The Notes inventory is invalid or too large."
        case .ambiguousIdentity: return "Two notes have the same source identity. Their contents were preserved; choose a smaller source folder."
        case .invalidCheckpoint: return "The saved sync checkpoint does not match the app ledger. It was not reset."
        case .unknownSession: return "This sync session is no longer current. Open Notes Sync settings."
        case .staleLease: return "This sync request belongs to an older run. No changes were applied."
        case .invalidBatch: return "The note batch does not match its reserved identities."
        case .changedReplay: return "A completed batch was retried with different contents. No changes were applied."
        case .missingExport: return "A selected note was not exported. The batch was not acknowledged."
        case .sourceChanged: return "Some notes changed during export. Run sync again to import their latest versions."
        case .confirmationRequired: return "Confirm that the previous shortcut has ended before recovering this batch."
        case .restartConfirmationRequired: return "Confirm that you want to restart this cancelled sync."
        case .blocked: return "Sync needs attention before it can continue."
        }
    }
}
