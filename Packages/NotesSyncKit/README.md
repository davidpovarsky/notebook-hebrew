# NotesSyncKit

Reusable Swift package for local note import, identity, durable batches and supported outbound operations.
It is the single implementation extracted from Notebook's existing sync engine. The package uses Foundation,
CryptoKit and coordinated Apple file access; iOS 16+ and macOS 13+. It does not open Apple's private Notes database.

The package retains the repository's GNU GPL version 3 license. [LICENSE](LICENSE) is a verbatim copy of
the root license; [NOTICE](NOTICE) preserves source provenance, copyright and the existing additional
permission text. Packaging the engine separately does not change those terms.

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

The canonical response contains a `checkpoint` object with `schemaVersion=2`, `sessionID`,
`manifestRevision`, `cursor`, `leaseEpoch`, and optional `receiptID`. `cursor` is the committed identity
count, not a source-list offset. `NotesSyncCheckpoint.canonicalJSON()` serializes the object for storage.

The prepare request accepts a `manifest` array, optional `checkpoint` object or encoded JSON string, and
optional `trigger` object. For a small Shortcut graph, `manifestJSON`, `checkpointJSON`, and `triggerJSON`
can instead carry their encoded JSON as strings. Empty optional transport strings mean absent; an empty
manifest is `[]`. Malformed nonempty values fail explicitly. Responses keep the checkpoint as an object.
`NotesSyncPrepareRequest` is `Decodable`; Swift hosts can construct it with its public initializer.
Pass the complete prepared envelope to Notebook's `commitSync` and `heartbeatSync` actions. After saving
the checkpoint, pass the complete acknowledged envelope to `continueSync`.

### Runtime limits

| Boundary | Limit |
| --- | --- |
| SDK metadata inventory | 25,000 records and 8 MiB canonical encoded metadata |
| SDK schema 2 batch | At most 100 notes and 128 MiB combined Markdown/assets |
| SDK note | 8 MiB Markdown and 64 MiB assets |
| Retained SDK legacy snapshot import | At most 25,000 notes and 128 MiB combined Markdown/assets |
| Notebook file bridge | At most 10,000 files and 128 MiB total content |
| Notebook prepare bridge | 12 MiB request JSON |
| Notebook commit/continue/heartbeat bridge | 512 KiB envelope JSON |
| Notebook resume control | 64 KiB request JSON |
| Prepare string transport | 8 MiB `manifestJSON`; 64 KiB each for `checkpointJSON` and `triggerJSON` |

Batch selection targets 32 MiB of estimated content before export, using 256 KiB for a missing estimate.
A first selected note can exceed that estimate target; the actual content limits still apply. Observed
heavy commits lower later batch sizes. These are validation ceilings, not device memory guarantees.
The file-count and bridge-transport limits belong to Notebook's adapter, not every SDK consumer.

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

## External native destinations (contract 1, opt-in)

`NotesSyncEngine(externalDestination:stateFolder:)` reuses the existing batch
scheduler, claims, checkpoints, controls and outbox. A host supplies a
`NotesSyncExternalDestination` adapter to its **existing** document SDK. This
package does not implement a second native document engine or source-ID registry.
Use a separate state folder for each immutable provider/account/workspace/space
and Apple source namespace. Existing local destinations are never migrated or
adopted implicitly.

```swift
let engine = try NotesSyncEngine(externalDestination: adapter.binding,
                                stateFolder: dedicatedSyncState)
let batch = try await engine.prepareBatch(request) // same <= 100-note contract
let ack = try await engine.commitExternalBatch(batch, notes: convertedNotes,
                                              using: adapter)
// After a lost response/process interruption, lookup only; no new write:
let recovered = try await engine.recoverExternalBatch(batch, using: adapter)
```

`convertedNotes` comes from the existing host export converter. The adapter
consumes the original Markdown and attachment bytes, remaps attachment aliases
through native assets, and preserves unsupported rich blocks/metadata. It must
atomically bind `(scope, sourceNamespace, sourceID)` inside the native authority.
A true Apple ID uses the existing `native:` identity; the legacy fallback still
contains creation time, folder and title and cannot promise stable identity after
a rename. The adapter must not invent another logical document ID when an
existing source binding is found.

The capability gate requires native atomic source binding, durable idempotent
recovery, CAS and opaque-content preservation. Size limits and the requested ACK
strength are enforced before dispatch. `localDurable`, `verifiedReadback` and
`remoteReplicated` remain distinct. The default is `verifiedReadback`; a local
write never implies replication. A receipt must cover every source identity and
asset hash/size, preserve existing logical/native/projection IDs, and match the
original operation ID and payload hash. Unsupported assets or conflicts retain
the pending claim; they are not dropped or acknowledged. The current Unified
Documents adapter must advertise these guarantees before this route is enabled;
protocol availability alone is not evidence of integrated shared sync.

Before network dispatch the existing session ledger fsyncs a prepared operation
with its immutable ID, input hash, native CAS references and asset digests. It
stores no duplicate document bodies. No `await` holds the process `flock`.
After a native commit and authenticated-session validation, a committed receipt
is fsynced before the verified-reference cache and final ACK. Restart can finish
from that receipt without another mutation, or recover the same native operation
without re-exporting. `unknown` retains the lease. An authoritatively absent
operation can be retried only with explicit `confirmedPreviousRunEnded`, using
identical bytes/ID/hash/CAS bases. Cancel/recover controls cannot retire an
unresolved external operation solely because Shortcuts stopped. An interrupted
operation with no native commit may still require an identical re-export; this
seam does not add a second offline document queue.

External state/session schemas are version 3 (the Shortcuts transport remains
schema 2). Older local clients reject those schemas; current local clients also
reject the external-mode marker. Default local state-v1, transient performance
journal-v2 and their on-disk receipts remain unchanged. Returning to the original
local destination and its original state folder is reversible; do not remove the
external marker or reinterpret external references as file paths.

The local initializer remains `init(destination: URL, stateFolder:normalizer:)`.
The public `destination` property is now `URL?`, and is `nil` for an external
engine; `localDestinationURL` makes that distinction explicit. Existing callers
that dereference this property must unwrap it. The sole in-repository test
consumer was updated; the Notebook host initializer is unchanged. Local `apply`,
local `commitBatch` and URL-based source lookup reject an external engine.

`sourceID(forDocumentID:)` resolves a verified native reference into the existing
supported outbound create/append contract. Timestamp collisions are remembered
as soon as inventory is observed. Outbox claim/ACK/replay still use the same
persistent state and never expire uncertain writes. No whole-body replacement,
source deletion or outbound attachment capability is added or claimed.

External checkpoint metadata is also bounded by the ledger's existing 32 MiB
read limit, independently of note/attachment body sizes. An oversized prepared
record is rejected before native dispatch and leaves the previous checkpoint
readable; an oversized native receipt cannot produce an ACK. A host must expose
this capacity failure and retain the source/pending operation.

Binding fields, native references, source metadata and attachment aliases use
exact UTF-8 identity checks. Swift's canonical-equivalent String equality cannot
merge two provider namespaces, retarget a native ID, or validate a different
asset alias. This is a boundary rule; it does not normalize document content.
