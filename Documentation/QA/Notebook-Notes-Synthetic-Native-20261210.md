# Native Apple Notes synthetic acceptance — 10 December 2026

Status at 16:52:37 UTC: **the native Notes source fixtures are qualified in part; current Notebook import, original WebArchive export, Shortcuts create/append, and PDF attachment acceptance remain open.** This report records observed native behavior, including failed and misleading command results. It does not grant current-app, iOS notification, Live Activity, physical-device, or release acceptance.

## Source and ownership

The intended Notebook candidate is `f0b1de974750e5430bdfc747a3568e60aaba4f57`. It was inspected for the macOS direct AppIntent route, but its isolated QA application has not run this fixture yet. The separate fixture harness is in commits `115812b3ad86b2de2d29bbabce54ce7a96b6367d`, `886901609dcfcb5d09d72ded576d863bd852a59c`, and `1871ed8d8e49030a21060f691be532605fd0b2bf`. These commits change QA tooling, not the frozen product.

Execution used the existing authorized Mac1 Aqua session, m1 UID 501, and the real installed Notes application. The guarded route is `launchctl asuser 501 sudo -n -u m1 osascript`. Every Notes mutation has a durable intent before dispatch. A failed or uncertain mutation is never repeated automatically.

The new scope is `edd324e7-2d29-453a-8f02-740d0aff92e7`. The two new folders are:

- `Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7`, native folder ID ending `ICFolder/p41`.
- `Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7`, native folder ID ending `ICFolder/p42`; reserved for the separate Shortcuts create/append capability probe.

These IDs were returned by Notes itself. They are not fabricated Shortcuts FolderEntity identifiers. No unscoped Find Notes, existing S07 lease, existing application defaults, shipping Sync172/Resume4 modification, or shared external destination activation occurred.

## Observed results

| Gate | Actual result | Evidence |
| --- | --- | --- |
| Fresh folders and notes | Three distinct notes created in the exact new main folder; each synthetic creation marker occurs once in native readback. | [Source snapshot](Evidence/Notes-Native-Synthetic-20261210/SNAPSHOT-20261210T163417.json) |
| English rich source | Native body and window show a 2×2 table, two paragraphs in the first cell, bold, italic, underline, blue text, and a link. | [Table screenshot](Evidence/Notes-Native-Synthetic-20261210/native-table-window-4830.png), [native HTML](Evidence/Notes-Native-Synthetic-20261210/note-01-20261210T163417-body.html) |
| Hebrew source | Native window shows right-aligned Hebrew, bold Hebrew, and mixed English 123 text. This is a Notes observation, not Notebook RTL acceptance. | [Hebrew screenshot](Evidence/Notes-Native-Synthetic-20261210/native-hebrew-window-4834.png) |
| PNG byte preservation | A real native `save` of the existing PNG produced exactly the original 81 bytes. Both native-body data URLs also decode to those exact bytes. | [Native save receipt](Evidence/Notes-Native-Synthetic-20261210/PNG-DIRECT-SAVE-RESULT.json), [body comparison](Evidence/Notes-Native-Synthetic-20261210/PNG-BODY-BYTE-COMPARISON.json) |
| PNG insertion cardinality | Open. One attachment write intent was dispatched. Notes returns two attachment-list entries with the same native ID, and the source displays two image placements. These do not establish two distinct asset objects. | [Visual and identity observations](Evidence/Notes-Native-Synthetic-20261210/NATIVE-VISUAL-OBSERVATIONS.json) |
| PDF attachment | **Not proven.** The insertion command returned exit 0, but independent direct-ID readback later returned attachment count 0 and no PDF in the source body. No write retry was made. | [Command receipt](Evidence/Notes-Native-Synthetic-20261210/PDF-BARE-ATTACH-RESULT.json), [actual readback](Evidence/Notes-Native-Synthetic-20261210/PDF-DIRECT-READ-RESULT.json) |
| Original WebArchive | Pending real native Shortcuts export. The captured body HTML is not relabeled or reconstructed as an original WebArchive. | [Manifest](Evidence/Notes-Native-Synthetic-20261210/SOURCE-MANIFEST.json) |
| Shortcuts create and append | Pending the separately named scoped native probe, genuine folder selection, one-write intent, and independent marker readback. | Probe folder reserved; no execution receipt yet |
| Current-app three-batch import/ACK/replay | Not run. Requires the matching signed QA app, exact QA AppIntent target, fresh configuration/destination, and the scoped derivative. | Application dependency remains open |

The repeated title line in the native screenshots follows the supplied fixture title plus HTML heading. The recorded distinct note IDs are `p43`, `p45`, and `p46`; it is not evidence of duplicate note creation.

### Exact fixture identities

All three IDs have the genuine prefix `x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/`.

| Native ID suffix | Exact title |
| --- | --- |
| `ICNote/p43` | NBQ edd324e7 01 English table |
| `ICNote/p45` | NBQ edd324e7 02 עברית ותמונה |
| `ICNote/p46` | NBQ edd324e7 03 PDF |

PNG source and native-export SHA-256: `e3a5bdde9625acef6e340e9c288cd4c1d51717d1b14ada32dac765e092bb0f69` (81 bytes). The native attachment ID is `ICAttachment/p47`; both list entries returned that same ID. The tiny 3×2 fixture qualifies byte preservation, not large-image quality or memory behavior.

The original PDF file is 677 bytes, SHA-256 `6c8295e2c6b3d9b7aa0f10ce69d022f61917ca46387a6f03f7232c09f69f87ad`. It remains available as a controlled fixture. It is **not** present in the independently read native PDF note.

## Failure and recovery history

1. Initial English note creation did create `p43`, then its container-property read failed with native error -1728. The failed execution is retained. A separate read-only exact-folder/title/ID query confirmed one note and one marker. Only that confirmed result was recovered; the creation was not repeated.
2. Harness R2 changed the verification to exact folder membership plus native note ID. It preserved the first failed execution and created only the two remaining notes.
3. The single PNG attachment command ended with -1728 while dereferencing the returned attachment reference. The reference in that error ended `p51`; subsequent native enumeration consistently reported two entries of the existing `p47` identity. The write intent was never cleared or repeated. Native save later proved the original bytes; source placement cardinality remains explicitly qualified.
4. The separate PDF command completed at 16:37:35 UTC with exit 0. A subsequent read-only attempt timed out at the initial exact account lookup, before attachment export. Direct-ID read at 16:44:25 UTC succeeded and found **zero** attachments. Command exit 0 is therefore retained as an execution fact, not an attachment-capability success.
5. A real native save of the existing PNG at 16:45:13 UTC succeeded, and exact window-only captures at 16:46:32 and 16:47:16 UTC show the synthetic table and Hebrew source. No personal Notes content was captured.

Raw failed executions and original harness copies remain in the frozen evidence bundle. No Notes deletion, attachment replacement, old S07 replay, or original ledger reset was used as recovery.

## Matching-app contract still required

The intended QA bundle is `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`. Its defaults domain must first be verified absent; an existing domain must not be cleared. The agreed fresh configuration is the original `AppleNotesSync.configuration.v1` NSData JSON with string identifier `edd324e7-2d29-453a-8f02-740d0aff92e7`, empty destination/source names, and `automatically: false`. The original preference keys are `AppleNotesSync.batchSize.v2` as integer 1 and `AppleNotesSync.direction.v2` as string `importOnly`.

The separate UUID library, app evidence, and debug command paths are owned by the native QA lane. Notes fixture files and Notes evidence are owned by this lane. The imported destination must be created by the normal current service. No hand-built ACK, source payload, fake key window, shared provider, ambiguous production URL scheme, or old QA0606 binary can substitute for current-app execution.

Source inspection confirms the original `AppleNotesSyncIntent` manual import/batch operations compile for macOS. The iTorah notification HostBindings and notification intent are explicitly iOS-only; their missing Mac actions do not authorize rewriting the original SDK or claiming notification execution on Mac.

## Evidence preservation

Frozen v1 recorded 65 files before the later independent PDF and PNG readbacks. Its SHA-256 is `64a23b53ecb1b523c1a035a87764251a72179598e5412f0dfaac6a7ac8930e24`.

Frozen v2 records 81 payload files, including all failure receipts, original and revised harnesses, actual native HTML/plaintext, the native saved PNG, and the two synthetic-window screenshots. The v2 bundle is 161,432 bytes, SHA-256 `20a41280e0653f88c8d9acc7c19def92536da60b5beffa3764a7bced08d47c8c`. Its manifest SHA-256 is `54ac7037981815422f8980f5db1afd7624da6e085440c35648dc607ae7f05923`.

A fresh GCP restore at 16:52:37 UTC verified every payload's byte length, SHA-256, and mode. [Restore receipt](Evidence/Notes-Native-Synthetic-20261210/native-preapp-v02-RESTORE.json).

The complete verified GCP copy is:

`/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/native-preapp-v02.tar.gz`

The corresponding immutable Mac bundle is below the owned fixture root in `notes-evidence/frozen/native-preapp-v02.tar.gz`. Remote encrypted archive upload remains pending the existing platform rate limit. A temporary download link also returned HTTP 403; permitted structured Sentinel reads completed the exact verified transfer instead. This report does not claim remote archive success.

The latest filesystem-only read at 16:49:09 UTC recorded 7,902,343,168 free bytes and 246,571 bytes in the then-current entire Notes scope. Earlier low-space reports and the account timeout are recorded separately; no causal relationship is asserted.

## Later native checkpoint

The [native inventory and QA routing follow-up](Notebook-Notes-Native-Routing-20261210.md) records the actual 17:48 inventory pass, isolated current-app launch/closure, and the native imported action-identifier rewrite caught before execution. It preserves the earlier outcomes and keeps full import/ACK/replay open.
