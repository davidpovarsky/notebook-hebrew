import Foundation
import Darwin

// Focused follow-on probe. These six durability scenarios do not rerun the
// frozen 13 workspace scenarios or the accepted 13 paragraph scenarios.
// Compile with -DDEBUG for the failure-only post-rename injection seam.

private enum ProbeFailure: Error, CustomStringConvertible {
    case failed(String)
    var description: String { switch self { case .failed(let message): message } }
}
private func expect(_ condition: Bool, _ message: String) throws {
    if !condition { throw ProbeFailure.failed(message) }
}
private func eventually(_ predicate: @escaping @Sendable () async -> Bool) async throws {
    let clock = ContinuousClock(), deadline = clock.now.advanced(by: .seconds(3))
    while !(await predicate()) {
        guard clock.now < deadline else { throw ProbeFailure.failed("Controlled event timed out") }
        try await Task.sleep(for: .milliseconds(1))
    }
}
private actor Gate {
    private var entered = false, released = false
    private var waiters: [CheckedContinuation<Void, Never>] = []
    func wait() async {
        entered = true
        if released { return }
        await withCheckedContinuation { waiters.append($0) }
    }
    func hasEntered() -> Bool { entered }
    func release() {
        released = true
        let pending = waiters; waiters = []
        for waiter in pending { waiter.resume() }
    }
}
private actor Counter {
    private var count = 0
    func next() -> Int { count += 1; return count }
    func value() -> Int { count }
}
private final class PublishFault: @unchecked Sendable {
    private let lock = NSLock()
    private var enabled = true
    func afterRename() throws {
        lock.lock()
        let fail = enabled
        enabled = false
        lock.unlock()
        if fail { throw ProbeFailure.failed("Injected refusal after rename, before directory sync") }
    }
}
@MainActor private final class Lifetime {
    var active = true
    var rejectValidation = false
    func validate() throws {
        guard active && !rejectValidation else { throw ManagedNotebookDocumentClient.Failure.wrongSession }
    }
}
@MainActor private final class Input {
    var recovery: ManagedNotebookRecovery?
    init(_ recovery: ManagedNotebookRecovery? = nil) { self.recovery = recovery }
}
private actor NativeFixture {
    let scope: ManagedNotebookDocumentClient.Scope
    private var createCalls = 0, reconcileCalls = 0, patchCalls = 0
    private var checkedIDs: [UUID] = []
    init(scope: ManagedNotebookDocumentClient.Scope) { self.scope = scope }
    func counts() -> (Int, Int, Int) { (createCalls, reconcileCalls, patchCalls) }
    func reconciledIDs() -> [UUID] { checkedIDs }
    func create(_ intent: ManagedNotebookWorkspaceOperations.Creation) throws -> ManagedNotebookWorkspaceOperations.Receipt {
        createCalls += 1
        throw ProbeFailure.failed("Durability recovery must not dispatch native creation")
    }
    func reconcile(_ intent: ManagedNotebookWorkspaceOperations.Creation) -> ManagedNotebookWorkspaceOperations.Reconciliation {
        reconcileCalls += 1; checkedIDs.append(intent.id)
        return .unresolved
    }
    func transport(_ request: ManagedNotebookDocumentClient.Request) throws -> Data {
        let p = request.path
        if request.method == "PATCH" {
            patchCalls += 1
            throw ProbeFailure.failed("Durability recovery must not dispatch a native edit")
        }
        let value: [String: Any]
        if request.method == "GET", p == ["v1", "pinkha", "capabilities"] {
            value = ["contract": "pinkha-torah-native-v1", "managedPlaintextDocuments": 1, "currentWriterObjectCreate": 1]
        } else if request.method == "POST", p == ["v1", "spaces", scope.spaceID, "query"] {
            value = ["records": [["id": "p-a", "type": "paragraph", "text": "Current live paragraph",
                                   "nav": ["parentId": "", "pos": "a"]]], "total": 1, "hasNext": false]
        } else if request.method == "GET",
                  p == ["v1", "spaces", scope.spaceID, "pinkha", "managed-documents", "doc-a"] {
            value = ["spaceId": scope.spaceID, "objectId": "doc-a", "managedPlaintext": true]
        } else if request.method == "GET", p == ["v1", "spaces", scope.spaceID, "objects", "doc-a"] {
            value = ["objectId": "doc-a", "record": ["id": "doc-a", "spaceId": scope.spaceID,
                                                     "any": ["type": "page", "name": "Synthetic live document"]]]
        } else if request.method == "GET",
                  p == ["v1", "spaces", scope.spaceID, "objects", "doc-a", "editor", "editor_blocks", "markdown"] {
            value = ["content": "Current live paragraph\n", "version": "native-current"]
        } else { throw ProbeFailure.failed("Unexpected fixture route") }
        return try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys])
    }
}

@main @MainActor
private struct ManagedNotebookDraftDurabilityProbe {
    typealias Store = ManagedNotebookDraftStore
    typealias Recovery = ManagedNotebookRecovery
    typealias Operations = ManagedNotebookWorkspaceOperations
    static let namespace = "Synthetic existing launch namespace / 20261201"
    static let creationID = UUID(uuidString: "21F726E3-620A-4A07-89C1-C921E62823E0")!

    static func recovery(text: String = "טיוטה / e\u{301} / é\nSecond line", creation: Bool = true,
                         submitted: Bool = false, paragraph: Bool = true) -> Recovery {
        .init(accountID: "account-a", spaceID: "space-a",
              draft: paragraph ? .init(objectID: "doc-a", title: "טיוטה", blockID: "p-a",
                                       text: text, baseVersion: "native-before") : nil,
              creation: creation ? .init(id: creationID, title: "יצירה סינתטית", initialParagraph: text) : nil,
              creationWasSubmitted: submitted)
    }
    static func directory(_ base: URL, _ name: String) throws -> URL {
        let url = base.appendingPathComponent(name, isDirectory: true)
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: false,
                                                attributes: [.posixPermissions: 0o700])
        return url
    }
    static func spawnSeed(_ directory: URL, mode: String = "unsent") throws {
        let process = Process(), output = Pipe()
        process.executableURL = URL(fileURLWithPath: CommandLine.arguments[0]).standardizedFileURL
        process.arguments = ["--seed", directory.path, mode]
        process.standardOutput = output; process.standardError = output
        try process.run()
        process.waitUntilExit()
        let bytes = output.fileHandleForReading.readDataToEndOfFile()
        guard process.terminationStatus == 0 else {
            throw ProbeFailure.failed("Synthetic seed child failed: \(String(decoding: bytes, as: UTF8.self))")
        }
    }
    static func seed(_ path: String, mode: String) async throws {
        let store = try await Store.open(runtimeDirectory: URL(fileURLWithPath: path), namespace: namespace)
        if mode == "prepared" {
            let input = Input(recovery(paragraph: false)), persistence = worker(store)
            _ = try await persistence.load()
            persistence.activate(provider: { input.recovery })
            guard let intent = input.recovery?.creation else { throw ProbeFailure.failed("Missing seed intent") }
            try await persistence.prepareCreation(intent)
        } else {
            let claim = try await store.claim(accountID: "account-a", spaceID: "space-a")
            _ = try await store.save(recovery(), revision: claim.revision + 1, claim: claim)
        }
        // Model abrupt termination without executing release/deinit. OS lock
        // release happens at process exit; the next process must re-read disk.
        Darwin._exit(0)
    }
    static func controller(_ fixture: NativeFixture, lifetime: Lifetime? = nil,
                           prepare: @escaping @Sendable (Operations.Creation) async throws -> Void = { _ in },
                           abort: @escaping @Sendable (Operations.Creation) async -> Void = { _ in })
        throws -> ManagedNotebookWorkspaceController {
        let scope = fixture.scope
        let client = try ManagedNotebookDocumentClient(scope: scope,
            validateLease: { if let lifetime { try await lifetime.validate() } },
            transport: { try await fixture.transport($0) })
        return .init(operations: .init(documentClient: client, displayName: "Synthetic Space",
            validateLease: { if let lifetime { try await lifetime.validate() } }, isCurrent: { lifetime?.active ?? true },
            list: { _ in .init(scope: scope, documents: [.init(objectID: "doc-a", title: "Live document")], nextCursor: nil) },
            pendingCreations: { [] },
            prepareCreation: prepare, abortPreparedCreation: abort,
            create: { try await fixture.create($0) },
            reconcile: { await fixture.reconcile($0) }))
    }
    static func fixture() -> NativeFixture {
        NativeFixture(scope: .init(accountID: "account-a", spaceID: "space-a",
                                   engineStartedAt: "fresh-authenticated-run", generation: UUID()))
    }
    static func worker(_ store: Store, save: (@Sendable (Recovery?, UInt64, Store.Claim) async throws -> Void)? = nil)
        -> ManagedNotebookDraftPersistence {
        .init(operations: .init(
            claim: { try await store.claim(accountID: "account-a", spaceID: "space-a") },
            save: save ?? { value, revision, claim in _ = try await store.save(value, revision: revision, claim: claim) },
            release: { await store.release($0) }))
    }
    static func expectStoreFailure(_ operation: () async throws -> Void, _ message: String) async throws {
        do { try await operation() }
        catch { return }
        throw ProbeFailure.failed(message)
    }

    static func reopenUnsentAfterExit(_ base: URL) async throws {
        let dir = try directory(base, "unsent")
        try spawnSeed(dir)
        let store = try await Store.open(runtimeDirectory: dir, namespace: namespace)
        let claim = try await store.claim(accountID: "account-a", spaceID: "space-a")
        try expect(claim.recovery == recovery(), "Abrupt exit changed UTF-8 text or creation UUID")
        let native = fixture(), consumer = try controller(native)
        await consumer.loadInitial()
        guard let recovered = claim.recovery else { throw ProbeFailure.failed("Missing persisted input") }
        try expect(consumer.offerRecovery(recovered), "Matching authenticated consumer rejected recovery")
        try expect(consumer.creationPhase == .editing && !consumer.creationStorageAcknowledged,
                   "Unsent creation did not require renewed consent")
        try expect(!consumer.canSubmitCreation && !consumer.canRestoreRecoveredDraft,
                   "Restoration bypassed consent or live-read review")
        await consumer.readForRecovery()
        try expect(consumer.canRestoreRecoveredDraft, "Fresh live read did not allow explicit review")
        try expect(consumer.restoreRecoveredDraftAfterReview(), "Explicit local restoration failed")
        try expect(consumer.selectedEditor?.draft?.text.utf8.elementsEqual(recovery().draft!.text.utf8) == true,
                   "Review changed exact local UTF-8 text")
        let counts = await native.counts()
        try expect(counts.0 == 0 && counts.1 == 0 && counts.2 == 0, "Restoration issued a native write")
        await store.release(claim)
    }

    static func preparedCrashRemainsReconcileOnly(_ base: URL) async throws {
        let dir = try directory(base, "prepared")
        try spawnSeed(dir, mode: "prepared")
        let store = try await Store.open(runtimeDirectory: dir, namespace: namespace)
        let claim = try await store.claim(accountID: "account-a", spaceID: "space-a")
        let native = fixture(), consumer = try controller(native)
        guard let restored = claim.recovery else { throw ProbeFailure.failed("Prepared intent missing") }
        try expect(consumer.offerRecovery(restored), "Prepared recovery was refused")
        await consumer.loadInitial() // Empty metadata is not proof of non-dispatch.
        try expect(consumer.creation?.id == creationID && consumer.creationPhase == .uncertain,
                   "Prepared crash window became a fresh editable request")
        await consumer.submitCreation()
        consumer.discardUnsubmittedCreation()
        await consumer.checkCreation()
        let counts = await native.counts(), ids = await native.reconciledIDs()
        try expect(counts.0 == 0 && counts.1 == 1 && counts.2 == 0 && ids == [creationID],
                   "Uncertain recovery retried or changed the original creation identity")
        try expect(consumer.creation?.id == creationID && consumer.creationPhase == .uncertain,
                   "Nil reconciliation or missing metadata consumed the retained intent")
        await store.release(claim)
        try await controlledPreparationAbort(base)
        try await revokeDuringPreparationFlush(base)
    }

    static func startCreation(_ consumer: ManagedNotebookWorkspaceController) throws -> UUID {
        try expect(consumer.beginCreation(), "Could not create local synthetic intent")
        consumer.updateCreation(title: "טיוטה מקומית", initialParagraph: "Unsent controlled paragraph")
        consumer.acknowledgeCreationStorage(true)
        guard let id = consumer.creation?.id else { throw ProbeFailure.failed("Missing local creation ID") }
        return id
    }

    static func controlledPreparationAbort(_ base: URL) async throws {
        let store = try await Store.open(runtimeDirectory: directory(base, "prepared-abort"), namespace: namespace)
        let persistence = worker(store), lifetime = Lifetime(), native = fixture(), aborted = Counter()
        let consumer = try controller(native, lifetime: lifetime, prepare: { intent in
            try await persistence.prepareCreation(intent)
            await MainActor.run { lifetime.rejectValidation = true }
        }, abort: { intent in
            _ = await aborted.next()
            await persistence.abortPreparedCreation(intent)
        })
        _ = try await persistence.load()
        persistence.activate(provider: { [weak consumer] in consumer?.recoverySnapshot() })
        await consumer.loadInitial()
        let id = try startCreation(consumer)
        persistence.observe(consumer.recoverySnapshot())
        await consumer.submitCreation()
        try expect(await aborted.value() == 1, "Prepared refusal did not invoke explicit local abort")
        try expect(consumer.creation?.id == id && consumer.creationPhase == .editing,
                   "Proven pre-dispatch failure made the intent uncertain")
        let snapshot = consumer.recoverySnapshot()
        persistence.beginClosing(with: snapshot)
        await persistence.close()
        let loaded = try await store.claim(accountID: "account-a", spaceID: "space-a")
        try expect(loaded.recovery?.creation?.id == id && loaded.recovery?.creationWasSubmitted == false,
                   "Controlled preparation abort did not persist the proven unsent state")
        let counts = await native.counts()
        try expect(counts.0 == 0 && counts.2 == 0, "Pre-dispatch abort issued a native write")
        await store.release(loaded)
    }

    static func revokeDuringPreparationFlush(_ base: URL) async throws {
        let store = try await Store.open(runtimeDirectory: directory(base, "prepared-revoke"), namespace: namespace)
        let gate = Gate(), lifetime = Lifetime(), native = fixture(), aborted = Counter()
        let persistence = worker(store, save: { value, revision, claim in
            if value?.creationWasSubmitted == true { await gate.wait() }
            _ = try await store.save(value, revision: revision, claim: claim)
        })
        let consumer = try controller(native, lifetime: lifetime,
            prepare: { try await persistence.prepareCreation($0) },
            abort: { intent in
                _ = await aborted.next()
                await persistence.abortPreparedCreation(intent)
            })
        _ = try await persistence.load()
        persistence.activate(provider: { [weak consumer] in consumer?.recoverySnapshot() })
        await consumer.loadInitial()
        let id = try startCreation(consumer)
        persistence.observe(consumer.recoverySnapshot())
        let submission = Task { await consumer.submitCreation() }
        try await eventually { await gate.hasEntered() }
        let captured = consumer.recoverySnapshot()
        try expect(captured?.creationWasSubmitted == false, "Waiting local I/O counted as native dispatch")
        lifetime.active = false
        // Match the app's synchronous revoke ordering, with no native drain.
        persistence.beginClosing(with: captured)
        consumer.invalidateSession()
        let drain = Task { await persistence.close() }
        await gate.release()
        await submission.value
        await drain.value
        let counts = await native.counts()
        try expect(counts.0 == 0 && counts.2 == 0 && !consumer.isSessionActive,
                   "Revocation while flushing admitted a native write or kept old content active")
        try expect(await aborted.value() == 1, "Interrupted preparation did not settle through abort")
        let loaded = try await store.claim(accountID: "account-a", spaceID: "space-a")
        guard let recovery = loaded.recovery else { throw ProbeFailure.failed("Revocation lost unsent input") }
        try expect(recovery.creation?.id == id && !recovery.creationWasSubmitted,
                   "Late prepared save overwrote the newer controlled unsent state")
        let next = try controller(fixture())
        try expect(next.offerRecovery(recovery) && next.creationPhase == .editing
                   && !next.creationStorageAcknowledged, "Fresh owner could not review the unsent same-ID intent")
        await store.release(loaded)
    }

    static func staleRevisionAndLateCompletion(_ base: URL) async throws {
        let store = try await Store.open(runtimeDirectory: directory(base, "revisions"), namespace: namespace)
        let old = try await store.claim(accountID: "account-a", spaceID: "space-a")
        _ = try await store.save(recovery(), revision: 1, claim: old)
        _ = try await store.save(nil, revision: 2, claim: old)
        try await expectStoreFailure({ _ = try await store.save(recovery(), revision: 1, claim: old) },
                                "Older save overwrote a newer tombstone")
        await store.release(old)
        let fresh = try await store.claim(accountID: "account-a", spaceID: "space-a")
        try expect(fresh.revision == 2 && fresh.recovery == nil, "Tombstone was not retained")
        try await expectStoreFailure({ _ = try await store.save(recovery(), revision: 3, claim: old) },
                                "Retired claim overwrote current ownership")
        await store.release(fresh)

        let first = Gate(), second = Gate(), counter = Counter(), input = Input()
        let persistence = worker(store, save: { value, revision, claim in
            let n = await counter.next()
            if n == 1 { await first.wait() }
            if n == 2 { await second.wait() }
            _ = try await store.save(value, revision: revision, claim: claim)
        })
        _ = try await persistence.load()
        persistence.activate(provider: { input.recovery })
        input.recovery = recovery(text: "Newer input", creation: false)
        persistence.observe(input.recovery)
        try await eventually { await first.hasEntered() }
        input.recovery = nil // Explicit local discard, not a native cancellation.
        persistence.observe(nil)
        await first.release()
        try await eventually { await second.hasEntered() }
        try expect(persistence.hasPendingChanges && persistence.status != .saved,
                   "Old completion falsely marked the newer tombstone saved")
        await second.release()
        try expect(await persistence.flush(), "Newest local tombstone did not flush")
        persistence.beginClosing(with: nil)
        await persistence.close()
        let final = try await store.claim(accountID: "account-a", spaceID: "space-a")
        try expect(final.recovery == nil && final.revision == 4, "Stale input returned after final flush")
        await store.release(final)
    }

    static func scopeIsolation(_ base: URL) async throws {
        let dir = try directory(base, "scope")
        try spawnSeed(dir)
        // Same physical store, different exact launch namespace.
        let wrongNamespace = try await Store.open(runtimeDirectory: dir, namespace: namespace + " / other")
        let foreignNamespace = try await wrongNamespace.claim(accountID: "account-a", spaceID: "space-a")
        try expect(foreignNamespace.recovery == nil, "Another runtime namespace saw local input")
        await wrongNamespace.release(foreignNamespace)
        let otherDir = try directory(base, "other-runtime")
        let store = try await Store.open(runtimeDirectory: otherDir, namespace: namespace)
        let original = try await store.claim(accountID: "account-a", spaceID: "space-a")
        _ = try await store.save(recovery(), revision: 1, claim: original)
        await store.release(original)
        for (account, space) in [("account-b", "space-a"), ("account-a", "space-b")] {
            let foreign = try await store.claim(accountID: account, spaceID: space)
            try expect(foreign.recovery == nil, "Foreign account/Space saw retained text")
            await store.release(foreign)
        }
        let native = fixture(), consumer = try controller(native)
        let foreignInput = Recovery(accountID: "account-b", spaceID: "space-a",
                                    draft: recovery().draft, creation: nil, creationWasSubmitted: false)
        try expect(!consumer.offerRecovery(foreignInput) && consumer.recoveredDraft == nil,
                   "Consumer displayed another account's draft")
    }

    static func publishFailureAndQuotaRetainLatestText(_ base: URL) async throws {
        let dir = try directory(base, "publish-failure"), fault = PublishFault()
        let store = try await Store.openForTesting(runtimeDirectory: dir, namespace: namespace,
                                                  afterPublish: { try fault.afterRename() })
        let input = Input(), confirmation = Gate(), counter = Counter()
        let persistence = worker(store, save: { value, revision, claim in
            if await counter.next() == 2 { await confirmation.wait() }
            _ = try await store.save(value, revision: revision, claim: claim)
        })
        _ = try await persistence.load()
        persistence.activate(provider: { input.recovery })
        input.recovery = recovery(text: "First visible input", creation: false)
        persistence.observe(input.recovery)
        try expect(!(await persistence.flush()), "Injected post-rename failure was reported saved")
        try expect(persistence.hasStorageFailure && persistence.hasPendingChanges && input.recovery?.draft != nil,
                   "Failure hid local input or lost pending state")
        input.recovery = recovery(text: "Edited after rename succeeded but sync failed", creation: false)
        persistence.observe(input.recovery)
        try expect(persistence.hasStorageFailure, "Editing cleared the failure before durability confirmation")
        try await eventually { await confirmation.hasEntered() }
        try expect(persistence.status == .failed && persistence.hasPendingChanges,
                   "Delayed newer confirmation falsely reported saved")
        await confirmation.release()
        try expect(await persistence.flush(), "Newer revision wedged after an owned uncertain rename")
        try expect(!persistence.hasStorageFailure && !persistence.hasPendingChanges,
                   "Durable newer confirmation did not clear the failure")

        input.recovery = recovery(text: String(repeating: "x", count: 262_145), creation: false)
        persistence.observe(input.recovery)
        try expect(!(await persistence.flush()) && persistence.hasStorageFailure && persistence.hasPendingChanges,
                   "Quota failure was silently acknowledged")
        try expect(input.recovery?.draft?.text.utf8.count == 262_145, "Quota refusal discarded visible input")
        input.recovery = recovery(text: "Corrected bounded local input", creation: false)
        persistence.observe(input.recovery)
        try expect(await persistence.flush(), "Corrected bounded input could not be saved")
        persistence.beginClosing(with: input.recovery)
        await persistence.close()
        let reopened = try await store.claim(accountID: "account-a", spaceID: "space-a")
        try expect(reopened.recovery == input.recovery, "Reopen lost text after publish/quota recovery")
        await store.release(reopened)
    }

    static func recordFile(_ directory: URL) throws -> URL {
        let folder = directory.appendingPathComponent("NotebookLocalDraftsV1", isDirectory: true)
        let records = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
            .filter { $0.pathExtension == "json" }
        guard records.count == 1 else { throw ProbeFailure.failed("Expected one synthetic record") }
        return records[0]
    }
    static func pathProtectionAndExclusiveOwner(_ base: URL) async throws {
        let lockDir = try directory(base, "lock")
        let owner = try await Store.open(runtimeDirectory: lockDir, namespace: namespace)
        try await expectStoreFailure({
            _ = try await Store.open(runtimeDirectory: lockDir, namespace: namespace)
        }, "Second store bypassed the exclusive owner lock")
        let valid = try await owner.claim(accountID: "account-a", spaceID: "space-a")
        _ = try await owner.save(recovery(), revision: 1, claim: valid)
        await owner.release(valid)

        for mode in ["symlink", "hardlink", "permissions", "backup-exclusion"] {
            let dir = try directory(base, mode)
            try spawnSeed(dir)
            let record = try recordFile(dir), original = try Data(contentsOf: record)
            var folder = dir.appendingPathComponent("NotebookLocalDraftsV1", isDirectory: true)
            let outside = dir.appendingPathComponent("synthetic-outside.txt")
            switch mode {
            case "symlink":
                try original.write(to: outside)
                try FileManager.default.removeItem(at: record)
                try FileManager.default.createSymbolicLink(at: record, withDestinationURL: outside)
            case "hardlink":
                try expect(Darwin.link(record.path, outside.path) == 0, "Could not prepare synthetic hardlink")
            case "permissions":
                try expect(Darwin.chmod(record.path, mode_t(0o644)) == 0, "Could not prepare permissive record")
            default:
                var values = URLResourceValues(); values.isExcludedFromBackup = false
                try folder.setResourceValues(values)
                try expect(try folder.resourceValues(forKeys: [.isExcludedFromBackupKey]).isExcludedFromBackup == false,
                           "Could not remove synthetic backup exclusion")
            }
            try await expectStoreFailure({
                let store = try await Store.open(runtimeDirectory: dir, namespace: namespace)
                _ = try await store.claim(accountID: "account-a", spaceID: "space-a")
            }, "Unsafe synthetic path/protection was admitted: " + mode)
            try expect(try Data(contentsOf: record) == original, "Refused input was overwritten")
            if mode == "symlink" || mode == "hardlink" {
                try expect(try Data(contentsOf: outside) == original, "Linked target was modified")
            }
        }
    }

    static func main() async {
        do {
            if CommandLine.arguments.count == 4, CommandLine.arguments[1] == "--seed" {
                try await seed(CommandLine.arguments[2], mode: CommandLine.arguments[3])
                return
            }
            let base = FileManager.default.temporaryDirectory.appendingPathComponent(
                "NotebookDraftDurability-" + UUID().uuidString, isDirectory: true)
            try FileManager.default.createDirectory(at: base, withIntermediateDirectories: false,
                                                    attributes: [.posixPermissions: 0o700])
            defer { try? FileManager.default.removeItem(at: base) }
            let scenarios: [(String, @MainActor (URL) async throws -> Void)] = [
                ("abrupt-exit-unsent-reopen-and-review", reopenUnsentAfterExit),
                ("prepared-crash-reconcile-only", preparedCrashRemainsReconcileOnly),
                ("stale-revision-owner-and-late-completion", staleRevisionAndLateCompletion),
                ("authenticated-scope-and-namespace-isolation", scopeIsolation),
                ("post-rename-failure-newer-edit-and-quota", publishFailureAndQuotaRetainLatestText),
                ("no-follow-private-path-backup-exclusion-lock", pathProtectionAndExclusiveOwner)
            ]
            for (name, run) in scenarios {
                try await run(base)
                print("PASS " + name)
            }
            print("{\"probe\":\"managed-draft-durability-v1\",\"scenarios\":6,\"passed\":6,\"nativeMutations\":0}")
        } catch {
            FileHandle.standardError.write(Data("FAIL \(error)\n".utf8))
            Darwin.exit(1)
        }
    }
}
