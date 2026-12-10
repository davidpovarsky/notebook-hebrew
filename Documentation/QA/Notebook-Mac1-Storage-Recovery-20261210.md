# Notebook Mac1 storage recovery — 10 December 2026

This receipt covers the narrow storage lane assigned by PRO-02. Exactly three verified duplicate restore targets were retired at **15:36:21 UTC** under the root coordinator's explicit authorization. The independent original archives, local canonical compressed packets, preserved applications, source, release IPA/archives and all original proof records remain.

**The allocated estimate was 357,912,576 bytes. The observed shared-volume free-space increase was only 8,638,464 bytes**, from 3,950,665,728 to 3,959,304,192. APFS sharing and concurrent jobs prevent treating the allocated estimate as actual reclaimed space. This operation does not satisfy a claim of 1–3 GB reclaimed.

## Exact retirement

| Removed duplicate | Allocated bytes | Retained evidence |
| --- | ---: | --- |
| `/Users/m1/builds/notebook-recovery-ios-f19b6fc7/archive-732-01/fresh` | 219,885,568 | Original encrypted packet, local canonical packet, preserved 732 application, original INDEX and archive RESULT |
| `/Users/m1/builds/notebook-recovery-ios-f19b6fc7/archive-732-01/fresh-restored.tar.gz` | 80,498,688 | Byte-identical 80,496,805-byte canonical packet in `closed-build02-packet` |
| `/Users/m1/builds/notebook-native-preview-evidence-20261203/restore-verification` | 57,528,320 | Original encrypted signed97 packet, local canonical ZIP, original evidence tree, payload manifest and original verified readback receipt |

The exact action receipt is [mac1-duplicate-retirement-20261210.json](Notebook-Evidence-Reuse-20261210/mac1-duplicate-retirement-20261210.json), **7,664 bytes**, SHA-256 `fae54f1acda56b347d555f7845657f0e8f387216f29e55d30a59968c46ade8cf`. Its original Mac location is `/Users/m1/builds/notebook-qa-reuse-d2f85ca0/mac1-duplicate-retirement-20261210.json`.

The immediate preflight reread both surviving compressed archives, verified current remaining target content against the original indexes, rejected extra entries and symlinks, checked ownership, checked all three exact targets for open descriptors, and guarded directory/file identity before removal. Post-operation hashes verified both compressed archives and seven original receipt/INDEX/manifest files unchanged. Normal `m1` privileges were used.

The current restored trees were already **partial**: 457 of 464 indexed 732 payloads remained, with seven old xcresult files absent; 241 of 736 preview manifest entries remained, with 495 absent. Every remaining entry matched its original recorded content and metadata, and there were no extra entries. The historical full fresh-restore receipts remain valid historical evidence; this report does not label the pre-retirement copies as complete.

A prior six-second lsof attempt timed out and made no changes. The subsequent bounded checks completed without open descriptors or errors before the authorized retirement.

## Canonical survivors

The 732 archive's SHA-256 is `d80c7eb1ee893fd8e6380cc2511968006b5d0a322cd79f112aa5f3fabe89b684`. Its surviving local copy is:

`/Users/m1/builds/notebook-recovery-ios-f19b6fc7/closed-build02-packet/notebook-7328a6bb-signed-simulator-build-only.tar.gz`

The original receipt is `/Users/m1/builds/notebook-recovery-ios-f19b6fc7/archive-732-01/RESULT.json`, recording encrypted upload/readback and 464 payloads, 437 application files and strict/deep signature checks. The remote object is recorded in both JSON receipts.

The signed97 ZIP's SHA-256 is `d9110ec5fa9729386b20d767e3a0d2a35c03ee9f8aec583cfb05841d5a7af852`, **149,229,450 bytes**. It remains under `/Users/m1/builds/notebook-native-preview-evidence-20261203`, beside `archive-retry-1-receipt.json` and `payload-metadata-manifest.json`.

## Live application protection

The managed cache `/Users/m1/caches/managed/derived/11324556d294bf733e995f67` has a finished lease but is still mapped by **Notebook PID 10627** and **NotebookThumbnail PID 16969**. Both load its `NotebookKit.framework`. The main application runs from the isolated NativeQA0606 application in the old direct-export native preflight tree. That tree, the cache, both processes and associated user data remain protected.

A finished lease is therefore insufficient grounds for retiring a cache. The earlier 806 retention receipt explicitly states that its encrypted archive has not yet been created/uploaded; its preserved application is retained.

## Separate reconstructible compiler-cache candidate

The old `/Users/m1/builds/notebook-connection-icloud-20261206/swift/out` has **927,387,648 allocated bytes**. It is SwiftPM-generated output, with its CACHEDIR.TAG, dependency state and retained source available. The current retained source is `40dd34903ed4021a661a54eb41ef8564e96d286d`; original 0702 bridge evidence records seven tests, zero failures and terminal exit 0, and the SDK log records 27 tests with zero failures. No tests were rerun for this audit.

Current source/checkouts/repositories/pins and all logs are outside this candidate. Its Products directory contains Swift modules, objects, libraries and the XCTest bundle; it is **225,021,952 bytes** and can be preserved separately. The remaining generated compiler children total **702,365,696 bytes**:

| Generated child | Allocated bytes |
| --- | ---: |
| Intermediates.noindex | 381,755,392 |
| SDKExplicitPrecompiledModules | 138,801,152 |
| ModuleCache.noindex | 93,900,800 |
| v5 | 72,585,216 |
| SDKStatCaches.noindex | 15,294,464 |
| CompilationCache.noindex | 28,672 |

No live old-cache handles were observed in the successful scoped probe. The old lock PID 13602 is absent. Main load commands for retained applications 401/732/806 and the running NativeQA0606 application do not reference this old SwiftPM output; the active application uses its separate managed cache.

At the 15:36 UTC snapshot, this cache remained pending. **Update at 15:45:06 UTC:** after the exact PRO-01 no-use ACK and coordinator authorization, only the six generated children listed above were retired; Products, source, pins and all original evidence remain unchanged. The separate [compiler-cache retirement receipt](Notebook-Mac1-Compiler-Cache-Retirement-20261210.md) records fresh handle/identity checks and the observed 682,659,840-byte shared-volume free-space increase.

## Scope and evidence

The accompanying [machine-readable inventory](Notebook-Evidence-Reuse-20261210/mac1-storage-inventory-20261210.json) includes the exact source and terminal receipts, archive identities, protected cache observation and candidate sizes.

The inspection was limited to Notebook build artifacts and managed lease metadata on the allocated Mac1. No new archive transfer, compiler run, native test, simulator operation, process termination, signing/configuration change or other cleanup was performed. Mac2 remains under the root coordinator's separate resource allocation.
