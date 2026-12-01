# Notebook completion ledger — 1 December 2026

Scope: Asana Notebook project `1220940805360104`, including the separate
Notebook × Pinkha managed-document experiment. Development takes place on
Google Cloud. Apple-native validation/signing takes place on the existing Mac.
This ledger distinguishes verified work from remaining acceptance.

## Source ownership

- Delivered 1.5.1 app source: `1f796bd52ef0009b290f84b51b926ca783e4ea79`
- Tree: `510c58c72c3a01eb9deaf0f417869b23add25b72`
- Delivered-source continuation branch: `codex/notebook-completion-20261201`
- PDF 1.5.2 candidate: `c562bac5bfa2f68468a610430833eae3876faa7d`, tree `9e9edc60a432c16b3adcbf2fb936c67e2fc5fc0d`, on `codex/notebook-pdf-release-20261201`.
- Combined SDK checkpoint/S04/S05/S06 candidate branch: `codex/notebook-sync-controls-20261201`; [reviewed source and native plan](Notes-Sync-Controls-Integration-20261201.md).
- Current combined Google workspace: `/mnt/development/projects/notebook-sync-controls-20261201`
- The ongoing migration's historical checkouts were left untouched; a separate
  clone was used for source changes.
- Shared-storage changes stay on the experimental branches and are excluded
  from the normal 1.5.1 candidate.
- Conversation: `conv-32f6953d532d4ffd89202afb7ed87542`

## Remaining-task matrix

The starting project audit found 33 tasks: 17 complete and 16 open. All open task
descriptions/comments/subtasks and relevant accepted evidence were read. Infrastructure
and both research deliverables, plus the reminder/outline UI task, have since met
their acceptance: **4 newly complete, 12 of the original open tasks still awaiting
remaining gates**.

| Asana task | Current result | Remaining acceptance |
| --- | --- | --- |
| [Infrastructure/Heartbeat](https://app.asana.com/0/0/1220973251738856) | **Completed**. Fresh Google report acknowledged; stale registration blocker removed. | None for this infrastructure task. |
| [Reminder/outline UI](https://app.asana.com/0/0/1220973364503539) | **Completed**. Inspector and content-direction evidence retained; actual notes-list add/cancel/reopen and 375 × 801-point iPad window in dark English/Hebrew **PASS**. | None for this UI task; physical-device matrix remains separate. |
| [File Provider/Nextcloud](https://app.asana.com/0/0/1220973374452024) | Existing picker/error and WebDAV results remain separate. | Real multiple picker selections, bookmark relaunch and unavailable parent folder. |
| [Notes bridge](https://app.asana.com/0/0/1220973251738915) | Native Mac V7 evidence retained; newly signed, source-bound V7 imported and signed-pair ZIP published. | Physical permission/automation/interruption cases. |
| [Wave 2 parent](https://app.asana.com/0/0/1220973323922384) | Child infrastructure blocker closed. | Remaining child acceptance above. |
| [S03 checkpoint/ACK](https://app.asana.com/0/0/1220975988549833) | Native completed replay preserves state/session byte for byte. Delayed external-file loss is reproduced separately; a 127-action SDK checkpoint replacement has 12 source checks PASS. | Matching replacement native acceptance, delayed durable readback, permission loss, force quit/reboot. |
| [S04 orchestration](https://app.asana.com/0/0/1220992686258883) | Exact-fence cancellation, claim retention, confirmed retirement and explicit restart implemented and independently reviewed; old ACK/current-presentation separation retained. | Combined native cases plus real simultaneous/manual automations, delayed notification/late ACK and restart. |
| [S05 notification continuation](https://app.asana.com/0/0/1220994928125428) | Original pinned iTorahShortcutsKit retained; reviewed budget now spans lease epochs within the same session/saved count, with three attempts and 10/20-second backoff. | Focused budget execution, actual notification→automation→Shortcut and locked/background cases. |
| [S06 Live Activity](https://app.asana.com/0/0/1220994928146852) | Previous OS active/stale observation retained; reviewed semantic-state publication immediately updates lease/control changes while throttling heartbeat-only changes. | Focused policy execution, Activity-surface Resume and complete visual/accessibility/locked acceptance. |
| [S07 outgoing changes](https://app.asana.com/0/0/1220975988539945) | **5/5 service tests pass**; actual UI enqueue → Notes append → durable ACK now PASS, independently read marker once, PNG retained, queue/leases empty. | Interrupted write/ACK retry and physical-device cases. |
| [S09 system acceptance](https://app.asana.com/0/0/1220994928146599) | **1.5.1 / 2026120101 delivered**: ASC VALID and IN_BETA_TESTING; encrypted IPA and full archive readback verified; 5 automated UI cases and additional manual notes-list/narrow-window gates PASS. PDF follow-up has 15 unique native tests, signed Mac build, actual PDF open/PNG update/UI append and completed replay PASS. | SDK-checkpoint successor app/Shortcut acceptance, 1.5.2 delivery and physical receipts. |
| [S11 physical iPad](https://app.asana.com/0/0/1220975988582793) | Exact TestFlight build is available to the existing internal group; no physical device was registered in live preflight. | Install exact TestFlight candidate and run the required >100-note, interruption, notification, lock and Activity cases. |
| [Wave 3 parent](https://app.asana.com/0/0/1220997607355509) | Accepted SDK/transport/design/delivery evidence preserved. | S03–S07, S09 and S11 remaining gates. |
| [Pinto research](https://app.asana.com/0/0/1220996333108422) | **Completed**. Published source comparison, 52-file manifest and 22 actual-source checks, all PASS. | Research accepted; proposed implementation is explicitly separate. |
| [MiniApps research](https://app.asana.com/0/0/1220996333778069) | **Completed**. Published Hanlin ownership/API/portability design and 14 synthetic checks, all PASS. | Research accepted; no production MiniApps or native-acceptance claim. |
| [Notebook × Pinkha](https://app.asana.com/0/0/1221023840458267) | Final native `3a4260d` has 37 top-level tests / 109 events PASS and Apple device/simulator framework builds PASS. The earlier 13 component scenarios are retained; published `9ee9e327` adds 13 workspace + 6 durability scenarios and SwiftUI typecheck PASS. Qualified native `8c5a9218` adds signed logical identity and explicit existing-creation recovery in the same SDK DB; final closure binds 5,158 files. | Swift v2 adapter/UI, Apple unified runtime, managed identity without recovery words, rich content and full cross-app/network acceptance; experiment remains isolated. |

## New normal-app correction

The settings view previously cached a source identity without a selection-keyed
refresh, and the copy action fetched its title after asynchronous document staging.
The new path captures the selected document/title, holds the destination during
copy staging, resolves the source identity again for append and rejects unmanaged
notes. Context changes clear the draft. Accessible identifiers support direct UI
checks without substituting SDK calls for user interaction.

The service suite passed five tests on `088000386345e6b97bea43a6951957dc39be0b7e`.
Service/test bytes are unchanged in the final candidate. The later UI draft-clear
line and version/release changes are validated separately.

## Delivered release and current follow-ups

The [1.5.1 release record](../Notes-Sync-1.5.1-Release.md) binds the delivered IPA,
App Store Connect build, signed Shortcuts and encrypted archive receipts to exact
source `1f796bd52ef0009b290f84b51b926ca783e4ea79`. TestFlight group **בדיקה**
reports IN_BETA_TESTING. Downloaded archive reconstruction matched all 4,189
recorded entries and the restored app passed signature verification.

The [physical-iPad execution checklist](Physical-iPad-Acceptance-1.5.1.md) contains
22 explicit scenarios and now includes the real ASC build ID and delivery time.
Preparing this checklist does not execute those scenarios.

The notes-list and narrow-window reminder gates now pass through actual native
simulator UI. The original bounded XCTest startup and animation-idleness failures
remain diagnostics. Real HID interaction verified notes-list Cancel, Tomorrow
09:00 save and reopening Change; real 375 × 801-point window geometry and dark
English/Hebrew screenshots verify narrow presentation. Original language, light
appearance and full window were restored. The [manual receipt](Evidence-20261201/manual-reminder-acceptance-1f796.json)
retains 23 exact artifact hashes; the release record links both narrow screenshots.

The synthetic PDF investigation demonstrated an actual PDF resource in Notes
WebArchive. The [1.5.2 candidate](../Notes-Sync-1.5.2-Release.md) now preserves that
resource through the existing asset and commit path. Its 9 SDK and 6 host cases
are accepted, with the original incorrect test-expectation failure retained and
only that corrected case rerun. The exact c562 Mac app build and signature now
pass at version 1.5.2 / 2026120102. Subsequent scoped native execution accepted
actual PDF import/open, PNG update, UI-enqueued append with marker once, and
completed replay with byte-identical durable state/session. The external
checkpoint file later disappeared, including in a separate file-only control.
The actor is unproven. A 127-action successor reads the existing durable SDK
checkpoint, preserving the rest of the workflow. Its matching native acceptance
and release delivery remain separate gates.

The combined managed-runtime source reconstruction is complete: all 5,133 files,
92,867,688 bytes and exact modes match manifest
`49d16088d17372efa88a26c6415013e65fdc6dd8932331bf42c606fa81d73b35`.
Baseline commit `75d80ae8e6246b8313dbf5f10270a7a621618efe` has tree
`060aa5e3f2138c8bafa349799d165ee8b929e137`. Missing bodies were recovered from
retained, authorized Mac source copies by exact hash and transferred privately
to Google; none were guessed or regenerated. The managed Any overlay and bounded
discovery route are now composed at `4e0814942a5cf3086b1a0a3338f7f967668d7358`,
with **5,146 files / 92,918,139 bytes** and manifest
`ece2c7c6ceb309733d8338133b45fec50ea2871bfaea7adcb18e80315e5e6cf1`.
Heart and Sync remain at their verified inputs. Authenticated managed-only discovery,
create/edit/read/reopen, pagination and title/body boundary checks pass on Google.
The exact 2,589,436-byte source delta has reached the Mac with SHA-256
`97a7daaf4a4943106dcf0c293769c1391e25c7bdc559a5cc41b398b241f26836`.
The logical-recovery successor `8c5a92182101e265f0eac37c8737a4f0d92d3538` now
binds 5,158 files / 92,999,769 bytes, manifest
`d17898cb6e5c5e88b82d96982a806c9958f643898221d34f5bb13204e25bb852`.
It preserves the intermediate closure and adds a native signed UUID/fingerprint,
recovery journal in the same SDK DB, read-only recovery status and explicit resume
that cannot reserve an absent creation. Actual HTTP/native tests cover lost ACK,
reopen, concurrent same-ID requests, changed input, later edits, deletion, stale
binding/heads and durability failures. Its guarantee is scoped to the same
account/Space within a retained native DB, not global cross-device uniqueness.
The additive Swift adapter and exact unified profile are published on isolated
Pinkha commit `a1076ca71809806d6f7982ae4ac8cc35ca221416`, tree
`d4288da201daa71da1c7952c734b7a8b3940ba63`. All 17 changed Git blobs and the
remote tree were verified. The native overlay and scoped controller delta reached
the Mac with exact hashes. Swift execution, the complete unified Apple artifact
and actual app/runtime acceptance remain pending; the scoped host packet is not
represented as a full repository checkout.

The opt-in Notebook product route is published at
`9ee9e3274ca9785a65a4ad5bea52889a9a69a58d` on the isolated durable-draft branch,
with tree `19e20ed099c9f831b5c1edae0256ef6652217bda`. Its existing 13 component
scenarios are reused by exact source identity. The sole native owner accepted
13 workspace scenarios, 6 durability scenarios and SwiftUI typecheck in one
16.8-second run, with no compiler diagnostics. The
[native run receipt](Evidence-20261201/managed-draft-9ee9e327-native-run.json) and
[scenario receipt](Evidence-20261201/managed-draft-9ee9e327-native-receipt.json)
retain exact source/log hashes. Mounted runtime and physical file-protection
acceptance are separate. Managed identity without a user recovery phrase,
complete rich content, Mac presentation and full cross-app/restart/migration
acceptance are still real product work.

## Research delivery

Both accepted reports and reproducible proofs are published at
[`38c750a438dc184ca08c709feb5c78ec9dedbc4d`](https://github.com/davidpovarsky/notebook-hebrew/tree/38c750a438dc184ca08c709feb5c78ec9dedbc4d/Documentation/Research).
The research lane inspected pinned Pinto, Notebook and Hanlin source, preserved
license distinctions, and tested actual pure source helpers separately from a
synthetic single-process artifact contract. The existing 22 + 14 successful checks
were reused without duplicate retesting during integration. These results do not
assert that MiniApps have been embedded or accepted on Apple devices.

## Environment facts

The live Google development host and the canonical Notebook Heartbeat project were
verified. The root report was acknowledged as run
`chat-9707c5fb6eea4428b99f3bdb07024ddc`. Each real worker has its own report identity.

Initial free-space observations were approximately 118 GiB on Google and 26 GiB
on the Mac. They are observations, not fixed reserves or claims of space recovered
by this run. The old Shortcuts large-data sharing setting was restored through its
actual settings UI from 1 to its original 0 and verified.

## Evidence rules

A compilation is not app interaction; an adapter test is not cross-app acceptance;
an uploaded build is not a physical-iPad pass. The historical 10,000-note writer
watchdog timeout and Hebrew readiness timeout retain their original classifications.
No task is completed solely because it has been assigned to a worker.
