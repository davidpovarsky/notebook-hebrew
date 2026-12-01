# Safe cancellation of Notes sync — 1 December 2026

This source increment implements S04's explicit cancellation and restart controls.
Its parent is the reviewed S05/S06 stack
`856e7a4e8f7da53a0f56080c898a078965cf2af8`.
It is separate from the SDK-checkpoint bridge and remains pending Apple validation.

## Durable contract

- Cancellation names the exact session and lease. Between batches it advances the
  fence and records `cancelled`. It preserves the manifest, committed identities,
  imported files, receipts, per-note journal and independent outbound queue.
- With an active claim it records optional `cancelRequested = true`, clears a
  pending pause and retains the claim and epoch. That one batch may still finish.
  Its commit becomes `cancelled` with `nextAction = wait`; the ACK retains the
  original claim's epoch so lost-ACK replay remains byte-identical.
- Failure or an old heartbeat leaves the uncertain claim intact. Only the separate
  app control confirming that the previous Shortcut actually ended can retire
  that claim and advance its fence. It does not retry or acknowledge outgoing work.
- Only a separately confirmed app restart with the latest session/lease can leave
  `cancelled`. It retains the same manifest and committed progress and advances
  the fence. If all identities already committed, it records `completed`.
  The existing retry budget therefore remains in the same session/count scope.
- Ordinary prepare, resume and confirmed recovery cannot restart a cancelled
  session. Legacy pause cannot change it into a resumable paused state.
  Cancellation and restart are not added to the automatically routable Shortcut
  action enum.
- Historical ACKs are never rewritten. The app publishes the current SDK ledger
  before and after an ACK replay, rather than showing the historical ACK's
  status or lease.
- The new ledger/progress/activity flag is optional. Missing fields in existing
  schema-2 sessions, receipts and installed ActivityKit content decode as nil.

The existing settings form provides cancellation, cancellation after a confirmed
end, and explicit restart. Each confirmation retains the displayed session and
lease plus the destination identity; changed or stale controls are rejected.
Normal restart opens the existing fixed main Shortcut only if unfinished work
remains. Forced cancellation never runs it.

## Focused acceptance handoff

Six new deterministic cases use synthetic temporary directories only:

| Case | Observable contract |
| --- | --- |
| SDK: between-batch cancellation | Fence advances; saved bytes, receipt and unknown outgoing claim remain unchanged; prepare/resume/recovery/legacy pause cannot restart. |
| SDK: active claim | Cancellation wins over pause; one claim finishes; exact cancellation ACK replays without another write. |
| SDK: partial failure and stale claim | A real partial file write is retained; lack of confirmation cannot retire; explicit ended-run confirmation fences a late writer. |
| SDK: explicit restart | Confirmation and latest fence are required; only remaining identities are selected; a fully committed cancelled session completes. |
| SDK: legacy schema | Session and embedded receipt without the optional flag reopen and replay unchanged. |
| Host: replay presentation | Old ACK bytes remain identical after cancel and restart; emitted progress uses the current ledger; uncertain outgoing lease and older activity payloads survive. |

The sole Apple owner should run these once against the final integrated pin:

```sh
swift test --package-path Packages/NotesSyncKit --filter NotesSyncCancellationTests
swift test --package-path Packages/NotebookKit --filter 'AppleNotesSyncCancellationTests|NotesSync(ActivityPublication|TriggerBudget)Tests'
```

The second command also contains the previously handed-off one S06 and three S05
cases, for **ten focused cases total across the stack**. The settings and host
adapter still need the final app's Apple compilation. Actual Shortcut interruption,
locked/background execution, notification routing, Live Activity rendering and
physical iPad controls remain separate native/device acceptance gates.

Only the canonical `Tools/Localization/notes-sync-cancellation-he.json` is
added here. The integration owner must run the existing localization generator
and its `--check` after combining this branch with the checkpoint change.
Generated catalogs are deliberately not rewritten in this isolated increment.
No native test, signing, version bump or release is claimed by this document.
