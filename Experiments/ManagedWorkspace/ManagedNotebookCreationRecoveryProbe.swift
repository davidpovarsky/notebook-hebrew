import Foundation

// Focused consumer-only v2 boundaries. The original workspace 13 and durable
// local-store 6 fixtures remain byte-identical and are not repeated here.
// Native signed storage and protected fingerprint authority are separate gates.

private enum ProbeFailure: Error, CustomStringConvertible {
    case failed(String)
    var description: String { switch self { case .failed(let message): message } }
}
private func expect(_ value: Bool, _ message: String) throws {
    if !value { throw ProbeFailure.failed(message) }
}
private func eventually(_ predicate: @escaping @Sendable () async -> Bool) async throws {
    let clock = ContinuousClock(), deadline = ContinuousClock().now.advanced(by: .seconds(3))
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
        for continuation in pending { continuation.resume() }
    }
}
@MainActor private final class Owner {
    var active = true
    func validate() throws {
        if !active { throw ManagedNotebookDocumentClient.Failure.wrongSession }
    }
}
private actor Fixture {
    typealias Operations = ManagedNotebookWorkspaceOperations
    typealias State = Operations.CreationRecoveryState
    nonisolated let scope: ManagedNotebookDocumentClient.Scope
    nonisolated let intent: Operations.Creation
    private var state: State = .bootstrapStored
    private var pending = true
    private var knownObjectID: String?
    private var foreignScope = false, foreignID = false
    private var readFailure = false, preparationFailure = false, disappearAtResume = false
    private var statusGate: Gate?, prepareGate: Gate?, resumeGate: Gate?
    private var creates = 0, statuses = 0, resumes = 0, legacyChecks = 0, prepares = 0, aborts = 0, patches = 0
    private var events: [String] = []
    private var dispatched: [Operations.Creation] = []
    private var title = "Current title / כותרת עדכנית"
    private var text = "Current native paragraph / פסקה עדכנית"

    init(scope: ManagedNotebookDocumentClient.Scope, intent: Operations.Creation) {
        self.scope = scope; self.intent = intent
    }
    func configure(state: State? = nil, knownObjectID: String? = nil,
                   foreignScope: Bool = false, foreignID: Bool = false,
                   readFailure: Bool = false, preparationFailure: Bool = false,
                   disappearAtResume: Bool = false,
                   statusGate: Gate? = nil, prepareGate: Gate? = nil, resumeGate: Gate? = nil) {
        if let state { self.state = state }
        self.knownObjectID = knownObjectID
        self.foreignScope = foreignScope; self.foreignID = foreignID
        self.readFailure = readFailure; self.preparationFailure = preparationFailure
        self.disappearAtResume = disappearAtResume
        self.statusGate = statusGate; self.prepareGate = prepareGate; self.resumeGate = resumeGate
    }
    func counts() -> [Int] { [creates, statuses, resumes, legacyChecks, prepares, aborts, patches] }
    func captured() -> [Operations.Creation] { dispatched }
    func eventOrder() -> [String] { events }
    func pendingCreations() -> [Operations.PendingCreation] {
        pending ? [.init(id: intent.id, objectID: knownObjectID,
                         contract: state == .legacyUnresolved ? "pinkha-managed-document-workflow/v1"
                            : "pinkha-managed-document-creation-v2")] : []
    }
    func list(_ cursor: String?) throws -> Operations.Page {
        guard cursor == nil else { throw ProbeFailure.failed("Unexpected pagination") }
        return .init(scope: scope, documents: [.init(objectID: "doc-other", title: "Other document")],
                     nextCursor: nil)
    }
    func create(_ input: Operations.Creation) throws -> Operations.Receipt {
        creates += 1
        throw ProbeFailure.failed("Recovery must never call fresh create")
    }
    func reconcile(_ input: Operations.Creation) -> Operations.Reconciliation {
        legacyChecks += 1
        return .unresolved
    }
    func status(_ id: UUID) async throws -> Operations.CreationRecovery {
        statuses += 1
        guard id == intent.id else { throw ProbeFailure.failed("Status changed the creation UUID") }
        if let statusGate { await statusGate.wait() }
        let responseScope = foreignScope ? ManagedNotebookDocumentClient.Scope(
            accountID: "another-account", spaceID: scope.spaceID,
            engineStartedAt: scope.engineStartedAt, generation: scope.generation) : scope
        let objectID: String? = state == .absent ? nil : "doc-original"
        let paragraphID = [.complete, .completeModified, .completeDeleted].contains(state)
            ? "p-doc-original" : nil
        return .init(scope: responseScope, creationID: foreignID ? UUID() : id, state: state,
                     objectID: objectID, firstParagraphID: paragraphID)
    }
    func prepare(_ input: Operations.Creation) async throws {
        prepares += 1; events.append("prepare")
        try requireOriginal(input)
        if let prepareGate { await prepareGate.wait() }
        if preparationFailure { throw ProbeFailure.failed("Local durability refused") }
        events.append("durable")
    }
    func abort(_ input: Operations.Creation) {
        aborts += 1
    }
    func resume(_ input: Operations.Creation) async throws -> Operations.Receipt {
        try requireOriginal(input)
        resumes += 1; events.append("resume"); dispatched.append(input)
        guard events.contains("durable") else { throw ProbeFailure.failed("Resume preceded local durability") }
        if let resumeGate { await resumeGate.wait() }
        if disappearAtResume {
            state = .absent
            throw ProbeFailure.failed("Native existing-intent resume refused an absent receipt")
        }
        guard state.canResumeOriginal else { throw ProbeFailure.failed("Terminal receipt was resumed") }
        state = .complete; pending = false
        title = input.title; text = input.initialParagraph
        return .init(scope: scope, creationID: input.id,
                     document: .init(objectID: "doc-original", title: title),
                     firstParagraphID: "p-doc-original", state: .complete)
    }
    private func requireOriginal(_ input: Operations.Creation) throws {
        guard input.id == intent.id, input.title.utf8.elementsEqual(intent.title.utf8),
              input.initialParagraph.utf8.elementsEqual(intent.initialParagraph.utf8) else {
            throw ProbeFailure.failed("Original creation input changed")
        }
    }
    func transport(_ request: ManagedNotebookDocumentClient.Request) throws -> Data {
        let p = request.path
        if request.method == "PATCH" {
            patches += 1
            throw ProbeFailure.failed("Recovery unexpectedly wrote a paragraph")
        }
        if readFailure { throw ProbeFailure.failed("Current native read unavailable") }
        if request.method == "GET", p == ["v1", "pinkha", "capabilities"] {
            return try json(["contract": "pinkha-torah-native-v1", "managedPlaintextDocuments": 1,
                             "currentWriterObjectCreate": 1])
        }
        if request.method == "POST", p == ["v1", "spaces", scope.spaceID, "query"],
           let body = request.body,
           let object = try JSONSerialization.jsonObject(with: body) as? [String: Any],
           let objectID = object["objectId"] as? String {
            return try json(["records": [["id": "p-" + objectID, "type": "paragraph",
                "text": objectID == "doc-original" ? text : "Other native text",
                "nav": ["parentId": "", "pos": "a"]]], "total": 1, "hasNext": false])
        }
        if request.method == "GET", p.count == 6,
           Array(p.prefix(5)) == ["v1", "spaces", scope.spaceID, "pinkha", "managed-documents"] {
            return try json(["spaceId": scope.spaceID, "objectId": p[5], "managedPlaintext": true])
        }
        if request.method == "GET", p.count == 5,
           Array(p.prefix(4)) == ["v1", "spaces", scope.spaceID, "objects"] {
            return try json(["objectId": p[4], "record": ["id": p[4], "spaceId": scope.spaceID,
                "any": ["type": "page", "name": p[4] == "doc-original" ? title : "Other document"]]])
        }
        if request.method == "GET", p.count == 8,
           Array(p.prefix(4)) == ["v1", "spaces", scope.spaceID, "objects"],
           Array(p.suffix(3)) == ["editor", "editor_blocks", "markdown"] {
            return try json(["content": (p[4] == "doc-original" ? text : "Other native text") + "\n",
                             "version": "current-native-version"])
        }
        throw ProbeFailure.failed("Unexpected read route")
    }
    private func json(_ body: [String: Any]) throws -> Data {
        try JSONSerialization.data(withJSONObject: body, options: [.sortedKeys])
    }
}

@main @MainActor private struct ManagedNotebookCreationRecoveryProbe {
    typealias Operations = ManagedNotebookWorkspaceOperations
    typealias Controller = ManagedNotebookWorkspaceController
    typealias State = Operations.CreationRecoveryState

    static func intent(text: String = "Original exact input / טקסט מקורי") -> Operations.Creation {
        .init(id: UUID(), title: "Original title / כותרת מקורית", initialParagraph: text)
    }
    static func fixture(_ intent: Operations.Creation) -> Fixture {
        .init(scope: .init(accountID: "account", spaceID: "space",
                           engineStartedAt: "engine-current", generation: UUID()), intent: intent)
    }
    static func controller(_ fixture: Fixture, owner: Owner,
                           retaining: Bool) async throws -> Controller {
        let client = try ManagedNotebookDocumentClient(scope: fixture.scope,
            validateLease: { try await owner.validate() },
            transport: { try await fixture.transport($0) })
        let operations = Operations(documentClient: client, displayName: "Synthetic managed Space",
            validateLease: { try await owner.validate() }, isCurrent: { owner.active },
            list: { try await fixture.list($0) }, pendingCreations: { await fixture.pendingCreations() },
            prepareCreation: { try await fixture.prepare($0) },
            abortPreparedCreation: { await fixture.abort($0) },
            create: { try await fixture.create($0) }, reconcile: { await fixture.reconcile($0) },
            creationRecovery: { try await fixture.status($0) },
            resumeOriginalCreation: { try await fixture.resume($0) })
        let result = Controller(operations: operations)
        if retaining {
            try expect(result.offerRecovery(.init(accountID: fixture.scope.accountID,
                spaceID: fixture.scope.spaceID, draft: nil, creation: fixture.intent,
                creationWasSubmitted: true)), "Retained same-scope input was refused")
        }
        await result.loadInitial()
        try expect(result.listingPhase == .ready, "Initial display did not load")
        return result
    }

    static func metadataOnlyStatusNeverInventsInputOrMutation() async throws {
        let actual = intent(), owner = Owner(), source = fixture(actual)
        let consumer = try await controller(source, owner: owner, retaining: false)
        await source.configure(state: .complete)
        await consumer.checkPriorCreation(actual.id)
        try expect(consumer.priorCreationRecoveries[actual.id]?.objectID == "doc-original",
                   "Metadata-only status did not recover the lost native ID")
        try expect(consumer.creation == nil && !consumer.canResumeOriginalCreation,
                   "Metadata-only status fabricated input or permitted resume")
        await source.configure(state: .bootstrapStored)
        await consumer.checkPriorCreation(actual.id)
        try expect(consumer.priorCreationRecoveries[actual.id]?.canResumeOriginal == true
                   && !consumer.canResumeOriginalCreation, "Missing input did not fence consumer resume")
        await consumer.resumeOriginalCreation()
        try expect(await source.counts() == [0, 2, 0, 0, 0, 0, 0],
                   "Metadata checks invoked a creator or local preparation")
    }

    static func explicitResumeRequiresConsentOriginalInputAndDurability() async throws {
        let original = intent(), owner = Owner(), source = fixture(original)
        let consumer = try await controller(source, owner: owner, retaining: true)
        await consumer.checkCreation()
        try expect(consumer.creationRecoveryResult?.state == .bootstrapStored
                   && !consumer.canResumeOriginalCreation, "Partial status bypassed renewed consent")
        await consumer.resumeOriginalCreation()
        try expect(await source.counts()[2] == 0, "Resume without consent reached owner")
        consumer.acknowledgeOriginalResumeStorage(true)
        try expect(consumer.canResumeOriginalCreation, "Matching partial original could not be resumed")
        await consumer.resumeOriginalCreation()
        try expect(await source.eventOrder() == ["prepare", "durable", "resume"],
                   "Explicit resume bypassed the local durability barrier")
        let captured = await source.captured()
        try expect(captured.count == 1 && captured[0].id == original.id
                   && captured[0].initialParagraph.utf8.elementsEqual(original.initialParagraph.utf8),
                   "Resume used a replacement UUID or changed body")
        try expect(consumer.creation == nil && consumer.selectedEditor?.draft?.text == original.initialParagraph,
                   "Verified resume did not show the original native result")
        await consumer.resumeOriginalCreation()
        let counts = await source.counts()
        try expect(counts[0] == 0 && counts[2] == 1 && counts[6] == 0,
                   "Successful recovery dispatched another create or editor write")
    }

    static func terminalLegacyAndInvalidInputRemainUncertainWithoutResume() async throws {
        for state in [State.absent, .completeDeleted, .deleted, .obsolete, .legacyUnresolved] {
            let original = intent(), owner = Owner(), source = fixture(original)
            await source.configure(state: state)
            let consumer = try await controller(source, owner: owner, retaining: true)
            await consumer.checkCreation()
            consumer.acknowledgeOriginalResumeStorage(true)
            await consumer.resumeOriginalCreation()
            try expect(consumer.creation == original && consumer.creationPhase == .uncertain,
                       "Terminal/legacy result erased retained original input")
            try expect(!consumer.canResumeOriginalCreation && !consumer.beginCreation(),
                       "Terminal/legacy result enabled replacement or resume")
            let counts = await source.counts()
            try expect(counts[0] == 0 && counts[2] == 0 && counts[4] == 0 && counts[6] == 0,
                       "Terminal/legacy check mutated content")
            try expect(counts[3] == (state == .legacyUnresolved ? 1 : 0),
                       "Legacy read-only reconciliation was not kept separate")
        }
        for text in ["contains\0nul", String(repeating: "x", count: 65_537)] {
            let original = intent(text: text), owner = Owner(), source = fixture(original)
            let consumer = try await controller(source, owner: owner, retaining: true)
            await consumer.checkCreation()
            consumer.acknowledgeOriginalResumeStorage(true)
            await consumer.resumeOriginalCreation()
            try expect(!consumer.canResumeOriginalCreation && consumer.creation == original,
                       "Invalid-for-native local text was lost or admitted")
            try expect(await source.counts()[2] == 0, "Invalid original input reached resume")
        }
    }

    static func modifiedReceiptReadsCurrentContentAndPreservesFailedOrDirtyRecovery() async throws {
        let original = intent(), owner = Owner(), source = fixture(original)
        await source.configure(state: .completeModified)
        let consumer = try await controller(source, owner: owner, retaining: true)
        await consumer.checkCreation()
        try expect(consumer.creation == nil && consumer.selectedEditor?.phase == .ready
                   && consumer.selectedEditor?.draft == nil, "Modified receipt reapplied original draft")
        try expect(consumer.selectedEditor?.snapshot?.title == "Current title / כותרת עדכנית"
                   && consumer.selectedEditor?.snapshot?.blocks.first?.text == "Current native paragraph / פסקה עדכנית",
                   "Modified receipt did not read current native content")
        try expect(consumer.lastRecoveredCreation?.state == .completeModified,
                   "Historical acknowledgement was presented as original current content")
        try expect(await source.counts() == [0, 1, 0, 0, 0, 0, 0], "Modified recovery wrote content")

        let failureSource = fixture(original), failureOwner = Owner()
        await failureSource.configure(state: .completeModified, readFailure: true)
        let failed = try await controller(failureSource, owner: failureOwner, retaining: true)
        await failed.checkCreation()
        try expect(failed.creation == original && failed.creationPhase == .uncertain
                   && failed.selectedEditor == nil, "Failed current read consumed original recovery")

        let dirtySource = fixture(original), dirtyOwner = Owner()
        await dirtySource.configure(state: .completeModified)
        let dirty = try await controller(dirtySource, owner: dirtyOwner, retaining: true)
        await dirty.open(.init(objectID: "doc-other", title: "Other document"))
        guard let editor = dirty.selectedEditor else { throw ProbeFailure.failed("Other editor missing") }
        try expect(editor.beginEditing(blockID: "p-doc-other"), "Could not begin other local draft")
        editor.updateDraft("Other unsaved input")
        await dirty.checkCreation()
        try expect(dirty.creation == original && dirty.selectedEditor === editor
                   && editor.draft?.text == "Other unsaved input", "Creation recovery discarded another dirty draft")
    }

    static func foreignAndLateStatusCannotEnableResumeOrRevealOldAccount() async throws {
        for foreignScope in [true, false] {
            let original = intent(), owner = Owner(), source = fixture(original)
            await source.configure(foreignScope: foreignScope, foreignID: !foreignScope)
            let consumer = try await controller(source, owner: owner, retaining: true)
            await consumer.checkCreation()
            try expect(consumer.creation == original && consumer.creationRecoveryResult == nil
                       && !consumer.canResumeOriginalCreation, "Foreign status became actionable")
            if foreignScope { try expect(!consumer.isSessionActive, "Foreign account scope was not revoked") }
        }
        let original = intent(), owner = Owner(), source = fixture(original), gate = Gate()
        let consumer = try await controller(source, owner: owner, retaining: true)
        await source.configure(statusGate: gate)
        let check = Task { await consumer.checkCreation() }
        try await eventually { await gate.hasEntered() }
        consumer.invalidateSession(); owner.active = false
        await gate.release(); await check.value
        try expect(consumer.creation == original && consumer.creationRecoveryResult == nil
                   && consumer.documents.isEmpty && consumer.selectedEditor == nil,
                   "Late status reopened revoked-account content")
    }

    static func failedCancelledOrRevokedResumeNeverDowngradesPriorSubmission() async throws {
        // A local durability refusal must precede any native resume.
        let original = intent(), owner = Owner(), source = fixture(original)
        await source.configure(preparationFailure: true)
        let consumer = try await controller(source, owner: owner, retaining: true)
        await consumer.checkCreation(); consumer.acknowledgeOriginalResumeStorage(true)
        await consumer.resumeOriginalCreation()
        try expect(await source.counts()[2] == 0 && consumer.creation == original
                   && consumer.recoverySnapshot()?.creationWasSubmitted == true,
                   "Durability refusal lost input or reclassified an old dispatch")

        // Controlled cancellation or forced revocation before resume dispatch
        // may abort local preparation but cannot make the original create unsent.
        for revoke in [false, true] {
            let original = intent(), owner = Owner(), source = fixture(original), gate = Gate()
            let consumer = try await controller(source, owner: owner, retaining: true)
            await consumer.checkCreation(); consumer.acknowledgeOriginalResumeStorage(true)
            await source.configure(prepareGate: gate)
            let resume = Task { await consumer.resumeOriginalCreation() }
            try await eventually { await gate.hasEntered() }
            if revoke { consumer.invalidateSession(); owner.active = false }
            else { resume.cancel() }
            await gate.release(); await resume.value
            let counts = await source.counts()
            try expect(counts[2] == 0 && counts[5] == 1 && consumer.creation == original
                       && consumer.recoverySnapshot()?.creationWasSubmitted == true,
                       "Pre-dispatch interruption downgraded existing uncertainty or resumed")
            try expect(consumer.creationPhase == .uncertain && !consumer.canResumeOriginalCreation,
                       "Cancelled resume retained actionable stale status")
        }

        // A native ACK arriving after forced teardown must remain recoverable,
        // while no old-account editor is exposed by this consumer.
        let lateOriginal = intent(), lateOwner = Owner(), lateSource = fixture(lateOriginal), lateGate = Gate()
        let late = try await controller(lateSource, owner: lateOwner, retaining: true)
        await late.checkCreation(); late.acknowledgeOriginalResumeStorage(true)
        await lateSource.configure(resumeGate: lateGate)
        let pending = Task { await late.resumeOriginalCreation() }
        try await eventually { await lateGate.hasEntered() }
        late.invalidateSession(); lateOwner.active = false
        await lateGate.release(); await pending.value
        try expect(late.creation == lateOriginal && late.recoverySnapshot()?.creationWasSubmitted == true
                   && late.selectedEditor == nil && late.documents.isEmpty,
                   "Late resume acknowledgement consumed recovery or reopened old content")
        let lateCounts = await lateSource.counts()
        try expect(lateCounts[0] == 0 && lateCounts[2] == 1, "Late resume issued a new create")
    }

    static func nativeAbsenceAtResumeRequiresAnotherReadWithoutFallback() async throws {
        let original = intent(), owner = Owner(), source = fixture(original)
        let consumer = try await controller(source, owner: owner, retaining: true)
        await consumer.checkCreation(); consumer.acknowledgeOriginalResumeStorage(true)
        await source.configure(disappearAtResume: true)
        await consumer.resumeOriginalCreation()
        try expect(consumer.creation == original && consumer.creationRecoveryResult == nil
                   && consumer.creationPhase == .uncertain && !consumer.canResumeOriginalCreation,
                   "Refused resume reused stale partial state")
        await consumer.checkCreation()
        try expect(consumer.creationRecoveryResult?.state == .absent && consumer.creation == original,
                   "Fresh absent status lost the original uncertain request")
        let counts = await source.counts()
        try expect(counts[0] == 0 && counts[1] == 2 && counts[2] == 1 && counts[6] == 0,
                   "Native absence caused fallback creation")
    }

    static func main() async throws {
        let cases: [(String, @MainActor () async throws -> Void)] = [
            ("metadata-only-status-without-invented-input", metadataOnlyStatusNeverInventsInputOrMutation),
            ("explicit-original-resume-consent-and-durability", explicitResumeRequiresConsentOriginalInputAndDurability),
            ("terminal-legacy-invalid-input-refusal", terminalLegacyAndInvalidInputRemainUncertainWithoutResume),
            ("modified-receipt-current-read-and-draft-preservation", modifiedReceiptReadsCurrentContentAndPreservesFailedOrDirtyRecovery),
            ("foreign-and-late-status-lifetime-fence", foreignAndLateStatusCannotEnableResumeOrRevealOldAccount),
            ("resume-durability-cancellation-and-revocation", failedCancelledOrRevokedResumeNeverDowngradesPriorSubmission),
            ("resume-absence-no-create-fallback", nativeAbsenceAtResumeRequiresAnotherReadWithoutFallback)
        ]
        for (name, run) in cases { try await run(); print("PASS \(name)") }
        print("PASS managed-creation-recovery \(cases.count)/\(cases.count); controlled consumer evidence only")
    }
}
