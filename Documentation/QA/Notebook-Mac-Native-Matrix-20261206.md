# Native Mac regression investigation — 2026-12-06

## Scope and disposition

After the owner reported that the signed direct-repeat candidate also failed on physical iPad, no further shortcut was released. Stable source/catalog remains 57226105505788821b04e4a1aca15ae6d7c5df88, product source 997af1f0590eb7270d240acdee2674bf586817f5, TestFlight 2026120606. Physical connection was previously reported working; physical data-path acceptance is still open. The actual error from the most recent physical attempt was not supplied, so its cause is not inferred.

All native Mac probes were restricted to existing synthetic QA fixtures. No personal note content or production sync state was reset. Current Mac 1 installed QA app is an older build 2026120102; we did not claim a full native integration run of 0606.

## Observed results

| Gate | Result | Evidence |
|---|---|---|
| Historical native single-image WebArchive count control | PASS | Fresh Mac 1 command in GUI domain: exit 0, 4.5 seconds, archive count 1, images 1 |
| NotebookKit current-source host suite | PASS | 44 tests, zero failures, exit 0 |
| NotesSyncKit current-source suite | PASS within selected scope | 40 discovered, 38 passed, 2 optional stress verification tests skipped; zero failures; exit 0 |
| NotesRichImport current-source suite | PASS | 5 passed; exit 0 |
| 1000 synthetic note writes/10 durable batches | PASS | Exact SDK test, 14.454 seconds |
| 10000 metadata entries bounded selection | PASS | Exact SDK test, 3.076 seconds |
| Native direct-repeat QA 49-action workflow | PARTIAL | Actual Shortcuts runner (PID 11008) started 18:52:58.985 Mac clock. Native dictionary writes executed twice; gettypeaction returned 1 item twice, setitemname returned 1 item twice; final getvariable returned 2 items and workflow finished 18:53:01.417. CLI did not return bytes or exit before 45 seconds and was terminated by timeout. No actual archive bytes verified. |
| Four independent stage probes | BLOCKED before execution | Cherri compiled, signed and opened; Add Shortcut dialogs remained open. Auto-import harness did not obtain accessibility access, and repeated SentinelX exec/script spawn failed with Errno 35. Existing pinned SSH route works for CLI but reports AXIsProcessTrusted false. No bypass or permission changes. |
| Current complete Apple Notes -> save/read -> Notebook AppIntent -> durable ACK -> next batch | NOT VERIFIED | No exact current native app/shortcut file-transfer proof; do not promote candidate |
| Native PDF/table/attachment types, background/locked iPad, live activity, all physical 339 notes and bidirectional E2E | NOT VERIFIED | Host synthetic tests are not substitutes |

The 87 passed automated tests include lossless PDF capture, replay, missing/corrupt ledger, retry, local/remote conflicts, attachment revisions, duplicate titles and identity, cancellation, bounded trigger attempts, rich import and tables. The two opt-in tests skipped are 10,000 physical synthetic file writes and verification of a retained old stress fixture. No duplicate test claim.

## Exact diagnostics

Candidate source 579c4a197eab6b0e1754a25b6a23a5dee2c9a37a, signed candidate a21642e574b7c1ffcb55bfd6a1b97db2b8732423. Compiler Cherri 174bddee87313445c3ce16e2e27af696bbe118f5. Four stage probes committed in 74cb4e82360189241d20a7c0596d137ffa166bff; signed probe receipts and artifacts in d3161ac8e22817e3da5970b215f3c82e98e00e9e. These are QA diagnostics, not new delivery candidates.

Mac 1 had intermittent agent process-spawn failures, including hreq_b2a36557045a489a and hreq_e28238fa1e2549da. Mac 2 had 1.3 GiB free at initial preflight and no active GUI domain at later preflight; not a substitute for native Mac Notes execution. No other project processes or data were stopped.

Evidence ZIP: Mac 1 ~/builds/notebook-connection-icloud-20261206/direct-export-native-preflight/native-matrix-20261206/Notebook-Mac-20261206-native-matrix-evidence.zip, 7989 bytes, SHA256 541945becacef7f27f6e5df1206cbb7d29f25bc7b171fde6d68b973d77a1d5fe. Contains exact host and SDK logs, native action receipt, import attempt results, and CLI result. Private encrypted archive upload attempted and failed with Google Drive rateLimitExceeded (exit 2); local evidence retained.

## Mandatory next acceptance gate

Restore authorized GUI availability without changing TCC or interrupting other projects. Use the existing signed stage probes to distinguish selection, map, direct entity conversion, indexed conversion. Then use one synthetic-only native workflow with the exact production save/read stage, independently validate actual WebArchive plist and attachment hashes, use a team-signed current-source QA Notebook app with a separate test destination, and assert durable commit/ACK/readback, replay, update, recovery and outbound guard. Do not send another installable candidate until the end-to-end Mac gate is demonstrated. Do not infer iPad physical acceptance from Mac.
