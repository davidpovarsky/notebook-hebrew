# Actual Mac windows, editing, saving and cold reopening — 10 December 2026

## Accepted scope

The current source `f0b1de974750e5430bdfc747a3568e60aaba4f57` completed a real Mac2 application run from **18:10:55 to 18:22:00 UTC**. This accepts the narrow window, document editing, saving and reopening cohort described below. **QL-04 remains open.** The complete machine receipt is [Notebook-Mac-Windows-20261210.json](Notebook-Mac-Windows-20261210.json).

The tested artifact is the original Debug QA build documented in [Notebook-Mac-QA-20261210.md](Notebook-Mac-QA-20261210.md). It was built with Xcode 27.0 / 27A266a from the frozen 710-file source and original package pins. Its bundle is `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`. The app still reports 1.5.2 / 2026120702; this QA binary is **not the distributed 0702 artifact** and was not uploaded to TestFlight.

## Isolation and actual launch

Mac2 used a fresh local preference domain and synthetic library/configuration UUID `5f215a58-35aa-476b-b3f3-5e45277adf96`. The configuration was stored as NSData JSON, with automatic sync false, direction importOnly and batch size 1. The Debug macOS App Group is empty. No Apple Notes, Shortcuts, Sync Now, Resume or AppIntent operation was invoked.

The owned library was:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library`

The initial app PID was 42932. The existing foreign Notebook PID 519 and other applications were not operated on or terminated. Normal Aqua user 501 ran the app. No fake-key swizzling, fabricated activation notifications, security changes or credentials were used. Exact launch argv is in the machine receipt.

The original DebugRemote command-file route performed document opening and the application appearance override. Actual editing and resize/close actions used System Events, with a freshly located numeric process index and exact PID guard. Name-based process references were avoided because two Notebook applications had the same display name.

## Actual native windows and independent document state

AppKit initially grouped the three secondary documents into native tabs. That state had two on-screen OS surfaces and was not counted as four windows. Two normal **Window → Move Tab to New Window** actions then produced independently observed counts of three and four.

CoreGraphics required owner PID 42932, layer 0 and on-screen true. System Events independently returned the owned windows. Each window had a distinct document body and was resized and repositioned through native accessibility properties.

| CG window | Synthetic document | Position | Size | Unique saved marker |
|---:|---|---|---|---|
| 62 | en.md | 200, 160 | 1160 × 760 | NSQ-SAVED-EN-5f215a58 |
| 66 | he.md | 850, 90 | 740 × 650 | NSQ-SAVED-ROOT-5f215a58 |
| 69 | sub/he.md | 80, 90 | 740 × 620 | NSQ-SAVED-SUB-5f215a58 |
| 72 | parallel-04.md | 700, 340 | 800 × 600 | NSQ-SAVED-PARALLEL-5f215a58 |

Each document was focused through its actual AX text area, moved to the end with normal Command+Down, given a newline and unique marker, and sent Command+S. Independent file reads found each marker exactly once in the correct file. The two he.md files retained independent bodies and identities.

All four source golden fixtures were unchanged by SHA-256. Only the writable copies were edited.

## Close, reload and cold process restart

Normal Command+W closed each of the three detached document windows. Independent CoreGraphics observations showed the window count decrease from four to three, two and one. Reopening each document through the actual app loaded its saved marker into the actual text view.

The original app was then asked to terminate normally. PID 42932 was absent in two observations before the exact original launch command was executed again. The new app PID was 45849. All four saved document bodies were read through System Events and matched their disk contents, ignoring only terminal newlines added to AppleScript output.

| Document | SHA-256 after actual editing and cold reload |
|---|---|
| en.md | `031f15b328702190e70efd772197a481abbbb68db2789bd46c8fd9aaf21b8ea3` |
| he.md | `8f698b71f732da304bfde5e73563e100cdf6824572f1a3d764a3f58b5fdfd019` |
| sub/he.md | `5741f92063fb808196fbbfe5f412b8ca7e9b29ca74c95acda7f973687fdb17f3` |
| parallel-04.md | `113809d905f08da0e7e0dafe4473217d5845555bbea27f33191f2594841ae246` |

Per-file geometry persistence across an entire app restart was not asserted. AppKit's normal tab grouping on document reopen was retained. This cohort does not establish simultaneous same-file conflict handling.

## Visual observations and measured resources

Seven actual window screenshots were reviewed. They show the English document, Hebrew with niqqud, mixed direction, bold and italic text, independent same-name documents and saved markers. Light appearance and the original DebugRemote `appearance dark` NSApp override were observed. The UI chrome locale was en_US; Hebrew-localized chrome and whole-product visual acceptance remain open.

The monitored application phase lasted **665.703 seconds**, below the original 900-second bound. There were **306 resource samples**, **zero process-observation gaps**, and a maximum observed owned-app RSS of **217,284,608 bytes**. Kernel pressure stayed at level 1, swap remained zero in observed samples, and the minimum observed free disk was 26,718,830,592 bytes. This is one short native cohort, not a leak-free or endurance claim.

At completion, controller 42909 and app PIDs 42932/45849 were absent twice; the runtime lock was free. No forced signal was used. App deep/strict signature verification still exited 0 and the AppIntent metadata hash remained unchanged.

Physical closure:
`95b5cb0c18094e7bee900fdabe30b86c144d31f389898b5334875ffd744df2ea`

Evidence root:
`/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac2-window-qa-5f215a58-35aa-476b-b3f3-5e45277adf96`

## Preserved instrumentation failures

Three harness errors are retained with their original failed outputs:

- The initial CoreGraphics CFArray unwrap required `ObjC.castRefToObject` before `deepUnwrap`. Corrected read-only observations were used for window counts.
- The literal Close Window menu label was absent after tab detachment. The failed lookup did not close anything; the normal Command+W successor produced verified closures.
- JXA's Objective-C bridge invoked the zero-argument terminate selector on property access, returning true. The erroneous following parentheses then caused TypeError. Actual process observations proved normal termination had occurred before cold relaunch and again at final closure. The nonzero instrumentation result was not converted into an exit-0 claim.

No product assertion failure was observed in this narrow cohort. These errors do not close any unrelated runtime or release gate.

## AppIntent identity finding

The actual metadata processor used the exact QA bundle identifier, and the output app's CodeDirectory identifier also matches QA. However, the original Debug app is **ad-hoc signed with TeamIdentifier not set**. That differs from the preserved manual175 descriptor TeamIdentifier NA6HPWARQ2.

The binding receipt is `28cfddcaa17bdf0f943f2c017f718fbab99c6c5ef965663c859d5b58dbfeffae`; actual extract.actionsdata is `a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80`. The identity discrepancy is a concrete finding, but its causal role in Shortcuts canonicalization is not established. No workflow was run and no descriptor, registry or existing app was changed by this QA lane.

## Encrypted archive and independent custody

A closed package contains the existing metadata-preserving full.app container, Mac build logs/results/source manifest, Mac1 immutable intake/configuration receipt snapshot, and this closed window cohort's raw receipts, scripts, screenshots and writable synthetic fixture state. It excludes full source trees and build caches.

- Archive: `notebook-macos-qa-evidence-f0b1de97-d2f85ca0.tar.gz`
- Bytes: **29,726,126**
- SHA-256: `a1774d54030cbba77af947bf036dd0757db6f9eb9ad05a3229be2eaf9848e19e`
- Member manifest: `cf7816414afb40699d485d6066150f356b95cc81399cf8470abb78c039314cf3`
- Exact membership: **130 indexed entries plus the manifest, 131 total**
- Encrypted object: `dev_archive_crypt:evidence/notebook-hebrew/20261210-sync-macqa-d2f85ca0-f0b1de97/notebook-macos-qa-evidence-f0b1de97-d2f85ca0.tar.gz`

The original same-account helper uploaded once, verified its remote copy, downloaded to a fresh path and restored to a new directory. Indexed hashes, sizes, mode, uid/gid, nanosecond mtime, links and xattrs were checked. PUT and GET both exited 0. The original files were retained. Archive result SHA-256 is `4dcbc4695e3a26bb0c8fd51542522040c1714156092ec8707baa6b4d7536258c`.

Archive processes and owned groups were absent twice; the archive lock was free. Physical closure is `1edbb6797ddf92e103346fe3eea0e75982ab99b960bf9194aaf6553d3ae7584a`. The maximum observed archive-process RSS was 157,499,392 bytes and retained allocated storage 92,454,912 bytes, within the 128 MiB forecast.

An independent GCP upload and fresh extraction verified the same archive and every regular-file hash/size:
`/mnt/development/projects/notebook-native-evidence-d2f85ca0/mac-qa-closed-20261210`.
GCP custody receipt SHA-256:
`82d775fc0d21f75b33d911aaa9cf1b8ff55b4b7a5a0477b7825e3a35f03ba6aa`.
Linux custody does not claim Mac metadata or runtime equivalence.

## Remaining gates

The next independent native lane uses copies of the existing real PDF/image/1000-document fixture corpus. Its full-app workload must record actual operations and invariants. The original 10,000-note / 100-ACK and 90,048-operation component campaigns are retained and not rerun.

The 5,000-event stress gate, hundreds of lifecycle/recovery actions, distinct 2/8/24-hour full-app terminal receipts, actual screen-readiness performance thresholds, large attachments/PDF app rendering, HE-localized UI, iPhone/iPad, Split View, offline/reconnect, shared-provider conflicts, Apple Notes integration and physical-device acceptance remain open. Release authority, distribution signing/archive and ASC/TestFlight acceptance remain separate.
