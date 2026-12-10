# Notebook iPhone UI attempt evidence — 10 December 2026

## Acceptance outcome

**The iPhone UI acceptance gate remains open. No completed UI test bodies were observed.** These attempts do not establish application behavior, visual acceptance, Shortcuts discovery, physical-device acceptance, or release readiness.

The source was frozen at `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The 710-file source manifest is SHA256 `b2e476b749f904d50e25bca91324a32c5acb82d58bff59fb4f4a8d2bd69c6b21`. The app and test runner are the exact normally signed original products from the successful full-app build-for-testing recorded in [the build receipt](Notebook-Full-App-BFT-20261210-Receipt.json). No rebuild, assertion change, signing bypass, source change, device erase, or data reset occurred between the three UI attempts.

All times below are UTC. The machine's displayed local timezone is not used to order events.

## Actual attempts

| Attempt | Actual execution | Result and limit |
| --- | --- | --- |
| 01 | 16:02:59–16:06:21. Created one isolated iPhone 18 Pro on iOS 27.0. | First boot exceeded its 180-second bound while AddressBookLegacy.migrator was running. The XCTest command never ran. The device was shut down and retained. |
| 02 | 16:09:37–16:10:37. Resumed the same device; boot succeeded in 16 seconds. | Our harness passed the invalid optional flag `-test-iterations 1`. Xcode rejected it with exit 64 before running tests. Its result summary explicitly contains total 0, passed 0, failed 0, skipped 0, result unknown. |
| 03 | 16:21:49–16:36:58. Resumed the same device; boot succeeded in 7.61 seconds. The single-run command omitted that flag and started at 16:22:18. | XCTest established its control session but no test body appeared in the log. Our process-monitoring `ps` command timed out after 10 seconds. The exception handler terminated only the owned UI process group and performed normal cleanup. |

Attempt 03 ended because of a monitoring failure, before its 1,080-second UI-command bound and 1,500-second overall bound. Its raw log contains `BUILD INTERRUPTED`. There is no final `ui-RESULT.json` because the monitor raised before that receipt could be written. **The UI command's final exit code is therefore unrecorded**, rather than inferred from the log.

The postmortem `xcresulttool` query returned exit 64 because the interrupted result bundle lacks `Info.plist`. Its aggregate test counts are unavailable. The receipt distinguishes “zero completed bodies observed” from a valid aggregate 0/0 summary. There is no observed product assertion failure, and no runtime success is claimed.

An assigned peer canceled its own stale Developer Tools Access dialog in the same interval. That temporal overlap does not establish a cause for either the monitoring timeout or the preceding stalled XCTest startup. This lane entered no credentials, changed no authorization settings, and canceled no new authorization request.

## Unchanged four selected cases

- `NotesSyncWave3UITests.testEnglishSettingsAndCommittedProgress`
- `NotesSyncWave3UITests.testHebrewSettingsAndRecoveryControls`
- `HebrewLocalizationUITests.testMixedHebrewEnglishNoteSurvivesEditingAndReopening`
- `ShortcutsDiscoveryUITests.testSyncActionIsDiscoverableInSystemEditor`

The source tests were intended to use synthetic libraries and fixtures. The discovery case inserts an action in the simulator's Shortcuts editor; it does not execute the Apple Notes synchronization workflow. Since the test bodies did not complete, none of those intended actions is credited as performed.

The exact executed attempt-03 command, every original runner, original logs, result material, source manifest, binary manifests, and shutdown receipts are retained in the evidence bundle. The `.xctestrun` hash remained `4e8162ad20921d86d00bf78fbf8c99659a997917bc55f421f6b131eadd5f3137`.

## Physical closure and preservation

The sole owned device was `B6AEB010-575C-40AD-AB42-30DC6919A63B`, named `Notebook-PRO02-Sync-iPhone-d2f85ca0`. It shut down successfully at 16:36:36. A fresh readback at 16:40:26 confirmed **Shutdown**, with its 536,150,016 bytes of synthetic state retained.

Two external observations five seconds apart found all nine known PIDs and eight command process groups absent. The source operation lock was free. Source and product verification both reported no mismatches. The external closure receipt is SHA256 `c906b3499c0aa266f26fbef9e46b1ab6094e0741c9974220748b95472b0b72c8`.

Admission estimates were explicitly forecasts, not enforced RSS caps. Available disk, kernel pressure and swap observations are preserved, including the gaps. No complete peak-memory or performance result is claimed for this failed startup. A missing observation must never be treated as zero memory use.

## Evidence retention

The three attempts and their source/product references comprise **124 original files, 758,130 logical bytes**. The 134,684-byte archive is SHA256 `4d6f7982054d5768172734ebcd391b72a4c23490b0df2fd8d0363a38e495a274`. A fresh local extraction matched byte count, SHA256, mode, nanosecond mtime and symlink target for every listed entry. The [archive manifest](Notebook-iPhone-UI-20261210-Archive-Manifest.json) is byte-exact with the Mac original, SHA256 `e6c2ee725f095c4f013930eb5bed94a9ccdd4e21858d19cf35cdd8edf078c3c6`.

A persistent GCP mirror was read back and verified at:

`/mnt/development/projects/notebook-native-evidence-d2f85ca0/notebook-iphone-ui-attempts01-03-f0b1de97-d2f85ca0.tar.gz`

The existing encrypted development archive is still quota-blocked. **Its remote upload and fresh remote restore gate remains open.** A local restore and GCP mirror are not presented as encrypted remote restore proof.

## Successor boundary

No further iPhone retry was authorized. The retained device and iOS build cache are idle. The next planned native phase is the original macOS app with the separately identified QA bundle and a fresh synthetic library, after explicit sequential resource allocation.

Only that prospective Mac runner's process observation was repaired: it queries its own process group, makes at most two bounded three-second attempts, records unavailable observations as null, and preserves the existing wall-clock, disk and critical-memory limits. Unavailable closure observations cannot prove closure. The original failed iPhone runner and results are unchanged.

See [the complete source-bound receipt](Notebook-iPhone-UI-20261210-Receipt.json) for full commands, hashes, timing, closures and archival status.
