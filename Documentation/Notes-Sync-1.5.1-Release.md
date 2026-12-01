# Notebook 1.5.1 — release and acceptance record

## Delivered build

- Version/build: **1.5.1 / 2026120101**
- Source: `1f796bd52ef0009b290f84b51b926ca783e4ea79`
- Root tree: `510c58c72c3a01eb9deaf0f417869b23add25b72`
- Branch: `codex/notebook-completion-20261201`
- Canonical source/edit host: Google Cloud `development-server`
- Apple validation/signing host: Scaleway Mac
- Conversation: `conv-32f6953d532d4ffd89202afb7ed87542`
- Asana: [Notebook](https://app.asana.com/0/1220940805360104/list), [system acceptance](https://app.asana.com/0/0/1220994928146599)

## Scope

This candidate incorporates the already verified native V7 import, image transport,
outbound creation/readback and queued append work. It also fixes the settings
selection lifetime: copy actions capture their selected file/title/destination,
append actions resolve the clicked document again, and a context change clears
the draft and refreshes the source capability.

The release scripts derive version/build from the exact clean source and reject
a mismatched SHA. The historical 1.5.0 tooling remains preserved.

## Verification recorded so far

| Check | Source | Outcome |
| --- | --- | --- |
| Focused AppleNotesSyncServiceTests | `088000386345e6b97bea43a6951957dc39be0b7e` | **5/5 PASS, 0 failures** |
| Source SHA mismatch in release tooling | Google local equivalent of release preparation | Rejected as required |
| Existing distribution identity and five profiles | Live Mac preflight 2026-12-01 | Valid and compatible |
| Original Shortcuts large-data setting restoration | Native settings UI 2026-12-01 | Observed 1 → 0; verified |
| Simulator app build-for-testing | `1f796bd52ef0009b290f84b51b926ca783e4ea79` | **PASS** |
| Reminder/sidebar UI | Final candidate | **3 automated PASS in dark appearance**; additional real notes-list and narrow-window English/Hebrew manual acceptance PASS |
| Notes Sync English/Hebrew UI | Same app, harness `c2049234ddde452dd863f31405e38c1a915c559f` | **2/2 PASS**, 0 failures/skips, dark appearance |
| Signed archive/IPA and ASC processing | Exact shipping source | **PASS**; export exit 0, upload COMPLETE, build VALID, internal IN_BETA_TESTING |
| Encrypted IPA and full release archive | Exact artifact hashes below | **PASS**; download/readback and restored application signature verified |
| Signed V7 Shortcut source binding and native import | Exact known V7 source and unsigned input | **PASS**; ZIP published with proper Shortcut names |

The service tests verify copy staging versus destination changes, append selection,
rejection of an unmanaged document, checkpoint reuse and configuration locking.
The service/test files are byte-identical between the tested commit and the final
candidate, so their receipt is reused; the later UI change clears a draft on
selection changes and is covered separately by native UI validation.

Service log SHA-256:
`68f18fb25d35f5d130d079b4d1dc9c9d89e07d7200613071e8857bfb86bb5454`.

[Machine-readable UI acceptance](QA/Evidence-20261201/native-ui-acceptance-1.5.1.json),
[focused UI result](QA/Evidence-20261201/ui-ipad-c204-focused-summary.json),
[service receipt](QA/Evidence-20261201/service-tests-0880003.json), and
[restored Shortcuts preference](QA/Evidence-20261201/shortcuts-sharing-restored-final.json)
are retained with their exact bytes. Full XCTest result bundles, source and signed
archive are preserved in the verified encrypted release container described below.
Completed local archive copies and source/container duplicates were later offloaded
after full verified restore. The IPA, working source, active build inputs, receipts
and failed attempts remain retained. The [scoped offload receipt](QA/Evidence-20261201/completed-artifact-offload-20261201.json)
records the exact four paths and 550,252,544 bytes of observed free-space recovery.

## TestFlight delivery and artifact preservation

At **2026-12-01 01:30:43 UTC**, App Store Connect reported the exact build as
VALID and unexpired. Its upload completed with no reported errors or warnings.
The existing internal group **בדיקה** includes the build and reports
**IN_BETA_TESTING**. This is internal TestFlight delivery; it does not assert
external beta approval or installation on a physical iPad.

| Field | Observed value |
| --- | --- |
| App Store Connect app | `6840483652` |
| Upload/build ID | `4e2d7f50-bdbf-4bf6-bd00-80a474b387cc` |
| Version/build | **1.5.1 / 2026120101** |
| IPA size | 33,892,046 bytes |
| IPA SHA-256 | `af28271c159632c1076e9a924db07cc1c525133696c1cb9f09da6dc47f218e92` |
| Archive container size | 293,516,862 bytes |
| Archive container SHA-256 | `164e567785576f86e1dccb5f1433b6206a878f2170434f51a5ac0b3584b737ba` |
| Restored entries checked | **4,189**, matching bytes, modes and symbolic-link targets |
| Restored application signature | **PASS** |

[ASC observation](QA/Evidence-20261201/asc-observation-20261201T013043Z.json),
[IPA export](QA/Evidence-20261201/export-r2.json),
[signing-context diagnosis](QA/Evidence-20261201/gui-signing-diagnostic.json),
[encrypted IPA receipt](QA/Evidence-20261201/archive-ipa-put.json), and
[full archive readback](QA/Evidence-20261201/release-archive-readback.json)
record the exact source, artifact hashes and result.

All five app/extension bundles carry the expected version/build, and the exported
App Intent/resource audits passed. The first export failed because the existing
distribution identity was not visible in that process's default keychain search.
Exporting the same signed archive with the same options in the existing m1 GUI
session succeeded; no identity, keychain ACL or provisioning profile was replaced.
The release tooling now diagnoses that visibility requirement before signing.

The existing encrypted archive paths are
`dev_archive_crypt:IPA/Notebook/1f796bd52ef0-1.5.1-2026120101/Notebook.ipa` and
`dev_archive_crypt:archives/Notebook/1f796bd52ef0-1.5.1-2026120101/Notebook-release-1f796-20261201.tar.gz`.
These are internal archive identifiers, not public download links.

## Signed Shortcuts

[Download the signed pair](../Tools/Shortcuts/Releases/1.5.1/Notebook-Notes-Shortcuts-1.5.1.zip)
(38,670 bytes), with [installation guidance and hashes](../Tools/Shortcuts/Releases/1.5.1/README.md)
and the [source/signing/import manifest](../Tools/Shortcuts/Releases/1.5.1/delivery.json).

ZIP SHA-256: `d79ca69d84b84fd21d755eb89a3a09426605c8573e420089126709ba119e6ea2`.
The archive retains the exact filenames **Notebook Notes Sync.shortcut** and
**Notebook Notes Resume.shortcut**. A renamed copy ending in “2” does not become
the main automation target. The new V7 signature was imported in a separate copy
for validation while preserving the existing main shortcut. No bulk inventory was
executed to validate the new signature.

The first UI run retained two harness failures: English startup never activated the
isolated demo/debug channel, and Hebrew's visible Advanced row was rejected by a
24-point bottom margin even though only 20 points were available. The test-only
follow-up terminates any previous app process, uses an 8-point bottom inset while
retaining top/hittability guards, and attaches logs, arguments, accessibility tree
and screenshot on command timeout. It changes no shipping app bytes. These failed
attempts remain evidence; only their two cases were rerun, both passing. The five
unique final UI cases have no failures or skips. The simulator's original light
appearance was restored after both dark-mode runs.

The new notes-list XCTest retained its original startup failure and a later
animation-idleness timeout. The test-only source `5845144` improved startup and
diagnostics; these attempts are not reported as automated passes.

Actual native simulator interaction subsequently completed the missing gates on
the unchanged shipping app. Long-pressing the Kyoto note in the notes list opened
the reminder form; Cancel kept the reminder count at 1, selecting Tomorrow 09:00
saved a second reminder, and reopening from the list showed Change. The actual
iPad OS window was resized to **375 × 801 points**, where the full form remained
inside the window in dark English and Hebrew RTL. Cancel preserved reminder state
within each launch. The demo fixture resets on a language relaunch, so this is not
a claim of cross-launch reminder persistence.

[Manual acceptance and 23 artifact hashes](QA/Evidence-20261201/manual-reminder-acceptance-1f796.json),
[English narrow window](QA/Evidence-20261201/reminder-narrow-english-dark.png), and
[Hebrew narrow window](QA/Evidence-20261201/reminder-narrow-hebrew-dark.png)
record the real UI. The original English launch arguments, light appearance and
**1,210 × 834-point** window were restored. Together with the earlier Inspector
and content-direction evidence, these complete the reminder/outline UI task.
Physical-device acceptance remains tracked separately.

## Acceptance still requiring its own environment

Physical iPad testing is separate from simulator/Mac tests and TestFlight delivery.
It includes notification-to-automation-to-Shortcut execution, locked/background
continuation, Live Activity interaction, interruptions across ACK/checkpoint saves,
duplicate automation attempts and an inventory over 100 notes. No physical device
was registered in the Mac's live device inventory at preflight.

The real Nextcloud File Provider picker/bookmark/relaunch/missing-parent-folder
scenario remains distinct from WebDAV and local filesystem controls. An actual
synthetic Notes WebArchive contains a 4,502-byte PDF subresource, but the shipping
Shortcut's image extraction drops it. A bounded PDF-import follow-up is being
implemented separately; arbitrary scans and attachment formats remain unverified.
The separate
Notebook/Pinkha managed-storage branches are not included in this normal release.

## Prior release

The independently observed ASC release preceding this delivered build was
**1.5.0 / 2026112904**, build ID
`9b5ca258-389d-44fd-852e-a9d5b81d0a7c`, VALID and unexpired. The separate receipts
above establish delivery of 1.5.1.
