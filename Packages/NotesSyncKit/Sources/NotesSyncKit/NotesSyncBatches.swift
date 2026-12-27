import Foundation

extension NotesSyncEngine {
    struct BatchClaim: Codable {
        var batchID: String
        var leaseEpoch: Int
        var items: [NotesSyncManifestItem]
        var selection: [NotesSyncSelectedEntry]
        var createdAt: Date
        var contentHash: String?
        var captureFormat: String? = nil
    }

    struct BatchCommit: Codable {
        var contentHash: String
        var envelope: NotesSyncBatchEnvelope
        var items: [NotesSyncManifestItem]
        var selection: [NotesSyncSelectedEntry]
    }

    struct SessionLedger: Codable {
        var schemaVersion = 2
        var sessionID: String
        var manifestRevision: String
        var manifest: [NotesSyncManifestItem]
        var committed: Set<String> = []
        var deferred: [String: String] = [:]
        var leaseEpoch = 0
        var batchNumber = 0
        var status: SyncPhase = .discovering
        var updatedAt = Date()
        var errorCode: String?
        var claim: BatchClaim?
        var receipts: [String: BatchCommit] = [:]
        var lastReceiptID: String?
        var consumedTriggers: [String: Int] = [:]
        var pauseRequested = false
        // Missing in older schema-2 ledgers; nil means no cancellation request.
        var cancelRequested: Bool?
        var suggestedBatchSize = 100
        /// Version of the capture used when this inventory was started.
        var captureFormat: String? = nil
    }

    private var sessionURL: URL { stateFolder.appendingPathComponent("session-v2.json") }

    func loadSession() throws -> SessionLedger? {
        do {
            guard let data = try NotesSyncDurableFile.readCheckpoint(at: sessionURL) else { return nil }
            guard data.count <= 32 * 1024 * 1024 else { throw NotesSyncBatchError.invalidCheckpoint }
            let ledger = try JSONDecoder().decode(SessionLedger.self, from: data)
            guard ledger.schemaVersion == 2, ledger.manifest.count <= 25_000 else {
                throw NotesSyncBatchError.invalidCheckpoint
            }
            let identities = Set(ledger.manifest.map(\.identity))
            guard identities.count == ledger.manifest.count, ledger.committed.isSubset(of: identities),
                  ledger.committed.isEmpty || FileManager.default.fileExists(atPath: stateURL.path),
                  ![.exporting, .committing].contains(ledger.status) || ledger.claim != nil,
                  ledger.status != .completed || (ledger.claim == nil && ledger.committed == identities),
                  receiptsMatch(ledger) else {
                throw NotesSyncBatchError.invalidCheckpoint
            }
            return ledger
        } catch { throw NotesSyncBatchError.invalidCheckpoint }
    }

    // A plausible count can still skip an unimported note if a committed identity was swapped.
    private func receiptsMatch(_ ledger: SessionLedger) -> Bool {
        var remaining = ledger.committed
        var lastID: String?
        for (id, commit) in ledger.receipts.sorted(by: { $0.value.envelope.leaseEpoch < $1.value.envelope.leaseEpoch }) {
            let ack = commit.envelope
            guard !commit.items.isEmpty, ack.sessionID == ledger.sessionID, ack.batchID == id,
                  ack.receipt?.runID == id, ack.manifestRevision == ledger.manifestRevision,
                  ack.leaseEpoch <= ledger.leaseEpoch else { return false }
            for item in commit.items {
                guard remaining.remove(item.identity) != nil else { return false }
            }
            guard ack.checkpoint == NotesSyncCheckpoint(sessionID: ledger.sessionID,
                manifestRevision: ledger.manifestRevision, cursor: ledger.committed.count - remaining.count,
                leaseEpoch: ack.leaseEpoch, receiptID: id) else { return false }
            lastID = id
        }
        return remaining.isEmpty && lastID == ledger.lastReceiptID
    }

    private func storeSession(_ ledger: SessionLedger) throws {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        try NotesSyncDurableFile.writeCheckpoint(encoder.encode(ledger), to: sessionURL)
    }

    private func archiveSession(_ ledger: SessionLedger) throws {
        let directory = stateFolder.appendingPathComponent("Sessions", isDirectory: true)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        try NotesSyncDurableFile.write(encoder.encode(ledger), to: directory.appendingPathComponent(ledger.sessionID + ".json"))
    }

    private func progress(_ ledger: SessionLedger, now: Date) -> NotesSyncProgress {
        let stale = ledger.claim != nil && now.timeIntervalSince(ledger.updatedAt) > 180
        let phase: SyncPhase = stale ? .stale : ledger.status
        return NotesSyncProgress(sessionID: ledger.sessionID, batchID: ledger.claim?.batchID,
            leaseEpoch: ledger.leaseEpoch, status: phase, committedCount: ledger.committed.count,
            totalCount: ledger.manifest.count, batchNumber: ledger.batchNumber, updatedAt: ledger.updatedAt,
            canResume: ledger.claim == nil && ledger.cancelRequested != true && [.paused, .waitingNext, .retryableFailure].contains(ledger.status),
            errorCode: ledger.errorCode, deferredCount: ledger.deferred.count, cancelRequested: ledger.cancelRequested,
            pauseRequested: ledger.pauseRequested ? true : nil)
    }

    private func envelope(_ ledger: SessionLedger, nextAction: String, selection: [NotesSyncSelectedEntry] = [],
                          receipt: Receipt? = nil, now: Date) -> NotesSyncBatchEnvelope {
        NotesSyncBatchEnvelope(sessionID: ledger.sessionID, batchID: ledger.claim?.batchID ?? receipt?.runID,
            leaseEpoch: ledger.leaseEpoch, manifestRevision: ledger.manifestRevision,
            selectedEntries: selection, selectedIndices: selection.map(\.index), status: progress(ledger, now: now).status,
            nextAction: nextAction,
            checkpoint: NotesSyncCheckpoint(sessionID: ledger.sessionID, manifestRevision: ledger.manifestRevision,
                cursor: ledger.committed.count, leaseEpoch: ledger.leaseEpoch, receiptID: ledger.lastReceiptID),
            receipt: receipt, progress: progress(ledger, now: now), captureFormat: ledger.claim?.captureFormat ?? ledger.captureFormat)
    }

    private func validateCheckpoint(_ checkpoint: NotesSyncCheckpoint?, ledger: SessionLedger?) throws {
        guard let checkpoint else { return }
        guard let ledger, checkpoint.schemaVersion == 2, checkpoint.sessionID == ledger.sessionID,
              checkpoint.manifestRevision == ledger.manifestRevision, checkpoint.cursor >= 0,
              checkpoint.cursor <= ledger.committed.count, checkpoint.leaseEpoch <= ledger.leaseEpoch,
              checkpoint.receiptID == nil || ledger.receipts[checkpoint.receiptID!] != nil else {
            throw NotesSyncBatchError.invalidCheckpoint
        }
    }

    /// Atomically reserves at most 100 identities. A second prepare gets no selection while any claim exists.
    /// An ordinal is only an ephemeral selector into this request's metadata; it is never the stored cursor.
    public func prepareBatch(_ request: NotesSyncPrepareRequest, batchSize: Int = 100, now: Date = Date()) throws -> NotesSyncBatchEnvelope {
        guard request.schemaVersion == 2, request.manifest.count <= 25_000,
              request.captureFormat == nil || request.captureFormat == "webarchive-v1" else { throw NotesSyncBatchError.invalidManifest }
        let inventory = try request.manifest.map { try $0.validated() }
        guard Set(inventory.map(\.identity)).count == inventory.count else { throw NotesSyncBatchError.ambiguousIdentity }
        let canonical = inventory.sorted { $0.identity < $1.identity }
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        let data = try encoder.encode(canonical)
        guard data.count <= 8 * 1024 * 1024 else { throw NotesSyncBatchError.invalidManifest }
        let revision = Self.hash(data)
        return try locked {
            var existing = try loadSession()
            try validateCheckpoint(request.checkpoint, ledger: existing)
            if let start = request.start {
                guard request.trigger == nil, request.captureFormat == "webarchive-v1", start.isValid(now: now) else {
                    throw NotesSyncBatchError.unknownSession
                }
                if let saved = existing, saved.consumedTriggers[start.requestID] != nil {
                    return envelope(saved, nextAction: saved.status == .completed ? "finish" : "wait", now: now)
                }
            }
            if let trigger = request.trigger {
                guard trigger.schemaVersion == 2, ["resume", "nextBatch"].contains(trigger.purpose),
                      UUID(uuidString: trigger.requestID) != nil,
                      let saved = existing, saved.sessionID == trigger.sessionID else { throw NotesSyncBatchError.unknownSession }
                guard saved.leaseEpoch == trigger.leaseEpoch else { throw NotesSyncBatchError.staleLease }
                if saved.consumedTriggers[trigger.requestID] != nil {
                    return envelope(saved, nextAction: saved.status == .completed ? "finish" : "wait", now: now)
                }
            }
            if let saved = existing, saved.claim != nil {
                return envelope(saved, nextAction: "wait", now: now)
            }
            if let saved = existing, saved.status == .paused || saved.status == .cancelled || saved.cancelRequested == true {
                return envelope(saved, nextAction: "wait", now: now)
            }
            if let saved = existing, saved.captureFormat == "webarchive-v1", request.captureFormat != saved.captureFormat {
                // Never downgrade an archive-first session to the lossy legacy shortcut.
                throw NotesSyncBatchError.invalidManifest
            }
            if let saved = existing, saved.status == .completed, saved.manifestRevision == revision,
               (saved.captureFormat == request.captureFormat || request.trigger != nil) {
                return envelope(saved, nextAction: "finish", now: now)
            }
            if let saved = existing,
               saved.status == .completed ||
               (saved.captureFormat == nil && request.captureFormat == "webarchive-v1" &&
                [.waitingNext, .retryableFailure].contains(saved.status)) ||
               (saved.status == .blocked && saved.errorCode == "sourceChanged" && saved.manifestRevision != revision) {
                try archiveSession(saved)
                existing = nil
            }
            var ledger = existing ?? SessionLedger(sessionID: UUID().uuidString, manifestRevision: revision, manifest: canonical, captureFormat: request.captureFormat)
            if ledger.status == .blocked { return envelope(ledger, nextAction: "wait", now: now) }
            let current = Dictionary(uniqueKeysWithValues: inventory.enumerated().map { ($0.element.identity, ($0.offset + 1, $0.element)) })
            var selected: [NotesSyncManifestItem] = []
            var selection: [NotesSyncSelectedEntry] = []
            var estimatedBytes = 0
            // Each rich archive is retained alongside its extracted assets, potentially
            // twice the transport size. Use a bounded initial window; actual successful
            // byte counts can shrink it further. Legacy batches remain unchanged.
            let richCapture = request.captureFormat == "webarchive-v1"
            let maximum = min(richCapture ? 8 : 100, max(1, min(batchSize, ledger.suggestedBatchSize)))
            for item in ledger.manifest where !ledger.committed.contains(item.identity) {
                guard let (index, candidate) = current[item.identity], item.revision == candidate.revision else {
                    ledger.deferred[item.identity] = "sourceChanged"
                    continue
                }
                ledger.deferred.removeValue(forKey: item.identity)
                let estimate = item.estimatedBytes ?? (richCapture ? 4 * 1024 * 1024 : 256 * 1024)
                if !selected.isEmpty && (selected.count >= maximum || estimatedBytes + estimate > 32 * 1024 * 1024) { break }
                selected.append(item)
                selection.append(NotesSyncSelectedEntry(index: index, exportBasename: "nsync-" + Self.hash(Data(item.identity.utf8))))
                estimatedBytes += estimate
            }
            if let trigger = request.trigger { ledger.consumedTriggers[trigger.requestID] = ledger.leaseEpoch }
            if let start = request.start { ledger.consumedTriggers[start.requestID] = ledger.leaseEpoch }
            ledger.updatedAt = now
            if selected.isEmpty {
                ledger.status = ledger.committed.count == ledger.manifest.count ? .completed : .blocked
                ledger.errorCode = ledger.status == .blocked ? "sourceChanged" : nil
                try storeSession(ledger)
                return envelope(ledger, nextAction: ledger.status == .completed ? "finish" : "wait", now: now)
            }
            ledger.leaseEpoch += 1
            ledger.batchNumber += 1
            ledger.status = .exporting
            ledger.errorCode = nil
            ledger.claim = BatchClaim(batchID: UUID().uuidString, leaseEpoch: ledger.leaseEpoch,
                items: selected, selection: selection, createdAt: now, captureFormat: request.captureFormat)
            try storeSession(ledger)
            return envelope(ledger, nextAction: "export", selection: selection, now: now)
        }
    }

    /// A stale delivery can be acknowledged without changing the ledger.
    /// Never return a selection or a continuation ACK from an obsolete trigger.
    public func obsoleteTriggerWait(_ trigger: NotesSyncTrigger, now: Date = Date()) throws -> NotesSyncBatchEnvelope? {
        try locked {
            guard let ledger = try loadSession(),
                  trigger.isObsolete(sessionID: ledger.sessionID, leaseEpoch: ledger.leaseEpoch) else { return nil }
            return envelope(ledger, nextAction: "wait", now: now)
        }
    }

    private func validate(_ envelope: NotesSyncBatchEnvelope, ledger: SessionLedger) throws -> BatchClaim {
        guard envelope.schemaVersion == 2, envelope.sessionID == ledger.sessionID,
              envelope.manifestRevision == ledger.manifestRevision else { throw NotesSyncBatchError.unknownSession }
        guard envelope.leaseEpoch == ledger.leaseEpoch else { throw NotesSyncBatchError.staleLease }
        guard let claim = ledger.claim, envelope.batchID == claim.batchID,
              claim.leaseEpoch == envelope.leaseEpoch, envelope.selectedEntries == claim.selection,
              envelope.captureFormat == claim.captureFormat else {
            throw NotesSyncBatchError.invalidBatch
        }
        return claim
    }

    /// Supplies authoritative metadata to a host's export converter, without accepting caller-provided titles.
    public func claimedItems(for envelope: NotesSyncBatchEnvelope) throws -> [NotesSyncManifestItem] {
        try locked {
            guard let ledger = try loadSession() else { throw NotesSyncBatchError.unknownSession }
            if let batchID = envelope.batchID, let receipt = ledger.receipts[batchID] {
                guard envelope.sessionID == ledger.sessionID,
                      envelope.leaseEpoch == receipt.envelope.leaseEpoch,
                      envelope.manifestRevision == receipt.envelope.manifestRevision,
                      envelope.selectedEntries == receipt.selection,
                      envelope.captureFormat == receipt.envelope.captureFormat else { throw NotesSyncBatchError.invalidBatch }
                return receipt.items
            }
            return try validate(envelope, ledger: ledger).items
        }
    }

    /// Uses the same process lock as legacy imports and the per-note journal. ACK is durable only after
    /// both imported files/state and the session receipt have been fsynced. Lost ACK can be replayed exactly.
    public func commitBatch(_ prepared: NotesSyncBatchEnvelope, notes: [Note], now: Date = Date()) throws -> NotesSyncBatchEnvelope {
        guard notes.count <= 100, notes.allSatisfy({ $0.markdown.utf8.count <= 8 * 1024 * 1024 && $0.assets.count <= 10_000 }),
              notes.reduce(0, { $0 + $1.markdown.utf8.count + $1.assets.reduce(0, { $0 + $1.data.count }) }) <= 128 * 1024 * 1024 else {
            throw NotesSyncBatchError.invalidBatch
        }
        guard let batchID = prepared.batchID else { throw NotesSyncBatchError.invalidBatch }
        let snapshot = Snapshot(runID: batchID, completeInventory: false, notes: notes)
        let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
        let contentHash = Self.hash(try encoder.encode(snapshot))
        return try locked {
            guard var ledger = try loadSession(), prepared.sessionID == ledger.sessionID else { throw NotesSyncBatchError.unknownSession }
            if let committed = ledger.receipts[batchID] {
                guard committed.contentHash == contentHash,
                      committed.envelope.leaseEpoch == prepared.leaseEpoch,
                      committed.envelope.manifestRevision == prepared.manifestRevision,
                      committed.selection == prepared.selectedEntries,
                      committed.envelope.captureFormat == prepared.captureFormat else { throw NotesSyncBatchError.changedReplay }
                return committed.envelope
            }
            let claim = try validate(prepared, ledger: ledger)
            guard notes.count == claim.items.count, Set(notes.map(\.id)) == Set(claim.items.map(\.identity)) else {
                throw NotesSyncBatchError.missingExport
            }
            let metadata = Dictionary(uniqueKeysWithValues: claim.items.map { ($0.identity, $0) })
            guard notes.allSatisfy({ note in
                guard let item = metadata[note.id] else { return false }
                return note.title == item.title && note.folder == item.folder && note.legacyCreatedAt == item.createdAt
            }) else { throw NotesSyncBatchError.invalidBatch }
            if let oldHash = claim.contentHash, oldHash != contentHash { throw NotesSyncBatchError.changedReplay }
            ledger.claim?.contentHash = contentHash
            ledger.status = .committing
            ledger.updatedAt = now
            try storeSession(ledger)
            do {
                let receipt = try applyUnlocked(snapshot)
                guard receipt.missingLocally == 0 else {
                    ledger.status = .blocked; ledger.errorCode = "missingLocalNote"; try storeSession(ledger)
                    throw NotesSyncBatchError.blocked
                }
                ledger.committed.formUnion(claim.items.map(\.identity))
                ledger.claim = nil
                ledger.lastReceiptID = batchID
                ledger.updatedAt = now
                ledger.errorCode = nil
                let byteCount = notes.reduce(0) { $0 + $1.markdown.utf8.count + $1.assets.reduce(0) { $0 + $1.data.count } }
                if byteCount > 32 * 1024 * 1024 {
                    ledger.suggestedBatchSize = max(1, min(ledger.suggestedBatchSize, notes.count * 32 * 1024 * 1024 / byteCount))
                }
                if ledger.cancelRequested == true {
                    ledger.status = .cancelled; ledger.cancelRequested = nil; ledger.pauseRequested = false
                    // Preserve this claim's epoch in its immutable ACK. A later explicit restart fences it.
                } else if ledger.pauseRequested { ledger.status = .paused; ledger.pauseRequested = false }
                else if ledger.committed.count == ledger.manifest.count { ledger.status = .completed }
                else if ledger.committed.count + ledger.deferred.count == ledger.manifest.count {
                    ledger.status = .blocked; ledger.errorCode = "sourceChanged"
                } else { ledger.status = .waitingNext }
                var result = envelope(ledger, nextAction: ledger.status == .completed ? "finish" : (ledger.status == .waitingNext ? "nextBatch" : "wait"), receipt: receipt, now: now)
                // A legacy session may be upgraded between batches. Preserve the exact
                // capture format of this claim in its immutable ACK for replay.
                result.captureFormat = claim.captureFormat
                ledger.receipts[batchID] = BatchCommit(contentHash: contentHash, envelope: result, items: claim.items, selection: claim.selection)
                try storeSession(ledger)
                return result
            } catch {
                if ledger.status != .blocked { ledger.status = .retryableFailure; ledger.errorCode = "commitInterrupted" }
                ledger.updatedAt = now
                try? storeSession(ledger)
                throw error
            }
        }
    }

    public func batchProgress(now: Date = Date()) throws -> NotesSyncProgress? {
        try locked { try loadSession().map { progress($0, now: now) } }
    }

    public func currentCheckpoint() throws -> NotesSyncCheckpoint? {
        try locked {
            guard let ledger = try loadSession() else { return nil }
            return envelope(ledger, nextAction: "wait", now: Date()).checkpoint
        }
    }

    public func pauseBatch(now: Date = Date()) throws -> NotesSyncProgress? {
        try locked {
            guard let ledger = try loadSession() else { return nil }
            return try pause(ledger, now: now)
        }
    }

    /// A Live Activity can outlive its session or lease. Validate and pause under
    /// the same durable lock so an old control cannot pause another writer.
    public func pauseBatch(sessionID: String, leaseEpoch: Int, now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard let ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            return try pause(ledger, now: now)
        }
    }

    private func pause(_ saved: SessionLedger, now: Date) throws -> NotesSyncProgress {
        var ledger = saved
        // Legacy and fenced pause actions share the same cooperative behavior.
        if ledger.status == .cancelled || ledger.cancelRequested == true { return progress(ledger, now: now) }
        if ledger.claim != nil { ledger.pauseRequested = true }
        else if ledger.status != .completed { ledger.status = .paused }
        ledger.updatedAt = now
        try storeSession(ledger)
        return progress(ledger, now: now)
    }

    public func resumeBatch(sessionID: String, leaseEpoch: Int, now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard var ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            guard ledger.claim == nil else { throw Failure.busy }
            guard ledger.status != .blocked && ledger.status != .completed && ledger.status != .cancelled,
                  ledger.cancelRequested != true else { throw NotesSyncBatchError.blocked }
            ledger.status = .waitingNext; ledger.pauseRequested = false; ledger.errorCode = nil; ledger.updatedAt = now
            // Fence duplicate taps/previous queued requests even before the next batch is prepared.
            ledger.leaseEpoch += 1
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// Only after the user confirms the previous Shortcut ended. Never called because a heartbeat is old.
    /// Existing imported data/journal are retained; the next claim has a newer fence, rejecting late writers.
    public func recoverInterruptedBatch(sessionID: String, leaseEpoch: Int, confirmedPreviousRunEnded: Bool,
                                        now: Date = Date()) throws -> NotesSyncProgress {
        guard confirmedPreviousRunEnded else { throw NotesSyncBatchError.confirmationRequired }
        return try locked {
            guard var ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            guard ledger.status != .completed && ledger.status != .cancelled,
                  ledger.cancelRequested != true else { throw NotesSyncBatchError.blocked }
            ledger.claim = nil; ledger.leaseEpoch += 1; ledger.status = .waitingNext
            ledger.pauseRequested = false; ledger.errorCode = nil; ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// Cancels only this exact inbound session. An active claim remains valid until it finishes;
    /// neither a stale heartbeat nor cancellation implies that the external writer has ended.
    public func requestCancellation(sessionID: String, leaseEpoch: Int,
                                    now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard var ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            if ledger.status == .completed || ledger.status == .cancelled || ledger.cancelRequested == true {
                return progress(ledger, now: now)
            }
            ledger.pauseRequested = false
            if ledger.claim != nil { ledger.cancelRequested = true }
            else {
                guard ledger.leaseEpoch < Int.max else { throw NotesSyncBatchError.invalidCheckpoint }
                ledger.status = .cancelled; ledger.cancelRequested = nil; ledger.leaseEpoch += 1
            }
            ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// Separate, explicit confirmation is required to retire an uncertain claim after cancellation.
    /// Imported files, partial journals, immutable receipts and the independent outbox are retained.
    public func confirmCancellationAfterRunEnded(sessionID: String, leaseEpoch: Int,
                                                 confirmedPreviousRunEnded: Bool,
                                                 now: Date = Date()) throws -> NotesSyncProgress {
        guard confirmedPreviousRunEnded else { throw NotesSyncBatchError.confirmationRequired }
        return try locked {
            guard var ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            if ledger.status == .cancelled { return progress(ledger, now: now) }
            guard ledger.cancelRequested == true, ledger.claim != nil else { throw NotesSyncBatchError.blocked }
            guard ledger.leaseEpoch < Int.max else { throw NotesSyncBatchError.invalidCheckpoint }
            ledger.claim = nil; ledger.leaseEpoch += 1; ledger.status = .cancelled
            ledger.cancelRequested = nil; ledger.pauseRequested = false; ledger.errorCode = nil; ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// Only an explicit user restart can leave cancelled. It keeps the same manifest, session and
    /// committed identities; queued/late triggers and the ordinary resume/recovery APIs cannot restart it.
    public func restartCancelledBatch(sessionID: String, leaseEpoch: Int, confirmedRestart: Bool,
                                      now: Date = Date()) throws -> NotesSyncProgress {
        guard confirmedRestart else { throw NotesSyncBatchError.restartConfirmationRequired }
        return try locked {
            guard var ledger = try loadSession(), ledger.sessionID == sessionID else { throw NotesSyncBatchError.unknownSession }
            guard ledger.leaseEpoch == leaseEpoch else { throw NotesSyncBatchError.staleLease }
            guard ledger.status == .cancelled, ledger.claim == nil else { throw NotesSyncBatchError.blocked }
            guard ledger.leaseEpoch < Int.max else { throw NotesSyncBatchError.invalidCheckpoint }
            ledger.leaseEpoch += 1
            ledger.status = ledger.committed.count == ledger.manifest.count ? .completed : .waitingNext
            ledger.cancelRequested = nil; ledger.pauseRequested = false; ledger.errorCode = nil; ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// A running shortcut may report a bounded heartbeat at safe boundaries. It cannot change the cursor.
    public func heartbeatBatch(_ prepared: NotesSyncBatchEnvelope, now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard var ledger = try loadSession() else { throw NotesSyncBatchError.unknownSession }
            _ = try validate(prepared, ledger: ledger)
            ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }

    /// Reads the authoritative SDK checkpoint and verifies the exact returned ACK before continuation.
    /// Authorizes the next-round notification; it does not mark that notification delivered or executed.
    public func authorizeContinuation(_ acknowledged: NotesSyncBatchEnvelope, now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard let ledger = try loadSession(), acknowledged.sessionID == ledger.sessionID else {
                throw NotesSyncBatchError.unknownSession
            }
            guard acknowledged.leaseEpoch == ledger.leaseEpoch, ledger.claim == nil else { throw NotesSyncBatchError.staleLease }
            guard acknowledged.checkpoint.sessionID == ledger.sessionID,
                  acknowledged.checkpoint.manifestRevision == ledger.manifestRevision,
                  acknowledged.checkpoint.cursor == ledger.committed.count,
                  acknowledged.checkpoint.leaseEpoch == ledger.leaseEpoch,
                  acknowledged.checkpoint.receiptID == ledger.lastReceiptID else { throw NotesSyncBatchError.invalidCheckpoint }
            if let receiptID = ledger.lastReceiptID {
                guard let stored = ledger.receipts[receiptID],
                      acknowledged.receipt?.runID == stored.envelope.receipt?.runID else { throw NotesSyncBatchError.invalidCheckpoint }
            } else {
                guard ledger.manifest.isEmpty, ledger.status == .completed else { throw NotesSyncBatchError.invalidCheckpoint }
            }
            return progress(ledger, now: now)
        }
    }

    public func recordBatchFailure(_ prepared: NotesSyncBatchEnvelope, errorCode: String = "exportFailed",
                                   now: Date = Date()) throws -> NotesSyncProgress {
        try locked {
            guard var ledger = try loadSession() else { throw NotesSyncBatchError.unknownSession }
            _ = try validate(prepared, ledger: ledger)
            if let claim = ledger.claim, claim.captureFormat == "webarchive-v1" {
                // A failed large batch is reduced only on an explicitly fenced recovery.
                ledger.suggestedBatchSize = max(1, min(ledger.suggestedBatchSize, claim.items.count / 2))
            }
            ledger.status = .retryableFailure
            ledger.errorCode = String(errorCode.prefix(80))
            ledger.updatedAt = now
            try storeSession(ledger)
            return progress(ledger, now: now)
        }
    }
}
