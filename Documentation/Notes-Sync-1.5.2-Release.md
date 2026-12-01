# Notebook 1.5.2 — Notes sync candidate and acceptance record

## Current status

**1.5.2 / 2026120102 is a validation candidate.** The c562 app and the scoped
134-action workflow have passed actual PDF import/open, PNG update, UI-enqueued
append and a replay that preserved the complete durable session byte for byte.
A delayed external-checkpoint-file loss remains a separate failure. A new
127-action candidate reads the existing durable SDK checkpoint; its matching
native app/Shortcut acceptance and TestFlight delivery are pending.
The delivered build remains [1.5.1 / 2026120101](Notes-Sync-1.5.1-Release.md).

| Field | Exact value |
| --- | --- |
| Accepted native PDF app source | `c562bac5bfa2f68468a610430833eae3876faa7d` |
| Accepted native PDF app tree | `9e9edc60a432c16b3adcbf2fb936c67e2fc5fc0d` |
| Current candidate branch | `codex/notebook-sync-controls-20261201` |
| Current integrated product source / tree | `1e6abbfbd22de34eef7d9ee634ec7a50000662ba` / `da163c2eadbe88a65b4bc818fe5586db9beb344e` |
| Version / build | **1.5.2 / 2026120102** |
| Authoritative source host | Google Cloud development-server |
| Apple validation host | Existing Scaleway Mac |
| Accepted PDF Shortcut core actions | **134**, preserving the original 131-action flow apart from its descriptive comment |
| Accepted PDF core SHA-256 | `c9b50b84645b5c499a230c5f44a97210c054beba651853e6ca3381678f244a4c` |

## User-facing change

The bridge forwards the selected note's WebArchive as a reserved companion to its
existing Markdown and image files. The app preserves supported top-level PDF
resources through the existing asset storage and commit receipt. This addresses
the demonstrated case where Notes exposes a PDF in its WebArchive but image
detection alone omits it.

The settings instructions also explain that automatic continuation requires an
automation route actually available on the device. Manual continuation remains
available when that route cannot be used.

This candidate uses the normal Notebook persistence path. The separate
Notebook × Pinkha storage experiment is excluded.

## Combined continuation and cancellation controls

The current normal-app candidate also includes three reviewed control fixes.
Retry attempts are counted across lease changes for the same session and saved
progress, with a three-attempt limit and 10/20-second backoff. A new lease or
cancellation flag is published to Live Activity immediately; heartbeat-only
updates retain the existing throttle. Cancellation preserves an active claim
until completion or explicit confirmation that the previous Shortcut ended.
Restart is a separate confirmed action that retains the original saved progress.
Historical ACK bytes remain unchanged while presentation follows the current
ledger.

The [combined source record](QA/Notes-Sync-Controls-Integration-20261201.md) binds
the independently reviewed increments, 5,907 regenerated translation entries,
12 new focused cases and 18 targeted existing batch regressions. **All 30 passed**
once on Apple Swift 6.4 at exact source `1e6abbfbd22de34eef7d9ee634ec7a50000662ba`,
with no failures or skips. The matching app and actual system workflow remain
pending. The successor Shortcut has
**127 actions**, SHA-256
`56d6aefa56b5c53b9065024defc171a875009ced0dd2149b0037de4b6a0cb145`.

## Accepted focused evidence

| Gate | Accepted result | Evidence |
| --- | --- | --- |
| SDK parser | **9 unique tests PASS** on Apple Swift 6.4 | [Original native receipt](QA/Evidence/PDF-WebArchive-20261201/native-focused-tests-2b3082d.json) |
| Notebook adapter and durable replay | **6 unique tests accepted**: five initial passes and one corrected-test pass | [Original run](QA/Evidence/PDF-WebArchive-20261201/native-focused-tests-2b3082d.json), [single-case rerun](QA/Evidence/PDF-WebArchive-20261201/host-corrected-single-3d8226.json) |
| Product/fixture byte reuse | Exact Git blobs match the tested product source | [Source reuse proof](QA/Evidence/PDF-WebArchive-20261201/native-test-reuse.json) |
| Matching Shortcut source and fixture contract | **9/9 PASS**, 134 actions | [Release source receipt](QA/Evidence/PDF-WebArchive-20261201/release-source-contract-1.5.2.json) |
| Localization source regeneration | Canonical source and generated catalogs reconciled; native presentation still checked in app | [Original PDF localization receipt](QA/Evidence/PDF-WebArchive-20261201/localization-source-contract.json) |
| Matching Mac application build and signature | **PASS**, exact 1.5.2 / 2026120102 | [Native build receipt](QA/Evidence/PDF-WebArchive-20261201/build-mac-c562bac-r2.json) |
| Matching c562 app/scoped Shortcut, PDF open and PNG replay | **PASS** on the native Mac, synthetic fixtures only | [Run 3](QA/Evidence/PDF-WebArchive-20261201/native-pdf-png-replay-c562-run3.json), [Quick Look](QA/Evidence/PDF-WebArchive-20261201/native-pdf-quicklook-selected-ax.json), [Run 4](QA/Evidence/PDF-WebArchive-20261201/native-completed-replay-c562-run4.json) |
| UI-enqueued append and independent Notes readback | **PASS**, marker once, queue and leases empty | [Run 2 durable readback](QA/Evidence/PDF-WebArchive-20261201/native-import-and-ui-append-c562-run2.json), Run 3 |
| External checkpoint-file retention | **FAILED / follow-up**; immediate read succeeded but later file was absent | Run 3/4; SDK replacement below |
| SDK checkpoint transport source | **12/12 structure checks PASS**, 127 actions; two service cases PASS within the host run | [Source receipt](QA/Evidence/PDF-WebArchive-20261201/sdk-checkpoint-source-contract.json), [host receipt](QA/Evidence/Notes-Sync-Controls-20261201/host-tests-1e6.json) |
| Combined controls and affected batch regression | **30/30 PASS**, no failures/skips; SDK 23 and host 7 | [SDK receipt](QA/Evidence/Notes-Sync-Controls-20261201/sdk-tests-1e6.json), [host receipt](QA/Evidence/Notes-Sync-Controls-20261201/host-tests-1e6.json) |
| Signed 1.5.2 Shortcut delivery, archive and TestFlight | **PENDING** | Requires the complete native path above |
| Physical iPad interruptions, notification and lock behavior | **PENDING** | Separate physical-device acceptance |

The earlier PDF parser/adapter gate contains **15 unique accepted focused tests**,
not 16 distinct scenarios. It is separate from the newer 30-case control run. The
first host run failed one assertion because the test expected a native reservation
identifier from an API whose append lookup returns its creation-date token. The
test-only correction `3d822635c49f0c456d0e579bee7be4648dde8ddc` checks that token
and directly verifies the original native identity and note path in persisted
state. Only that case was rerun. Product bytes did not change; the original failed
receipt remains intact.

The tests establish byte-preserving extraction, bounded and malformed-input
rejection before commit, source association, safe linking, durable replay and
legacy image-only compatibility. They do not demonstrate Shortcuts execution or
PDF rendering.

## Build admission and preservation

The initial Mac build was refused before Xcode by the existing disk-admission
guard; its [original failed receipt](QA/Evidence/PDF-WebArchive-20261201/build-mac-c562bac-r1.json)
is retained. Completed Notebook-owned archive copies and package-test outputs
were archived, read back and verified before scoped local offload. Active source,
dependency checkouts, failed attempts and native evidence were preserved.
The [package-output offload receipt](QA/Evidence-20261201/compiled-package-output-offload-20261201.json)
records all 16,009 restored entries and 1,146,220,544 bytes of net observed recovery.

The next build used the measured existing cache footprint and a bounded
replacement estimate under the unchanged 2 GiB free-space margin. It finished
with exit 0 at 2026-12-01 03:15:08 UTC. The built app reports version 1.5.2,
build 2026120102 and passes deep/strict signature verification. The subsequent scoped
native execution is recorded below. The SDK-checkpoint successor requires its own
matching build and execution; signing the final delivery pair and TestFlight
remain separate gates.

## Supported boundary and required native check

The [PDF scope record](QA/Notes-Sync-PDF-WebArchive-20261201.md) specifies the
32 MiB archive, 16 MiB per PDF, 1,024-resource and existing batch limits. Resource
addresses serve as opaque aliases; the parser never opens those paths or fetches
their URLs. Unsupported nested frames fail before commit.

The exact synthetic captured archive contains a 4,502-byte PDF with SHA-256
`c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f`.
Notes transformed the original input, so byte acceptance compares the imported
file with the captured resource.

Native acceptance used exactly two selected synthetic Notes: one PDF and one PNG
control. Run 3 exited 0, with zero created, one updated PNG and one unchanged PDF;
the imported PDF and PNG match the captured bytes. A double-click on the PDF card
in Notebook opened a real Quick Look window with a PDF page and the expected
filename. The selected accessibility subtree is published with the original
capture's hash; unrelated application windows are omitted.

The UI-enqueued append request was acknowledged, its marker independently read
from Notes exactly once, and both queue and leases were empty. Run 4 exited 0 and
preserved state, session, imported notes and assets byte for byte. The original
Run 2 CLI exit 1 remains a failure even though the app had committed and the append
was acknowledged. The receipt separates those observed outcomes.

The external checkpoint file was saved and read after Run 3, then absent after
Run 4. A file-reader control with no Notebook App Intent also showed delayed
absence after an initially successful read. The deleting actor has not been
identified; this is not treated as proof that Notebook or a particular system
component deleted it.

The new [SDK checkpoint candidate](QA/Notes-Sync-SDK-Checkpoint-20261201.md)
returns metadata from the existing destination-scoped durable session. The commit
already writes that session before returning its ACK, and continuation verifies
the exact ACK against the current session. Seven external-checkpoint plumbing
actions are removed; the Notes selection, outbound markers, PDF/PNG staging,
commit and continuation actions are preserved. Two service tests cover reopening,
destination isolation, corruption refusal and no outbox consumption; both passed
in the exact integrated host run. The matching 127-action signed Shortcut must also be
accepted through actual native execution and delayed readback.

The companion bridge requires the matching 1.5.2 app; the 1.5.1 app does not consume
it. Scans, audio and arbitrary attachment formats require their own evidence.
The original native UI/PDF evidence was [encrypted, downloaded and verified](QA/Evidence/PDF-WebArchive-20261201/native-ui-pdf-encrypted-readback.json):
213 entries, with all source bodies preserved.

## Related delivery and remaining project gates

The [completion ledger](QA/Notebook-Completion-2026-12-01.md) tracks each Asana
task separately. Existing 1.5.1 TestFlight and encrypted archive evidence remains
in its release record. Simulator and Mac evidence cannot close physical iPad or
actual Nextcloud File Provider acceptance.


## Physical iPad candidate checklist

The [1.5.2 device checklist](QA/Physical-iPad-Acceptance-1.5.2.md) follows the
127-action SDK-checkpoint candidate and adds explicit cancellation, restart and
continuation-budget checks. Its 26 rows are instructions, not execution results.
The candidate delivery fields must be filled from fresh signed-artifact and ASC
evidence before device acceptance. The 1.5.1 checklist remains historical.
