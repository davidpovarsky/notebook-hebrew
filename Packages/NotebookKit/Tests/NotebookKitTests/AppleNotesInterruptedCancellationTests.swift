#if os(macOS)
import Darwin
import Foundation
import NotesSyncKit
import XCTest
@testable import NotebookKit

/// Synthetic service boundary only. The parent observes the first host exit before starting recovery.
/// No Shortcut is invoked. The outbound operation stops at claim, before any dispatch.
@MainActor
final class AppleNotesInterruptedCancellationTests: XCTestCase {
    private struct Ledger: Decodable {
        struct Claim: Decodable {
            let batchID: String
            let leaseEpoch: Int
            let items: [NotesSyncManifestItem]
            let selection: [NotesSyncSelectedEntry]
            let contentHash: String?
        }
        struct Commit: Decodable { let envelope: NotesSyncBatchEnvelope }
        let sessionID, manifestRevision: String
        let manifest: [NotesSyncManifestItem]
        let leaseEpoch: Int
        let status: SyncPhase
        let claim: Claim?
        let cancelRequested: Bool?
        let committed: [String]
        let receipts: [String: Commit]
        let lastReceiptID: String?
    }

    // OutboundClaim is Equatable but its members are fileprivate. Read the actual persisted
    // generation and IDs independently, including across the process boundary.
    private struct Fence: Codable, Equatable {
        let outboxClaimGeneration: UUID
        let outboxLeaseIDs: [String]
    }

    private struct Marker: Codable {
        let pid, parent: Int32
        let suite, destinationID, batchID: String
        let checkpoint: NotesSyncCheckpoint
        let fence: Fence
    }

    private struct Exit: Codable {
        let pid, parent: Int32
        let suite: String
        let observedExit: Bool
        let returncode: Int
    }

    private func require(_ ok: Bool, _ stage: String) throws {
        guard ok else { throw NSError(domain: "REC08", code: 1, userInfo: [NSLocalizedDescriptionKey: stage]) }
    }

    func testConfirmEndedOwnerThenRestartOnlyB() async throws {
        let host = try AppleNotesTestHost(Self.self, prefix: "REC08-", timeout: 120)
        let id = host.id
        let suite = "REC08-" + id
        let fm = FileManager.default
        let root = host.root
        func url(_ name: String) -> URL { root.appendingPathComponent(name) }
        func save(_ data: Data, _ name: String) throws {
            try data.write(to: url(name), options: .withoutOverwriting)
        }
        guard let phase = host.role else {
            addTeardownBlock { try await host.cleanUp(suite: suite) }
            let owner = try host.start("arm")
            try await host.wait(for: owner, marker: "armed.json")
            let armed = try JSONDecoder().decode(Marker.self, from: Data(contentsOf: url("armed.json")))
            try require(armed.pid == owner.processIdentifier && armed.parent == getpid() &&
                        armed.suite == suite && owner.isRunning, "live owner")
            try await host.stop(owner)
            try require(!owner.isRunning, "owner still running")
            try require(owner.terminationReason == .uncaughtSignal && owner.terminationStatus == SIGKILL,
                        "owner did not exit by interruption")
            let exit = Exit(pid: owner.processIdentifier, parent: getpid(), suite: suite,
                            observedExit: !owner.isRunning, returncode: -Int(owner.terminationStatus))
            try save(try JSONEncoder().encode(exit), "exit.json")
            let recovery = try host.start("recover")
            try await host.wait(for: recovery)
            let done = try JSONDecoder().decode(Marker.self, from: Data(contentsOf: url("complete.json")))
            try require(done.pid == recovery.processIdentifier && done.parent == getpid() &&
                        done.suite == suite && done.destinationID == armed.destinationID &&
                        done.fence == armed.fence && done.batchID != armed.batchID &&
                        done.checkpoint.cursor == 2, "recovery host")
            return
        }
        let notes = url("Notes")
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: url("State"), managedRoot: notes,
                                            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        let marker = url("armed.json")
        if phase == "arm" {
            try fm.createDirectory(at: notes, withIntermediateDirectories: false)
            try service.chooseDestination(notes)
            service.batchSize = 1
        } else {
            try require(phase == "recover" && !fm.fileExists(atPath: url("expired.json").path), "phase")
            let exit = try JSONDecoder().decode(Exit.self, from: Data(contentsOf: url("exit.json")))
            let before = try JSONDecoder().decode(Marker.self, from: Data(contentsOf: marker))
            try require(exit.observedExit && exit.returncode == -SIGKILL && exit.pid == before.pid &&
                        exit.pid != getpid() && before.parent == getppid() && exit.parent == getppid() &&
                        before.suite == suite && exit.suite == suite && before.destinationID == service.destinationIdentifier,
                        "reaped owner and same destination")
        }
        try require(service.batchSize == 1 && service.hasDestination && service.isSyncEnabled &&
                    service.syncDirection == "both", "isolated destination")
        let folder = url("State").appendingPathComponent(service.destinationIdentifier)
        let session = folder.appendingPathComponent("session-v2.json")
        let state = folder.appendingPathComponent("state.json")
        let a = NotesSyncManifestItem(sourceID: "PAIR-A", title: "PAIR-A", createdAt: "2026-12-01T07:00:00Z")
        let b = NotesSyncManifestItem(sourceID: "PAIR-B", title: "PAIR-B", createdAt: "2026-12-01T07:01:00Z")
        let manifest = String(decoding: try JSONEncoder().encode([a, b]), as: UTF8.self)
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        encoder.dateEncodingStrategy = .iso8601
        func decode(_ data: Data) throws -> NotesSyncBatchEnvelope {
            try decoder.decode(NotesSyncBatchEnvelope.self, from: data)
        }
        func prepare(_ checkpoint: String, index: Int) async throws -> String {
            let request = try JSONSerialization.data(withJSONObject: [
                "schemaVersion": 2, "manifestJSON": manifest, "checkpointJSON": checkpoint
            ])
            let wire = try await service.prepareBatchSync(payload: String(decoding: request, as: UTF8.self))
            let batch = try decode(Data(wire.utf8))
            try require(batch.nextAction == "export" && batch.selectedIndices == [index] &&
                        batch.selectedEntries.map(\.index) == [index] && batch.receipt == nil, "single selection")
            return wire
        }
        func body(_ item: NotesSyncManifestItem) -> String { item.title + "\n\n" + suite + ":" + item.title + ":v1" }
        func commit(_ wire: String, _ item: NotesSyncManifestItem) async throws -> Data {
            let entry = try XCTUnwrap(try decode(Data(wire.utf8)).selectedEntries.first)
            let file = AppleNotesSyncEngine.ExportFile(name: entry.exportBasename + ".md", data: Data(body(item).utf8))
            let ack = try await service.commitBatchSync(payload: wire, files: [file])
            return Data(ack.utf8)
        }

        var reference: NotesSyncEngine.OutboundClaim?
        func outbox(_ stage: String) async throws -> Fence {
            let snapshot = try await service.pendingChangeSnapshot()
            let operation = try XCTUnwrap(snapshot.changes.first)
            let claim = try XCTUnwrap(snapshot.claim)
            if let reference { try require(reference == claim, stage + " changed claim") }
            reference = claim
            let bytes = try Data(contentsOf: state)
            let fence = try JSONDecoder().decode(Fence.self, from: bytes)
            let stored = try JSONDecoder().decode(NotesSyncEngine.State.self, from: bytes)
            try require(snapshot.changes.count == 1 && operation.id == id && operation.kind == .create &&
                        operation.title == "REC08" && operation.markdown == suite && operation.sourceNoteID == nil &&
                        operation.marker == "[notebook-sync:" + id + "]" && snapshot.undoableIDs.isEmpty &&
                        fence.outboxLeaseIDs == [id] && stored.acknowledged.isEmpty, stage + " outbound fence")
            let queue = try Data(contentsOf: url("queued.json"))
            try require(try encoder.encode(stored.outbox) == queue && encoder.encode(snapshot.changes) == queue,
                        stage + " original operation")
            if stage == "claimed" { try save(bytes, "claimed-state.json") }
            return fence
        }
        if phase == "arm" {
            let first = try await prepare("", index: 1)
            let firstBatch = try decode(Data(first.utf8))
            let ack = try await commit(first, a)
            let returned = try decode(ack)
            try require(firstBatch.checkpoint.cursor == 0 && firstBatch.batchID == returned.batchID &&
                        returned.checkpoint.cursor == 1 && returned.status == .waitingNext, "A committed")
            try save(ack, "ack-A.json")
            try await service.enqueue(kind: .create, id: nil, title: "REC08", markdown: suite, requestID: id)
            let pending = try await service.pendingChangeSnapshot()
            try require(pending.changes.map(\.id) == [id] && pending.undoableIDs == [id] && pending.claim == nil,
                        "pending before claim")
            try save(try encoder.encode(pending.changes), "queued.json")
            let claimed = try await service.claimPending()
            try require(claimed.map(\.id) == [id], "claimed once")
            try require(try encoder.encode(claimed) == encoder.encode(pending.changes), "original operation")
            _ = try await outbox("claimed")
            let second = try await prepare(returned.checkpoint.canonicalJSON(), index: 2)
            try save(Data(second.utf8), "original-B.json")
        }
        let ackA = try Data(contentsOf: url("ack-A.json"))
        let first = try decode(ackA)
        let idA = try XCTUnwrap(first.batchID)
        let old = try decode(Data(contentsOf: url("original-B.json")))
        let oldID = try XCTUnwrap(old.batchID)
        var expected = first.checkpoint
        expected.leaseEpoch += 1
        try require(first.receipt?.runID == idA && first.receipt?.created == 1 && expected.receiptID == idA &&
                    oldID != idA && old.checkpoint == expected && old.sessionID == first.sessionID &&
                    old.leaseEpoch == expected.leaseEpoch && old.selectedIndices == [2], "owned B")
        let baseline = try Data(contentsOf: url("claimed-state.json"))
        let fence = try JSONDecoder().decode(Fence.self, from: baseline)

        func inspect(_ stage: String, _ status: SyncPhase, claim: NotesSyncBatchEnvelope? = nil,
                     pending: Bool = false, finalACK: Data? = nil) async throws -> Data {
            let checkpoint = try await service.batchCheckpointJSON()
            try require(try checkpoint == expected.canonicalJSON(), stage + " checkpoint")
            let bytes = try Data(contentsOf: session)
            if stage == "pending" { try save(bytes, "pending-ledger.json") }
            let ledger = try JSONDecoder().decode(Ledger.self, from: bytes)
            let items = finalACK == nil ? [a] : [a, b]
            try require(ledger.manifest == [a, b] && ledger.manifestRevision == first.manifestRevision &&
                        ledger.sessionID == first.sessionID && ledger.leaseEpoch == expected.leaseEpoch &&
                        ledger.status == status && (ledger.cancelRequested == true) == pending &&
                        Set(ledger.committed) == Set(items.map(\.identity)) && ledger.receipts.count == items.count &&
                        ledger.lastReceiptID == expected.receiptID, stage + " ledger")
            try require(try encoder.encode(XCTUnwrap(ledger.receipts[idA]).envelope) == ackA, stage + " immutable A")
            if let finalACK {
                let key = try XCTUnwrap(expected.receiptID)
                try require(try encoder.encode(XCTUnwrap(ledger.receipts[key]).envelope) == finalACK, "B ACK")
            }
            if let claim {
                let live = try XCTUnwrap(ledger.claim)
                try require(live.batchID == claim.batchID && live.leaseEpoch == expected.leaseEpoch &&
                            live.selection == claim.selectedEntries && live.items == [b] && live.contentHash == nil &&
                            claim.checkpoint == expected, stage + " B uncommitted")
            } else { try require(ledger.claim == nil, stage + " unexpected inbound claim") }
            let current = try await outbox(stage)
            try require(current == fence, stage + " changed generation")
            let data = try Data(contentsOf: state)
            if finalACK == nil { try require(data == baseline, stage + " changed import/outbox state") }
            let imported = try JSONDecoder().decode(NotesSyncEngine.State.self, from: data)
            let original = try JSONDecoder().decode(NotesSyncEngine.State.self, from: baseline)
            try require(Set(imported.entries.keys) == Set(items.map(\.identity)) &&
                        imported.entries[a.identity]?.path == original.entries[a.identity]?.path, stage + " identities")
            var files = [Data]()
            for path in try fm.subpathsOfDirectory(atPath: notes.path) {
                let file = notes.appendingPathComponent(path)
                let info = try file.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey])
                try require(info.isSymbolicLink != true, "unexpected symlink")
                if info.isRegularFile == true { files.append(try Data(contentsOf: file)) }
            }
            try require(files.count == items.count, stage + " inventory")
            for item in items {
                let converted = AppleNotesImport.convert(body(item), title: item.title) { _ in nil }
                try require(files.filter { $0 == Data(converted.utf8) }.count == 1, stage + " file bytes")
            }
            return bytes
        }

        func event(_ batchID: String) -> Marker {
            Marker(pid: getpid(), parent: getppid(), suite: suite, destinationID: service.destinationIdentifier,
                   batchID: batchID, checkpoint: expected, fence: fence)
        }
        if phase == "arm" {
            _ = try await inspect("prepared", .exporting, claim: old)
            let pending = try await service.requestBatchCancellation(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch)
            try require(pending.cancelRequested == true && pending.batchID == oldID && !pending.canResume &&
                        pending.committedCount == 1 && pending.leaseEpoch == old.leaseEpoch, "cancel pending")
            _ = try await inspect("pending", .exporting, claim: old, pending: true)
            try require(defaults.synchronize(), "persist suite")
            try encoder.encode(event(oldID)).write(to: marker, options: .atomic)
            defer {
                do { try fm.moveItem(at: marker, to: url("expired.json")) }
                catch { XCTFail("Could not expire the owner marker: \(error)") }
            }
            try await Task.sleep(nanoseconds: 120_000_000_000)
            return XCTFail("No interruption observed")
        }

        let armed = try JSONDecoder().decode(Marker.self, from: Data(contentsOf: marker))
        try require(armed.batchID == oldID && armed.fence == fence && armed.checkpoint == expected, "exit boundary")
        let cold = try await inspect("cold", .exporting, claim: old, pending: true)
        try require(try cold == Data(contentsOf: url("pending-ledger.json")), "cold pending")
        func reject(_ stage: String, _ error: NotesSyncBatchError, unchanged: Data,
                    action: @MainActor () async throws -> NotesSyncProgress) async throws {
            do {
                _ = try await action()
                throw NSError(domain: "REC08 unexpected acceptance " + stage, code: 2)
            } catch let failure as NotesSyncBatchError {
                try require(failure == error, stage + " rejection")
            }
            let active = unchanged == cold
            let after = try await inspect(stage, active ? .exporting : .cancelled,
                                          claim: active ? old : nil, pending: active)
            try require(after == unchanged, stage + " mutation")
        }
        try await reject("unconfirmed", .confirmationRequired, unchanged: cold) {
            try await service.confirmBatchCancellation(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch,
                                                        confirmedPreviousRunEnded: false)
        }
        try await reject("premature", .blocked, unchanged: cold) {
            try await service.restartCancelledBatch(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch,
                                                     confirmedRestart: true)
        }
        let cancelled = try await service.confirmBatchCancellation(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch,
                                                                    confirmedPreviousRunEnded: true)
        expected.leaseEpoch += 1
        try require(cancelled.sessionID == first.sessionID && cancelled.leaseEpoch == expected.leaseEpoch &&
                    cancelled.status == .cancelled && !cancelled.canResume && cancelled.batchID == nil &&
                    cancelled.committedCount == 1 && cancelled.cancelRequested != true, "confirmed cancellation")
        let stopped = try await inspect("cancelled", .cancelled)
        try await reject("no-restart", .restartConfirmationRequired, unchanged: stopped) {
            try await service.restartCancelledBatch(sessionID: old.sessionID, leaseEpoch: cancelled.leaseEpoch,
                                                     confirmedRestart: false)
        }
        try await reject("stale", .staleLease, unchanged: stopped) {
            try await service.restartCancelledBatch(sessionID: old.sessionID, leaseEpoch: old.leaseEpoch,
                                                     confirmedRestart: true)
        }
        let restarted = try await service.restartCancelledBatch(sessionID: old.sessionID, leaseEpoch: cancelled.leaseEpoch,
                                                                 confirmedRestart: true)
        expected.leaseEpoch += 1
        try require(restarted.sessionID == first.sessionID && restarted.leaseEpoch == expected.leaseEpoch &&
                    restarted.status == .waitingNext && restarted.canResume && restarted.batchID == nil &&
                    restarted.committedCount == 1 && restarted.totalCount == 2, "explicit restart")
        _ = try await inspect("restarted", .waitingNext)
        let wire = try await prepare(expected.canonicalJSON(), index: 2)
        let fresh = try decode(Data(wire.utf8))
        let idB = try XCTUnwrap(fresh.batchID)
        expected.leaseEpoch += 1
        try require(idB != oldID && idB != idA && fresh.sessionID == first.sessionID &&
                    fresh.leaseEpoch == expected.leaseEpoch && fresh.selectedEntries == old.selectedEntries,
                    "only unfinished B with new lease")
        _ = try await inspect("selected", .exporting, claim: fresh)
        let ackB = try await commit(wire, b)
        let last = try decode(ackB)
        expected.cursor = 2
        expected.receiptID = idB
        try require(last.checkpoint == expected && last.batchID == idB && last.sessionID == first.sessionID &&
                    last.receipt?.runID == idB && last.receipt?.created == 1 &&
                    last.status == .completed && last.nextAction == "finish" && last.progress.committedCount == 2,
                    "final B ACK")
        let reclaimed = try await service.claimPending()
        try require(reclaimed.isEmpty, "outbound operation still fenced")
        _ = try await inspect("finished", .completed, finalACK: ackB)
        try save(try encoder.encode(event(idB)), "complete.json")
    }
}
#endif
