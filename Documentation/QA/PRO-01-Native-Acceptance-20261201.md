# PRO-01 native acceptance checkpoint — 2026-12-01

Reporter: PRO-01-native-acceptance. Conversation: `conv-3b3f1c5888e048daa80dd707b6a202fc`.
This checkpoint records completed observations and unresolved gates. It does not authorize or claim a new release, TestFlight upload, physical-device pass, or successful final integrated application build.

## Source and ownership

| Scope | Source |
| --- | --- |
| Existing distributed application and native S07 fixture | `1e6abbfbd22de34eef7d9ee634ec7a50000662ba` |
| Existing normal controls evidence branch | `2cc1fa7e459f098607f65d425fec6a39a44b27d6` |
| Store runtime change | `ba65eb1d51d69a41a84e3a262834998d47ec7b8b` |
| Performance diagnostic source | `6b9af1f3ffb199b4f4bd55e76a80cfdeb9a974a2` |
| Accepted store package tree | `1a4ea87772dc71fa5c3ddf953776746b41e95d9d` |
| Completed 10,000-note evidence commit | `850873083272853b98808ac152e202e8e951ef6d` |
| Integrated editor/performance candidate staged for native build | `e853541792ec7a9bc6baf787bc1d5bc4802a5640` |
| Canonical cancellation acceptance test, on that candidate | `6eeff7534c835acb61fc04332cde770e3f140899` |

The final whole-application build is held for the parent integrator's final Notes external-provider candidate. No application compilation of the staged candidate has been dispatched by this worker. The staged source readback verified 830 regular files with zero mismatches; archive SHA-256 `2c57aa9e4515825b971b40948f7f62bc840e78c3ae6ce9c81d80271b1bfa3f55`.

Canonical work and Git are on Google Cloud. Native execution and raw logs are on Scaleway Mac. This worker alone owns the 10,000-note readback and final Notes controls application acceptance; the editor worker owns its focused SDK tests. PRO-03 owns final integration/release.

## Completed 10,000-note writer and independent readback

The existing writer was not rerun. It completed on 2026-12-01 at 13:35:23.069717 UTC (15:35:23 Israel), exit 0, with 10,000 notes in 100 batches and 506.531305 seconds wall time. Peak sampled RSS was 237,551,616 bytes.

The independent filesystem verifier ran once after confirming that no completed readback receipt existed. It completed at 14:16:39.392538 UTC, exit 0, in 1.942012375 seconds. It verified all 10,000 physical Markdown files, manifest/ledger/checkpoint/session agreement, content/source hashes, 100 durable receipts and snapshot hashes, no duplicate/missing logical IDs, completed session with no outstanding claim/deferred work, and compacted state with no window/pending/entry journals. State and session bytes did not change during readback.

See [the detailed store acceptance](Notes-Sync-Store-Performance-20261201-Acceptance.md) and its adjacent evidence manifest. These measurements validate the specified store workload and fixture, not Apple Notes or physical-device end-to-end throughput.

## Supplemental native S07 gate

The allowed shortcut scope remained exactly the existing five synthetic QA notes. No unrelated notes were added to its filters.

| Observation | Result |
| --- | --- |
| Existing interrupted append/lost-ACK replay | Reuse prior native acceptance; no duplicate rerun |
| Existing interrupted create/retry | Reuse prior native acceptance; one synthetic create body retained |
| Existing duplicate marker ambiguity | Reuse prior refusal evidence; no outgoing write or ACK |
| Supplemental newly ACKed append content refresh | **Open**: native Shortcuts execution did not progress |
| Distinct notes sharing one legacy creation timestamp | **Open**: the prior two fixture timestamps differ |
| Synthetic PDF and PNG retention | Verified by direct filesystem readback, exact original SHA-256 |
| Ambiguous operation lease/outbox retention | Verified unchanged, not ACKed |
| Original QA configuration and application restoration | Verified exact configuration bytes, import-only, automatic sync false, original app running |

The existing uncertain operation `17F90528-7D64-4CA2-B9A8-C0B7DCC85589` was not released, reset, or ACKed. The fixture remained waitingNext at 3/5 in session `96ABFE73-54BD-427B-BC32-FCC1F096C0AA`.

Before and after all supplemental attempts, the fresh fixture retained:
- State SHA-256: `638bb14bc251c6f916d41334894868117f3243c2f8ef802350328271f264ad9b`.
- Session SHA-256: `07cac15a44343a2c12dfe77423e51165596264e72f102ff6c8567ef696e65084`.
- PNG SHA-256: `64a28ab0c1f7f5001d70c989307eecc0a452b33eb97d0a3d5d8dfb0e9c56e435`.
- PDF SHA-256: `c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f`.

The first GUI CLI attempt ended with the owned process terminated after its 260-second bound. A direct service-context attempt stopped before execution because Shortcuts could not communicate with its helper. The second GUI attempt ended at 14:36:21.536161 UTC with the same 260-second bound. These are environment-blocked attempts; they do not establish an application regression or an S07 pass. A fourth attempt was not made.

**Readback interpretation:** the GUI Python context could not enumerate the Downloads fixture. Its original receipts therefore contain zero file counts and `assetsPreserved: false`. Those observations are retained verbatim. The direct Mac context independently enumerated all five Markdown files and both original assets. `direct-file-readback.json` records this correction; it is not a claim of data recovery. The newly ACKed append body still does not appear in the persisted PNG Markdown snapshot, so its independent refresh gate remains open.

The original QA application and configuration were restored using the pre-existing, guarded `restore_prior_qa` helper. It checked exact candidate/app identity and configuration IDs, gracefully stopped the candidate, restored only the backed-up configuration and import-only direction, re-registered and opened the prior app. The postcheck at 14:45:20.852510 UTC verified original state, session, and all eight files unchanged, plus the retained uncertain fresh fixture. No global ACL, TCC, signing, or server permission changes were made.

## Native UI startup and environment diagnosis

Existing native evidence includes Hebrew settings/paused Resume/Advanced and an ActivityKit committed-count transition of 100/201 from active to stale on the normal application. That evidence is reused, with its original source attribution.

English and cancellation UI acceptance previously failed before reaching controls: the debug channel did not produce `ready`. Their attachments show the welcome screen rather than the isolated synthetic library. A targeted, instrumented test-without-building at the existing binary was classified as diagnosis only, not acceptance. It confirmed that the launched application process received the intended library, language, fixture, and debug-command arguments. A late LLDB attach timed out before it could read UserDefaults. The diagnostic itself exited 65 at 14:45:58 UTC.

The test's debug file is in the UI-test runner's container. A manual run had used the application's own container. This is an **unconfirmed hypothesis**, not an established root cause. No speculative path patch or longer test timeout was committed. The canonical test commit only retains the existing cancellation confirmation/restart acceptance method, which had previously lived as an evidence overlay.

The host was under material runtime pressure: at 14:51:26 UTC the bounded snapshot recorded 2,270 processes, load averages 180.19/491.90/480.27, and 7,167.12 MB swap use. Several ReportCrashService instances consumed high CPU, and eleven other simulators were booted. A preceding sample had 2,489 processes and load averages 359.91/639.66/520.51. This is host evidence, not evidence of a Notebook product defect.

Only this worker's simulator `51231720-0D9C-4B0A-9B0B-26D842FB3E3F` was parked, after its diagnostic ended, exit 0. Other project simulators were left to their owners. No further speculative UI execution or final application build was started under this pressure.

## Remaining acceptance and safe resumption

1. Integrator pins the final Notes external-provider + editor SDK source SHA and cherry-picks the canonical cancellation acceptance test if required.
2. Confirm the Mac can support the build and coordinate other active simulator owners; do not stop their work or remove their caches.
3. Use one managed, isolated application build-for-testing for that exact source. Record source readback, toolchain, build command, exit status, app/framework hashes, and managed cache plan. Run the focused English/controls/cancellation acceptance once.
4. If the debug channel still fails in a stable environment, obtain a bounded runtime observation that distinguishes launch-default handling from command-file container access before changing the harness. A timeout alone is not a root cause.
5. Resume the five-note S07 content-refresh gate only after the native Shortcuts helper/interactive session is functional. Preserve the uncertain lease; do not infer that a stale heartbeat authorizes replay. Verify the append against independent Notes content and persisted content, including unchanged attachment hashes.
6. Keep physical iPad, locked/background/force-stop/notification-resume, interactive Live Activity, and real Nextcloud/WebDAV file-provider permission tests as **external gates** until an appropriate device/provider is available. For each, record source/build, device/OS, committed cursor and pending lease before interruption, actual stop/restart action, post-resume logical IDs/receipt count/content hashes, and any user-granted permission changes. Notification scheduling alone is not Shortcut execution.

## Evidence locations

Mac:
- `/Users/m1/builds/notebook-store-performance-ba65eb1/` — original writer and completed readback.
- `/Users/m1/builds/notebook-hebrew-release-20261127/validation/native-20261201/NormalControls-1e6abbf/` — original fixture and supplemental native receipts.
- `/Users/m1/builds/notebook-pro01-native-6eeff75-20261201/` — staged source, source manifest/readback, no accepted final build.

Google:
- `/mnt/development/projects/evidence/pro-01-native-acceptance-20261201/native-gates/` — bounded copied raw receipts and manifest.
- `/mnt/development/projects/agent-workspaces/notebook-pro-01-native-20261201/` — this evidence branch.
- `/mnt/development/projects/agent-workspaces/notebook-pro-01-native-ui-20261201/` — canonical cancellation test branch.

The adjacent [native evidence directory](PRO-01-Native-Acceptance-20261201-Evidence/) contains the small, original receipts and a SHA-256 manifest. Larger XCResult/raw logs remain in the named native locations. The closed-scope archive receipt below records their verified encrypted retention.

## Closed-scope encrypted archive receipt

The completed writer fixture, readback, supplemental S07 receipts, restoration and diagnostic XCResult were archived and independently verified by the existing archive helper at 2026-12-01T15:07:48Z. The final integrated application is a later, distinct source scope and is not claimed by this object.

- Remote: dev_archive_crypt:evidence/Notebook/pro-01-native-closed-20261201/pro-01-native-closed-20261201.tar.gz.
- Artifact: 20,806,689 bytes; SHA-256 0767734b9e86fde51a8e092e7d9ac7172ee451fed9de049f14ec23853bdbd70b.
- Payload: 10,072 files, 25,823,913 logical bytes; the object includes its per-file SHA-256 manifest.
- Helper result: VERIFIED_OFFLOAD_OK; local files were retained. No space reclamation is claimed.
- Mac free disk after upload: 62,404,747,264 bytes.
- Small original receipts are retained in PRO-01-Native-Acceptance-20261201-Evidence/Archive/.
