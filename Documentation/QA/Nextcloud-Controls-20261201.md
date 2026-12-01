# Nextcloud pause and resume — native component acceptance

Source: `89ed5328c7632b98cd81a28f5e0069552c62da65`  
Owner: PRO-01 · conversation `conv-3b3f1c5888e048daa80dd707b6a202fc`

## Result

Two focused tests passed on the authorized Scaleway Mac (exit 0). The entire
NotebookKit test target was compiled; only `NextcloudSyncManagerTests` executed.
The run started at 2026-12-01T15:05:04.928483Z and ended at
2026-12-01T15:08:12.318867Z, taking 187.391 seconds including compilation.
All 378 staged input files matched the source manifest.

The original manager now owns the synchronization task until it finishes.
A pause requests cooperative cancellation and keeps the busy state while the
operation is still alive. A competing synchronization is refused. Cancellation
of the parent foreground task reaches the owned child. The paused preference is
loaded by a new manager and suppresses automatic attempts until explicit resume.
The UI adds localized pause, pausing and resume controls.

The original WebDAV engine, conditional requests, conflict copies and per-file
checkpoints are unchanged. The existing 19 WebDAV/Nextcloud engine tests were
not repeated.

## Controls executed

- `testPauseRetainsOwnershipUntilCompletionAndResumesExplicitly`: holds a live
  operation at a continuation; requests pause; proves a competing operation
  cannot start; observes cancellation inside the original task; verifies the
  paused setting in a new manager; and starts a new operation only after the
  first has actually returned.
- `testParentCancellationReachesOwnedWorkAndCannotReleaseItEarly`: cancels the
  caller while work remains held, verifies ownership and refusal of a second
  run, then observes cancellation and the paused state after completion.

These are native manager lifecycle controls. The deliberately held operation
does not contact a server or write user documents. A real Nextcloud account,
File Provider permission behavior, device background behavior and integrated
iOS UI acceptance remain separate gates.

## Evidence

- `Nextcloud-Controls-20261201-Evidence/native-run.json`: command, exact source,
  timing and exit code.
- `Nextcloud-Controls-20261201-Evidence/input-manifest.json`: staged source hashes.
- `Nextcloud-Controls-20261201-Evidence/native.log`: original compiler/test output.

Log SHA-256:
`6aea263105723953cdd9c180b55e777f10116dc3b3bc92696cede961b7aff221`.

Mac source and receipts remain at
`/Users/m1/builds/notebook-nextcloud-controls-89ed532-20261201`.
The cache was exclusively owned by PRO-01 and the command used `--jobs 2`.
No unrelated simulator, native build or source tree was changed.
