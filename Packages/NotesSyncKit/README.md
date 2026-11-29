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
