import Foundation

// Compile only the exact client/controller plus the new workspace consumer.
// These scenarios cover workspace races/navigation/creation ownership. The
// accepted 13 document-controller scenarios are not repeated here.

private enum ProbeFailure: Error, CustomStringConvertible {
    case failed(String)
    var description: String {
        switch self { case .failed(let message): message }
    }
}

private func expect(_ condition: Bool, _ message: String) throws {
    if !condition { throw ProbeFailure.failed(message) }
}

private func eventually(_ predicate: @escaping @Sendable () async -> Bool) async throws {
    let clock = ContinuousClock()
    let deadline = clock.now.advanced(by: .seconds(3))
    while !(await predicate()) {
        guard clock.now < deadline else { throw ProbeFailure.failed("Timed out waiting for a controlled probe event") }
        try await Task.sleep(for: .milliseconds(1))
    }
}

private actor Gate {
    private var entered = false
    private var released = false
    private var waiters: [CheckedContinuation<Void, Never>] = []
    func wait() async {
        entered = true
        if released { return }
        await withCheckedContinuation { waiters.append($0) }
    }
    func hasEntered() -> Bool { entered }
    func release() {
        released = true
        let pending = waiters
        waiters = []
        for waiter in pending { waiter.resume() }
    }
}

private actor Counter {
    private var value = 0
    func next() -> Int { value += 1; return value }
}

@MainActor
private final class OwnerLifetime {
    var active = true
    var rejectValidation = false
    var validationGate: Gate?
    func validate() async throws {
        if let validationGate { await validationGate.wait() }
        guard active else { throw ManagedNotebookDocumentClient.Failure.wrongSession }
        guard !rejectValidation else { throw ProbeFailure.failed("Synthetic pre-dispatch refusal") }
    }
}

private actor Fixture {
    typealias Operations = ManagedNotebookWorkspaceOperations
    enum CreateBehavior: Sendable {
        case success, uncertain, wrongScope, wrongIntent
    }
    struct NativeDocument: Sendable {
        let title: String
        var text: String
        var version: Int
    }

    let scope: ManagedNotebookDocumentClient.Scope
    private var native: [String: NativeDocument] = [
        "doc-a": .init(title: "מסמך A", text: "Paragraph A", version: 1),
        "doc-b": .init(title: "מסמך B", text: "Paragraph B", version: 1)
    ]
    private var behavior: CreateBehavior = .success
    private var createGate: Gate?
    private var dispatched: [Operations.Creation] = []
    private var reconciliations = 0
    private var patches = 0
    private var knownReceipt: Operations.Receipt?
    private var pending: [Operations.PendingCreation] = []
    private var canReconcile = false

    init(scope: ManagedNotebookDocumentClient.Scope) { self.scope = scope }

    func configure(_ behavior: CreateBehavior, gate: Gate? = nil) {
        self.behavior = behavior
        createGate = gate
    }
    func setPending(_ entries: [Operations.PendingCreation]) { pending = entries }
    func pendingCreations() -> [Operations.PendingCreation] { pending }
    func setReconciliationVerified() { canReconcile = true }
    func setText(_ text: String, for objectID: String) {
        native[objectID]?.text = text
        native[objectID]?.version += 1
    }
    func counts() -> (creates: Int, reconciles: Int, patches: Int) {
        (dispatched.count, reconciliations, patches)
    }
    func intentions() -> [Operations.Creation] { dispatched }

    func list(_ cursor: String?) throws -> Operations.Page {
        guard cursor == nil else { throw ProbeFailure.failed("Unexpected cursor in fixture") }
        return .init(scope: scope, documents: native.keys.sorted().map {
            .init(objectID: $0, title: native[$0]!.title)
        }, nextCursor: nil)
    }

    func create(_ intent: Operations.Creation) async throws -> Operations.Receipt {
        dispatched.append(intent)
        if let createGate { await createGate.wait() }
        let objectID = "doc-created"
        native[objectID] = .init(title: intent.title, text: intent.initialParagraph, version: 1)
        let receipt = Operations.Receipt(scope: scope, creationID: intent.id,
            document: .init(objectID: objectID, title: intent.title), firstParagraphID: "p-" + objectID)
        knownReceipt = receipt
        switch behavior {
        case .success: return receipt
        case .uncertain:
            pending = [.init(id: intent.id, objectID: objectID)]
            throw ProbeFailure.failed("Synthetic lost creation acknowledgement")
        case .wrongScope:
            return .init(scope: .init(accountID: "foreign-account", spaceID: scope.spaceID,
                                     engineStartedAt: scope.engineStartedAt, generation: scope.generation),
                         creationID: intent.id, document: receipt.document,
                         firstParagraphID: receipt.firstParagraphID)
        case .wrongIntent:
            return .init(scope: scope, creationID: UUID(), document: receipt.document,
                         firstParagraphID: receipt.firstParagraphID)
        }
    }

    func reconcile(_ intent: Operations.Creation) -> Operations.Reconciliation {
        reconciliations += 1
        guard canReconcile, let knownReceipt, knownReceipt.creationID == intent.id else { return .unresolved }
        return .verified(knownReceipt)
    }

    func transport(_ request: ManagedNotebookDocumentClient.Request) throws -> Data {
        let p = request.path
        if request.method == "PATCH" {
            patches += 1
            throw ProbeFailure.failed("Workspace probe must never dispatch an editor PATCH")
        }
        if request.method == "GET", p == ["v1", "pinkha", "capabilities"] {
            return try json(["contract": "pinkha-torah-native-v1", "managedPlaintextDocuments": 1,
                             "currentWriterObjectCreate": 1])
        }
        if request.method == "POST", p == ["v1", "spaces", scope.spaceID, "query"],
           let body = request.body,
           let object = try JSONSerialization.jsonObject(with: body) as? [String: Any],
           let objectID = object["objectId"] as? String, let document = native[objectID] {
            return try json(["records": [["id": "p-" + objectID, "type": "paragraph",
                                          "text": document.text, "nav": ["parentId": "", "pos": "a"]]],
                             "total": 1, "hasNext": false])
        }
        if request.method == "GET", p.count == 6,
           Array(p.prefix(5)) == ["v1", "spaces", scope.spaceID, "pinkha", "managed-documents"],
           native[p[5]] != nil {
            return try json(["spaceId": scope.spaceID, "objectId": p[5], "managedPlaintext": true])
        }
        if request.method == "GET", p.count == 5,
           Array(p.prefix(4)) == ["v1", "spaces", scope.spaceID, "objects"],
           let document = native[p[4]] {
            return try json(["objectId": p[4], "record": ["id": p[4], "spaceId": scope.spaceID,
                "any": ["type": "page", "name": document.title]]])
        }
        if request.method == "GET", p.count == 8,
           Array(p.prefix(4)) == ["v1", "spaces", scope.spaceID, "objects"],
           Array(p.suffix(3)) == ["editor", "editor_blocks", "markdown"],
           let document = native[p[4]] {
            return try json(["content": document.text + "\n", "version": "native-\(document.version)"])
        }
        throw ProbeFailure.failed("Unexpected synthetic transport route: \(request.method) \(p)")
    }

    private func json(_ object: [String: Any]) throws -> Data {
        try JSONSerialization.data(withJSONObject: object, options: [.sortedKeys])
    }
}

@main @MainActor
private struct ManagedNotebookWorkspaceProbe {
    typealias Controller = ManagedNotebookWorkspaceController
    typealias Operations = ManagedNotebookWorkspaceOperations

    static func scope(account: String = "account", space: String = "space") -> ManagedNotebookDocumentClient.Scope {
        .init(accountID: account, spaceID: space, engineStartedAt: "engine-20261201", generation: UUID())
    }

    static func operations(_ fixture: Fixture, owner: OwnerLifetime,
                           list: (@Sendable (String?) async throws -> Operations.Page)? = nil) throws -> Operations {
        let client = try ManagedNotebookDocumentClient(scope: fixture.scope,
            validateLease: { try await owner.validate() },
            transport: { try await fixture.transport($0) })
        return .init(documentClient: client, displayName: "מרחב סינתטי",
            validateLease: { try await owner.validate() },
            isCurrent: { owner.active },
            list: list ?? { try await fixture.list($0) },
            pendingCreations: { await fixture.pendingCreations() },
            create: { try await fixture.create($0) },
            reconcile: { await fixture.reconcile($0) })
    }

    static func prepared(_ fixture: Fixture, owner: OwnerLifetime) async throws -> Controller {
        let controller = Controller(operations: try operations(fixture, owner: owner))
        await controller.loadInitial()
        try expect(controller.listingPhase == .ready, "Fixture list did not become ready")
        return controller
    }

    static func edit(_ controller: Controller, text: String = "טיוטה שלא נשמרה") async throws {
        await controller.open(.init(objectID: "doc-a", title: "מסמך A"))
        guard let editor = controller.selectedEditor else { throw ProbeFailure.failed("Missing editor") }
        try expect(editor.beginEditing(blockID: "p-doc-a"), "Could not begin synthetic paragraph")
        editor.updateDraft(text)
        try expect(editor.hasUnsavedDraft, "Expected modified local paragraph")
    }

    static func startCreation(_ controller: Controller) throws -> UUID {
        try expect(controller.beginCreation(), "Could not begin creation")
        controller.updateCreation(title: "יצירה סינתטית", initialParagraph: "First paragraph / פסקה ראשונה")
        controller.acknowledgeCreationStorage(true)
        guard let id = controller.creation?.id else { throw ProbeFailure.failed("Creation intent missing") }
        return id
    }

    static func newestListWins() async throws {
        let bound = scope(), owner = OwnerLifetime(), gate = Gate(), counter = Counter()
        let fixture = Fixture(scope: bound)
        let controller = Controller(operations: try operations(fixture, owner: owner, list: { _ in
            if await counter.next() == 1 {
                await gate.wait()
                return .init(scope: bound, documents: [.init(objectID: "old", title: "Old")], nextCursor: nil)
            }
            return .init(scope: bound, documents: [.init(objectID: "new", title: "New")], nextCursor: nil)
        }))
        let old = Task { await controller.refresh() }
        try await eventually { await gate.hasEntered() }
        await controller.refresh()
        await gate.release()
        await old.value
        try expect(controller.documents.map(\.objectID) == ["new"], "Late list replaced newer list")
    }

    static func lateListAfterRevocation() async throws {
        let bound = scope(), owner = OwnerLifetime(), gate = Gate()
        let fixture = Fixture(scope: bound)
        let controller = Controller(operations: try operations(fixture, owner: owner, list: { _ in
            await gate.wait()
            return .init(scope: bound, documents: [.init(objectID: "old", title: "Old")], nextCursor: nil)
        }))
        let read = Task { await controller.refresh() }
        try await eventually { await gate.hasEntered() }
        owner.active = false
        await gate.release()
        await read.value
        try expect(!controller.isSessionActive && controller.documents.isEmpty,
                   "Revoked account content became visible")
        try expect(controller.listingPhase == .sessionEnded, "Revocation did not close listing")
    }

    static func uncertainCreationIsReadOnly() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        await fixture.configure(.uncertain)
        let controller = try await prepared(fixture, owner: owner)
        let id = try startCreation(controller)
        await controller.submitCreation()
        try expect(controller.creationPhase == .uncertain && controller.creation?.id == id,
                   "Uncertain creation lost its identity")
        let original = controller.creation
        await controller.submitCreation()
        try expect(!controller.beginCreation(), "Uncertain creation allowed replacement UUID")
        controller.discardUnsubmittedCreation()
        try expect(controller.creation == original, "Uncertain creation payload was discarded")
        await controller.checkCreation()
        let counts = await fixture.counts()
        try expect(counts.creates == 1 && counts.reconciles == 1 && counts.patches == 0,
                   "Uncertain check issued a second write")
        try expect(controller.creation == original && controller.creationPhase == .uncertain,
                   "Unresolved read lost retained intent")
        await fixture.setReconciliationVerified()
        await controller.checkCreation()
        try expect(controller.creation == nil && controller.selectedEditor?.objectID == "doc-created",
                   "Verified reconciliation did not expose the actual document")
        try expect(await fixture.counts().creates == 1, "Reconciliation redispatched creation")
    }

    static func foreignCreationReceiptsAreRejected() async throws {
        let behaviors: [Fixture.CreateBehavior] = [.wrongScope, .wrongIntent]
        for behavior in behaviors {
            let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
            await fixture.configure(behavior)
            let controller = try await prepared(fixture, owner: owner)
            let id = try startCreation(controller)
            await controller.submitCreation()
            try expect(controller.creation?.id == id && controller.creationPhase == .uncertain,
                       "Foreign receipt consumed local intent")
            try expect(controller.selectedEditor == nil, "Foreign receipt opened a document")
            if case .wrongScope = behavior {
                try expect(!controller.isSessionActive, "Foreign scope did not invalidate consumer")
            }
        }
    }

    static func verifiedCreateOpensFirstParagraph() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        let controller = try await prepared(fixture, owner: owner)
        let id = try startCreation(controller)
        let text = controller.creation?.initialParagraph
        await controller.submitCreation()
        let intentions = await fixture.intentions()
        try expect(intentions.count == 1 && intentions[0].id == id, "Creation did not use captured intent")
        try expect(controller.creation == nil && controller.creationPhase == .idle, "Verified intent not settled")
        try expect(controller.selectedEditor?.objectID == "doc-created"
                   && controller.selectedEditor?.draft?.blockID == "p-doc-created",
                   "Verified creation did not open its actual first paragraph")
        try expect(controller.selectedEditor?.draft?.text == text
                   && controller.selectedEditor?.hasUnsavedDraft == false,
                   "Opening verified paragraph changed its native text")
    }

    static func dirtyNavigationRequiresDecision() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        let controller = try await prepared(fixture, owner: owner)
        try await edit(controller)
        let target = Operations.Document(objectID: "doc-b", title: "מסמך B")
        await controller.open(target)
        try expect(controller.pendingSelection == target && controller.selectedEditor?.objectID == "doc-a",
                   "Dirty navigation bypassed decision")
        await controller.resolveSelection(discardDraft: false)
        try expect(controller.selectedEditor?.hasUnsavedDraft == true && controller.pendingSelection == nil,
                   "Keep-editing decision lost draft")
        await controller.open(target)
        await controller.resolveSelection(discardDraft: true)
        try expect(controller.selectedEditor?.objectID == "doc-b" && controller.selectedEditor?.phase == .ready,
                   "Explicit discard did not navigate")
    }

    static func leaveCancellationAndForcedRevocation() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        let controller = try await prepared(fixture, owner: owner)
        try await edit(controller)
        let keep = Task { await controller.requestLeave() }
        try await eventually { await MainActor.run { controller.awaitsLeaveDecision } }
        controller.resolveLeave(discardLocalDraft: false)
        try expect(await keep.value == false && controller.hasUnsavedDraft, "Keep-editing leave decision failed")
        let cancelled = Task { await controller.requestLeave() }
        try await eventually { await MainActor.run { controller.awaitsLeaveDecision } }
        cancelled.cancel()
        try expect(await cancelled.value == false && !controller.awaitsLeaveDecision,
                   "Cancelled leave dialog did not settle")
        let forced = Task { await controller.requestLeave() }
        try await eventually { await MainActor.run { controller.awaitsLeaveDecision } }
        controller.invalidateSession()
        owner.active = false
        try expect(await forced.value == false && controller.selectedEditor?.hasUnsavedDraft == true,
                   "Forced revocation lost draft or leaked decision")
        try expect(controller.documents.isEmpty && !controller.isSessionActive, "Revoked list stayed visible")
    }

    static func lateCreateCannotReopenRevokedAccount() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope()), gate = Gate()
        await fixture.configure(.success, gate: gate)
        let controller = try await prepared(fixture, owner: owner)
        let id = try startCreation(controller)
        let create = Task { await controller.submitCreation() }
        try await eventually { await gate.hasEntered() }
        try expect(await controller.requestLeave() == false, "Ordinary close interrupted live creation")
        let recovery = controller.recoverySnapshot()
        controller.invalidateSession()
        owner.active = false
        await gate.release()
        await create.value
        try expect(controller.creation?.id == id && controller.creationPhase == .uncertain,
                   "Late completion consumed unresolved intent")
        try expect(controller.selectedEditor == nil && controller.documents.isEmpty,
                   "Late completion reopened revoked account")
        try expect(recovery?.creation?.id == id && recovery?.creationWasSubmitted == true,
                   "Owner did not capture submitted intent before revoke")
    }

    static func malformedPagesAndCursorCyclesAreRejected() async throws {
        let bound = scope(), owner = OwnerLifetime(), fixture = Fixture(scope: bound)
        let duplicate = Controller(operations: try operations(fixture, owner: owner, list: { _ in
            .init(scope: bound, documents: [.init(objectID: "same", title: "A"),
                                           .init(objectID: "same", title: "B")], nextCursor: nil)
        }))
        await duplicate.loadInitial()
        try expect(duplicate.listingPhase == .failed && duplicate.documents.isEmpty,
                   "Duplicate page identities were accepted")
        let cycle = Controller(operations: try operations(fixture, owner: owner, list: { cursor in
            .init(scope: bound, documents: [.init(objectID: cursor == nil ? "doc-a" : "doc-b", title: "Synthetic")],
                  nextCursor: "repeat")
        }))
        await cycle.loadInitial()
        await cycle.loadMore()
        try expect(cycle.listingPhase == .failed && cycle.documents.map(\.objectID) == ["doc-a"],
                   "Cursor cycle replaced accepted rows")
        await fixture.setPending([.init(id: UUID(), objectID: "invalid id")])
        let metadata = Controller(operations: try operations(fixture, owner: owner))
        await metadata.loadInitial()
        try expect(metadata.listingPhase == .failed && metadata.priorCreations.isEmpty,
                   "Malformed pending identity became actionable")
    }

    static func sameAccountRecoveryRequiresFreshReadAndChoice() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        let controller = try await prepared(fixture, owner: owner)
        try await edit(controller, text: "הטקסט המקומי נשמר בזיכרון")
        guard let recovery = controller.recoverySnapshot() else { throw ProbeFailure.failed("Missing recovery value") }
        controller.invalidateSession()
        owner.active = false
        let nextOwner = OwnerLifetime(), nextFixture = Fixture(scope: scope())
        await nextFixture.setText("The native paragraph changed while closed", for: "doc-a")
        let next = try await prepared(nextFixture, owner: nextOwner)
        next.offerRecovery(recovery)
        try expect(next.recoveredDraft?.text == recovery.draft?.text && !next.canRestoreRecoveredDraft,
                   "Recovery did not require current read")
        await next.readForRecovery()
        try expect(next.canRestoreRecoveredDraft
                   && next.selectedEditor?.snapshot?.blocks.first?.text == "The native paragraph changed while closed",
                   "Recovery did not read current native paragraph")
        try expect(next.restoreRecoveredDraftAfterReview(), "Explicit local restore failed")
        try expect(next.recoveredDraft == nil && next.selectedEditor?.draft?.text == recovery.draft?.text
                   && next.selectedEditor?.draft?.originalText == "The native paragraph changed while closed",
                   "Recovery did not preserve draft against current base")
        try expect(await nextFixture.counts().patches == 0, "Draft restoration performed a write")
        for foreign in [scope(account: "other-account"), scope(space: "other-space")] {
            let rejectedFixture = Fixture(scope: foreign), rejectedOwner = OwnerLifetime()
            let rejected = try await prepared(rejectedFixture, owner: rejectedOwner)
            rejected.offerRecovery(recovery)
            try expect(rejected.recoveredDraft == nil && rejected.creation == nil,
                       "Foreign account or Space received private retained text")
        }
    }

    static func preDispatchFailurePreservesEditableIntent() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope())
        let controller = try await prepared(fixture, owner: owner)
        let id = try startCreation(controller)
        owner.rejectValidation = true
        await controller.submitCreation()
        try expect(controller.creationPhase == .editing && controller.creation?.id == id,
                   "Pre-dispatch refusal incorrectly became an uncertain write")
        try expect(await fixture.counts().creates == 0, "Pre-dispatch refusal reached creator")
        owner.rejectValidation = false
        await controller.submitCreation()
        let intentions = await fixture.intentions()
        try expect(intentions.count == 1 && intentions[0].id == id,
                   "Safe resubmission allocated a replacement identity")
    }

    static func revocationBeforeDispatchRetainsUnsentIntent() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope()), gate = Gate()
        let controller = try await prepared(fixture, owner: owner)
        let id = try startCreation(controller)
        owner.validationGate = gate
        let create = Task { await controller.submitCreation() }
        try await eventually { await gate.hasEntered() }
        let beforeRevoke = controller.recoverySnapshot()
        try expect(beforeRevoke?.creationWasSubmitted == false,
                   "Validation in flight was incorrectly classified as dispatched")
        controller.invalidateSession()
        owner.active = false
        let recovery = controller.recoverySnapshot()
        await gate.release()
        await create.value
        try expect(await fixture.counts().creates == 0, "Revoked validation dispatched creation")
        try expect(controller.creationPhase == .editing && recovery?.creationWasSubmitted == false,
                   "Unsent creation became permanently uncertain on revoke")
        let nextOwner = OwnerLifetime(), nextFixture = Fixture(scope: scope())
        let next = try await prepared(nextFixture, owner: nextOwner)
        guard let recovery else { throw ProbeFailure.failed("Unsent recovery was lost") }
        try expect(next.offerRecovery(recovery), "Same-scope unsent recovery was refused")
        try expect(next.creation?.id == id && next.creationPhase == .editing && !next.canSubmitCreation,
                   "Unsent recovery lost identity or bypassed renewed storage acknowledgement")
        next.acknowledgeCreationStorage(true)
        try expect(next.canSubmitCreation, "Unsent recovery did not remain editable under the same intent")
        next.discardUnsubmittedCreation()
        try expect(next.creation == nil, "Recovered unsent creation could not be discarded")
        try expect(await nextFixture.counts().creates == 0, "Recovery silently submitted creation")
    }

    static func restartMetadataDoesNotInventContentOrRetry() async throws {
        let owner = OwnerLifetime(), fixture = Fixture(scope: scope()), id = UUID()
        await fixture.setPending([.init(id: id, objectID: "doc-a")])
        let controller = try await prepared(fixture, owner: owner)
        try expect(controller.priorCreations.count == 1 && controller.priorCreations[0].id == id,
                   "Restart metadata was not shown")
        try expect(controller.creation == nil && !controller.beginCreation(),
                   "Restart metadata invented payload or replacement request")
        await controller.open(.init(objectID: "doc-a", title: "Known document"))
        try expect(controller.selectedEditor?.snapshot?.objectID == "doc-a",
                   "Known native identity could not be read")
        let counts = await fixture.counts()
        try expect(counts.creates == 0 && counts.reconciles == 0 && counts.patches == 0,
                   "Restart inspection wrote or fabricated reconciliation input")
    }

    static func main() async throws {
        let scenarios: [(String, @MainActor () async throws -> Void)] = [
            ("newest-list-wins", newestListWins),
            ("revocation-fences-late-list", lateListAfterRevocation),
            ("uncertain-creation-read-only-reconciliation", uncertainCreationIsReadOnly),
            ("foreign-creation-receipts-rejected", foreignCreationReceiptsAreRejected),
            ("verified-create-opens-first-paragraph", verifiedCreateOpensFirstParagraph),
            ("dirty-navigation-choice", dirtyNavigationRequiresDecision),
            ("leave-cancellation-and-forced-revocation", leaveCancellationAndForcedRevocation),
            ("late-create-fenced-after-revocation", lateCreateCannotReopenRevokedAccount),
            ("page-and-cursor-admission", malformedPagesAndCursorCyclesAreRejected),
            ("same-account-draft-recovery-choice", sameAccountRecoveryRequiresFreshReadAndChoice),
            ("pre-dispatch-refusal-keeps-intent", preDispatchFailurePreservesEditableIntent),
            ("pre-dispatch-revocation-keeps-unsent-recovery", revocationBeforeDispatchRetainsUnsentIntent),
            ("restart-metadata-read-only", restartMetadataDoesNotInventContentOrRetry)
        ]
        for (name, scenario) in scenarios {
            try await scenario()
            print("PASS \(name)")
        }
        print("PASS managed-workspace \(scenarios.count)/\(scenarios.count); synthetic consumer evidence only")
    }
}
