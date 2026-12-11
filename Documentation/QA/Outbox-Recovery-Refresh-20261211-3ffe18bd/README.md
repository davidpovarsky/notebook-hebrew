# Outbox recovery visibility after a failed Settings refresh

## Status and scope

Source candidate only, based directly on frozen product 57f8ff693807700e6dc9f177a845c5f1ebc38a91.
The shipped/tested 1.5.2/2026121102 source and all live Notes data remain unchanged.
No Mac call, application launch, ledger mutation, Shortcut replay, compiler, or XCTest execution was performed for this leaf.

The patch changes one Settings Swift file, one English and one Hebrew localization entry, and adds two regressions to the existing AppleNotesSyncCheckpointBridgeTests class. The service, adapter, shared engine, state format, claim generation, confirmation dialog, and AppIntent routes are unchanged.

## What the evidence proves

The retained 04b Settings capture at 2026-12-11T23:07:14.375716Z shows the complete sync-status card: Sync complete, Notes saved 3, Sync now, and Show imported notes. The install/update section follows. The expected outgoing recovery control is not visible in that card at this observation. The 43-node AX observation is evidence about that recorded tree, not proof that every possible offscreen/lazy control was inspected.

- AX: UI-OBSERVATION-03.json, SHA-256 e95622c371f581ef51ccef22932cfd37a6cb253b09d067caaa0b1097afa8e174.
- Screenshot: UI-OBSERVATION-03-WINDOW-00.png, SHA-256 8b3b72eb11a746d33f9556c0484b0ed33ff5887823fadbda157893cff78823fc.
- Locked preservation: 3b730068513772b18332352c9766b23fac74953ef369c84b70deb36e302db8ee.
- Raw directory: /mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-claim-recovery04b-actual/native.

The actual state still has incoming completed, enabled true, direction both, outgoing operation DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5 claimed by generation 268CA23D-A931-48DB-A74F-E21109D13706, and no outgoing ACK. This state should expose recovery after a successful outgoing snapshot. Incoming completion is not a condition that hides it.

The Settings input completed at 23:07:08.403183Z. Retained helper records show no preservation lock spanning that input: the input's state read finished before AXPress; the live monitor only read metadata. App-internal lock attempts and the swallowed error were not recorded. Therefore the source failure mode below is established, but it is not proven to be the runtime cause of 04b.

## Source defect

Frozen AppleNotesSyncSettings.swift (c1603db217e7b4df3c4218eb0e2c80fd2d3c8c84cf9ddd1933b0241994ddf3b8) starts incoming-progress and outgoing-snapshot reads in separate tasks at lines 259–274. refreshPending at 640–651 first clears the captured claim and destination; the task suppresses all thrown errors with try?. A failed read thus looks like no outgoing claim and has no retry until selection/outboxRevision changes.

AppleNotesSyncService.swift (501d4667d2c0b23e58d67ad808ea350edb0f9761f52c19cbc6f79c2820ac68f6) creates a new engine for each connection (331–341). Incoming refresh (505–511) and pending snapshot (408–410) therefore use different actors.

NotesSyncEngine.swift (352de45ef28ba1add98841fddc96bacd6575caf8baf0a9493324963eed659086) uses the same nonblocking LOCK_EX|LOCK_NB state lock (161–169). Its outgoing snapshot (634–638) returns the durable outbound claim. NotesSyncBatches.swift (e537b2979c5bab22dcff069fddb27ccc0f4f13d2c304d2d9a32dd2a74911d970) reads progress under that lock (315–316). Two initial readers can contend; unrelated read errors have the same misleading UI outcome.

## Correction

1. Perform the outgoing read, then the incoming progress read in one Settings task. Either read still gets its own error handling; an incoming failure cannot prevent the outgoing attempt.
2. Retain the last successful snapshot for the same destination during loading, failure, or cancellation. A destination change discards it.
3. Represent unknown/loading/failure separately from a successfully observed empty queue. Sync configuration, a new Sync now, Undo, and recovery activation are disabled until the outgoing state is current. A retained recovery button remains visible but inactive while its snapshot is unknown.
4. Show a localized Reload queued changes button only after an actual read failure. It performs the existing read only, with no automatic outgoing action and no debug text.
5. Fence accepted completions by captured destination, revision, and a per-request identity. Cancellation and stale results cannot erase or rebind a newer snapshot.

The existing recovery confirmation still captures destination and full claim. The service/core revalidate those identities under the original lock before an explicit recovery. The production patch introduces no call to resume, claim, release, requeue, or acknowledge.

## Focused regression contract — NOT RUN

Two methods are added to the existing AppleNotesSyncCheckpointBridgeTests class:

- testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry: establish a completed incoming session and a separately claimed outgoing operation using existing service APIs in a test-owned temporary fixture. Hold the actual sync.lock to deterministically force Failure.busy. Verify initial failure is unknown with a retry; after unlocking, an explicit snapshot read establishes the real claim. Force another busy refresh and verify the same claim remains visible, controls remain unverified, and a later explicit retry restores current state. Exact state.json, session-v2.json, and note bytes remain unchanged throughout all reads.
- testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions: use a genuine claimed snapshot from the same fixture. Deliver older revision success/failure, overlapping requests with identical destination and revision, a cancelled completion, and a previous destination completion in a controlled order. Verify they cannot clear or transplant the current claim. Only a successful read for the current destination may establish no claim.

The fixture uses an isolated UserDefaults suite and temporary directory, following existing tests; it references no live UUID, app defaults, or actual note paths. No sleep or probabilistic race is used. These tests are source preparation, not a claimed native or XCTest PASS.

## Verification and required acceptance

Completed source checks: exact base/preimage checks, git diff --check, scoped changed-file review, and unchanged service/core/claim-confirmation call sites. Full patch is in SETTINGS-REFRESH.diff and file hashes are in SOURCE-BINDINGS.json.

Required before native acceptance: compile and run the two focused methods in the existing NotebookKit test target through the coordinated original Mac route. Then a new built/signed application must demonstrate the normal Settings recovery control with completed incoming plus a claimed outgoing operation, including a transient read failure/retry. Existing 1102 warm/cold acceptance is retained for its original scope and does not cover this new leaf. Any real recovery invocation must use the existing in-app confirmation, original captured-claim/Notes-worker fences, and a separately coordinated finite native phase. The user's execution authorization is already established; this source-only leaf does not itself admit a native phase.

## Independent source review

Root and Apple Notes peer review accepted the Settings design. The peer directly verified the final same-destination/same-revision overlap regression and reported no remaining concrete source blocker. Final Settings SHA-256 is77afdc3cfeaedccbdd953df08b7a8b162457ba76708c4ede8d6587e77159391d; tests9ef0b1c17e8a5723febe7b515f2594d53438fb34840b898edbd85e4284a9f4e1; full patch0f1d40978bf507888c1033936c454a7d4c48637df2cb34651190d00c8b383b56. This is source review only; the two XCTest methods and new application behavior remain NOT_RUN.
