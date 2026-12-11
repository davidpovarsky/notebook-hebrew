# Manual175 first batch04: real prepare and preserved partial session

## Outcome

The single native invocation reached the real signed QA Notebook app. Checkpoint and prepare completed successfully, and the original NotesSyncKit created an automatic Apple Notes destination plus a fenced session and one-note claim.

The workflow did **not** export a selected rich file, import a note, commit a receipt, or return a durable ACK. The original failure is retained. No second first-batch invocation, ledger reset, or new session was launched.

App source remains f0b1de974750e5430bdfc747a3568e60aaba4f57. This delivery contains QA evidence and a separate proposed recovery control only.

## Actual run

- Provider job: job_b5d85427991e, one dispatch, provider exit0.
- Native entry:2026-12-11 06:06:38.107960 UTC.
- Original native deadline:06:07:38.105754 UTC; original whole deadline:06:08:32.839913 UTC.
- Native exit:−15. Original reason:OBSERVER_OR_ENTRY_ERROR_UNCERTAIN.
- Controller recorded PermissionError(1, 'Operation not permitted'). The original code stored repr without traceback, so the exact Python operation is unknown. This is not an AppIntent exception string.
- Native workflow cancellation completed at06:07:36.868110 UTC after its XPC connection was invalidated, before the native deadline.
- QA app was normally closed; independent recorded PID/group absence was confirmed twice at06:08:20.210698 and06:08:20.620885 UTC.

The raw lifecycle binds BackgroundShortcutRunner97474 to the actual175-action F604 workflow. Runner97781 was a separate zero-action Spotlight request, not another manual175 invocation.

## Actual permission and where progress stopped

The full public AX tree and screenshot showed the standard question asking whether the exact QA shortcut may share3 notes and1 text item with Notebook. All three synthetic fixture titles were visible. The agent reviewed that actual image/text and pressed **Allow Once** once. Native logs independently confirm the response at06:07:20.235493 UTC. No Always Allow, system permission database, authentication setting, or source note was changed.

Checkpoint43 completed at06:06:39.567269 UTC. Prepare51 completed at06:07:20.264134 UTC. The next original QA action, pendingChanges60, began at06:07:20.303834 UTC and was cancelled at06:07:36.867827 UTC. The importOnly bridge would return[] without claiming the outbox, but the native action did not complete.

After the successful Allow Once, the public CG Privacy window resized before the AX geometry observation. The exact-match observer stopped with zero matching AX windows. No second prompt text or image was captured, and its meaning is not inferred from the resize.

## Durable state preserved exactly

The verifier opened the **existing** sync.lock with O_RDONLY|O_NOFOLLOW and LOCK_EX|LOCK_NB. It did not create a lock or edit product state. Two locked reads were stable. A direct scandir check, which raises on errors, separately established that the managed Apple Notes directory was empty. Exact original session bytes were copied read-only under that same existing lock to RECOVERED-PARTIAL-session-v2.json.

| Field | Actual value |
|---|---|
| Session |6D04AF39-6A25-4729-A2F5-E22210403E3D |
| Claim |56B3DCB6-3CFF-4013-867F-AAB653987E9D |
| Lease epoch |1 |
| Batch number |1 |
| Status |exporting |
| Capture format |webarchive-v1 |
| Committed / receipts |[] / {} |
| Selected note |NBQ edd324e7 03 PDF |
| Selection |One-based source-inventory ordinal1 |
| Destination |Automatic managed Apple Notes directory |
| Configuration |Same QA identifier; importOnly; batchSize1; automatically=false |

The selected export basename is nsync-dbb4e1bc4f78c829797ae0f77a3ab7a49fde00657d48f17fc363544e2f3f69d7. The original manifest uses the source-defined legacy identity, not a genuine Apple Notes UUID. No claim of native-ID equivalence is made.

## Source-bound recovery proposal

The original SDK refuses ordinary resume while a claim exists; another prepare returns wait. The explicit recovery path is the original QA AppleNotesSyncIntent resumeSync action with:

    {"confirmedPreviousRunEnded":true,"leaseEpoch":1,"sessionID":"6D04AF39-6A25-4729-A2F5-E22210403E3D"}

The app routes this to original recoverInterruptedBatch under its SDK lock. Expected result: same session/manifest/committed/receipts, claim retired, epoch2, waitingNext. This is fenced recovery, not an import or ACK.

A separate three-action QA control was compiled with approved Cherri174bd/a30cae and signed through the previously accepted Hubsign route: Nothing clears inherited input, the original QA AppIntent performs the exact literal control, and Return outputs its progress. The signed artifact is staged only. Native import, current three-field/route qualification, and actual execution remain separate coordinated gates. Shipping Resume4 is the production iTorah notification dispatcher and is not used or modified.

The proposed manual-continuation observer changes only bounded re-observation of zero-match CG/AX transitions and recognition of the exact already observed3-fixture-plus1-text prompt. It still captures current full AX/image, uses Allow Once only for that exact scope, preserves per-prompt input fencing, and stops for unknown prompts. It has not run.

After a recovery invocation, even an uncertain output must be reconciled through the existing lock before any successor. No manual ledger editing, automatic retry, or automatic next batch is allowed.

## Evidence

| Receipt | SHA256 |
|---|---|
| Actual native result |39b59b7db415262e21fd40995e2f991ee73330a045b693afe3b3f7770b8f9376 |
| Independent physical closure |94480a8b59e911e6028c5c1d1da7c9752d77f991c1400a24338e0c1a993c7e80 |
| Locked durable readback |33d36ffbc0d0a8983aa73912ec645f0df5893284ccd8b005e6486d777234bc05 |
| Strict directory-read completeness |aea1a8554e31abfbd82c27af21748a052a06a9478c16d1c811868e179bb9b66a |
| Exact original session bytes |8c0bc78d56b3a621e9d054f6d8f410c7b38fec7025cecb332ee300c811a26611 |
| Post-partial configuration |cf70a872c79f2b192c3f6c7063c5307c386af8b9a350f32cca728d553dd5f67e |
| Actual raw lifecycle |60ea2114ce429c3b91ab939279b10fa410e172a03f8fbf1328c0b9f178fe571b |
| Causal/state reconciliation |6f457e03308d9268cae04717a7acf70cfff14c2f3e84d815383566f91b46f1ee |
| Mac mirror manifest |e5cb8296f66a8a59e24f4db965480503aa8b8627d995157b4cf116e219bde417 |

The full raw42-file Mac snapshot, exact session bytes, provider results, immutable executed source, controller/observer receipts, actual prompt image, and source-bound recovery reads are in manual175-firstbatch04/. Recovery preparation is in same-session-recovery01-preparation/. Original runs01–03 and all prior Save/ZIP/export evidence remain unchanged.
