# NotesRichImport table fidelity — 10 December 2026

## Source and change

This is an independent correction based on shipped product `8cd13b0615b518b6c94afe83f7ff478a07c76187`. The parser, parser tests, package manifest and lock were first compared with recovery source `f206f7a9747022e76d00fe34d374fc3ef12efb11` and were identical. No experimental editor, MiniApps, shared provider or external-destination implementation is introduced by this branch.

- Regression-only source: `5634b5921eafffd33cb1c982a55eb44bdc8da029`.
- Corrected source: `e36ad0599d5a82e9190416a08109fa82a71731fb`.
- Branch: `fix/notebook-rich-tables-20261210-d2f85ca0`.

Two defects in the original WebArchive converter were reproduced on the Apple toolchain. Consecutive paragraphs inside a table cell lost their boundaries, producing concatenated words. A table with more than 64 columns returned an empty projection without throwing an error.

The correction routes ordinary table-cell block content through the existing block renderer. It retains adjacent inline runs, Hebrew direction markers, line breaks and attachments. It retains the existing limited nested-table projection rather than placing a second pipe table inside an outer cell. Tables above the existing 64-column bound now throw the original `tooComplex` error. The supported 64-column boundary retains every value.

No asset bytes, source archive bytes, ledger format, outbox, source identifier or Shortcut graph are rewritten. The original WebArchive remains a byte-identical captured resource for successful imports. Source inspection of the unchanged host bridge confirms that conversion happens before `core.commitBatch`; conversion errors are recorded by `recordBatchFailure` and rethrown. That inspection is not a claim of a newly executed full host-chain test.

## Actual native result

The test owner ran a single baseline-then-candidate job, `job_47a17468d760`, on Mac1, host `109bcd84-6a7a-475f-9c53-0cf427912d04`. It finished successfully at **15:04:13 UTC / 17:04:13 Israel** on 10 December 2026.

| Source | Selection | Observed result |
| --- | --- | --- |
| Baseline 5634b59 | Four new table regression methods | Three intended failures and one passing 64-column control; Swift exit 1 |
| Candidate e36ad05 | Four new methods and the five original NotesRichArchive methods | Nine passed, zero failures; Swift exit 0 |

The new methods cover multiple paragraphs without splitting inline runs; Hebrew paragraphs and exact attachment/source bytes; explicit rejection of 65-column HTML and WebArchive inputs; and retention of all 64 supported columns.

Toolchain: Xcode 27.0 (27A266a), Apple Swift 6.4 (`swiftlang-6.4.0.34.1`), arm64 macOS 27. SwiftSoup remained clean at exact revision `8397a860c6955924b584c50c5265c6aac0970015` (2.14.4). All 23 frozen package/instruction files matched their SHA-256 and modes before and after each source run. No source or dependency was silently patched on the Mac.

The original native49 recovery cohort was inspected separately: its raw log hash matched and 27 of 28 frozen recovery files matched f206, with only the post-run documentation changed. Those SDK tests were not rerun or added to the nine new parser results. The live external provider remains a separate, unaccepted contract and was not enabled.

## Evidence and one reporting correction

[Evidence directory](Evidence/Rich-Tables-20261210/) retains raw logs, per-phase commands, source manifests, the unchanged executed runner, process closure and the final result.

| Evidence | SHA-256 |
| --- | --- |
| Baseline raw log, 5,656 bytes | `dfa37e40d64a31f6a86449118ea79aebf633745f4e616a5ef77ab0e59ff4b127` |
| Candidate raw log, 3,925 bytes | `cb7d68f9919ea872fd69dae91dc8000ecc450975d133d4f093eb52320b1eab49` |
| Original executed runner | `5cc98a3b5dba749bde1a269098a3668bc25c4d4729a8bc0c07909cd664a4ffc7` |
| Original final result | `e5055031c3468275e7e46b3334bea57fd73a7530097a0dcd4fd48a4c5d2e2e25` |
| Process-closure receipt | `35dd8d330e2e9e0b7c08fe00bfe8ad2695e5dadfeb3fffa6185061660f346312` |
| Closed evidence bundle, 149,420 bytes | `427949885d852679c0f16527f7f9f50e0d2950b24b2f83cd6f74b7dcbd036e53` |

The runner reused a mutable command list when selecting the candidate tests. Consequently, only the final result's nested baseline command shows the later candidate filter. The baseline per-phase files were persisted before this mutation and retain the actual `NotesRichArchiveTableTests` filter. The raw baseline log contains the four actual methods. The original final result and runner are retained unchanged; `COMMAND-RECONCILIATION.json` explicitly records the discrepancy and authoritative commands. Test counts, actual process exits, source identities, logs and assertions were unaffected. No repeat test was needed to correct this reporting detail.

The first dispatch route returned an internal transport error. Before a single successful direct dispatch, absence of RUNNER.py, PROCESS.json and RESULT.json was checked and recorded. No duplicate native execution occurred.

At 15:05:22 UTC, the actual runner and final test process were absent, no scoped compiler/test process remained, and the operation lock was available. The Mac1 native slot and cache ownership were explicitly handed to the Shortcuts/Live Activity lane. This lane performs only closed-artifact archival afterward.

## Retention and remaining acceptance

Canonical immutable evidence is under `/Users/m1/builds/notebook-rich-tables-d2f85ca0`; the verified GCP mirror is `/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/native`. The encrypted archive destination is:

`dev_archive_crypt:evidence/Notebook/conv-d2f85ca0a5224cbe89f6598b3ced21cc/notes-rich-tables-e36ad059/notebook-rich-tables-e36ad059-evidence.tar.gz`

Encrypted upload completed with VERIFIED_OFFLOAD_OK at 15:06:59 UTC. A separate restore into a fresh destination completed with VERIFIED_RESTORE_OK at 15:09:38 UTC (job job_e6b3bc6941a4). The restored 149,420-byte bundle matched SHA-256; all 20 payloads and all 46 nested frozen source file hashes and modes were verified. ARCHIVE-UPLOAD.json, ARCHIVE-RESTORE.json and ARCHIVE-RESTORE-VERIFY.json are recorded separately because they postdate the immutable bundle. Original source and evidence remain retained.

These are genuine parser-level native checks using synthetic inputs. Full Notebook rendering, real Apple Notes/Shortcuts batching, permissions, interruption/recovery, physical iPad, background/locked execution and final release acceptance remain separate gates. S12 is not closed by this result. Nested and merged table cells retain their explicitly documented limitations.

Reporter: `agent-261ddd33961247bc8daf0b61a20022b2`; conversation: `conv-d2f85ca0a5224cbe89f6598b3ced21cc`.
