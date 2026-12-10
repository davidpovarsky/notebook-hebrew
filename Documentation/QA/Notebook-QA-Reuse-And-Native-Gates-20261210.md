# Notebook QA evidence reuse and open native gates — 10 December 2026

## Decision and exact sources

The original **10,000-note / 100-ACK** writer and independent readback are recovered. The original **90,048-operation** parser archive was restored once and all **54 payloads** were verified. Neither test campaign was rerun.

Product baseline: `8cd13b0615b518b6c94afe83f7ff478a07c76187`.
Reviewed current candidate: `1436d4df20bc907c3d87b8435668caf8f374565f`.
Historical recovery: `f206f7a9747022e76d00fe34d374fc3ef12efb11`.
This is an evidence-recovery lane, not a current whole-application or distribution acceptance.

Machine evidence is in [Notebook-Evidence-Reuse-20261210](Notebook-Evidence-Reuse-20261210).
The original report and eight raw evidence files were restored byte-for-byte from
`308c9a11c1bc6bcebc2b0538d8f0af393bb10091`; no historical product branch was merged:
[storage performance acceptance](Notes-Sync-Store-Performance-20261201-Acceptance.md).

## The 10,000-note cohorts remain distinct

| Cohort | Original result | Reuse boundary |
|---|---|---|
| Original 1.5.0 writer | Watchdog TIMEOUT at 900 seconds; descendant later completed 10,000 / 100 | The later verifier passed separately. Its 4.265 seconds / 282,132,480-byte maximum RSS are verifier measurements. The writer remains TIMEOUT. |
| Source `1e6abbfbd22de34eef7d9ee634ec7a50000662ba` | Writer TIMEOUT at 1,200.117 seconds, 8,100 notes / 81 receipts | A verified copy continued with 1,900 new notes / 19 receipts to 10,000 / 100. The 243.43-second / 135,086,080-byte result is continuation, not a fresh writer. |
| Source `ba65eb1d51d69a41a84e3a262834998d47ec7b8b` | Fresh writer PASS, 10,000 actual synthetic Markdown files, 100 batches, replay preserved | 506.531305 seconds observer wall time; 505.551406 seconds internal measurement; maximum RSS 237,551,616 bytes. Preserve the original environment and input scope. |
| Independent PRO-01 readback, diagnostic `6b9af1f3ffb199b4f4bd55e76a80cfdeb9a974a2` | PASS once, 1.942012 seconds | Verified every file/source/import hash, all identities, 100 receipts and snapshot hashes, no claim/deferred/pending journal, compacted v1 state, unchanged state/ledger. It was not rerun here. |

The fresh writer package tree is `1a4ea87772dc71fa5c3ddf953776746b41e95d9d`,
Xcode 27.0 / 27A266a, Swift 6.4, arm64 macOS 27. Original Mac metadata and raw
log were read from `/Users/m1/builds/notebook-store-performance-ba65eb1`.
The raw 2,513-byte writer log matches SHA-256
`7719f0854081630f4b7b8ba6a34168d44807734d53dd21650409df92ebbaa067`.
The independent readback receipt matches
`066790f447f44fec64791ec2f7bd2adf23eef5242542d524e85a27a3f6cda694`.
These bytes are also in the original published 308c9a11 evidence folder.
The older Asana-local evidence commit `850873083272853b98808ac152e202e8e951ef6d`
was not resolvable through GitHub; the published 308c9a11 tree is the recovered source of the same evidence.

### Why the storage result is retained

All six original SDK source files, its package manifest and large-inventory test
on the retained Mac match the original Git blobs. The contiguous 26,271-byte
`NotesSyncEngine.swift` region from `private struct Journal` through
`canonicalCreationDate`, including locking, load/store, entry-window compaction,
file journal, durable writes, recovery and apply, is byte-identical at ba65,
product 8cd and candidate 1436:
SHA-256 `780c056e957126221d7c1853399ff036cd9c3b5705083adc25943296143cd4de`.
The durable storage helper and large-inventory test are also exact unchanged blobs.

Whole-package equality is **not** claimed. Later outbox fields/methods, capture-format
binding, rich batch limits, start/obsolete-trigger handling and fenced pause/progress
changed. The existing test uses legacy Markdown with no rich capture format and
an identity normalizer. Its timing does not measure rich WebArchive processing,
new Live Activity controls, actual Apple Notes export, shared external destinations,
the current host graph or physical-device operation. Those changes receive their
own focused and system acceptance. The original result is evidence to retain,
not a new benchmark attributed to today's candidate.

## The 90,048-operation archive

The immutable encrypted object is:

`dev_archive_crypt:evidence/Notebook/conv-5ee2d430ae46417b9e9d341cd2f1bd15/parser-308c9a11-r1/notebook-parser-308c9a11-r1-evidence.tar.gz`

It is 1,770,405 bytes with SHA-256
`f4f309a1222f2958b790d6123162ae010bb093909ac5afacb098f7ba50b8c036`.
A fresh restore at 15:04 UTC on 10 December used the existing archive helper and
normal Mac user. All 55 regular members, including 54 indexed payloads, matched
their recorded bytes, SHA-256 and POSIX mode. Nothing was compiled, launched or
re-executed. The new readback receipt is
[parser-reuse.json](Notebook-Evidence-Reuse-20261210/parser-reuse.json),
SHA-256 `b546f736ad83c2b968a60814df0201376abc820b0c4d25797876223cc55c4e81`.

| Original terminal phase | Operations | Resource-byte checks | Correct expected refusals |
|---|---:|---:|---:|
| Archive, 2 workers | 5,000 | 14,000 | 1,500 |
| Archive, 3 workers | 5,000 | 14,000 | 1,500 |
| Archive, 4 workers | 5,000 | 14,000 | 1,500 |
| Large archive, 4 workers | 48 | 36 | 12 |
| Timestamp cache, 4 workers | 75,000 | 0 | 0 |
| **Total** | **90,048** | **42,036** | **4,512** |

The timestamp phase consists of 65,000 unique inputs followed by 10,000 revisits.
Large archives use synthetic PDF-signature payloads at 1 MiB, 8 MiB, 16 MiB and
16 MiB + 1. This verifies resource extraction/refusal, not a PDF renderer.

The archive's original `NotesSyncWebArchive.swift` blob
`fefbd2095053cf7b0a48196bea11cd867fc7a30c` and
`NotesSyncTimestamp.swift` blob
`33c46550bc9b0de8af45cda69d87cde70011af58` match product 8cd, recovery f206 and
candidate 1436. The candidate rich parser is a different file,
`Sources/NotesRichImport/NotesRichArchive.swift`, so this receipt does not
qualify its new table/list handling.

The original executable is Linux Swift 6.4.3, language mode 5, SHA-256
`0c562f1b46f95df15e32dea5afe1be1df3d369cb24afb67c13916eaba23df270`.
Workers are concurrent tasks, not real application windows. The full Darwin /
CryptoKit Notes engine was outside this portable lane.

## Later component-duration and PDF evidence

[QL-04 story 1221150237950467](https://app.asana.com/0/0/1221095794107967)
records accepted 24-hour component evidence at original 308c9a11: 1,441 cycles,
138,336 timestamp checks, 69,163 PDF cases and 17,292 archive checks, including
source reconciliation at 2, 8 and 24 hours. Work-cycle p95 was 68.04 ms.
The exact recorded receipt is
`/mnt/development/projects/itorah-quality-lab-runs/conv-0d48488488a7441f8294a511fec3448d/checkpoints/reconciler-r1/outputs/accepted-notebook.json`,
SHA-256 `f7f0c8ae0e53a1957eea6ba3f7587f63e8aa728a71d1f9a731c230848e2a542a`.

The same parent, story 1221115298494696, records native PDF/Pencil data readback
of 64 documents, 160 pages, 319 strokes and 7,975 points. Four initial unbundled
CLI reader crashes remain preserved failures; the same executable in an identified
test app bundle passed against unchanged PDFs. Recorded receipt:
`/Users/m1/itorah-quality-lab/reports/conv-0d48488488a7441f8294a511fec3448d/notebook-pdf-ink-r3/verified.json`,
SHA-256 `baa310fbc2a69abd696fe42413e1399e56a5ccda3b01ec6c39cc6cbaea9c56dc`.

Both exact paths are currently absent. One bounded read of the corresponding
archive metadata prefix timed out; there was no retry or second transfer.
Their original owner acceptance is retained, while fresh raw restoration remains
open. Do not rerun accepted unchanged component work because the child task
description is older. These records do not establish three independent full-app
soaks, real Pencil gestures, UI windows or current app acceptance.

## Native and physical gates that remain actionable

| Gate | Evidence retained | Required current acceptance |
|---|---|---|
| File-provider regression | Source `54516abc460df9fd648e22d966d6072d1accdd30`; exact original selected-Markdown test restored; source review accepted | Four focused LocationTests in current native package, then real supported file/multiple selection and original-bookmark relaunch. |
| Nextcloud cancellation | Original `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1`, 2 native controls; unchanged 19 engine/WebDAV controls retained | Real authorized account/provider: open/save, multiple files, folder grants, unavailable provider, reconnect, explicit pause/resume and crash recovery. |
| Apple Notes and Shortcuts | Historic Mac text/PNG/PDF/create/append cohorts, later two-note direct handoff and identical replay, current 172-action signed workflow | Exact current full app plus shipping graph on actual Notes/Shortcuts, synthetic fixtures only; verify export bytes, original WebArchive, durable ACK, visible/openable notes and next batch. |
| Rich content | Original parser scope above; new rich parser has separate acceptance | Tables, lists, styles, links, images, PDFs/attachments, HE/EN and mixed direction, complete resources and unchanged original archive. |
| Live Activity | Prior actual Activity at 100/201 and source-focused publication controls | Real ACK-based progress; Continue, Pause, Cancel, stale-control rejection, relaunch/recovery, all displayed states and applicable physical surfaces. |
| Real parallel use | Portable 2/3/4 workers are not app windows | Current real 2/3/4 windows/processes, simultaneous save/reopen/conflict and applicable shared-provider lifetime. |
| Duration | Original component 2/8/24-hour checkpoint acceptance | Current full-app 2h/8h/24h terminal receipts under original specification, only after the current application is ready and resources are assigned. |
| Visual/performance | Historical source-specific screenshots, native tests and timings | HE/EN, RTL/LTR, light/dark, iPhone/iPad/Mac, multiwindow/Split View, large PDFs/attachments, offline/reconnect, memory/latency on exact current app. |
| Physical S11 | User-reported 0606 connection PASS; earlier first-100 ACK observed; actual export/continuation failures remain recorded | Exact delivered build, current signed shortcut/catalog, content and multi-batch flow, lock/background, real Continue/Pause/Cancel/recovery, permitted create/append and no duplicate writes. |

The physical history is mixed and must not be flattened into either a blanket pass
or “nothing was ever tested.” Story 1221147019556972 observed 100/338 committed
but continuation and visibility failed. Story 1221201614725809 accepted the 0606
connection from the user's report, while rich export still failed. The 0701
stale-trigger failure led to the separately tested 0702 repair; no physical 0702
content PASS is recorded.

The latest **recorded** delivery is 1.5.2 / 2026120702, signed source
`40dd34903ed4021a661a54eb41ef8564e96d286d`, ASC
`774ac6cb-438f-4932-b331-c7320f935ccb`, COMPLETE / VALID / IN_BETA_TESTING in
the existing internal group “בדיקה”. This lane did not make a fresh ASC query.
The existing [26-case physical guide](Physical-iPad-Acceptance-1.5.2.md) is a
historical checklist whose old delivery/shortcut header must be replaced by a
real release receipt before the next physical run. Preserve the current ledger,
installed data and actual destination; a new-user test uses the automatic destination.
Do not require reinstallation of the unchanged 172-action shortcut solely for 0702.

## Evidence collection for the next current app run

Record exact app build/source, OS/device, shortcut signed hash/action count,
catalog minimum build and one authorized execution owner. Use an isolated synthetic
Notes corpus (text, mixed direction, table/list/style, PNG, PDF, attachment-only and
large attachment cases) and a uniquely owned destination. Capture counts and hashes,
not personal note bodies. After every ACK, compare the committed cursor and receipt
with actual visible/openable files. Retain pre/post ledger and original archive
hashes. Do not infer completion from a notification, a staged file count, a connected
label or successful compilation.

Interrupt at known pre-commit and post-commit/pre-ACK boundaries, preserve the
interrupted claim until the owned work has actually ended, then use explicit
fenced recovery. Verify replay preserves receipt and content bytes, local edits
survive, outbound operation markers occur once and unknown outcomes are not
acknowledged. Pause/cancel must keep active ownership until drain; resumed work
must advance from durable state. Repeat the applicable cases with offline/reconnect,
background/lock, duplicate triggers and permission loss. Keep unsupported Apple
Notes operations visibly unsupported.

All six QL-04 child descriptions and their comment/subtask collections, plus S09,
S11 and Nextcloud, were read with the supported 50-comment limit. Counts and exact
story IDs are in the machine index. The six child records have no returned comments;
the parent has later receipts. No task was closed or reassigned by this lane.
