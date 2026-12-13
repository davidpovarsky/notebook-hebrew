# S07: actual UI copy reached the original durable outbox

The unchanged QA1001 app queued exactly one new Create operation, **DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5**, from the existing UI-created 97-byte note. The actual route was select the existing note, File, Apple Notes, Create a copy. The app displayed “Queued for the next sync.” The actual UI and locked state prove this enqueue; no Apple Notes consumer or ACK has run.

## Scope and preservation

The earlier partial creation and direction-setting phases remain preserved. This phase did not create another note, type content, change Settings, dismiss/replay the confirmation, invoke a Shortcut/AppIntent, or write an Apple note. The stable saved-byte checkpoint preceded the queue action; it does not claim an unsupported Cmd+S handler.

The new outbox has the single Create object and one unclaimed ID. Session 2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067, all three incoming receipts, all eight managed content files, the private 97-byte file, and the actual BOTH configuration are unchanged. The new state is e9a7b5276efdaa8f57b5c6b3c27df5c74584368b73247ff86634313dd06ef302.

## Actual execution and closure

One controller (PID45219, PG45218) launched QA PID45240 at17:09UTC. Four input actions and five observations completed within the original270-second observation /30-second normal-close envelope. It closed normally at17:11:02UTC with OPERATOR_COMPLETED_NORMAL_UI.

The independent closure records 39 PIDs and 38 process groups absent in both17:11:19 and17:11:24 observations. The existing ledger lock was used for two stable post-closure reads. The source stage and all native/UI resource scope are returned.

## Evidence and next gate

UI-DONE.json, PHASE-RESULT.json, PHYSICAL-CLOSURE.json, and LOCKED-QUEUE-RECONCILIATION.json are the original Mac bytes. MIRROR-MANIFEST.json binds all62 raw files (1,291,622bytes); the five actual screenshots are retained.

The next separately coordinated operation is the original outgoing claim/Create/readback/ACK path for this exact UUID. It must verify the complete actual body and marker before ACK. An uncertain Create must retain the claim and must not be retried. This result remains partial OUT01 scope until that path succeeds; it is not acceptance of the full production172/174 Shortcut.

![Actual queued confirmation](UI-OBSERVATION-05-WINDOW-00.png)
