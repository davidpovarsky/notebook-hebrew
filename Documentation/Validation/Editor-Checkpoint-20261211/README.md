# Original editor checkpoint native24 acceptance

## Accepted component

The original NotebookKit editor checkpoint and retention path at code commit
`aaedca7efa0bf908dd0b9de62a10316e9d863ba5` passed **24 actual AppKit XCTest cases,
zero failures and zero skips**, on 11 December 2026. The source descends directly from the
accepted presentation-retirement handoff `cfd8f388230753ca4a1244f2bc161f4bd97146af`.

The run used the original AppKit controller and session in the actual Aqua user session on
Mac1, Xcode 27.0 (27A266a), Swift 6.4, arm64 macOS 27. The real XCTest cases executed in
2.358 seconds; build, discovery and native commands all exited zero. Discovery selected
exactly 24 named cases, each passed once, with no missing or unexpected cases. The new
checkpoint class contributes 16 cases; eight existing cases cover the affected authority,
unknown-save/create, presentation, original host, projection and embedded-content seams.

`SOURCE.json` binds all 435 staged source files. They and the four exact dependency pins
were verified before and after execution. The native phase began at 01:10:34 UTC and ended
at 01:18:13 UTC. `CLOSURE.json` records the owned process tree closed, original run lock
free, GUI job not running and exit zero at 01:19:05 UTC.

## Reproducible records

- `native.log`: original complete XCTest output, SHA-256
  `7e298e6a3a22e3949516727d908e995812cbadce0af7620e1ba450c22213f684`.
- `RESULT-SANITIZED.json`: every original acceptance field except the unrelated host
  resident-process snapshot. It is explicitly a sanitized view, not the original receipt.
- Original raw `RESULT.json` SHA-256:
  `08fa8fba3ebe575e67fa465fb97f734bbefa508c12595aa4a9e5ca615a04ba06`.
- `runner.py`, `submit_gui_job.py`, selected cases, four dependency pins, exact command
  records, complete compressed build/discovery logs, allocation and closure are retained.
- `INDEX.json` binds every public evidence file. The accepted source remains the code
  commit above; the documentation successor does not introduce untested product changes.

The raw result, unchanged logs and closed run packet are preserved in the encrypted archive:

`dev_archive_crypt:evidence/notebook/editor-checkpoint-aaedca7-native24-20261211/NATIVE24-RAW.tar.gz`

Archive size: 177,885 bytes; SHA-256:
`947f67fda80636a819bb3cd389faebcebbbfa40ce24c4a01d4c10dc4f0de85c9`.
The existing archive helper reported `VERIFIED_OFFLOAD_OK` at 01:21:54 UTC. A separate
restore to a new path reported `VERIFIED_RESTORE_OK` at 01:25:55 UTC and matched that SHA.
The restored packet has 17 regular members, including the exact raw result and native log
hashes above. Both helper receipts are included. Neither original was deleted or rewritten.

## Behavior covered and limits

The tested original sessions retain exact rich source, baseline revision, opaque identity,
assets, unsaved title and selection. An empty original target independently validates its
provider snapshot and returns the original retention receipt before the source can retire.
No Save, create, CAS, asset write or provider mutation occurs during transfer. A later
explicit first Save remains the only creation point for an unsaved reservation. Cancellation
retains the source's real native Undo/Redo, controller and selection; a successful target
starts a new Undo history. There is no cross-session UndoManager serialization.

The tests cover provider/context drift including byte-distinct Unicode, cancellation and
revocation during suspended load, stale receipts, one-target reservation, unknown original
save/create results, no-write discard, permission isolation and native busy/IME boundaries.
The fixture is the identified original storage boundary, not a live shared provider.

The prior native31 authority, native7 presentation and native21 Unified Documents receipts
retain their original source identities and scope. Some of the eight affected cases overlap
those suites. Their totals must not be added as unique new cases or treated as a rerun of
all historical acceptance against this source.

This accepts the original Notebook-to-Notebook in-memory checkpoint component. External
renderers and live embedded content remain refused until their original drain contract is
available. Pinkha/other-editor import receipts, live managed-workspace owner/session
permissions, installed three-app transitions, UIKit runtime, physical iPad and remote
convergence remain separate acceptance. Shared writes remain disabled; the no-E2EE
experiment remains isolated. A later no-boot [UIKit compilation check](UIKit/README.md) passed for this exact source.
That separate gate adds compilation compatibility; UIKit runtime acceptance remains separate. No product merge, deployment or TestFlight action
is included in this component handoff.
