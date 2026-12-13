# c846 encrypted archive and exact retirement — actual result

The two closed generated-intermediates subtrees were retired once under the root coordinator’s exact finite grant. Both encrypted objects had already passed fresh byte download and complete filesystem restoration. Every Product and test resource remains local. No app, Shortcut, device, user-data or Notes-ledger action was performed.

## Actual phase chain

| Phase | Actual evidence | Scope |
| --- | --- | --- |
| Initial PACK | ZIP 269da358 / PACK eb0ba56f / FULL 286e14f4 | Artifact verified; initial peer-accounting limitation retained |
| ZIP PUT and fresh GET; metadata PUT | Original result d32be58d remains FAILED; final metadata PUT success is reconciled from raw log 9526d7c2 and exit code 0 | FULL 80ccb3ae |
| Missing-only metadata GET | efb0c331 / FULL e2503afc | Both encrypted objects and fresh byte copies verified; no repeated PUT or ZIP GET |
| Fresh filesystem restore | 3b85ed9b / FULL 7ff4844c at 02:51:44 UTC | All 5,517 entries matched, including mtimeNS |
| Exact two-path retirement | 813d1a7b / FULL 68566495 at 03:09:59 UTC | Both exact subtree roots absent; all protected local data unchanged |

The initial PACK admission omitted an active peer whose entry was disclosed later. That accounting limitation remains explicit. It does not alter the recorded artifact hashes or source-preservation checks. Every later phase used a separate fresh grant and admission. Original failed preflight, delivery and parser receipts remain unchanged.

## Exactly retired

1. /Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex
2. /Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd/archive-closed-intermediates-01/restore-only-01/FreshIntermediates/Intermediates.noindex

Each root was freshly measured at **358,428,672 allocated bytes**; their sum is **716,857,344 bytes**. Free disk immediately before and after removal measured **7,794,159,616 → 8,515,858,432 bytes**, an observed increase of **721,698,816 bytes**. That volume delta is not exclusively attributed to these removals. At the final physical check, free space measured **8,518,033,408 bytes**.

The grant was issued at 03:08:59.946 UTC with an absolute deadline of 03:10:59.946. Outer entry occurred at 03:09:20.449; controller 19944 admitted at 03:09:30.255. Provider job_8b422bc869aa returned naturally with exit code 0 at 03:09:34.644. The five recorded PIDs and groups were absent twice, and all three locks were free, at 03:09:59.065. External helper 20201 was reaped and its group closed. The original 120-second envelope was met. All 0.25 GiB RAM and 64 MiB future disk allocation was returned; no successor was automatically entered.

## Preserved locally and durably

The 710 source files, all four pinned clean checkouts, source/cache leases and all 7,627 derived entries outside the target remained exact. This includes every Product, executable, resource and dependency repository.

Both local ZIP copies remain exact: 92,603,273 bytes each, SHA-256 `269da358af36c0e1ef10ebba65887b4c327e374e563b8ec0f8247f447ab6d419`. Both metadata object copies remain exact: 2,284,744 bytes each, SHA-256 `50ef74471b84ddd1508bc4d9c1e245678d297b73fc2fb1a746cf4a3236c1b7be`. All raw metadata, failures, archive receipts and restore receipts remain local.

The durable encrypted object paths are:

- `dev_archive_crypt:evidence/Notebook/c8468208-3ffe18bd/closed-intermediates-01/C846-INTERMEDIATES.zip`
- `dev_archive_crypt:evidence/Notebook/c8468208-3ffe18bd/closed-intermediates-01/RESTORE-METADATA.json`

The authenticated sidecar was applied only to the fresh extracted tree to restore nanosecond modification times. The final strict comparison included that field. The original generated tree was never changed to manufacture equality.

## Controls and failure semantics

The original finite retirement recipe d26e39be was adapted to these two exact paths. Final worker 87a18ae4, plan 4f11d956, opaque ENTRY af741901 and PHYSICAL aff46346 were reviewed by root and independently by the Apple owner. Source and raw proof files are retained in this packet. The original lsof `+D` option was restored before execution; the unexecuted `+RET` draft remains available for comparison.

Each removal has a recorded PROCESS and OWNED-PHASE-EXIT. The physical-only failure correction distinguishes an attempted, incomplete tree from a never-attempted tree. It never grants retirement success for a partial removal or retries automatically. Success still requires both exact roots absent, all protected source, Products and ZIPs unchanged, and complete process and lock closure under the same absolute deadline.

This archive and capacity result adds no app UI, sync, release or new regression acceptance. The previously recorded c846 two-test result remains separate; PR11 stays isolated and unmerged.
