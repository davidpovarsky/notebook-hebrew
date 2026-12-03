# Upstream #414 — reminder test acceptance, 3 December 2026

## Verified result

**The notes-list reminder test passed three consecutive times on the same iPad simulator, with zero failures, expected failures or skips in every run.** The closed aggregate receipt reports `PASS`, finished at **2026-12-03 17:56:13.351731 UTC**. The release owner observed loop exit status 0.

This record covers the single targeted upstream reminder test. Product release, TestFlight and physical-device acceptance are tracked separately.

## Exact source and scope

| Field | Value |
| --- | --- |
| Tested source | `c9d4d4f3c534e844fb8fc74be780e39aeb685042` |
| Tested source tree | `8022708efc5fa8fda3d7d8f4c87de2d3481d1478` |
| Upstream `main` prerequisite | `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81` |
| Isolated branch | `contrib/reminder-cleanup-414-20261203`; [exact candidate published in the fork](https://github.com/davidpovarsky/notebook-hebrew/commit/c9d4d4f3c534e844fb8fc74be780e39aeb685042) |
| Source change | `NotebookUITests/ReminderPresentationUITests.swift`, 82 insertions / 2 deletions |
| Executed test | `NotebookUITests/ReminderPresentationUITests/testNotesListReminderCanBeCancelledSavedAndReopened` |
| Platform | iOS Simulator 27.0, OS build `24A434`, arm64 |
| Device | iPad Pro 11-inch (M5) |
| Simulator UUID | `A1A3E5E4-C028-4E3B-9AC4-7593445D115C` |

The test opens the note's native menu and checks cancellation without creating a reminder, saving, and reopening the saved reminder. Reminder lookup is scoped to the UUID-named demo library and exact note path. The successful path removes its reminder and verifies removal; teardown attempts the same scoped cleanup if an earlier failure interrupted the test. The existing outline save/reopen test also uses this cleanup, while the three recorded runs target only the notes-list case.

The source contains no fork localization or product changes. The startup wait and timeout-diagnostic helpers already accepted in #424 are unchanged. Independent source review found no blocker before the native runs.

## Three consecutive runs

All times below are UTC. Test durations come from each `run-N-tests.json` test-case node. Command wall times are calculated from the aggregate receipt's start/end timestamps and include runner overhead.

| Run | Command start | Command end | Passed / total | Failed | Skipped | Test duration | Command wall time |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 17:30:35.644842 | 17:38:23.449259 | 1 / 1 | 0 | 0 | 420.375 s | 467.804 s |
| 2 | 17:38:23.760175 | 17:46:20.663179 | 1 / 1 | 0 | 0 | 428.264 s | 476.903 s |
| 3 | 17:46:23.067659 | 17:56:13.100793 | 1 / 1 | 0 | 0 | 441.130 s | 590.033 s |

Each summary reports `Passed`, expected failures 0 and no runtime warnings. Each tests JSON identifies the exact method above as `Passed`. All three `xcodebuild` invocations exited 0.

The owner ran the cases serially using the same simulator UUID and compiled `.xctestrun`, without resetting the simulator or uninstalling the app between runs. `-parallel-testing-enabled NO` and the exact `-only-testing` selector are recorded for every invocation. Each run has its own result bundle; the loop was configured to stop at the first failure.

Before and after the runs, the runner checked the source SHA, upstream parent, clean tracked state, seven source/project/dependency hashes and unchanged compiled artifacts. The simulator's retained name includes an earlier fork run identifier; the UUID, upstream source checks and compiled artifact hashes establish the identity of this acceptance.

## Closed evidence

Mac source worktree:

`/Users/m1/builds/notebook-upstream-reminder-414-20261203`

Result directory:

`/Users/m1/builds/notebook-upstream-reminder-414-20261203-results`

The directory contains `three-run-receipt.json` and, for each N = 1, 2, 3, `run-N.log`, `run-N-summary.json`, `run-N-tests.json` and `run-N.xcresult`.

- Aggregate receipt SHA-256: `0d189de045fadfdd9461ba94167e6141dd71a266862c22300e65db52b0a82658`.
- Tested Swift file SHA-256: `1650a18aa8f38e217a4bfe267957ab2e6c52a55b66e7e14d62633376e6aeedab`.
- `.xctestrun` SHA-256: `8555325c2c8b6ea26d9df22b0a5e65b4aa60ccd77011682e930bc2518ab1e5d3`.

The `.xctestrun` is under `/Users/m1/caches/managed/derived/4a3f5c6e19f7220094203466/Build/Products/NotebookUITests_iphonesimulator27.0-arm64.xctestrun`. The aggregate receipt also records the app's Info.plist, executable, debug dylib and NotebookKit framework hashes.

### Verified encrypted archive

The closed evidence ZIP is **6,006,012 bytes**, SHA-256 `81ca7b58dddf93720e334942f1d740b55e59836afdcce431a6e976f9b7449aca`. Its local restore proof was verified before archival, and the local ZIP and original evidence were retained.

The archive owner completed one bounded retry at **2026-12-03 18:10:42.534559 UTC**, with helper and wrapper exit status 0 and `VERIFIED_OFFLOAD_OK`. Streamed encrypted-remote readback matched the ZIP's exact bytes and SHA-256.

Encrypted remote logical path:

`dev_archive_crypt:evidence/Notebook/upstream-reminder-414/c9d4d4f3c534e844fb8fc74be780e39aeb685042/evidence-three-consecutive-passes.zip`

Successful receipt:

`/Users/m1/builds/notebook-reminder-414-c9d4d4f/evidence-archive-retry-20261203-1.json`

- Receipt SHA-256: `32ad0d64b50112dbad698573a76088eb49df09418c879701f4eaab4dac4e67cb`.
- Log: sibling `archive-evidence-retry-20261203-1.log`.

The earlier attempt encountered a Google shared-client per-minute quota HTTP 403 at approximately 18:00 UTC. Its original `evidence-archive.json` was preserved unchanged, SHA-256 `70a45c72d54eea3cc10da65a9945b6ca7eeadbea008f3accf1dc6f6e5f8dbc42`. The successful retry did not repackage or delete local evidence.

## Remaining maintainer gate

Lukas's [#414 response](https://github.com/lukaskaibel/notebook/pull/414#issuecomment-7377314369) accepted the startup/diagnostic changes through #424 and requested reminder cleanup plus three consecutive passes against upstream main before the new test is offered again. This source and the receipts above supply that requested implementation and run evidence.

At the time the original acceptance record was written, no replacement pull request had been submitted; that documentation step did not submit, reopen or modify an upstream pull request. The original contribution and discussion remain at [PR #414](https://github.com/lukaskaibel/notebook/pull/414), which is closed and unmerged.

## Replacement pull request submitted

The tested cleanup was submitted as **[upstream PR #425](https://github.com/lukaskaibel/notebook/pull/425)** on **3 December 2026 at 19:30:54 UTC**, following the maintainer's invitation to resubmit after cleanup and three consecutive passes. The release owner verified the created PR by readback:

| Field | Verified value |
| --- | --- |
| Pull request | [lukaskaibel/notebook #425](https://github.com/lukaskaibel/notebook/pull/425) |
| State | **OPEN**, `isDraft: false`, `mergedAt: null` |
| Head repository / branch | `davidpovarsky/notebook-hebrew` / `contrib/reminder-cleanup-414-20261203` |
| Exact head | `c9d4d4f3c534e844fb8fc74be780e39aeb685042` — the source tested above |
| Base branch / exact source | `main` / `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81` |
| Mergeability at readback | `mergeStateStatus: CLEAN` |

The PR description cites #414 and #424 and includes the exact three-run results and receipt. The branch-specific PR inventory returned exactly #425. The tested source and evidence remain unchanged.

**Maintainer review and merge remain pending.** The CLEAN merge state records Git mergeability; approval and a merge have not yet been observed.
