# Notes sync control integration — 1 December 2026

## Source and status

This normal-app candidate combines the SDK checkpoint reader with S04 cancellation,
S05 continuation budgeting and S06 immediate control-state publication. It excludes
the separate Notebook × Pinkha experiment.

The independently reviewed Google product checkpoint is
`bb5ad37dc755e83798b9b7e9c5f70063d3a64fd4`, tree
`50e4faa8e9aae7b45ff984f65a6ad3bec0ba693d`, based on published
`af4c492682e087b69b5b7a9abed8e29a5c11d0b7`.
The publication receipt binds the eventual remote commit to the complete tree.
The exact published product is `1e6abbfbd22de34eef7d9ee634ec7a50000662ba`,
tree `da163c2eadbe88a65b4bc818fe5586db9beb344e`. Focused native acceptance now
passed **30/30**, with no failures or skips, on Apple Swift 6.4 / arm64 macOS 27.
The source stayed clean and unchanged. The matching app build, real Shortcut/UI
path and delivery remain separate gates. Version/build is **1.5.2 / 2026120102**;
TestFlight delivery of this candidate is pending.

| Reviewed increment | Original Google commit | Result |
| --- | --- | --- |
| SDK checkpoint bridge | `96ffab95d5a526a47926e72a5450e1c6a5e2d432` | Metadata-only destination-scoped read; no external checkpoint-file dependency |
| S06 semantic publication | `569d9b2e3f3b89416e4eb3c63cd8b2101477a4a7` | Lease and control changes publish immediately; heartbeat-only updates retain the 15-second throttle |
| S05 retry budget | `856e7a4e8f7da53a0f56080c898a078965cf2af8` | Three attempts scoped to session + committed count across lease changes; 10/20-second backoff |
| S04 cancellation | `fc8bb696d155c626eac9954adb5f58872460be6a` | Exact-fence cancellation, confirmed claim retirement and explicit restart; immutable ACK/current-progress separation |

All three control commits applied cleanly. Canonical localization regeneration and
`--check` passed for **5,907 entries in seven targets**. The unchanged **127-action**
Shortcut source passed its **12 structural checks**, SHA-256
`56d6aefa56b5c53b9065024defc171a875009ced0dd2149b0037de4b6a0cb145`.

## User-visible behavior

Notebook owns the durable checkpoint. The Shortcut reads it through the existing
App Intent, exports the selected batch, commits it and sends the exact returned
ACK back for authorization. Files remains the export staging area.

Cancellation between batches immediately fences old requests. During an active
claim, Notebook records the request and lets that batch finish. A stale heartbeat
does not prove that the Shortcut ended. Retiring an uncertain claim requires the
separate confirmation in Advanced. The ordinary Resume, recovery and Pause
operations cannot leave the cancelled state.

Restart is an explicit confirmed action using the current session/lease. It keeps
the same inventory and saved identities, selects only unfinished notes, and keeps
the same retry-budget scope. Imported files, receipts, incomplete work and unknown
outgoing attempts are preserved.

Historical ACKs remain byte-for-byte immutable. The settings and Live Activity
receive current ledger progress, so an old successful ACK cannot restore a stale
Resume control after cancellation or restart. New lease/flag changes bypass the
heartbeat throttle.

## Native acceptance and remaining system gates

The sole Apple owner executed the following once at the exact published source:

| Cases | Gate |
| --- | --- |
| 2 checkpoint service cases | Reopen without an external file; destination isolation; corrupt-ledger refusal; outbox unchanged |
| 5 SDK cancellation cases | Saved content preservation, pending cancellation, real partial failure, confirmed retirement, explicit restart, old schema-2 records |
| 1 host cancellation case | Immutable ACK with current presentation, uncertain outgoing claim retention and old ActivityKit content |
| 3 trigger-budget cases | Cross-epoch limits/backoff, progress/session scope, installed receipt compatibility |
| 1 Activity publication case | New lease publishes immediately while heartbeat-only updates remain throttled |
| Existing `NotesSyncBatchTests` — 18 cases | Targeted regression because prepare, commit, pause, resume and continuation code changed |

These are **12 new focused cases plus 18 existing batch regressions**. The SDK
run passed 23/23 at 05:33:31 UTC and the host run passed 7/7 at 05:36:35 UTC on
1 December 2026. Minimum observed free space was 3,232,235,520 bytes and
3,034,959,872 bytes respectively; the 2 GiB live floor was maintained. Exact
commands, names, logs and counts are preserved in the [SDK receipt](Evidence/Notes-Sync-Controls-20261201/sdk-tests-1e6.json)
and [host receipt](Evidence/Notes-Sync-Controls-20261201/host-tests-1e6.json).
Their SHA-256 values are `f9f6dfa78a96fa3d6d9ed66ca2cd239969f789ded06729f675ed1fb5d61c8cd9`
and `23962bd6ee1754d5655f22f6982c28100164866417bb7875c7ffd6024ad4733c`.

Existing PDF
parser/fixture evidence is reused only at its unchanged boundary; it is not a pass
for the new app, controls or signed Shortcut.

After the focused checks, build the matching app and sign/import the matching
127-action Shortcut. Run the actual scoped synthetic Notes path, then delayed SDK
checkpoint readback and replay. Exercise the visible cancel/confirm/restart
controls. Physical iPad notification, lock, interruption and real Nextcloud gates
remain separate from Mac/simulator evidence.

## Related records

- [SDK checkpoint transport](Notes-Sync-SDK-Checkpoint-20261201.md)
- [Cancellation design and focused cases](Notes-Sync-Cancellation-20261201.md)
- [Prior actual PDF/PNG/append integration](Evidence/PDF-WebArchive-20261201/native-integration-summary-c562.json)
- [External-file diagnosis](Evidence/PDF-WebArchive-20261201/checkpoint-diagnostic-final-c562.json)
- [1.5.2 candidate record](../Notes-Sync-1.5.2-Release.md)
