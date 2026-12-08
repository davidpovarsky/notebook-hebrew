import Foundation

extension NotesSyncEngine {
    struct ExternalStoredLink: Codable {
        var reference: NotesSyncExternalDocumentReference
        var sourceHash: String
        var legacyCreatedAt: String?
    }

    struct ExternalPreparedCommit: Codable {
        var operation: NotesSyncExternalOperation
        var payloadHash: String
        /// nil is prepared/uncertain. A verified receipt is fsynced before reference cache and ACK.
        var receipt: NotesSyncExternalReceipt?
    }

    private struct ExternalMode: Codable {
        var schemaVersion = 3
        var binding: NotesSyncExternalBinding
    }

    /// Called inside the existing process lock. Local stores never acquire an external marker or
    /// change schema. External activation is allowed only in a fresh, separately selected state folder.
    func validateStorageMode() throws {
        let fm = FileManager.default
        let marker = stateFolder.appendingPathComponent("external-destination.json")
        guard let externalBinding else {
            guard !fm.fileExists(atPath: marker.path) else { throw NotesSyncExternalError.wrongDestination }
            return
        }
        if fm.fileExists(atPath: marker.path) {
            let bytes = try Data(contentsOf: marker)
            guard bytes.count <= 64 * 1024 else { throw NotesSyncExternalError.wrongDestination }
            let mode = try JSONDecoder().decode(ExternalMode.self, from: bytes)
            guard mode.schemaVersion == 3, mode.binding == externalBinding else {
                throw NotesSyncExternalError.wrongDestination
            }
        } else {
            let oldFiles = ["state.json", "session-v2.json", "pending.json", "entry-window.json"]
            guard !oldFiles.contains(where: { fm.fileExists(atPath: stateFolder.appendingPathComponent($0).path) }) else {
                throw NotesSyncExternalError.wrongDestination
            }
            let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
            try NotesSyncDurableFile.write(encoder.encode(ExternalMode(binding: externalBinding)), to: marker)
        }
        let stateURL = stateFolder.appendingPathComponent("state.json")
        if fm.fileExists(atPath: stateURL.path) {
            _ = try load()
        } else {
            // A crash during first activation can leave only the marker. Never adopt an intervening
            // old client's session or pending write, and never migrate an existing local store implicitly.
            guard !["session-v2.json", "pending.json", "entry-window.json"].contains(where: {
                fm.fileExists(atPath: stateFolder.appendingPathComponent($0).path)
            }) else { throw NotesSyncExternalError.wrongDestination }
            var state = State(); state.version = 3; state.externalBinding = externalBinding
            state.externalLinks = [:]
            try store(state)
        }
    }

    func sourceCount(createdAt: String, state: State) -> Int {
        if externalBinding != nil {
            return (state.externalLinks ?? [:]).values.filter { $0.legacyCreatedAt == createdAt }.count
        }
        return state.entries.values.filter { $0.legacyCreatedAt == createdAt }.count
    }

    func recordExternalInventory(_ inventory: [NotesSyncManifestItem]) throws {
        guard externalBinding != nil else { return }
        var state = try load()
        var identities: [String: Set<String>] = [:]
        for (id, link) in state.externalLinks ?? [:] {
            if let created = link.legacyCreatedAt { identities[created, default: []].insert(id) }
        }
        for item in inventory { identities[item.createdAt, default: []].insert(item.identity) }
        let observed = Set(identities.filter { $0.value.count > 1 }.map(\.key))
        let previous = Set(state.ambiguousCreationDates ?? [])
        if !observed.isSubset(of: previous) {
            state.ambiguousCreationDates = Array(previous.union(observed)).sorted()
            try store(state)
        }
    }

    /// Uses the verified native reference cache solely to select the existing supported Apple Notes
    /// append operation. It does not derive a filesystem path, add replacement/deletion, or clear leases.
    public func sourceID(forDocumentID documentID: String) throws -> String? {
        guard externalBinding != nil else { throw NotesSyncExternalError.wrongDestination }
        return try locked {
            let state = try load()
            let matches = (state.externalLinks ?? [:]).filter { NotesSyncExact.string($0.value.reference.documentID, documentID) }
            guard matches.count == 1, let match = matches.first else { return nil }
            if let created = match.value.legacyCreatedAt,
               !(state.ambiguousCreationDates ?? []).contains(created), sourceCount(createdAt: created, state: state) == 1 {
                return "created:" + created
            }
            return match.key.hasPrefix("created:") ? "legacy:" + match.key : match.key
        }
    }

    /// Commits a reserved batch through the existing native document authority. No network await holds
    /// flock. An uncertain prior attempt is recovered first; explicit confirmation is required before
    /// retrying an authoritatively absent operation, always with its original ID/hash/CAS bases.
    public func commitExternalBatch(_ prepared: NotesSyncBatchEnvelope, notes: [Note],
                                    using destination: any NotesSyncExternalDestination,
                                    confirmedPreviousRunEnded: Bool = false,
                                    now: Date = Date()) async throws -> NotesSyncBatchEnvelope {
        try await driveExternal(prepared, notes: notes, using: destination,
                                confirmedPreviousRunEnded: confirmedPreviousRunEnded, now: now)
    }

    /// Resolves a lost native ACK without re-exporting bytes or issuing a write. Unknown/notCommitted
    /// results retain the prepared operation and its lease. There is no timeout-based release.
    public func recoverExternalBatch(_ prepared: NotesSyncBatchEnvelope,
                                     using destination: any NotesSyncExternalDestination,
                                     now: Date = Date()) async throws -> NotesSyncBatchEnvelope {
        try await driveExternal(prepared, notes: nil, using: destination, confirmedPreviousRunEnded: false, now: now)
    }

    private enum ExternalAction {
        case acknowledged(NotesSyncBatchEnvelope)
        case pending(ExternalPreparedCommit, fresh: Bool)
    }

    private func driveExternal(_ prepared: NotesSyncBatchEnvelope, notes: [Note]?,
                               using destination: any NotesSyncExternalDestination,
                               confirmedPreviousRunEnded: Bool, now: Date) async throws -> NotesSyncBatchEnvelope {
        guard let binding = externalBinding, destination.binding == binding else { throw NotesSyncExternalError.wrongDestination }
        let generation = destination.sessionGeneration
        guard NotesSyncExternalBinding.valid(generation) else { throw NotesSyncExternalError.invalidBinding }
        guard let batchID = prepared.batchID else { throw NotesSyncBatchError.invalidBatch }
        guard !externalInFlight.contains(batchID) else { throw Failure.busy }
        externalInFlight.insert(batchID)
        defer { externalInFlight.remove(batchID) }
        let capabilities = destination.capabilities
        try validateCapabilities(capabilities, binding: binding)
        do {
            try await destination.validateSession()
            try validateAdapter(destination, binding: binding, generation: generation)
            let action = try locked {
                try prepareExternal(prepared, notes: notes, capabilities: capabilities, now: now)
            }
            switch action {
            case .acknowledged(let ack): return ack
            case .pending(let pending, let fresh):
                let operation = pending.operation
                let receipt: NotesSyncExternalReceipt
                if let saved = pending.receipt {
                    // This durable receipt already passed the negotiated acknowledgement check.
                    receipt = saved
                } else if fresh {
                    guard let notes else { throw NotesSyncExternalError.unresolvedOperation }
                    try validateExternalLimits(operation, capabilities: capabilities)
                    try Task.checkCancellation()
                    receipt = try await destination.commit(.init(operation: operation, notes: notes))
                } else {
                    switch try await destination.recover(operation) {
                    case .committed(let recovered): receipt = recovered
                    case .unknown: throw NotesSyncExternalError.unresolvedOperation
                    case .notCommitted:
                        guard let notes, confirmedPreviousRunEnded else { throw NotesSyncExternalError.confirmationRequired }
                        try validateExternalLimits(operation, capabilities: capabilities)
                        try await destination.validateSession()
                        try validateAdapter(destination, binding: binding, generation: generation)
                        try Task.checkCancellation()
                        receipt = try await destination.commit(.init(operation: operation, notes: notes))
                    }
                }
                try await destination.validateSession()
                try validateAdapter(destination, binding: binding, generation: generation)
                try validateExternalReceipt(receipt, operation: operation,
                    maximum: pending.receipt == nil ? capabilities.maximumAcknowledgement : nil)
                return try locked { try finishExternal(prepared, operation: operation, receipt: receipt, now: now) }
            }
        } catch {
            // Re-read after every suspension/failure. Never overwrite another caller's durable ACK,
            // cancellation request or committed receipt with a stale in-memory ledger.
            try? locked {
                guard var ledger = try loadSession(), ledger.sessionID == prepared.sessionID,
                      ledger.claim?.batchID == batchID, ledger.externalCommit != nil else { return }
                ledger.status = .retryableFailure; ledger.errorCode = "externalCommitUnresolved"; ledger.updatedAt = now
                try storeSession(ledger)
            }
            throw error
        }
    }

    private func validateAdapter(_ destination: any NotesSyncExternalDestination,
                                 binding: NotesSyncExternalBinding, generation: String) throws {
        guard destination.binding == binding, NotesSyncExact.string(destination.sessionGeneration, generation) else {
            throw NotesSyncExternalError.wrongDestination
        }
    }

    private func validateCapabilities(_ capabilities: NotesSyncExternalCapabilities,
                                      binding: NotesSyncExternalBinding) throws {
        guard capabilities.atomicSourceBinding, capabilities.durableIdempotentRecovery,
              capabilities.compareAndSwap, capabilities.preservesOpaqueContent,
              capabilities.maximumAcknowledgement.rank >= binding.requiredAcknowledgement.rank,
              capabilities.maximumAssetBytes >= 0, capabilities.maximumBatchBytes > 0 else {
            throw NotesSyncExternalError.unsupportedCapabilities
        }
    }

    private func externalContentHash(_ notes: [Note], batchID: String) throws -> String {
        guard notes.count <= 100,
              notes.allSatisfy({ $0.markdown.utf8.count <= 8 * 1024 * 1024 && $0.assets.count <= 10_000 }),
              externalByteCount(notes) <= 128 * 1024 * 1024 else { throw NotesSyncBatchError.invalidBatch }
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        return Self.hash(try encoder.encode(Snapshot(runID: batchID, completeInventory: false, notes: notes)))
    }

    private func externalByteCount(_ notes: [Note]) -> Int {
        notes.reduce(0) { $0 + $1.markdown.utf8.count + $1.assets.reduce(0) { $0 + $1.data.count } }
    }

    private func validateExternalLimits(_ operation: NotesSyncExternalOperation,
                                        capabilities: NotesSyncExternalCapabilities) throws {
        guard operation.byteCount <= capabilities.maximumBatchBytes,
              operation.items.allSatisfy({ $0.assets.allSatisfy { $0.byteCount <= capabilities.maximumAssetBytes } }) else {
            throw NotesSyncExternalError.unsupportedCapabilities
        }
    }

    private func validateExternalIntent(_ pending: ExternalPreparedCommit, claim: BatchClaim) throws {
        let operation = pending.operation
        func validHash(_ value: String) -> Bool {
            value.utf8.count == 64 && value.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) }
        }
        guard operation.hasSupportedContractVersion, operation.items.count == claim.items.count,
              Set(operation.items.map(\.sourceID)).count == operation.items.count,
              Set(operation.items.map(\.sourceID)) == Set(claim.items.map(\.identity)),
              operation.byteCount >= 0, operation.byteCount <= 128 * 1024 * 1024,
              validHash(operation.contentHash), pending.payloadHash == (try operation.payloadHash),
              operation.items.allSatisfy({ item in
                  validHash(item.sourceHash) && (item.previous?.isValid ?? true) && item.assets.count <= 10_000
                    && Set(item.assets.map { Data($0.sourceAlias.utf8) }).count == item.assets.count
                    && item.assets.allSatisfy { NotesSyncExternalBinding.valid($0.sourceAlias) && validHash($0.sha256)
                        && $0.byteCount >= 0 && $0.byteCount <= 128 * 1024 * 1024 }
              }) else { throw NotesSyncBatchError.invalidCheckpoint }
        if operation.contractVersion == NotesSyncExternalOperation.legacyContractVersion {
            guard operation.items.allSatisfy({ $0.originalSourceID == nil }) else {
                throw NotesSyncBatchError.invalidCheckpoint
            }
        } else {
            let claimedItems = Dictionary(uniqueKeysWithValues: claim.items.map { ($0.identity, $0) })
            guard operation.items.contains(where: { $0.originalSourceID != nil }),
                  operation.items.allSatisfy({ item in
                      if let originalID = item.originalSourceID,
                         originalID.isEmpty || originalID.utf8.count > 8_192 { return false }
                      return NotesSyncExact.optionalString(item.originalSourceID, claimedItems[item.sourceID]?.sourceID)
                  }) else { throw NotesSyncBatchError.invalidCheckpoint }
        }
    }

    private func prepareExternal(_ prepared: NotesSyncBatchEnvelope, notes: [Note]?,
                                  capabilities: NotesSyncExternalCapabilities, now: Date) throws -> ExternalAction {
        guard let binding = externalBinding, let batchID = prepared.batchID,
              var ledger = try loadSession(), ledger.sessionID == prepared.sessionID else { throw NotesSyncBatchError.unknownSession }
        let inputHash = try notes.map { try externalContentHash($0, batchID: batchID) }
        if let saved = ledger.receipts[batchID] {
            guard inputHash == nil || inputHash == saved.contentHash,
                  saved.envelope.externalReceipt?.binding == binding,
                  saved.envelope.leaseEpoch == prepared.leaseEpoch,
                  saved.envelope.manifestRevision == prepared.manifestRevision,
                  saved.selection == prepared.selectedEntries,
                  saved.envelope.captureFormat == prepared.captureFormat else { throw NotesSyncBatchError.changedReplay }
            return .acknowledged(saved.envelope)
        }
        let claim = try validate(prepared, ledger: ledger)
        if let pending = ledger.externalCommit {
            try validateExternalIntent(pending, claim: claim)
            guard pending.operation.binding == binding, pending.operation.operationID == batchID,
                  pending.operation.sessionID == ledger.sessionID, pending.operation.leaseEpoch == claim.leaseEpoch,
                  pending.operation.manifestRevision == ledger.manifestRevision,
                  pending.operation.contentHash == claim.contentHash,
                  inputHash == nil || inputHash == pending.operation.contentHash else { throw NotesSyncBatchError.changedReplay }
            return .pending(pending, fresh: false)
        }
        guard let notes, let contentHash = inputHash else { throw NotesSyncExternalError.unresolvedOperation }
        guard notes.count == claim.items.count, Set(notes.map(\.id)) == Set(claim.items.map(\.identity)) else {
            throw NotesSyncBatchError.missingExport
        }
        let metadata = Dictionary(uniqueKeysWithValues: claim.items.map { ($0.identity, $0) })
        guard notes.allSatisfy({ note in
            guard let item = metadata[note.id] else { return false }
            return NotesSyncExact.string(note.title, item.title) && NotesSyncExact.string(note.folder, item.folder)
                && note.legacyCreatedAt == item.createdAt
                && Set(note.assets.map { Data($0.path.utf8) }).count == note.assets.count
                && note.assets.allSatisfy { NotesSyncExternalBinding.valid($0.path) && $0.data.count <= capabilities.maximumAssetBytes }
        }), externalByteCount(notes) <= capabilities.maximumBatchBytes else {
            throw NotesSyncExternalError.unsupportedCapabilities
        }
        if let previousHash = claim.contentHash, previousHash != contentHash { throw NotesSyncBatchError.changedReplay }
        let state = try load()
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        let items = try notes.map { note in
            NotesSyncExternalItem(sourceID: note.id, originalSourceID: metadata[note.id]?.sourceID,
                sourceHash: Self.hash(try encoder.encode(note)),
                previous: state.externalLinks?[note.id]?.reference,
                assets: note.assets.map { .init(sourceAlias: $0.path, sha256: Self.hash($0.data), byteCount: $0.data.count) })
        }
        let contractVersion = items.contains(where: { $0.originalSourceID != nil })
            ? NotesSyncExternalOperation.originalSourceIDContractVersion : NotesSyncExternalOperation.legacyContractVersion
        let operation = NotesSyncExternalOperation(contractVersion: contractVersion, operationID: batchID, binding: binding,
            sessionID: ledger.sessionID, leaseEpoch: claim.leaseEpoch, manifestRevision: ledger.manifestRevision,
            contentHash: contentHash, items: items, byteCount: externalByteCount(notes))
        let pending = ExternalPreparedCommit(operation: operation, payloadHash: try operation.payloadHash, receipt: nil)
        try validateExternalIntent(pending, claim: claim)
        ledger.claim?.contentHash = contentHash; ledger.externalCommit = pending
        ledger.status = .committing; ledger.errorCode = nil; ledger.updatedAt = now
        try storeSession(ledger)
        return .pending(pending, fresh: true)
    }

    private func validateExternalReceipt(_ receipt: NotesSyncExternalReceipt, operation: NotesSyncExternalOperation,
                                         maximum: NotesSyncAcknowledgement?) throws {
        guard operation.hasSupportedContractVersion, receipt.operationID == operation.operationID,
              receipt.payloadHash == (try operation.payloadHash), receipt.binding == operation.binding,
              receipt.acknowledgement.rank >= operation.binding.requiredAcknowledgement.rank,
              maximum == nil || receipt.acknowledgement.rank <= maximum!.rank,
              receipt.completedAt.timeIntervalSince1970.isFinite,
              receipt.documents.count == operation.items.count,
              Set(receipt.documents.map(\.sourceID)) == Set(operation.items.map(\.sourceID)),
              Set(receipt.documents.map { Data($0.reference.documentID.utf8) }).count == receipt.documents.count,
              Set(receipt.documents.map { Data($0.reference.nativeObjectID.utf8) }).count == receipt.documents.count else {
            throw NotesSyncExternalError.invalidReceipt
        }
        let expected = Dictionary(uniqueKeysWithValues: operation.items.map { ($0.sourceID, $0) })
        for document in receipt.documents {
            guard let item = expected[document.sourceID], document.sourceHash == item.sourceHash,
                  document.reference.isValid, document.assets.count == item.assets.count,
                  Set(document.assets.map { Data($0.sourceAlias.utf8) }).count == document.assets.count else { throw NotesSyncExternalError.invalidReceipt }
            if let previous = item.previous {
                guard NotesSyncExact.string(document.reference.documentID, previous.documentID),
                      NotesSyncExact.string(document.reference.nativeObjectID, previous.nativeObjectID),
                      NotesSyncExact.string(document.reference.projectionID, previous.projectionID),
                      document.outcome != .created else { throw NotesSyncExternalError.invalidReceipt }
            }
            let assets = Dictionary(uniqueKeysWithValues: document.assets.map { (Data($0.sourceAlias.utf8), $0) })
            for asset in item.assets {
                guard let observed = assets[Data(asset.sourceAlias.utf8)], observed.sha256 == asset.sha256,
                      observed.byteCount == asset.byteCount, NotesSyncExternalBinding.valid(observed.nativeAssetID) else {
                    throw NotesSyncExternalError.invalidReceipt
                }
            }
        }
    }

    private func finishExternal(_ prepared: NotesSyncBatchEnvelope, operation: NotesSyncExternalOperation,
                                 receipt: NotesSyncExternalReceipt, now: Date) throws -> NotesSyncBatchEnvelope {
        guard var ledger = try loadSession(), ledger.sessionID == operation.sessionID else { throw NotesSyncBatchError.unknownSession }
        if let saved = ledger.receipts[operation.operationID] {
            guard saved.contentHash == operation.contentHash, saved.envelope.externalReceipt == receipt,
                  saved.envelope.captureFormat == prepared.captureFormat else {
                throw NotesSyncBatchError.changedReplay
            }
            return saved.envelope
        }
        let claim = try validate(prepared, ledger: ledger)
        guard let pending = ledger.externalCommit, pending.operation == operation,
              pending.receipt == nil || pending.receipt == receipt else { throw NotesSyncBatchError.changedReplay }
        try validateExternalIntent(pending, claim: claim)
        // The first durability boundary records proof of the native commit before touching the cache.
        ledger.externalCommit?.receipt = receipt
        try storeSession(ledger)
        #if DEBUG
        try externalCommittedReceiptFault?()
        #endif
        var state = try load()
        var links = state.externalLinks ?? [:]
        let metadata = Dictionary(uniqueKeysWithValues: claim.items.map { ($0.identity, $0) })
        for document in receipt.documents {
            guard !links.contains(where: { $0.key != document.sourceID
                && (NotesSyncExact.string($0.value.reference.documentID, document.reference.documentID)
                    || NotesSyncExact.string($0.value.reference.nativeObjectID, document.reference.nativeObjectID)) }) else {
                throw NotesSyncExternalError.invalidReceipt
            }
            links[document.sourceID] = .init(reference: document.reference, sourceHash: document.sourceHash,
                legacyCreatedAt: metadata[document.sourceID]?.createdAt)
        }
        state.externalLinks = links
        let counts = Dictionary(grouping: ledger.manifest, by: \.createdAt)
        let ambiguous = counts.filter { $0.value.count > 1 }.map(\.key)
        state.ambiguousCreationDates = Array(Set(state.ambiguousCreationDates ?? []).union(ambiguous)).sorted()
        try store(state)
        var summary = Receipt(runID: operation.operationID)
        summary.created = receipt.documents.filter { $0.outcome == .created }.count
        summary.updated = receipt.documents.filter { $0.outcome == .updated }.count
        summary.unchanged = receipt.documents.filter { $0.outcome == .unchanged }.count
        summary.completedAt = receipt.completedAt
        return try finishBatch(&ledger, claim: claim, contentHash: operation.contentHash, receipt: summary,
                              byteCount: operation.byteCount, externalReceipt: receipt, now: now)
    }
}
