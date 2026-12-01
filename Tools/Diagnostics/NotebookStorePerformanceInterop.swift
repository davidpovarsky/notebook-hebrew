// Compile separately against the shipping and candidate NotesSyncKit modules. Each invocation
// runs in a fresh process against a synthetic directory supplied by the caller.
import Foundation
import NotesSyncKit

enum Check: Error { case expectedInterruption, mismatch(String) }
func require(_ condition: Bool, _ message: String) throws {
    if !condition { throw Check.mismatch(message) }
}

@main enum StoreInterop {
    static func main() async throws {
        let mode = CommandLine.arguments[1]
        let root = URL(fileURLWithPath: CommandLine.arguments[2], isDirectory: true)
        let state = root.appendingPathComponent("State")
        let notes = root.appendingPathComponent("Notes")
        let engine = NotesSyncEngine(destination: notes, stateFolder: state) { text, title, _ in
            if mode == "interrupt", title == "Second" { throw Check.expectedInterruption }
            return text
        }
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        let legacy = NotesSyncManifestItem(title: "Original", createdAt: "2026-12-01T10:00:00Z")
        let content = [NotesSyncEngine.Note(id: legacy.identity, title: legacy.title, markdown: "Original text", legacyCreatedAt: legacy.createdAt)]
        let input = NotesSyncEngine.Snapshot(runID: "new-import", notes: [
            .init(id: "first", title: "First", markdown: "First text"),
            .init(id: "second", title: "Second", markdown: "Second text")
        ])
        let requestID = "71A3CE37-43A0-4211-8C56-258CB9316749"
        let reserveFile = root.appendingPathComponent("original-reservation.json")
        let ackFile = root.appendingPathComponent("original-receipt.json")
        switch mode {
        case "seed":
            let prepared = try await engine.prepareBatch(.init(manifest: [legacy]))
            let ack = try await engine.commitBatch(prepared, notes: content)
            try encoder.encode(prepared).write(to: reserveFile)
            try encoder.encode(ack).write(to: ackFile)
            _ = try await engine.enqueue(kind: .create, sourceNoteID: nil, title: "Queued", markdown: "Unsent", requestID: requestID)
            try require(try await engine.claimPendingChanges().map(\.id) == [requestID], "seed outbox claim")
        case "interrupt":
            do {
                _ = try await engine.apply(input)
                throw Check.mismatch("normalizer did not interrupt second item")
            } catch Check.expectedInterruption {}
        case "old-reject":
            do {
                _ = try await engine.apply(.init(runID: "old-write", notes: [.init(id: "unwanted", title: "Unwanted", markdown: "Unexpected")]))
                throw Check.mismatch("old writer accepted active checkpoint")
            } catch NotesSyncEngine.Failure.invalid(let reason) {
                try require(reason == "The sync data was created by a newer version.", "unexpected rejection: " + reason)
                print(reason)
            }
        case "torn-reject":
            do {
                _ = try await engine.pendingChanges()
                throw Check.mismatch("truncated entry journal was accepted")
            } catch DecodingError.dataCorrupted { }
        case "finish":
            let receipt = try await engine.apply(input)
            try require(receipt.created == 1 && receipt.unchanged == 1, "new engine did not recover one published entry")
        case "verify":
            let prepared = try JSONDecoder().decode(NotesSyncBatchEnvelope.self, from: Data(contentsOf: reserveFile))
            let ack = try await engine.commitBatch(prepared, notes: content)
            try require(try encoder.encode(ack) == Data(contentsOf: ackFile), "original acknowledgement changed")
            try require(try await engine.pendingChanges().map(\.id) == [requestID], "original outbox changed")
            try require(try await engine.claimPendingChanges().isEmpty, "uncertain outbox claim released")
            try require(try await engine.sourceID(for: notes.appendingPathComponent("First.md")) == "first", "lost new identity")
            try require(try FileManager.default.contentsOfDirectory(atPath: notes.path).sorted() == ["First.md", "Original.md", "Second.md"], "physical inventory mismatch")
        default: throw Check.mismatch("unknown mode")
        }
        print("PASS " + mode)
    }
}
