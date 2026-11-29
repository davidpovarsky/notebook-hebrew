# NotesSyncKit

Reusable Swift package for local note import, identity, durable batches and supported outbound operations.
It is the single implementation extracted from Notebook's existing sync engine. The package uses Foundation,
CryptoKit and coordinated Apple file access; iOS 16+ and macOS 13+. It does not open Apple's private Notes database.

## Host adapter

Create NotesSyncEngine(destination:stateFolder:normalizer:). The normalizer receives Markdown, the original
title and verified attachment targets; use the host's existing converter to preserve its format rules.
Notebook's AppleNotesSyncEngine is a thin adapter and keeps the legacy export parser. Other hosts can supply
their own converter and bridge without copying this package. Anytype integration is a future host adapter,
not a claim that its CRDT or native store has been changed.

The existing snapshot/import/outbox APIs and v1 state.json/pending.json are retained. Session metadata
is added in session-v2.json; no data or queue is deleted during migration. Completed sessions are retained
under Sessions. State and journals use atomic replacement and fsync before success is returned.

## Version 2 batch contract

1. Discover metadata only and call prepareBatch: title, folder, creation date, optional modification date,
   optional verified native source ID and optional estimated byte count.
2. The package persists a reservation for up to 100 identities. The selection contains a one-based index
   into that exact metadata snapshot and an opaque exportBasename. Only then convert those source notes.
3. Export exportBasename.md; attachments share the prefix exportBasename^. Notebook's adapter binds
   exports to the authoritative reserved metadata, preserving title/folder and asset association.
4. Call commitBatch with that exact prepared envelope and content. The existing per-note journal, file
   coordination, conflict handling, state commit and session receipt complete before ACK.
5. Persist the returned canonical checkpoint in Shortcuts. Then call the bridge's continueSync, which
   authorizes a next-round trigger against the current receipt and fence. Notification delivery never
   counts as successful Shortcut execution.

nextAction: export, wait, nextBatch, or finish. A competing prepare returns no selection.
The persisted cursor is diagnostic only; selection uses identity sets. Legacy identity combines full
creation timestamp, folder and title. Duplicate identities stop before writing. Changes during scanning
are deferred and not counted as committed; a later current inventory starts a retained delta session.

Canonical checkpoint fields: schemaVersion=2, sessionID, manifestRevision, cursor, leaseEpoch,
and optional receiptID. The bridge accepts checkpoint objects or encoded JSON. For a small Shortcut
graph, manifestJSON, checkpointJSON, and triggerJSON can be supplied as strings; empty optional
transport strings mean absent. Malformed nonempty values fail explicitly.

Limits: 25,000 metadata records / 8 MiB encoded metadata, maximum 100 notes, 128 MiB content per batch,
8 MiB Markdown per note and 64 MiB assets per note. Known estimates reduce batches at 32 MiB before export;
observed heavy commits lower later batch sizes. These are validation ceilings, not device memory guarantees.

## Recovery and progress

batchProgress, pauseBatch, resumeBatch, heartbeatBatch and recoverInterruptedBatch expose current
state. NotesSyncProgress has no note titles or content. A stale heartbeat is not evidence that a Shortcut
has ended, and cannot clear its reservation. Explicit recovery requires confirmation that the prior Shortcut
ended, advances the fence and retains imported files/journals. Old requests and late writes are rejected.
Repeated batch content returns the exact stored receipt; changed content under a completed batch ID is rejected.

Pause while exporting allows the already reserved batch to finish and prevents continuation. Resume with no
active claim advances the epoch, invalidating old queued triggers. authorizeContinuation requires the
current durable ACK and no active claim. The host decides whether an authorized automation is enabled.

## Outbound writes

The existing create/append outbox is preserved. Claims are capped at 100 and never expire implicitly:
a permission dialog may remain open longer than any timeout. Operation markers and partial acknowledgements
allow the bridge to confirm each write individually. Ambiguous source or marker matches must remain
unacknowledged. No full-body replacement, automatic deletion or unverified attachment upload is implemented.

## Verification

swift test on the dedicated Scaleway Mac is the focused package gate. The recorded r3 run passed 18 tests
with no failures, covering 0/1/99/100/101/200/201 boundaries; 1,000 actual note writes in ten durable batches;
10,000 metadata selection; replay; partial failure; commit-before-ACK; checkpoint corruption; fencing,
pause/resume, continuation authorization and outbound claims. The 10,000 case is metadata planning, not
10,000 file writes. Receipt and source hashes are retained in Evidence.

Notebook's native package, UI, system Shortcuts, signing and physical-device gates are separate.

## Additional 10,000-file acceptance

The focused large-inventory invocation reached its 900-second watcher bound (exit 124), with 9,800
notes durably acknowledged at the first post-timeout observation. Its XCTest descendant briefly outlived
the terminated SwiftPM watcher and finished 10,000 notes / 100 batches. This invocation remains recorded
as TIMEOUT, not as a passing XCTest run.

A separate verification-only XCTest passed 1/1 in 4.265 seconds on that retained fixture: all 10,000 file
contents and imported hashes, exact names/count, 100 durable receipts, completed state and last-batch
replay were verified. The state and ledger bytes remained identical after replay. It did not reimport notes
or call recovery on an already completed ledger. Session ledger: 4,105,144 bytes; import state: 3,755,073
bytes; Shortcut checkpoint: 239 bytes. Source hashes match the accepted runtime revision. The write phase
has no reliable terminal peak-RSS receipt because the watcher ended; the verification process metrics
are reported separately. See Evidence/sdk-stress-10000-* for the original timeout and distinct verification.

The verification test requires NOTES_SYNC_EXISTING_STRESS_FIXTURE to identify this synthetic fixture;
without that fixture it reports a skip, never an inferred pass. The dedicated recorded invocation had
zero skips. The fixture is retained for review and recovery evidence.

### Explicit stress command

Normal swift test keeps the 18 focused tests; the long 10,000-write case is an explicit opt-in gate:

    NOTES_SYNC_RUN_LARGE_STRESS=1 swift test --filter NotesSyncLargeInventoryTests

Use a process watcher with a 900-second bound and ensure the actual XCTest descendant is included in
the termination scope. The existing-fixture verifier is separate:

    NOTES_SYNC_EXISTING_STRESS_FIXTURE=/absolute/path/to/synthetic-fixture swift test --filter NotesSyncStressVerificationTests

Without their explicit environment inputs these two acceptance-only cases report skips, not passes.
The environment guard was added after the recorded stress evidence; it changes test dispatch only.
Runtime sources and their accepted SHA256 values are unchanged.
