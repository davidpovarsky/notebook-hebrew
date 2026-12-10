# Notebook old compiler cache — authorized retirement, 10 December 2026

At **15:45:04–06 UTC**, six generated compiler-cache children under `/Users/m1/builds/notebook-connection-icloud-20261206/swift/out` were retired with normal `m1` privileges. Root PRO-02 authorized these exact paths after PRO-01's no-current-or-future-use acknowledgment, `msg-8a4074ee676e4051aa105dccda5e7075` (15:34 UTC). Original native21/190 evidence remains referenced immutably; no execution is planned from that old cache.

This updates the pending cache decision in [the earlier storage report](Notebook-Mac1-Storage-Recovery-20261210.md). It is a separate operation from the three duplicate restores.

## Exact scope and measured space

| Removed generated child | Allocated bytes before removal |
| --- | ---: |
| Intermediates.noindex | 381,755,392 |
| SDKExplicitPrecompiledModules | 138,801,152 |
| ModuleCache.noindex | 93,900,800 |
| v5 | 72,585,216 |
| SDKStatCaches.noindex | 15,294,464 |
| CompilationCache.noindex | 28,672 |
| **Total** | **702,365,696** |

The shared volume had **7,810,375,680 bytes free before** this operation and **8,493,035,520 bytes free after**: an observed increase of **682,659,840 bytes**. The earlier increase from the previous audit's free-space snapshot occurred before this operation and is not attributed to it. APFS sharing and concurrent activity mean allocated size and observed free-space change remain separate metrics.

## Preconditions and preserved data

The immediate preflight verified the exact six directories, ownership, absence of symlinks, absence of application/archive/xcresult bundles, retained source HEAD and terminal run receipts. No process command referenced the old SwiftPM scratch; the historical lock PID 13602 was absent. An exact `lsof +D` check on the old output tree returned no descriptors and no errors before mutation. Directory identity guards were checked again before removal.

The retained source is `40dd34903ed4021a661a54eb41ef8564e96d286d`. Original 0702 bridge evidence records seven tests with zero failures and exit 0; the SDK log records 27 tests with zero failures. These are historical results and were not rerun.

**Products remains intact.** Its full content/metadata manifest was identical before and after: 222 entries, 160 files, 224,655,329 logical bytes, manifest SHA-256 `eca3f38b35b2cc1f57a9ba5c609221556b624fc5916dc4cbbb5fb5e74dc6529f`. The empty PCH directory also remains. Thirteen specific proof, pin, manifest and lock files have unchanged hashes; source HEAD/status and dependency checkout/repository metadata are unchanged.

No source, checkouts, repositories, pins, .lock, original logs/evidence, signing material, IPA/xcarchive or preserved application was removed. The live managed cache `11324556d294bf733e995f67`, NativeQA0606 processes and current native scratch8db remain protected. No process was stopped and no fallback deletion occurred.

## Immutable receipt

[mac1-six-generated-cache-retirement-20261210.json](Notebook-Evidence-Reuse-20261210/mac1-six-generated-cache-retirement-20261210.json) is the exact **9,029-byte** Mac receipt; SHA-256:

`434809e128b41f16ba2c24920dfabd82cbb18e29df279e8128e1273fd45aa01e`

Original location: `/Users/m1/builds/notebook-qa-reuse-d2f85ca0/mac1-six-generated-cache-retirement-20261210.json`.

Status: `EXACT_SIX_GENERATED_CHILDREN_RETIRED_SURVIVORS_UNCHANGED`.
