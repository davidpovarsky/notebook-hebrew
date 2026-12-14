# Notebook V5 — native print/save and weighted table corrections

Owner: גלעד, internal subagent of שירה.
Conversation: `conv-56df3cb99b3b4f8796b9573fc70be6d5`.
Agent: `agent-7658883f5c314ba49cac64b7bc1e7641`.
Run: `chat-cf63730d44a14e118a844437d6cf40a7`.

## Product changes

The isolated development branch starts at the verified late PR17 head
`063a1cff3e33f47c6ce164ef8c73d2ee26917107`.
The original V3 checkout stayed clean and was not edited.

- `470e86b49ec5b3ef81129bd9f2afb6ab27daf480` adopts Ilan's original print-lifecycle
  correction `58669a23912f544e0e839c12b0c521267bf5eb61` with its source history.
  A queued print is tied to its originating document before the task executes.
  The rendering copy remains owned through native completion and is then released.
- `6c26432c1406f4d60b9ca9f4de89c42e8fab6a7a` repairs previously uncompiled Print/Save
  fixtures to change origin using the public document-load transaction. The private
  folder setter and product encapsulation remain unchanged.
- `c90966b8de887da4729dd470dc9c40766f0a9dcb` adds native AsciiDoc geometry regressions.
- `3b3b0fe02d616ae19420e2c11b3fb1da2d6b2c4e` corrects weighted-column sizing:
  minimum usable widths survive narrow viewports, and excess width is shared across
  columns that can still shrink. Unweighted imported-cell padding is unchanged.

The exact original weighted-sizing algorithm also exists in upstream
`lukaskaibel/notebook` at `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`.
The new upstream request #426 for manual column resizing is a separate enhancement
and is not claimed as implemented here.

## Native validation

All times in this table are UTC, 14 December 2026.

| Exact source / phase | Actual result | Evidence |
| --- | --- | --- |
| 470e86b4, Print/Save attempt01 | Product compiled; test target failed because two existing fixtures wrote a private folder setter. No tests ran. | PrintSaveNative20261214/attempt01/evidence |
| 6c26432c, Print/Save attempt02 | Six real AppKit cases passed, zero failures/skips; finished 16:45:07. | PrintSaveNative20261214/attempt02/evidence |
| c90966b8, weighted table baseline01 | Three cases executed: two failed with nine assertions, one passed. Actual column widths included -68 at a 100pt viewport and 50 for skewed weights. Finished 16:50:22. | WeightedTables20261214/baseline01/evidence |
| 3b3b0fe0, integrated candidate01 | Thirteen real AppKit cases passed, zero failures/skips; finished 16:55:56. Print3 + Save3 + imported RichTable4 + weighted Table3. | WeightedTables20261214/candidate01/evidence |

Candidate native log SHA-256:
`2d142a8d4a182864e449b34545c4284f7abcbee143b7d3aa07c1c8c5b8f8da89`.

The candidate covers actual blocking and modal NSPrintOperation completion,
copy lifetime after the caller drops its session, private PDF output,
PDF/PNG decoding, refusal of retired and reentrant save/print requests,
preservation of existing destination bytes, imported padding and vertical alignment,
Hebrew caret hit testing, vertical table navigation, and weighted geometry.

The original SwiftPM command used the existing package and pinned dependencies,
`--force-resolved-versions --jobs 2`, with an isolated reusable scratch directory.
The 455 staged source inputs matched before and after execution. A separate
readback at 16:57:54 verified all source hashes again and found the owned process
group and source-specific compiler/test processes absent.

Host: restored Mac1, M4/32 GiB, Xcode 27.0/Swift 6.4. Original route_probe and
mac-storage plan were used; live pressure was normal and phase entry had
12,824,002,560 available RAM bytes and 874,910,179,328 free disk bytes.
The 4 GiB RAM / 4 GiB incremental-disk figures are forecasts, not measured peaks.
Retained build caches were not deleted or counted as freed space.

The initial candidate dispatch failed before spawning SSH because its source
payload exceeded the argument limit. The same source and test selection were
transported on standard input; no duplicate Swift job started. That pre-entry
failure is retained in candidate01/PREENTRY-FAILURE.json.

Swift 6.4's Xcode-backed SwiftPM test runner did not emit the requested xUnit file.
Qualifications use the raw per-case XCTest starts and passes plus native exit codes;
no XML was fabricated. No physical printer, interactive user print panel,
full-app UI, iOS simulator, signing, or TestFlight acceptance is inferred.

## Task and source recovery

TaskIndex-20261214.json records the complete one-page Notebook project listing:
52 direct tasks and 89 unique records after recursive child traversal, including
children outside the project. It classifies development, fixes, tests, dependencies,
handoffs and remaining acceptance. Completed historical records and progress logs
are not reopened as new development tasks.

PR17 was open/draft at source 063a1cff, targeting feat/hebrew-localization.
PreIntegrationHeads.json records the actual remote refs and untouched original
checkout before the development merge.

The merge route is one V5 PR into `feat/notebook-pro01-gilad-v3-20261213`.
PR17's base and release/signing/TestFlight ownership stay in their existing path.
Post-merge source verification and the focused native check are recorded separately.

Late V3 artifacts have also been recovered without launching duplicate native jobs:
Composer8 run 49184391696 succeeded at original source 3e87dfad, whereas UIKit
Context9 run 49186653773 executed nine cases and failed four assertions in its
single responder-fallback focus case. Their raw source-bound qualification and
compatibility review are separate from the thirteen passes above.

## Actual development merge and post-merge check

PR18 merged normally into the existing PR17 development branch as
`f79d7f139a61690107575481d248785506df3cf1`, preserving both original parents.
The merged tree equals reviewed head b201f9e4 and all 455 staged inputs match.
The same 13 native cases ran again after the merge and passed 13/13, 0 failures/skips,
ending 17:03:42 UTC. This is a post-merge repeat, not 13 additional unique cases.
Raw log SHA256 `c3f5c197120be63618db0fdbe1c109ffac69d3e816426c0900cb85e2b17098c2`.
Receipts: PostMerge20261214. Original V3 worktree remained clean at 063a1cff.
