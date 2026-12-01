# Notebook 1.5.1 — release and acceptance record

## Candidate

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
| Reminder/sidebar UI | Final candidate | **3 PASS in dark appearance**; narrow-window and notes-list cases tracked separately |
| Notes Sync English/Hebrew UI | Same app, harness `c2049234ddde452dd863f31405e38c1a915c559f` | **2/2 PASS**, 0 failures/skips, dark appearance |
| Signed archive/IPA and ASC processing | Final candidate | Not yet recorded |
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
are retained with their exact bytes. Full XCTest result bundles and logs remain in
the scoped Mac validation directory pending the archive receipt.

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

## Acceptance still requiring its own environment

Physical iPad testing is separate from simulator/Mac tests and TestFlight delivery.
It includes notification-to-automation-to-Shortcut execution, locked/background
continuation, Live Activity interaction, interruptions across ACK/checkpoint saves,
duplicate automation attempts and an inventory over 100 notes. No physical device
was registered in the Mac's live device inventory at preflight.

The real Nextcloud File Provider picker/bookmark/relaunch/missing-parent-folder
scenario remains distinct from WebDAV and local filesystem controls. Arbitrary
non-image/scanned attachment transport is still under investigation. The separate
Notebook/Pinkha managed-storage branches are not included in this normal release.

## Prior release

The last independently observed ASC release before this candidate was
**1.5.0 / 2026112904**, build ID
`9b5ca258-389d-44fd-852e-a9d5b81d0a7c`, VALID and unexpired. It is not evidence
that 1.5.1 has already been uploaded.

This record must be updated with actual artifact hashes, upload/processing receipts
and delivery links before describing the new release as delivered.
