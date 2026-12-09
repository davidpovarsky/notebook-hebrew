# Nextcloud pause/resume recovery — native acceptance, 2026-12-09

## Result and source

**PASS for the two original Nextcloud lifecycle controls on the current product graph.** Actual execution was 2026-12-08T22:20:47.771785Z–22:22:48.427726Z (December 9 in Asia/Hebron). No full-app, physical-device, FileProvider or real-server acceptance is inferred.

- Product base: `8cd13b0615b518b6c94afe83f7ff478a07c76187`.
- Published tested source: `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1`.
- Tested Git tree: `512571afbecb0006ff2bfebb3a146149a912990c`.
- Own branch: `fix/notebook-nextcloud-pause-20261209-f19b6fc7`.
- Exact original donor: `022276248f25c4041483f8219d73e379e2ec737a` (inherited original feature `89ed5328c7632b98cd81a28f5e0069552c62da65`).
- Native host: Mac1 `109bcd84-6a7a-475f-9c53-0cf427912d04`, macOS 27 arm64, Xcode 27.0/27A266a, Apple Swift 6.4.
- Sentinel execution: `job_f4d70d651c29`, terminal exit 0; no timeout.
- Full native input: 394 files, 8,211,354 bytes, verified against the Git source before transfer and against SHA256 before/after execution; zero source mismatches.

The product had no owned cooperative pause. The recovered original manager retains its synchronization Task and busy state until work actually returns; pause requests cancellation without releasing ownership; competing starts remain blocked; parent cancellation reaches owned work. Explicit resume clears the persisted pause and admits the next synchronization. The existing native settings view adds Pause/Pausing/Resume controls.

The manager, settings view and two-test file match the original donor Git blobs exactly. Only these runtime files, Nextcloud source localization, three localized keys in 14 resource tables and the existing feature documentation changed in the source commit (19 paths, 206 additions/27 deletions). NotesSyncKit, Apple Notes service, shortcuts, sync ledger and package manifests were not modified.

## Actual selected tests

| Original XCTest method | Outcome | Raw duration |
|---|---|---|
| testParentCancellationReachesOwnedWorkAndCannotReleaseItEarly | PASS |0.008s |
| testPauseRetainsOwnershipUntilCompletionAndResumesExplicitly | PASS |0.006s |

Selected suite executed 2 tests with 0 failures in 0.014s. The real NotebookKit target and test target compiled in the existing resolved package graph; only these two methods executed. Build output records 103.59s. Compiler warnings in other existing test files remain in the raw log; they are not hidden or called zero-warning acceptance.

The frozen original methods were not weakened or replaced. No redundant native baseline was executed: the already approved source was restored, then run once against the latest product graph.

```sh
swift test --jobs 2 \
  --package-path /Users/m1/builds/notebook-recovery-nextcloud-f19b6fc7/source/Packages/NotebookKit \
  --scratch-path /Users/m1/caches/DerivedData/notebook-recovery-nextcloud-f19b6fc7 \
  --cache-path /Users/m1/caches/managed/packages/6ecdd3232e7b0b8a1185380d \
  --disable-automatic-resolution --skip-update \
  --filter NextcloudSyncManagerTests
```

The source-tar preflight initially found Git archive 0664/0775 export permissions versus the original Git 0644/0755 modes. Before any compiler started, only the owned extracted files' modes were restored to their exact original Git modes. 394 bodies remained unchanged. That preflight correction is preserved in the mode-normalization receipt and is not reported as a native test attempt.

## Reuse of unchanged engine and WebDAV evidence

The 19 original engine/WebDAV controls were not rerun. Their production sources and both old test files have identical Git blobs at product base, donor and tested source:

| Path within NotebookKit | Git blob, all three sources |
|---|---|
| Sources/NotebookKit/Files/NextcloudSyncEngine.swift |922bda26121b6ff677866fe5319e48343fde2312 |
| Sources/NotebookKit/Files/WebDAVClient.swift |d1b7dc0fdd613edf42625b8d39bd43b9d4789f63 |
| Tests/NotebookKitTests/NextcloudSyncTests.swift |6b9efdabcba5f0c56a68885ca107a2fc88e0cbd2 |
| Tests/NotebookKitTests/WebDAVClientTests.swift |065cb29f0b927334ed2f23f69c8358b899828a2f |

The manager is now `dac5f0dabe3b4d4e997eded918acae779edb4705`; settings `5b31991a42db466bb91e8fcc06d8870c317ba1ff`; focused tests `d5bb51d4b004f8d9d20fc4464d8a0e2a654e3aaa`. See [original accepted cohort](https://github.com/davidpovarsky/notebook-hebrew/blob/308c9a11c1bc6bcebc2b0538d8f0af393bb10091/Documentation/QA/Nextcloud-Controls-20261201.md).

## Evidence and restore

The adjacent [evidence directory](Nextcloud-Controls-20261209-Evidence/) retains the exact runner, RUN/RESULT, raw native log (native.log.gz, lossless gzip), SOURCE manifest, source/mode verification and archive receipts.

| Artifact | Bytes | SHA256 |
|---|---:|---|
| native.log |40,084 |930b8425bacda975b20b4f0483bd1a7fbc2dc375d07ece1fc4ba392e0920e174 |
| RESULT.json |1,405 |b4cb950720b70f34ae4d084882eaa9117ae5cf482a0a3efec7970213f48770e9 |
| source tar.gz |2,685,063 |f25eb425a47dfb9851aea4e596178c89db2a19ecea0882f9dbd0a203fda2b6bc |
| SOURCE.json | See adjacent manifest |1bcff3eecf72fdd6fd498cbb15c84df56019a73595f516b8aa07d7b6da8db2df |
| closed native evidence tar.gz |46,509 |b6a5d08d691d98e44fddb706fa0571743fd9c3ff41495a9dad7ad4e5e507ba46 |

Encrypted remote:
`dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/nextcloud-d72940a/notebook-nextcloud-d72940a-native-evidence.tar.gz`.

Original helper upload job `job_e3db9c6546f4` returned VERIFIED_OFFLOAD_OK. Its first internal attempt encountered the shared Drive query quota; its bounded second attempt succeeded. Independent fresh restore job `job_549426cba631` returned VERIFIED_RESTORE_OK: all 9 archive members and 8 indexed payloads matched recorded bytes/SHA256. The helper's existing shared OAuth-client retirement notice is preserved. No credential/configuration was changed or archived.

Local originals and restored copies remain on Mac1 under `/Users/m1/builds/notebook-recovery-nextcloud-f19b6fc7`; independently verified GCP mirror is `/mnt/development/projects/evidence/notebook-nextcloud-recovery-f19b6fc7/native-evidence-d72940a`. Initial GCP scp into a root-owned evidence directory failed permission before copying; a dedicated ubuntu-owned transfer staging directory corrected that route, without widening the existing evidence-directory permissions. The resulting tar and all payload hashes matched.

Storage plan was obtained using the original mac-storage helper. Actual free space was 40,633,790,464 bytes before and 39,699,288,064 bytes afterward; projected incremental work was 3 GiB plus 2 GiB OS margin. Existing processes and source/evidence were preserved, no blanket cleanup or duplicate heavy build.

## Integration boundaries

The current product generator already fails its check for four existing localization files because newer Apple Notes strings live in appended tails. This patch preserved those tails byte-identically and adds only the three original Nextcloud keys. Root owns the independent source-table/generator repair; this is not a new Nextcloud test failure and must not justify dropping shipped labels.

Parent owns product merge/build/release and further visual acceptance. Real Nextcloud account and FileProvider permission/reconnect/multiselect behavior, mounted settings screenshots on iPhone/iPad/Mac, and subsequent whole-app signing/TestFlight are open outside this focused native receipt. [Existing Nextcloud task](https://app.asana.com/0/0/1220973374452024) stays open.
