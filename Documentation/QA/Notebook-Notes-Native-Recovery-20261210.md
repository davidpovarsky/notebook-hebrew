# Apple Notes native recovery and remaining gates — 10 December 2026

## Scope and live actions

This checkpoint recovers the original native evidence and scoped tools for the current PRO-02 conversation `conv-d2f85ca0a5224cbe89f6598b3ced21cc`. It does not replace historical evidence or claim a new end-to-end pass. The inspection used existing file APIs on the verified Mac2 host `b9c3396a-d75c-4700-870e-9cb7387c97ae`. No simulator command, GUI action, Notes producer, Shortcut, permission change or note-content read was dispatched.

The independently corrected WebArchive parser is source `e36ad0599d5a82e9190416a08109fa82a71731fb`; its baseline/candidate native proof and verified archive are in [the table correction report](Notebook-Rich-Tables-20261210.md). The native acceptance below remains bound to its original source.

## Current task comments recovered

Asana's `get_task` returned actual comments with `comment_limit: 50`; the earlier request at 100 omitted them. All six assigned tasks were reread, including comments and subtasks. They returned 14 comments in total and empty subtask arrays.

| Task | Comments | Material remaining boundary |
| --- | ---: | --- |
| 1220973251738915 — Apple Notes | 1 | The implemented outbound pipeline is create/append text. New native PNG/PDF creation and byte-identical WebArchive readback must be proven before extending the original outbox to assets. Full body replacement and deletion are not verified capabilities. |
| 1221060790677031 — NotesSyncKit | 7 | Preserve genuine `originalSourceID`, original scope, exact UTF-8 and legacy v1 identity/hash. The recovered native49 cohort does not activate a shared native destination. |
| 1220975988549833 — S03 | 1 | Existing 10,000-note / 100-ACK writer and independent readback are accepted at their original source; do not repeat that workload merely for recovery. |
| 1220992686258883 — S04 | 0 | Existing description remains authoritative; no newly hidden comment was found. |
| 1220975988539945 — S07 | 1 | Retain the unresolved lease and original isolated fixture. Supplemental append-content refresh and legacy same-timestamp ambiguity remain open. |
| 1221156165948819 — S12 | 4 | Historical WebArchive native/component and release milestones retain their attribution. Physical visual fidelity, additional assets and the full real-Notes workload remain separate gates. |

Important source comments: Apple Notes `1221069829076466`; S03 `1221057727733553`; S07 `1221071473473366`; external recovery `1221305410073348`. No task was marked completed.

## Mac2 simulator ownership recovered from original commands and terminal logs

All paths in this table are relative to `/Users/m1/builds/notebook-connection-icloud-20261206/`. Each UUID was read from its original `.udid` file and independently found in the matching xcodebuild command. The original run terminal outcome was read from the raw log and exit file.

| Device | Exact original use | Terminal evidence |
| --- | --- | --- |
| `0E652702-A467-4C4C-AA2C-D01A9550821F` | `native-v3-ipad-0606.udid`; `testVersionFencedNativeReceiverOnIPad` | `native-v3-ipad-0606-r3.log`: one passed, zero failed, TEST SUCCEEDED; exit 0 at 2026-12-06 16:13:56 UTC |
| `0ED088C1-9D5C-48EF-A924-790EB79BF9ED` | `native-ipad-primitive-0604.udid`; later `testOldShortcutCannotAcknowledgeV3` | `native-v3-old-shortcut-negative-0606-r2.log`: one passed, zero failed, TEST SUCCEEDED; exit 0 at 2026-12-06 16:25:42 UTC |
| `768D0450-3BAF-45A3-8B4F-4195CEB7047F` | `native.udid`; created by `native.sh`; `testAutomaticShortcutConnectionPermissionAndRecovery` | `native.log`: one failed, TEST FAILED; exit 65 at 2026-12-05 23:32:19 UTC |

The current device plists retain state 3 and the corresponding Notebook QA names. That is not proof of current exclusive ownership or inactivity. The original runs are demonstrably finished; subsequent foreign reuse has not been excluded by this file-only inspection. The release coordinator must obtain the current resource-owner check before any normal shutdown of those exact devices. No device was shut down in this lane.

Retention receipts for the successful 0604 and 0606 cohorts show verified encrypted offload with originals retained. The separate stale-shortcut negative cohort's original archive attempt failed with a shared Drive query-quota error. Its local evidence remains present; this checkpoint does not relabel that upload as successful.

[Ownership observations](Evidence/Notes-Native-Recovery-20261210/simulator-ownership.json) retain the exact plist, UUID, terminal and archive readings.

## Existing real Notes and Shortcuts evidence on Mac2

The existing isolated application remains at:

`/Users/m1/builds/notebook-connection-icloud-20261206/mac2-native-isolated-qa-0606/Notebook Native QA 0606.app`

Its current Info.plist identifies `com.davidpovarsky.NotebookHebrew.NativeQA0606`, version 1.5.2/build 2026120606. The historical native receipts bind it to source `997af1f0590eb7270d240acdee2674bf586817f5`. This is not the new release candidate.

The original two synthetic fixture names are `Notebook Local QA 01 — English` and `Notebook Local QA 08 — PNG image`, in `Notebook Local QA 20261130`. The 7 December handoff additionally reports an updated English fixture and a third Hebrew/table fixture. Their current contents/counts were not inspected here.

The original `Notebook QA 1206 direct commit` workflow had 74 actions. Its signed artifact is bound by receipt to SHA-256 `ca3dc8b14ce66c58054d1efde789b323315bb9467bcf3c455a50538ceea4cd2d`. The native first import produced two Markdown files, two byte-preserved WebArchives and one exact 116-byte PNG. A later original replay receipt establishes a completed ledger, committed count 2, one receipt and unchanged original file hashes. It does not establish multiple one-note batches.

The retained native application launch plist opens this isolated app with import-only direction and batch size 1. The later replay launch relies on persisted configuration. Neither should be blindly replayed against an unknown current state.

### Original tools and derivative limitations

The same native evidence directory contains:

- `ax.py`: normal macOS AX trust query and bounded application-window attribute inspection.
- `qa-ax-small.py`: bounded accessibility traversal, allowlisted matching labels, AXTextArea exclusion and an exact-one-element guard before an action.
- `launch-qa.plist` and `launch-qa-replay.plist`: original GUI launch recipes, retained as evidence.
- `native-direct-commit-receipt.json`, `native-replay-1207-receipt.json`, `replay-session-proof.json` and `replay-native-lifecycle.log`: actual native evidence.

The signed `Notebook QA 1207 full manual` has 132 actions and SHA-256 `8f90a6ede4a8ba9b1517b624aa6388b045b78217b74ae48127321a5492abf3e7`. It removes the iOS notification branches from the then-current 172-action graph. The handoff records it reaching prepareSync but waiting for the ordinary permission prompt. The three-fixture/full-manual run remains `PENDING_PREPARE_PERMISSION`.

That 132-action generator does **not** narrow Find Notes. It must not be dispatched against Mac1's personal Notes library. Separate QA destination storage is not source isolation.

A safer existing derivative is generated by `Tools/Shortcuts/cherri-webarchive-direct-repeat-20261206/generate_native_scoped_commit_qa.py`. It restricts the native Find Notes query to the two exact synthetic names, requires a count of two before preparation, then verifies expected folder and names again. Its signed 80-action artifact is SHA-256 `f8457b15bcddd8144de2ab39bc8b0699616a6ba372c590f809cea4b88a2a0ffb`. Its own signing receipt has `nativeImportVerified: false` and `nativeExecutionVerified: false`; it is a candidate tool, not an accepted native test.

The current Shortcuts owner must qualify any new scoped derivative against the approved compiler and original SDK. The production 172-action Shortcut and catalog are not changed by this recovery.

## Separate legacy S07 fixture — preserve its unresolved state

The exact historical continuation instructions were recovered from [PRO-01's source-bound acceptance report](https://github.com/davidpovarsky/notebook-hebrew/blob/308c9a11c1bc6bcebc2b0538d8f0af393bb10091/Documentation/QA/PRO-01-Native-Acceptance-20261201.md). This is the separate Mac1 five-note fixture, not Mac2 NativeQA0606.

The prior owner restored the original import-only QA configuration and original application. Do not run the five-note scoped Shortcut against that restored destination.

The retained isolated fresh destination is `F97C6F1C-1BC2-432F-9A7D-9E5FFFBEE7CE`, `/Users/m1/Downloads/Notebook SDK 1e6 Fresh Acceptance 20261201`. Session `96ABFE73-54BD-427B-BC32-FCC1F096C0AA` remains waitingNext at 3/5 in the original receipt. Operation `17F90528-7D64-4CA2-B9A8-C0B7DCC85589` and its uncertain lease must not be released, reset or ACKed. The separate acknowledged append `91851ECF-6B9A-4327-B0ED-4A66F49BBE2E` still requires refreshed native body and persisted Markdown comparison.

The existing scoped workflow is `Notebook S07 Marker Replay Scope QA 1e6`, UUID `B50EB809-BC8E-4BE1-8D1D-751962C9DC96`, SHA-256 `e1dc7ac0b79234d591148173b1c6e7d26a90e944363e4f229559485dfab456e0`. Both Find Notes actions must retain the exact five synthetic filters. A new destination alone cannot make an unfiltered query safe.

Before continuation, the assigned owner must preserve the current exact configuration privately, verify the candidate/fixture identities, establish a responsive normal GUI helper, and use the original guarded setup/restoration helpers. The old fixture has no controlled equal-creation-timestamp pair; that separate test must not be claimed from the existing pair. No legacy fixture configuration or lease was modified here.

## Next native acceptance, after resource allocation

1. Verify a responsive, exclusively allocated GUI session and the actual selected app source/bundle. Existing 0606 receipts may diagnose the environment but cannot qualify the new candidate.
2. Inspect only the synthetic folder's metadata, exact fixture names and count. Preserve all existing destination/ledger/outbox bytes. Stop if the source scope differs from the allowlist.
3. Use the Shortcuts owner's qualified scoped full graph. Import the selected three fixtures with batch size 1; record real reserve/commit/ACK transitions, resulting three durable receipts, exact logical IDs and source/resource hashes. Do not infer progress from notification delivery.
4. Replay the completed operation and verify no extra files, duplicate IDs, changed source archives or unexpected receipts. For any failure, retain the original run outcome and pending state.
5. Exercise the separately assigned pause/resume/cancellation and crash/restart boundaries only on this isolated candidate and fixture. Never retire an ambiguous original operation automatically.
6. Keep outbound asset capability as a distinct native probe: one new synthetic note with one original PNG or PDF, native WebArchive readback and byte/digest comparison before extending the original outbox. Current create/append text support does not establish asset support.
7. Preserve precise raw receipts, restore any changed synthetic settings through guarded original controls, and keep physical iPad/background/locked/rendering gates open unless actually executed.

Reporter: `agent-261ddd33961247bc8daf0b61a20022b2`.
