# Notebook 1.5.2 — PDF candidate and acceptance record

## Current status

**1.5.2 / 2026120102 is a validation candidate.** The matching app and 134-action
Shortcut are being checked on the sole Apple validation host. This record does
not yet establish their complete Notes import path or TestFlight delivery.
The delivered build remains [1.5.1 / 2026120101](Notes-Sync-1.5.1-Release.md).

| Field | Exact value |
| --- | --- |
| Candidate app source | `c562bac5bfa2f68468a610430833eae3876faa7d` |
| Candidate root tree | `9e9edc60a432c16b3adcbf2fb936c67e2fc5fc0d` |
| Branch | `codex/notebook-pdf-release-20261201` |
| Version / build | **1.5.2 / 2026120102** |
| Authoritative source host | Google Cloud development-server |
| Apple validation host | Existing Scaleway Mac |
| Source Shortcut actions | **134**, preserving the original 131-action flow apart from its descriptive comment |
| Source Shortcut SHA-256 | `c9b50b84645b5c499a230c5f44a97210c054beba651853e6ca3381678f244a4c` |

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

## Accepted focused evidence

| Gate | Accepted result | Evidence |
| --- | --- | --- |
| SDK parser | **9 unique tests PASS** on Apple Swift 6.4 | [Original native receipt](QA/Evidence/PDF-WebArchive-20261201/native-focused-tests-2b3082d.json) |
| Notebook adapter and durable replay | **6 unique tests accepted**: five initial passes and one corrected-test pass | [Original run](QA/Evidence/PDF-WebArchive-20261201/native-focused-tests-2b3082d.json), [single-case rerun](QA/Evidence/PDF-WebArchive-20261201/host-corrected-single-3d8226.json) |
| Product/fixture byte reuse | Exact Git blobs match the tested product source | [Source reuse proof](QA/Evidence/PDF-WebArchive-20261201/native-test-reuse.json) |
| Matching Shortcut source and fixture contract | **9/9 PASS**, 134 actions | [Release source receipt](QA/Evidence/PDF-WebArchive-20261201/release-source-contract-1.5.2.json) |
| Localization source regeneration | Canonical source and generated catalogs reconciled; native presentation still checked in app | [Original PDF localization receipt](QA/Evidence/PDF-WebArchive-20261201/localization-source-contract.json) |
| Matching Mac application build and signature | **PASS**, exact 1.5.2 / 2026120102 | [Native build receipt](QA/Evidence/PDF-WebArchive-20261201/build-mac-c562bac-r2.json) |
| Matching app/Shortcut, PDF open and PNG replay | **PENDING** | Sole native owner |
| Signed 1.5.2 Shortcut delivery, archive and TestFlight | **PENDING** | Requires the complete native path above |
| Physical iPad interruptions, notification and lock behavior | **PENDING** | Separate physical-device acceptance |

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
build 2026120102 and passes deep/strict signature verification. This establishes
the Mac build only; import execution, signing the delivery pair and TestFlight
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

Native acceptance must use a selected synthetic PDF note and a PNG control,
open the resulting PDF, compare their exact captured/imported bytes, verify the
local attachment link and source identity, then replay without duplicate notes
or assets. The new companion bridge requires the matching 1.5.2 app; the 1.5.1 app
does not consume it. Scans, audio and arbitrary attachment formats require their
own evidence.

## Related delivery and remaining project gates

The [completion ledger](QA/Notebook-Completion-2026-12-01.md) tracks each Asana
task separately. Existing 1.5.1 TestFlight and encrypted archive evidence remains
in its release record. Simulator and Mac evidence cannot close physical iPad or
actual Nextcloud File Provider acceptance.
