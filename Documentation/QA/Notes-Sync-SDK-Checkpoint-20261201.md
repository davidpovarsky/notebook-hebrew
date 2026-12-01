# Notes sync checkpoint ownership — 1 December 2026

## Finding and decision

The 1.5.2 PDF candidate imported the actual synthetic PDF and updated PNG note,
opened the PDF through Notebook's Quick Look UI, and completed a same-checkpoint
replay without changing the app's session, ledger, note or asset bytes. Its
external `checkpoint.json` was nevertheless missing after the replay.

A separate native file-only reproducer, with no Notes query and no Notebook
App Intent, also lost a previously saved/readable checkpoint several minutes
after completion. Immediate post-exit readback was therefore insufficient to
establish persistent checkpoint ownership. Exact actor/lifetime diagnosis
continues in the preserved native evidence.

The revised bridge uses the **existing durable NotesSyncKit session** as the
checkpoint store, as allowed by the S03 SDK-storage alternative. It adds a
metadata-only read action; it does not add a second document store, new cursor
database, file-provider dependency or automatic retry queue.

## Sequence and guarantees

1. The Shortcut asks Notebook for the selected destination's saved checkpoint.
   A missing session returns an empty string. A corrupt session throws; it is
   never silently replaced with an empty checkpoint.
2. The existing prepare operation validates that checkpoint against the native
   session and reserves at most 100 note identities under its existing fence.
3. Only selected notes are converted and saved to the export staging folder.
4. Commit verifies the selected bytes, stores notes/assets and durably saves the
   existing session before producing the ACK.
5. Continue rereads that session and verifies the exact session, manifest,
   cursor, lease and receipt. Only then can the existing continuation adapter
   request another run.

The checkpoint response contains IDs and counts only. It neither reads note
bodies into notifications nor acknowledges an outgoing operation. Changing
destinations binds a read to that destination's existing connection. Active
claims, stale heartbeat behavior, explicit confirmed recovery, late-ACK fences
and identity-based batch selection retain their existing SDK implementations.

The Shortcut's Files actions now serve only export staging. The application's
committed notes and checkpoint do not depend on those staging files surviving
after the native run.

## Source and validation

The preserved prior PDF source is
`Tools/Shortcuts/cherri-webarchive-pdf-20261201/Notebook Notes Sync.cherri`.
It has 134 actions and SHA-256
`c9b50b84645b5c499a230c5f44a97210c054beba651853e6ca3381678f244a4c`.

The new source is
`Tools/Shortcuts/cherri-sdk-checkpoint-20261201/Notebook Notes Sync.cherri`.
It has 127 actions: one read action is replaced, the introductory instructions
are updated, and seven external-checkpoint plumbing actions are retired.
All selected-note export, outgoing marker/ACK, PDF, image, commit, continuation
and final-result actions are otherwise unchanged.

Focused service acceptance is in
`AppleNotesSyncCheckpointBridgeTests`:

- Durable reservation and commit readback, service reopen, next-batch selection
  without a Shortcut checkpoint file, and no outgoing queue consumption.
- Destination-specific checkpoint selection and explicit refusal of a corrupt
  existing session without resetting or overwriting it.

Static source validation and canonical localization regeneration are separate
from Apple compilation and real Shortcut execution. Native source acceptance
must use the final integrated 1.5.2 app plus the signed 127-action workflow and
verify the saved app checkpoint again after the observed cleanup interval.
The previous native failures and the external-file disappearance remain part
of the evidence; this document does not relabel them as passes.

## Native service acceptance — 1 December 2026

Both `AppleNotesSyncCheckpointBridgeTests` passed in the exact integrated source
`1e6abbfbd22de34eef7d9ee634ec7a50000662ba`, tree
`da163c2eadbe88a65b4bc818fe5586db9beb344e`. The [host receipt](Evidence/Notes-Sync-Controls-20261201/host-tests-1e6.json)
records Apple Swift 6.4, the full command, test names and zero failures/skips.
These two cases are part of the seven-case host run and the combined 30-case
acceptance; they are not an additional duplicated run. Matching signed-Shortcut
execution, delayed system readback and physical-device interruptions remain
separate gates.
