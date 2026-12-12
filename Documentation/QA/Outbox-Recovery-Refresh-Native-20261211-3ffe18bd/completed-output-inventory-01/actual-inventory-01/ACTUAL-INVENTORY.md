# Actual completed-output inventory: bounded partial result

The one metadata inventory stopped at its unchanged 2 MiB final-row bound. Outcome: REFUSED_OR_BOUNDED_INCOMPLETE. This is not a complete inventory, not a deletion qualification and not a test failure. No deletion, app launch, build, resolver or test occurred.

## Actual entry and return

Provider job_918d72ffae59 entered at 2026-12-12 01:07:42.276305 UTC. The outer was PID 84414/PG 84413, launcher child 84424/PG 84424, and worker 84425. Fresh disk was 7,224,545,280 bytes against 5,117,050,880 required, with memory 51%, pressure 1, no heavy producer and no exact target process references. The conservative C19/ordinary budgets were retained.

The metadata worker stopped after about 1.45 seconds and the provider exited naturally 1 at 01:07:43.946589. RESULT SHA-256 is 5acefdec104333f8937686b0570abcd0a1d7b265c253bbced35e85e79ca55d70,3,892,929 bytes. The original physical observer completed at2026-12-12T01:08:20.631522+00:00, observed all 11 recorded PIDs / 10 groups absent twice and all 3 locks free, and exited naturally 0. FULL SHA-256 is b6d2d0b659439e23c237e58a08251694662bf802d929ebdd014b140a2544d697, within the 01:08:42.276305 whole deadline. All .25 GiB RAM/16 MiB future NEW returned.

## Actual measured roots

| Root | Allocated bytes reported by the original bounded du |
| --- | ---: |
| derived65b99 | 909,606,912 |
| packagee4c | 21,254,144 |
| isolated c846 source | 22,638,592 |
| prior native evidence | 118,784 |

These are observations at this read, not deletion credit. The generated root is 65b99/out. The existing debug symlink points to out/Products/Debug and remains protected.

The partial result contains 4,992 generated metadata rows. It stopped at out/Intermediates.noindex/SwiftMath.build/Debug/SwiftMath-t.build/Objects-normal/arm64/MTFont.o. Final directory traversal fences did not run. Every directory's completeness therefore remains UNKNOWN; no apparent traversal order is promoted to completion.

Existing-record extraction found ExplicitPrecompiledModules with 126 observed rows/26,910,720 allocated bytes, SwiftExplicitPrecompiledModules with 9 rows/1,290,240 bytes, and CompilationCache.noindex with 10 rows/28,672 bytes. The narrower classifier's Swift cache sum excludes protected module-product rows. Neither the partial result, native.log 6fb81d95 nor the original native plan contains an exact ModuleCache or index/store path. That absence from the records does not establish filesystem absence.

## GCP-only exact object selection

Observed ordinary nonexecuting, single-link UID501 .o files total848 paths/146,579,456 allocated bytes. The explicitly requested largest-first selection stops at 256 paths or 192 MiB, whichever comes first. This produced256 paths/112,578,560 observed allocated bytes; targetMet=False. It does not widen beyond observed files. The exact path/stat manifest is OBJECT-SELECTION-MAX256.json, SHA-256 0ad4b647002c6244f8663a05ea356ea815f66e8d005a7f01d50a63d4cb7df9c7.

All fresh handle, identity, original three-lock, object-format, alias and Products symlink/thin-archive dependency qualifications remain pending. No physical reclaim or retirement authority is asserted. Source, four pinned checkouts/repositories, e4c, all Products/test resources/executables and raw evidence remain protected.

## Raw custody

All four raw receipts are exact in native/. The first temporary-download HTTP request failed 403 before any receipt bytes were copied; that transport failure is retained. The existing pinned SSH route then copied only those four known files to GCP and verified every exact byte count/hash. Its four reader PIDs/groups exited 0 and were absent twice. No inventory or source traversal was repeated. CUSTODY.json and BOUNDED-PARTIAL-SUMMARY.json retain the details.
