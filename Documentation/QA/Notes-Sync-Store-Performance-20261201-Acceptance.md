# NotesSyncKit storage performance acceptance — 1 December 2026

Owner: PRO-01 native acceptance. Conversation: `conv-3b3f1c5888e048daa80dd707b6a202fc`.

## Result

**PASSED in the recorded native SDK scope.** The already-running synthetic writer finished on 1 December 2026 at 13:35:23 UTC (15:35:23 Israel). PRO-01 reused that run and executed the independent Python readback once at 14:16:37–14:16:39 UTC. The writer was not repeated.

- Runtime source: `ba65eb1d51d69a41a84e3a262834998d47ec7b8b`.
- Diagnostic source: `6b9af1f3ffb199b4f4bd55e76a80cfdeb9a974a2`.
- NotesSyncKit Git tree: `1a4ea87772dc71fa5c3ddf953776746b41e95d9d`.
- Mac: Xcode 27.0 (27A266a), Apple Swift 6.4, arm64 macOS 27.
- Exact fixture: `/Users/m1/builds/notebook-store-performance-ba65eb1/writer-fixture/notes-sdk-large-7937FC9A-274E-4D09-818C-478CB5E21222`.

## Writer evidence reused

The original XCTest completed 10,000 actual synthetic note writes in 100 batches, with exit code 0 and zero XCTest failures. Observer elapsed time was **506.531305 seconds**. The test's internal elapsed time was 505.551406 seconds; these are different measurement scopes. The real `time -l` maximum resident set size was **237,551,616 bytes**. The observer's maximum sampled entry-window plus pending journal size was **37,329 bytes**, sampled every second; this is not an unsampled upper bound. Batch median was 4.763470 seconds and maximum was 10.994486 seconds.

Final inventory: 10,000 Markdown files. The acknowledged Shortcut checkpoint was 239 bytes, state was 3,755,069 bytes and session ledger was 4,105,135 bytes. Receipt replay was byte-stable in the original XCTest.

The historical 900-second timeout, 1,200.117-second timeout at 8,100/81 and the successful 1,900-note old-source continuation remain historical evidence. This run neither deletes nor changes those observations; elapsed times from different source/environment conditions are not a controlled benchmark ratio.

## Independent readback performed once

The Mac verifier was byte-identical to the diagnostic commit: SHA-256 `0ce962d2e1d47db134eac69a331c636335c6d67d9aa928b942b8d503167fa8b7`.

Command:

```sh
python3 /Users/m1/builds/notebook-store-performance-ba65eb1/NotebookStorePerformanceVerify.py /Users/m1/builds/notebook-store-performance-ba65eb1/writer-fixture/notes-sdk-large-7937FC9A-274E-4D09-818C-478CB5E21222
```

It returned exit 0 in 1.942012 seconds and independently checked:

- Exactly 10,000 manifest identities, persisted entries, committed identities and physical Markdown files.
- Every file's expected bytes and imported SHA-256, plus every source-note canonical hash.
- Exactly 100 durable receipts and snapshot hashes, complete coverage with no missing or duplicate identity, cursor sequence 100 through 10,000.
- Matching receipt, batch, checkpoint, run, manifest revision and session identities.
- Completed session without a claim or deferred work.
- Compacted version-1 state without an entry journal ID, entry-window file or pending journal.
- Identical state and session-ledger hashes before and after verification.

Readback result SHA-256: `066790f447f44fec64791ec2f7bd2adf23eef5242542d524e85a27a3f6cda694`.
Writer log SHA-256: `7719f0854081630f4b7b8ba6a34168d44807734d53dd21650409df92ebbaa067`.
State SHA-256: `02a9bb40fd6dce5c5c73ed35410b2437ed584e645e63e43f8aa64d88ed56367b`.
Session ledger SHA-256: `3b9d22af288d899a815e4828c7ed89a412fbd06a0920a87b285c83e52d1e1bfd`.

The first dispatch produced no receipt or output and was checked with a separate read-only inspection before retrying. The exclusive run receipt then recorded the sole executed readback. No second writer or readback was dispatched after the pass.

## Evidence and integration boundary

Raw receipts and logs are retained in [Notes-Sync-Store-Performance-20261201-Evidence](Notes-Sync-Store-Performance-20261201-Evidence). SHA-256 manifest accompanies those bytes. The 26 earlier focused durability/cancellation/entry-window cases and old-writer interoperability are reused from the unchanged package tree, as recorded in the Codex handoff; they were not repeated.

This accepts the exact SDK storage performance and independent durability readback gate. The final Notebook host integration, shared documents integration, full mounted-app acceptance and physical iPad gates remain separate. PRO-03 owns final merge and TestFlight delivery. No version assignment, archive, upload or production merge was performed by this lane.
