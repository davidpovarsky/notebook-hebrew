# Notes sync wave 3

## Baseline and purpose

The approved plan is [Asana wave 3](https://app.asana.com/1/1219597879016953/project/1220940805360104/task/1220997607355509). Baseline source is `47be4accba672c89eaf4dee1d8ba291bada6c6c3`.

The prior binary 1.4.1 (2026112903), source `2964570f0d29d0cfd75580cc708cc73be7cb727f`, was independently verified on 2026-11-29 18:35:05 UTC: upload COMPLETE, processing VALID, internal IN_BETA_TESTING, existing group included. This receipt does not apply to the new candidate.

Candidate 1.5.0 (2026112904) adds bounded, resumable sync and Live Activity, retaining Notebook's original system UI and existing file format.

## Boundaries

| Component | Responsibility |
| --- | --- |
| NotesSyncKit | Reusable import/journal/receipt/identity/session/fencing/batch/outbox engine; no Notebook UI |
| NotebookKit | Existing export conversion, security-scoped destination, settings and status; thin engine adapter |
| NotebookCapture | Lightweight Activity attributes and interactive resume intent shared with Widgets |
| Notebook app | Discoverable action, original generated host bindings and trigger adapter |
| NotebookWidgets | Live Activity layout; no heavyweight app/trigger library dependency |
| Shortcut | Apple's Notes access, metadata, reserved subset conversion, checkpoint save and supported create/append |

Use the original [iTorahShortcutsKit](https://github.com/davidpovarsky/iTorahShortcutsKit) pinned to `927141c25475f99a0f2a5e1b4e2318005bc99fa1` (v0.1.0-rc.5). Generate host bindings with its own installer. Preserve exactly one root entity association.

## Bridge contract

Original action/files/payload parameters and importFiles/importFolder/importManifest/pendingChanges/acknowledgeChanges remain compatible.

| Operation | Behavior |
| --- | --- |
| prepareSync | Reconcile metadata and exclusively reserve at most 100 notes before content conversion |
| commitSync | Validate reservation/content, commit via durable journal, return receipt and canonical checkpoint |
| syncStatus | Read authoritative state without claiming work |
| pauseSync | Pause while preserving uncertain external work |
| resumeSync | Resume a safe paused/acknowledged session; `confirmedPreviousRunEnded: true` explicitly invokes interrupted-batch recovery |
| continueSync | After Shortcut checkpoint save, validate ACK/fence and request the next round |
| heartbeatSync | Update the existing reservation heartbeat; never infer that stale external work has ended |

Schema 2 responses carry `sessionID`, optional `batchID`, `leaseEpoch`, `manifestRevision`, `status`, `nextAction` and a canonical `checkpoint` object. The checkpoint fields are `schemaVersion=2`, `sessionID`, `manifestRevision`, `cursor`, `leaseEpoch` and optional `receiptID`. The cursor is a diagnostic committed count, not a source-list offset. Selected entries contain a one-based `index` into that exact current metadata list and opaque `exportBasename`; the index is transient lookup only.

Prepare requests accept a `manifest` array, optional `checkpoint` object or encoded JSON string, and optional `trigger` object. The equivalent `manifestJSON`, `checkpointJSON` and `triggerJSON` fields simplify Shortcut transport by carrying encoded JSON strings. Empty optional transport strings mean absent; an empty manifest is `[]`. Malformed nonempty values fail. Responses keep `checkpoint` as an object; serialize it when saving the checkpoint file. Pass the complete prepared envelope to `commitSync` and `heartbeatSync`; after checkpoint save, pass the complete acknowledged envelope to `continueSync`.

Metadata contains `title`, `folder` and `createdAt`; `modifiedAt`, `estimatedBytes` and a genuine `sourceID` are optional. No invented Apple Notes ID. Legacy compound identities preserve ambiguous rename/move as a copy rather than risking overwrite.

The SDK accepts at most 25,000 metadata records / 8 MiB canonical metadata and reserves at most 100 notes per schema 2 batch. Actual batch content is capped at 128 MiB, with 8 MiB Markdown and 64 MiB assets per note. The 32 MiB selection estimate is a target, not that hard content ceiling. Notebook additionally bounds file count and bridge JSON; the [SDK runtime limits](../Packages/NotesSyncKit/README.md#runtime-limits) distinguish these host limits from public SDK limits.

## Ordering and recovery

1. Gather metadata without converting all note bodies.
2. Reserve one bounded subset under the engine lock.
3. Convert only that subset and its supported attachments.
4. Commit files/journal and durable receipt.
5. Save canonical checkpoint in the Shortcut's dedicated file.
6. Validate it through continueSync, then queue a next-batch request.
7. The authorized receive automation runs the exact name Notebook Notes Sync.

App ledger is authoritative. Interruption after commit but before checkpoint save can be recovered from the ledger. Identical replay returns its original receipt; a changed payload cannot reuse an old batch. Corrupt/missing/stale Shortcut state never silently clears engine state. Duplicate triggers cannot claim the same active reservation. Stale heartbeat is not proof of process death; confirmed recovery advances the fencing epoch.

Outbox remains separate from import cursor. Preserve non-expiring uncertain claims, operation IDs, retry markers and individual ACKs. Ambiguous target/write remains pending. No automatic source deletion, full-body Notes replacement or unverified outgoing attachment round trip.

## Progress and privacy

Show real committed counts, known total, phase, batch and last update. Unknown totals remain indeterminate. Animate supported update transitions; do not claim perpetual background animation. Display stale status without claiming a running external process stopped.

No note titles/bodies on the lock screen. Resume validates session/fence, and never repeats an active uncertain write. In-app status/controls remain available when ActivityKit is unavailable. Trigger payload contains routing identifiers only. Queued notification is distinct from Shortcut execution.

## Migration and rollback

Preserve existing destination bookmarks, note files, identity maps, journals and outbox. Extend state with versioned session data; never reset it as migration. Keep legacy bridge operations and documented import-only/folder fallback.

Disable conflicting old automations before enabling the new fixed-name Shortcut. During rollback, preserve application support and note data; pause synchronization if an older binary cannot interpret an active newer session, then reinstall a compatible binary to recover.

## Verification ownership

| Gate | Owner and evidence |
| --- | --- |
| Core | 18 focused Mac SDK tests passed: 0/1/99/100/101/200/201 boundaries, 1,000 actual writes, 10,000 metadata planning, interruptions/replay/fences/identity/outbox |
| Large write evidence | Original 10,000-write invocation reached its 900-second watcher bound (TIMEOUT); its descendant completed the fixture. A separate verification-only XCTest passed 1/1, checking all 10,000 contents, 100 receipts, exact counts and unchanged replay state. These are distinct receipts in `Packages/NotesSyncKit/Evidence` |
| Shortcut | Deterministic generation, structural contract validation, original signing receipt and SHA256 |
| Integration | Exact-SHA Xcode build, focused native iPhone/iPad UI and actual Shortcuts catalog/import/action checks |
| Release | Signed archive/IPA/hash, entitlements and metadata audit, upload COMPLETE, processing VALID, existing tester group |
| S11 physical acceptance | Installed exact build/device/OS and real background/locked/interruption tests; never substituted by simulator evidence |

## New release evidence

Implementation and new candidate validation are in progress. Append exact final SHA, observed checks and release receipt here and in Asana. Do not reuse the baseline release receipt as evidence for the new candidate.
