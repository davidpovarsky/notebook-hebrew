# Mac2 generated cache assessment — 12 December 2026

These bounded read-only observations concern only the named generated children of /Users/m1/caches/managed/derived/1c27976098a9f84a2c9d9f4a. No cache, source, product, package, log, evidence, or device was deleted or changed. No new release phase was admitted by this assessment.

## Actual observations

| Child | Actual status | Allocated bytes | Qualification limit |
|---|---|---:|---|
| CompilationCache.noindex | Complete metadata walk in read02; 7 regular files and 3 directories | 28,672 | No subsequent handle check in that incomplete phase |
| Index.noindex | Partial walk in read02: 3,423 regular files and 704 directories observed | At least 39,993,344 | Not a complete inventory; no size extrapolation or handle qualification |
| ModuleCache.noindex | Absent in read03 | No allocation attributed | Absence cause and any prior reclaimed bytes are unknown |
| SDKExplicitPrecompiledModules | Absent in read03 | No allocation attributed | Absence cause and any prior reclaimed bytes are unknown |
| SDKStatCaches.noindex | Complete in read03: one regular file and one directory | 15,294,464 | Exact lsof result: exit1, empty stdout and stderr; no active handles observed |

The SDK stat-cache file is 15,290,384 logical bytes, device16777233/inode63514622, owner501:20, mode0644, nlink1. Its directory identity was stable. The complete metadata walk found no symlinks, special files, cross-device members, duplicate inodes, or owner mismatches. The bounded raw metadata is mac2-1c-generated-three-read-03/MANIFEST.jsonl (640 bytes, SHA256 f894090f1cb4d48acece3f2b3fd721348b757812ad7a0066cc9d8bdc44c3c0f0), extracted byte-exactly from the retained original output.

This one complete compiler-cache candidate provides only about15.3MB of observed allocated storage. It does not solve the current multi-gigabyte release-capacity deficit. No deletion eligibility is inferred for the incomplete Index inventory or for the earlier CompilationCache observation. Allocated bytes are not a guarantee of physically reclaimed bytes.

The separate earlier macqa-intermediates-read-01 RESULT95f66999/FULLd0a8 already recorded Build/Intermediates.noindex absent. This assessment did not rewalk it.

## Finite execution history

- Read01 (job_7d66cc56299c) stopped at the bulk process-census output cap before any directory walk. RESULT59f12207, FULLab01607b; natural exit1 at01:04:57.364950 UTC. This remains an incomplete result.
- Read02 (job_eb89466e4171) used the reviewed exact-name census. It passed the producer, existing lock and finished-lease gates, then reached the bounded leaf-metadata serialization cap partway through Index. RESULT69745ec8, FULLbd00f84c; natural exit1 at01:08:08.643876 UTC. Its partial facts are retained without promotion.
- Read03 (job_a47be9cb66f6) inspected only the three previously unvisited children. RESULT64b0bc1e, FULLcc412441, GCP handoffd8fc9f5e; natural exit0 at01:12:20.652541 UTC. The Mac supervisor was87878/PG87871 and the normal501/Aqua worker87886/PG87885. All11 recorded PIDs/9PGs were absent twice, and all three existing locks were free by01:12:20.030791 UTC.

All phases retained the original60s whole/40s active/20s closure, .25GiB RAM and256KiB new-metadata limits. Evidence was written only on GCP. Each actual provider terminal is preserved. The failure corrections changed only the producer census and then the explicitly narrowed path list/namespace; no build or transfer floor was changed.

## Custody and protection

The exact existing lease0a8d89c8 remained finished with exit0. The original build RESULTc142a38e and physicalCD33 receipts were hash-checked. Source/checkouts/repositories, package7395, Build/Products, Logs, signed134-member app copies and all release receipts remain protected and were not traversed or modified by this assessment.

The original remote read03 result SHA8da9c9b1 is preserved as RESULT.remote-original.json; the physical receipt binds that exact original output. RESULT.json is the explicitly summarized GCP record with the lossless raw-output custody reference. No observation was recreated retrospectively.

All actually entered scopes returned. No deletion, signing-input retry, Archive copy, BFT or automatic successor followed.
