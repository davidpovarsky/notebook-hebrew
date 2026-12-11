# Notebook native sync quality — 10 December 2026

## Result and boundary

The focused macOS NotebookKit lane passed **10 tests, zero failures and zero skips** on `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The original failed compilation and the successful successor are preserved together. This receipt covers the actual host service/adapter/core path, activity state publication, Nextcloud task ownership and local file/folder opening. It does not claim full app UI, real Apple Notes execution, physical device acceptance or release readiness.

The complete machine-readable record is [Notebook-Native-Sync-Quality-20261210-Receipt.json](Notebook-Native-Sync-Quality-20261210-Receipt.json).

## Source-bound failure and repair

The first run used `1436d4df20bc907c3d87b8435668caf8f374565f`. It failed during compilation at `AppleNotesSyncService.swift:523`: the service called the fenced `pauseBatch(sessionID:leaseEpoch:)` operation, but the host engine only forwarded the parameterless operation. No test body executed in that failed run.

The existing SDK already implemented the fenced operation. The Shortcuts owner supplied the missing host forwarding method as `17f465d8c915a048148ba4a9de8406d4800bcdae`; the coordinated candidate cherry-pick is `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The successor verified every one of its 710 frozen inputs by content hash, byte size and canonical Git mode before and after execution. There were no source mismatches.

The source advance changes the host engine and includes the previously recorded Hebrew localization generator input. It does not switch the product to the recovered experimental package graph.

## Actual command and environment

The run used Xcode 27.0, build 27A266a, in the existing Mac1 Aqua session. Strict dependency resolution exited zero before the test command. The original selector was preserved:

```sh
/usr/bin/xcrun swift test \
  --package-path /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit \
  --scratch-path /Users/m1/caches/managed/derived/8db0194e6b35b088f68a9e54 \
  --cache-path /Users/m1/caches/managed/packages/e4c21eb7ee12213e52f381db \
  --skip-update --disable-automatic-resolution --jobs 2 \
  --filter 'NotesSyncLiveControlTests|NotesSyncActivityPublicationTests|NextcloudSyncManagerTests|LocationTests/(testAChosenMarkdownFileOpensWithoutAddingAFolder|testAFolderThatIsAFileIsNotAdded|testAChosenFolderKeepsTheBookmarkMadeFromThePickersURL|testAnUnreadableLocationsAlertRemovesIt)'
```

| Actual macOS group | Passed | Observed coverage |
| --- | ---: | --- |
| Live controls | 2 | Exact session/lease rejection; service → adapter → core pause request; pending-pause publication; ACK changes committed count from zero to one after durable commit; UI state capabilities |
| Activity publication | 2 | Unfinished-writer deadline; immediate publication on a new lease; heartbeat throttling |
| Nextcloud manager | 2 | Pause retains ownership until work completes; explicit resume; cancellation reaches owned work without releasing it early |
| Local file/folder opening | 4 | Picked Markdown file, rejection of file-as-folder, picker bookmark preservation, unreadable-location removal |
| **Total** | **10** | **Zero failures and zero skips** |

The two `#if os(iOS)` pause/cancel AppIntent test bodies are not executed by this macOS command and receive no pass credit.

The command ran from 15:34:34.646739 UTC to 15:36:00.993392 UTC (86.35 seconds), with exit zero. Its sampled owned-process-group peak RSS was 731,381,760 bytes. This is an observed sample, not an enforced memory guarantee. Admission used an estimated 0.75 GiB new disk requirement, 1.5 GiB peer growth and 1 GiB operating margin; those estimates are not measurements of exclusive job growth.

## Physical closure

The runner, strict resolver and native command used PIDs 54334, 54339 and 54605. Two external process samples five seconds apart found none of these PIDs or process groups. The source operation lock was acquired and released successfully. All 710 source inputs still matched. The previous failure's physical closure is retained independently.

| Evidence | SHA-256 |
| --- | --- |
| Original failed native log | `cf07aac7600ceb98b3f7de5406fc77b62e888243b94ee93cf4c429a188428a66` |
| Original failure classification | `59e2a12224fbe12f00b617202d1e1cab9a3ff48fc11cc1fb76300272013f9959` |
| Original physical closure | `2b8f1e1d9a16e7f3ddc9f9a4e79ddf5ca27bc6bcc9f482eef492a648cc36d8b7` |
| Successful successor result | `a352f4708bd95635197f16282d4de944c1c05dd895216b6a40f6e751f5d7bbb9` |
| Successful native log | `c7df9ed63e27dd17404c62be85224e39c1c03a875ac5062e4a511ec695c9acb7` |
| Successful physical closure | `7154cd07d5269bb4ae75577bebb716c7537244d98ffe1172a20b0589f842c205` |

All phase evidence remains under `/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/notebookkit-native-01` and `notebookkit-native-02`.

## Evidence preservation and the open archive gate

The immutable local archive `notebook-native-1436-f0b1de97-d2f85ca0.tar.gz` contains 38 original evidence/manifest files (662,199 bytes uncompressed), with no source tarballs, build caches, app binaries, credentials or signing files. The compressed object is **156,292 bytes**, SHA-256:

```text
2dcefb54fff2b814c4cdd387e3fcc62e832f4d7d80dd4cc00b3402127183e91b
```

A fresh local extraction reproduced all 38 files' content, size, mode and modification time. The original raw files were not corrected or rewritten; the first runner's literal trailing backslash-n on JSON records is retained byte-for-byte.

A second host copy was read back and hash-verified at:

```text
/mnt/development/projects/notebook-native-evidence-d2f85ca0/notebook-native-1436-f0b1de97-d2f85ca0.tar.gz
```

The encrypted Development Archive gate remains **OPEN**. Status initially reported ready, but immutable upload failed with Google Drive API 403 `RATE_LIMIT_EXCEEDED`. One retry on the same authorized account after 97.6 seconds failed identically. No account/configuration rotation, destructive action or further request loop was performed. No successful encrypted upload or fresh remote restore is claimed.

Intended destination, still pending:

```text
dev_archive_crypt:evidence/notebook-hebrew/20261210-sync-native-d2f85ca0-f0b1de97/notebook-native-1436-f0b1de97-d2f85ca0.tar.gz
```

The archive can be uploaded once the existing service recovers, then restored to a new local path through `archive-object.py get` using the exact object hash. The local original and GCP mirror are retained until the normal evidence retention gates permit retirement.

## Next app phase and remaining acceptance

A separate original full-app build-for-testing phase began at 15:46:36 UTC on the same frozen source, using the NotebookUITests scheme, the original five remote pins (including iTorahShortcutsKit `927141c25475f99a0f2a5e1b4e2318005bc99fa1`), both original local packages, all four app extensions, normal Simulator signing and two compile tasks. The full app build subsequently passed, including strict/deep Simulator signatures and verbatim App Intents metadata packaging. Its source-bound evidence is [Notebook-Full-App-BFT-20261210-Receipt.json](Notebook-Full-App-BFT-20261210-Receipt.json); no runtime UI or release credit is inferred from compilation.

The following gates remain separate: real app launch and EN/HE RTL/LTR UI; light/dark; actual iPhone/iPad and Mac windows; system Split View; saving and large attachments/PDF; network loss/recovery against real authorized providers; full-app 2/8/24-hour runs; physical device/background/locked acceptance; signed Archive/IPA/Apple validation/TestFlight. The source Info.plist template has `UIApplicationSupportsMultipleScenes=false`, but inspection of the actual generated Notebook.app Info.plist after the full build found `UIApplicationSupportsMultipleScenes=true`. The built artifact supersedes the earlier source-only inference; sidebar rotation tests still do not prove actual multiple app windows.

Existing accepted 10,000-note/100-ACK and 90,048-operation evidence was not rerun by this lane. No product merge, Xcode Archive, distribution signing or TestFlight upload was performed by this worker.
