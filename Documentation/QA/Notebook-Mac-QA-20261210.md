# Notebook macOS QA build and isolated app custody — 2026-12-10

## Outcome and scope

The original Notebook app and its four macOS extensions built successfully from frozen source `f0b1de974750e5430bdfc747a3568e60aaba4f57` using Xcode 27.0 (27A266a), the macOS 27.0 SDK, arm64 and the existing Debug signing configuration. The actual build ran from 17:36:22.416 to 17:39:39.884 UTC (197.47 seconds). The runner completed artifact and unchanged-source checks at 17:39:45.451 UTC.

This receipt credits the native full-app build, signatures, packaged resources and metadata, exact app transfer, and fresh typed QA configuration. It does not credit GUI acceptance, real Notes synchronization, actual App Intent discovery, physical devices or a distribution release. The version strings remain 1.5.2 / 2026120702 in this isolated QA binary; it is not the previously distributed 0702 binary.

## Verified inputs and outputs

All 710 frozen source files retained their expected content, size and mode. All five actual checkout HEADs match the original Package.resolved file, including original iTorahShortcutsKit at `927141c25475f99a0f2a5e1b4e2318005bc99fa1`. The local NotebookKit and NotesSyncKit graph is retained.

The generated app uses `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`, with matching Widgets, Share, QuickLook and Thumbnail extension suffixes. Deep strict codesign verification passed for the app and all four extensions. The normal Debug app contains get-task-allow and has no product App Group, iCloud or app-sandbox entitlement. The extensions retain their original sandbox entitlements.

NotebookKit_NotebookKit.bundle and SwiftMath_SwiftMath.bundle are present in the embedded framework. Hebrew and English resource localizations are present. Embedded NotebookKit App Intents metadata matches the generated build inputs byte for byte. The app's own generated metadata contains `AppleNotesSyncIntent`, fully qualified `Notebook.AppleNotesSyncIntent`, with required action and optional files/payload parameters. Metadata presence is separate from actual Shortcuts discovery or execution.

The exact command, original dependency revisions, result hashes and receipt locations are recorded in [the machine-readable receipt](Notebook-Mac-QA-20261210.json).

## Resource accounting and closure

The source-bound operation used outer Xcode jobs1, a 1,500-second wall bound, a 3.3125 GiB incremental disk forecast, a 4 GiB operating disk reserve, and a monitored 1.5 GiB own-RSS stop policy. Original prepared jobs2 files remain preserved. The runtime monitor included the owned process group, the runner, and compiler requests containing the unique source or cache paths; it deduplicated by PID.

Sixty-two samples observed a peak attributed RSS of 910,704,640 bytes and peak main-process-group RSS of 219,856,896 bytes. Kernel pressure stayed at level 1, swap stayed zero and there were no monitoring gaps. The sampled RSS policy is not an OS allocation guarantee. Shared services that cannot be attributed to a unique request are excluded; outer jobs1 also does not override every inner Swift driver's concurrency.

Independent observations at 17:41:47 and 17:41:53 UTC found all 45 previously observed owned or source-attributed PIDs and the owned groups absent. Source, workspace and package7395 writer locks were free; the managed lease was finished with exit zero. App runtime was not started by this build phase.

The later app packaging, transfer and typed-configuration phase was physically closed on both hosts, with paired process observations. Its retained allocations were 108,781,568 bytes on Mac2 and 108,511,232 bytes on Mac1, below the 225,258,748-byte per-host forecast. Existing payloads were retained. This releases only that finite operation's future growth; it does not assert that either host or every other owner is idle.

## Metadata-preserving app package and Mac1 intake

The app contains 131 regular files and three symbolic links, totaling 79,074,942 logical bytes. The package includes the app and a small set of source-bound receipts, manifest, pinned dependency file and setup/launch guidance; it excludes source trees and build caches.

The compressed package is 28,610,428 bytes with SHA-256 `108a9f1835443fbdb9c5050ad7d92a6c28052d17499ef9e0dc167d2392763b5b`. The package manifest is `3058804e74bfa872b7579bd2d96bec4249f47a82f70a0d99b8d5b41f2fa141a8`.

An independent Mac2 extraction and the actual Mac1 intake compared all 226 entries: 139 files, three symbolic links and 84 directories. SHA-256, size, mode, nanosecond modification times, uid/gid, symbolic-link targets, xattrs and PAX metadata matched. There were no original xattrs on this payload. Deep strict codesign verification passed again on each freshly restored app.

Mac1 app location:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-from-mac2-01/verified/Notebook.app`

The data-only intake used 18,169,856 bytes peak self RSS. Its admission recorded Mac1's actual pressure level 2 and existing swap; it did not claim pressure level 1 or zero swap. No GUI activation was performed by the transfer owner.

## Fresh typed QA configuration

Before configuration, the unique QA preference domain, library, ledger and managed import destination were absent. Setup wrote NSData containing JSON for configuration UUID `edd324e7-2d29-453a-8f02-740d0aff92e7`, automatic sync false, direction string importOnly, and integer batch size 1. The typed values were exported and verified. NotebookDemo is false and NotebookDemoExport is NO. Original product preferences and existing ledgers were not modified.

The verified setup receipt is `bdc9c89e85062c7473101d4740087dc82cc5f1bf9c389b06db1add1810c52564`. The original default-export absence guard stopped before mutation because macOS exported a nonexistent domain as an empty dictionary with exit zero. The corrected helper requires an empty export, an independent defaults read reporting that exact missing domain, and absent data paths. It never clears a domain. The original helper and failed attempt are preserved. The corrected helper is provided as [prepare-qa-defaults.py](Notebook-Mac-QA-20261210-prepare-qa-defaults.py); it must not be rerun once valid configuration exists.

A separate packaging attempt found that this native Python lacks os.listxattr. No archive or app mutation had occurred; the retained successor used the system xattr CLI and verified the resulting package metadata.

Mac1 GUI ownership remains with the Notes worker. It has the exact app, signature and typed-configuration receipts and owns normal first launch, scoped Shortcut discovery and the three synthetic Notes workflow. Never use Sync Now, Resume or recovery-resume in this QA route: the current settings/service dispatches a fixed shipping Shortcut name. Manual QA synchronization still requires exact native source-folder/title guards and the actual QA App Intent target.

## Remaining gates

Actual app-window and multidocument behavior, Hebrew/English visual acceptance, light/dark appearance, save/reopen, attachments/PDFs, offline recovery, long-duration whole-app runs and physical-device acceptance remain open. Existing accepted component stress/soak receipts were not rerun. Prior iOS UI attempts remain incomplete and are not converted into passes by this Mac build. Root remains the merge and release coordinator; this work did not archive for distribution, upload to TestFlight or alter tester groups.

The new Mac evidence archive's encrypted put/get status is recorded separately when complete. Earlier native failure/pass, iOS build and iPhone UI archives remain separately preserved and verified.
