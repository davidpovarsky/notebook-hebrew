# Notebook 1.5.2 release and acceptance record

> Historical delivery record for **1.5.2 / 2026120102**, verified on 1 December 2026. The [3 December release record](Notes-Sync-1.5.2-2026120303-Release.md) tracks build 2026120303, whose five individual native acceptance cases and Apple upload succeeded. The exact upload/build is verified COMPLETE / VALID / IN_BETA_TESTING and available to the existing internal group, with its own source-bound receipts. All original receipts below remain evidence for their stated source and build.

## Delivery verified on 1 December 2026

**Notebook 1.5.2 / 2026120102 is available to the existing internal TestFlight group בדיקה.** App Store Connect reported the upload COMPLETE, the exact build VALID, and the group IN_BETA_TESTING at 12:38:35 UTC on 1 December 2026. [App Store Connect](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios)

The signed 127-action Shortcut reads its checkpoint from Notebook. Native macOS acceptance replayed the same completed two-note synthetic session after an app relaunch and a 307.75-second delay. The returned checkpoint, saved ledger and session, Markdown, PDF and PNG all matched their prior bytes. The original installed Shortcut was kept.

[Download the signed sync and resume Shortcuts](../Tools/Shortcuts/Releases/1.5.2/Notebook-Notes-Shortcuts-1.5.2.zip). [Installation guidance and hashes](../Tools/Shortcuts/Releases/1.5.2/README.md).

| Field | Exact value |
| --- | --- |
| Accepted native PDF app source | `c562bac5bfa2f68468a610430833eae3876faa7d` |
| Accepted native PDF app tree | `9e9edc60a432c16b3adcbf2fb936c67e2fc5fc0d` |
| Shipping app source | `1e6abbfbd22de34eef7d9ee634ec7a50000662ba` |
| Shipping tree | `da163c2eadbe88a65b4bc818fe5586db9beb344e` |
| Publication branch | `codex/notebook-sync-controls-20261201` |
| App Store Connect build ID | `f214c95f-b344-4bb9-9b1d-703903d35902` |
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
12 new focused cases and the targeted existing batch regression class. The exact combined source passed 23 SDK tests and 7 host tests in Apple Swift 6.4. The successor Shortcut has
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
| SDK checkpoint transport | **12/12 structure checks PASS**, 127 actions; actual signed Mac import, checkpoint and delayed replay passed | [Source receipt](QA/Evidence/PDF-WebArchive-20261201/sdk-checkpoint-source-contract.json), [native receipt](QA/Evidence/Notebook-152-1e6/native-shortcut-acceptance.json) |
| Exact integrated focused tests | **30/30 PASS**, Mac Debug build and app signature passed | [Apple Swift receipt](QA/Evidence/Notebook-152-1e6/focused-apple-tests.json) |
| Signed 1.5.2 Shortcut delivery, archive and TestFlight | **PASS**, ASC COMPLETE / VALID / IN_BETA_TESTING | [Signed release receipt](QA/Evidence/Notebook-152-1e6/signed-testflight-release.json) |
| Physical iPad interruptions, notification, lock behavior and Nextcloud File Provider | **Blocked by device availability** | [Device inventory receipt](QA/Evidence/Notebook-152-1e6/physical-device-availability.json) |

There are **15 unique accepted focused tests**, not 16 distinct scenarios. The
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
build 2026120102 and passes deep/strict signature verification. The subsequent scoped native execution is recorded below. The final integrated SDK-checkpoint app and Shortcut passed their separate native and TestFlight gates.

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
destination isolation, corruption refusal and no outbox consumption. Both passed on Apple Swift 6.4. The matching 127-action signed Shortcut was imported as a distinct copy using Keep Both. The execution fixture constrained both Find Note queries to the two established synthetic titles and used a local export folder. All other actions matched the signed workflow. After a same-version QA registration caused the first native attempt to select the default import action, the existing older QA registration was removed temporarily, the exact candidate was registered again and the scoped Shortcut was re-imported. Both subsequent native executions passed and returned the same checkpoint. [Native acceptance evidence](QA/Evidence/Notebook-152-1e6/native-shortcut-acceptance.json).

The companion bridge requires the matching 1.5.2 app; the 1.5.1 app does not consume
it. Scans, audio and arbitrary attachment formats require their own evidence.
The original native UI/PDF evidence was [encrypted, downloaded and verified](QA/Evidence/PDF-WebArchive-20261201/native-ui-pdf-encrypted-readback.json):
213 entries, with all source bodies preserved.

## Signed artifact and archive

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Signed Shortcut ZIP | 58,618 | `e3eebbdb42e97438c02c47c832a96b13680094aed958f0c4ef5ff16ee34b290b` |
| Signed IPA | 34,015,379 | `82ca9ad219c5f1f3ed6636b43fa86385cbcff86bed0b4b912261cbf57f5aa3d6` |
| Signed XCArchive container | 44,613,607 | `fdb4346ffa93d290b9336eb8ea3ad2bb566da796761900eab87e9d9008a6440b` |

The signed archive and IPA use the existing distribution identity and five profiles. The archive and exported IPA passed App Intent embedding, Siri phrase and English/Hebrew resource audits. Apple validated the IPA and accepted the upload. The IPA and archive passed encrypted readback. The restored archive passed application signature verification, and the local restoration comparison matched all 249 entry modes, bytes and symlink targets. [Signed release evidence](QA/Evidence/Notebook-152-1e6/signed-testflight-release.json).

## Additional acceptance on the shipping source

- **Fresh native import and replay:** The Mac Settings picker selected an empty synthetic destination. The signed, scoped Shortcut imported two Apple Notes and their exact PDF and PNG bytes, created a new checkpoint and durable receipt, and completed a replay after app relaunch. The checkpoint, state, session and output files matched byte for byte, and the earlier QA destination stayed unchanged. [Fresh import and checkpoint evidence](QA/Evidence/Notebook-152-1e6/fresh-native-commit-and-replay-1e6.json).
- **Interrupted outgoing append:** An explicit QA stop ended the Shortcut after the actual Notes append and marker readback and before the ACK. Notebook retained the operation and lease. Explicit recovery followed the verified exit. The next native run found the marker, acknowledged the operation without requesting another append, and read back one marker and one copy of the text. The PNG remained unchanged. [Interrupted-append evidence](QA/Evidence/Notebook-152-1e6/s07-interrupted-native-acceptance.json).
- **Interrupted outgoing create and duplicate marker:** The exact SDK retained both claimed requests when stopped before writing. The scoped native Shortcut then ended after Apple Notes created the synthetic note and before the ACK. After explicit lease recovery, a native retry issued durable ACKs without requesting another create. The new Notes capture contained one created Markdown body, including the Hebrew text, and one operation marker. Two synthetic Notes with the same marker caused a separate run to keep the request and lease with no write or ACK. The capture at 3 of 5 left the additional append body unverified, and a duplicate legacy source token still needs its own check. [Create and duplicate-marker evidence](QA/Evidence/Notebook-152-1e6/s07-additional-native-acceptance-1e6.json).
- **iPad simulator:** The Hebrew settings and recovery case passed. The exact app's synthetic ActivityKit session displayed 100 of 201 saved notes and transitioned from active to stale after the configured interval. Simulator automation was unavailable for ActivityKit Resume. The English and supplemental cancellation XCTest attempts stopped at startup before their UI assertions. [Simulator evidence](QA/Evidence/Notebook-152-1e6/simulator-ui-activity-1e6.json).
- **10,000-note writer:** The exact-source XCTest reached its 1,200-second watchdog. Independent post-timeout readback found 8,100 committed notes and 81 receipts. The writer exited, leaving a partial fixture. The complete-write and peak-RSS gates remain open. [Writer run](QA/Evidence/Notebook-152-1e6/sdk-10k-writer-attempt-1e6.json) · [Retained-fixture readback](QA/Evidence/Notebook-152-1e6/writer-post-watchdog-durable-readback.json).
- **Interrupted 10,000-note recovery:** After the first writer exited, the SDK recovered a verified copy using the original frozen manifest. It continued from 8,100 to 10,000 notes, preserved all 81 earlier receipts, and verified every Markdown file and imported hash. The last receipt replay left state and ledger bytes unchanged. The continuation completed in 243.43 seconds with a measured 135,086,080-byte peak resident set. A four-second process sample observed repeated state encoding during per-note recovery. [Continuation and sample evidence](QA/Evidence/Notebook-152-1e6/sdk-10k-interrupted-continuation-1e6.json).

## Related delivery and remaining project gates

The [completion ledger](QA/Notebook-Completion-2026-12-01.md) tracks each Asana task separately. Physical iPad notification and lock behavior, and actual Nextcloud File Provider acceptance, depend on a physical device. [Physical iPad acceptance guide](https://github.com/davidpovarsky/notebook-hebrew/blob/e5b52e03aa19925d39049ef631374a905eabcc28/Documentation/QA/Physical-iPad-Acceptance-1.5.2.md). The [1.5.1 release record](Notes-Sync-1.5.1-Release.md) retains its earlier evidence.
