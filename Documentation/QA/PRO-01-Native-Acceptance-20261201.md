# PRO-01 native acceptance checkpoint — 2026-12-01

Reporter: PRO-01-native-acceptance. Conversation: `conv-3b3f1c5888e048daa80dd707b6a202fc`.
This checkpoint records completed native builds, accepted observations and unresolved gates. It does not claim a new release, TestFlight upload or physical-device pass. Compilation, focused simulator UI results and external acceptance are reported separately.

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
| Whole-application build baseline | `718d21f2127c0b2e561f807f2ffed81f202e3ca8` |
| Final accepted application compile | `e1377cc254eec70c45231b28285c4273b6268164` |
| Final iPad confirmation test-only correction | `9c7df14b4281919d281388bf7cb0e12509e96161` |

The initial e853/6ee staging contained 830 verified files and was not compiled while the product pin was still moving. The final accepted application source is e137, preceded by the whole-application build at 718. The later 9c7 revision changes only the cancellation UI test. Exact native results and provenance follow.

Canonical work and Git are on Google Cloud. Native execution and raw logs are on Scaleway Mac. This worker alone owns the 10,000-note readback and final Notes controls application acceptance; the editor worker owns its focused SDK tests. PRO-03 owns final integration/release.

## Integrated iOS build and focused UI acceptance

All times below are UTC. These are native simulator `build-for-testing` results; they are not distribution archives or TestFlight uploads.

| Gate | Exact source | Observed result |
| --- | --- | --- |
| Whole application, editor UIKit seam, performance integration | `718d21f2127c0b2e561f807f2ffed81f202e3ca8` | **PASS**, exit 0 at 15:35:44.727038, 167.570877458 seconds |
| Final editor committed-save API and public Apple Notes import facade | `e1377cc254eec70c45231b28285c4273b6268164` | **PASS**, incremental build exit 0 at 16:08:14.556906, 97.527291416 seconds |
| iPad confirmation test correction only | `9c7df14b4281919d281388bf7cb0e12509e96161` | **PASS**, test-harness incremental build exit 0 at 16:28:36.708973, 24.453730583 seconds; app and NotebookKit binaries identical to e137 |
| English settings, committed progress, running/completed controls | e137, `testEnglishSettingsAndCommittedProgress` | **PASS** |
| Hebrew settings, paused Resume, Advanced recovery surface | e137, `testHebrewSettingsAndRecoveryControls` | **PASS** |
| Cancellation, retained active claim, explicit retirement/restart surface | e137 then test-only 9c7 | **OPEN**. Initial test failed on the native iPad dismissal assumption. Corrected test subsequently failed during startup before reaching the control. |

The e137 invocation executed three tests: two passed, one failed, zero skipped, exit 65 at 16:19:43.414845. It used the fresh, owned iPad Pro 11-inch (M5/12GB) simulator `ACBF9137-D9FD-4037-99AE-7ECAA474C4DE`, iOS 27.0 (24A434). All three initial startup paths reached their fixtures. English and Hebrew results are accepted at that source and were not repeated.

The cancellation failure at `NotesSyncWave3UITests.swift:61` expected the Hebrew `role: .cancel` action to appear as a button. The actual accessibility tree contained the destructive action and a native popover dismissal region. Apple's [confirmationDialog documentation](https://developer.apple.com/documentation/swiftui/view/confirmationdialog(_:ispresented:titlevisibility:actions:message:)-2s7pz) specifies tap-outside dismissal for regular-size iOS presentations. The canonical test-only correction requires the affirmative action, dismisses the native popover when appropriate, and checks that dismissal retains the running or cancelled state. Compact presentations continue to use their explicit cancel button. No product control was removed and no timeout was increased.

Only the affected cancellation case was invoked after that correction. It ended at 16:31:45.098163, exit 65, zero passed/one failed/zero skipped, 94.982863250 seconds wall time. The debug channel did not produce `ready`. The diagnostic attachment records requested Hebrew/library/fixture/debug arguments, an English welcome screen, and no response log. It records requested launch arguments, not independently observed process arguments or the app's runtime UserDefaults domain. The corrected popover path was not reached and is not marked passed.

At 16:36:54.492140 the bounded host snapshot recorded load averages 351.8618/293.0532/312.2153; a `simctl get_app_container` query timed out. Direct metadata inspection of the owned simulator found the three earlier successful synthetic libraries and no directory for the failed launch. Read-only review of the canonical launch/bootstrap code at c2189b975e27d403fab13215070a31a96658a8eb found no causal reset or argument-parsing defect. The reviewed production files are byte-unchanged from e137; see Final-App/startup-code-audit.json. The startup gate is therefore **environment/bootstrap blocked with no proven specific platform root cause**, rather than a product fix claimed without evidence. No further unchanged UI test was dispatched under that pressure.

### Exact build provenance

- Xcode 27.0 (27A266a), Swift 6.4 (`swiftlang-6.4.0.34.1 clang-2100.3.34.1`).
- Source readback: 875 tracked files at 718; 889 at e137; 889 at 9c7; zero mismatches for each accepted build.
- Managed workspace: `/Users/m1/builds/notebook-pro01-native-718d21f-20261201/source`. Its name preserves the baseline run; `CURRENT_SOURCE.json` and revision manifests identify the current source, 9c7.
- Managed DerivedData and source dependency cache key: `bb927e43bab4515a7281b904`. No other worker's mutable cache was used.
- e137 and 9c7 app binary SHA-256: `1f0b3540422d223c2aeeb556a75ec7082c63e0ced12e5e99ea9d61744b22241d`.
- e137 and 9c7 NotebookKit framework SHA-256: `103f3617aa8a72e8a1d9b540279cf7b9578117dd0afe265331ec41bd6fce70e0`.
- Build log SHA-256: 718 `e383ef7a1f6f2e0204ca960658ffbe6fc4c638a559f779b96606ce09c7cd02ae`; e137 `ceb21c2b78296a24d309c8e5f578e7d9b2d5a861896514d22c2efc1da65bd735`; 9c7 `fc6d5ad8987d65a9b8d637f364790fe73f992ea56561fe258f1f4e5399f69ac1`.
- UI log SHA-256: e137 `66cadf2fe402cf1fbb05c8c7372ce9b86a75d26cffca6d75e18e667003b911a0`; 9c7 `142a98c40608b05ce7b4b8859e7be987fd96770036e03b7181f6acfee4964fa8`.

The exact commands and toolchain/cache plans are preserved in the adjacent `Final-App` receipts. The native build used the managed wrapper with scheme `NotebookUITests`, Debug, `generic/platform=iOS Simulator`, `-jobs 2`, arm64, ad-hoc signing, resolved-package-only settings and `-skipPackageUpdates`. The final correction changed only the UI test file; its build recompiled the test target.

Initial dependency resolution failures (exit 74 before compilation) are preserved. The private iTorahShortcutsKit pin `927141c25475f99a0f2a5e1b4e2318005bc99fa1`, tree `11ac0a44aa7e7313c8d73576b5f99a586348aa78`, was verified and copied into independent owned caches with `git clone --mirror --no-hardlinks`. No new credentials, broad permissions or shared mutable cache were introduced. The e137 download-cache rotation was traced to an evidence-only copied `Package.swift`; the integrator separately renamed that documentation artifact for future routing, without changing the accepted app graph.

The native iOS compile covers the actual Notebook editor UIKit code and public import facade. It does not substitute for embedding the SDK in Otzaria/Pinkha, testing an external provider on-device, or accepting background/locked Shortcuts behavior. The SDK owner retains the separate focused SDK acceptance receipts.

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

Only this worker's simulator `51231720-0D9C-4B0A-9B0B-26D842FB3E3F` was parked, after its diagnostic ended, exit 0. Other project simulators were left to their owners. At that checkpoint no further speculative UI execution or final application build was started under the observed pressure. The later managed builds and focused UI results are recorded above.

## Remaining acceptance and safe resumption

### Focused cancellation gate

PRO-03 should integrate the canonical test-only correction `9c7df14b4281919d281388bf7cb0e12509e96161` with the chosen application source. Reuse the accepted English/Hebrew results when the relevant product code is unchanged. After shared-host owners establish that the simulator is responsive, record a current bounded preflight and invoke only:

```text
-only-testing:NotebookUITests/NotesSyncWave3UITests/testNativeCancellationConfirmationAndRestartSurface
```

Use the matching accepted `.xctestrun` and a new result-bundle path. The existing command and exact simulator identity are in `Final-App/9c7df14/ui-run.json`. If startup fails again, capture actual process arguments and runtime UserDefaults/debug-file access before choosing a fix. Do not infer a root cause from a timeout, raise the timeout cosmetically, or silently label the corrected test passed. The current accepted application binaries do not require another full build merely to retry a test after the environment recovers.

### Guarded continuation of the isolated S07 fixture

The original import-only QA configuration and original application have already been restored. **Do not run the five-note scoped shortcut against that restored destination.**

1. Record and back up the currently restored configuration exactly, including direction and automatic-sync state. Keep bookmark/configuration bytes in the private fixture evidence, not a public Git report. Verify the prior app and candidate hashes against the restoration receipt.
2. Require a functioning interactive Shortcuts helper/session before dispatch. The earlier direct service context had no GUI helper, and the bounded GUI attempts made no progress. Do not launch a fourth unchanged attempt merely because time has passed.
3. Re-establish the existing isolated fresh destination `F97C6F1C-1BC2-432F-9A7D-9E5FFFBEE7CE`, automatic sync false, and the exact guarded candidate `NormalControls-1e6abbf/Notebook Hebrew QA1e6.app` using the saved fixture setup guards. Its destination is `/Users/m1/Downloads/Notebook SDK 1e6 Fresh Acceptance 20261201`; session `96ABFE73-54BD-427B-BC32-FCC1F096C0AA` remains waitingNext at 3/5. If accepting a different app source, record that new candidate separately instead of relabelling the old native evidence.
4. Verify both Find Notes actions still restrict the source to exactly the original five synthetic notes. The signed scoped shortcut is `Notebook S07 Marker Replay Scope QA 1e6`, UUID `B50EB809-BC8E-4BE1-8D1D-751962C9DC96`, SHA-256 `e1dc7ac0b79234d591148173b1c6e7d26a90e944363e4f229559485dfab456e0`. A separate destination does not itself isolate the Notes source.
5. Preserve the uncertain outbox operation `17F90528-7D64-4CA2-B9A8-C0B7DCC85589` and its lease. Do not release, reset or ACK it, or infer completion from stale heartbeat/timeouts. The separately ACKed append `91851ECF-6B9A-4327-B0ED-4A66F49BBE2E` needs independent refreshed-content verification; its ACK is not that verification.
6. Read back the actual synthetic Notes body and the persisted Markdown independently. Require one expected append marker/body, unchanged logical Note ID, retained original body, and unchanged PNG/PDF hashes. Record a distinct controlled same-creation-timestamp identity fixture before claiming that separate gate; the old pair does not satisfy it.
7. Restore the backed-up original QA configuration/application through the existing guarded `restore_prior_qa` helper. Recheck exact configuration bytes, import-only direction, automatic sync false, all original QA state/files, and the fresh uncertain operation. Preserve new raw receipts even when a step is blocked.

### Physical iPad and real provider gates

Use the existing [physical iPad execution guide](Physical-iPad-Acceptance-1.5.1.md). The inspected file contains **22 numbered rows**, and its header identifies historical 1.5.1/build 2026120101. Before execution, bind a new run record to PRO-03's actual selected source SHA, version/build, signed shortcut hashes, device/iPadOS, tester and UTC times. The historical guide's TestFlight availability is not acceptance of this new source.

| Guide rows | Outstanding execution |
| --- | --- |
| 01–09 | Actual installed App Intent discovery, 201-note batches, persisted checkpoint/ACK interruption boundaries, pause/restart/reboot and concurrent triggers |
| 10–13 | Real Receive/Return chain, supported background/locked behavior, interactive Live Activity and permission-disabled fallback |
| 14–17 | Native outgoing create/append through the real controls, lost-ACK boundaries and ambiguity refusal |
| 18–20 | Real Nextcloud File Provider multiple-file selection, independent grants/bookmarks after relaunch/reboot, parent revocation/network loss and draft preservation |
| 21–22 | Actual narrow iPad windows, accessible/Hebrew/English layout, appearance/text-size checks and the guide's concluding restoration checks |

These device/provider gates remain external and unpassed. Direct WebDAV/package tests, simulator settings screenshots and ad-hoc iOS compilation do not close them. For each attempted row retain the observed result, exact interruption action, committed cursor/receipt/lease before and after, logical IDs/content hashes, permissions changed and restoration. Notification scheduling is not evidence that a Shortcut executed. PRO-03 owns final integration, distribution and the acceptance record.

## Evidence locations

Mac:
- `/Users/m1/builds/notebook-store-performance-ba65eb1/` — original writer and completed readback.
- `/Users/m1/builds/notebook-hebrew-release-20261127/validation/native-20261201/NormalControls-1e6abbf/` — original fixture and supplemental native receipts.
- `/Users/m1/builds/notebook-pro01-native-6eeff75-20261201/` — historical staging only.
- `/Users/m1/builds/notebook-pro01-native-718d21f-20261201/` — accepted baseline build and exact source manifests.
- `/Users/m1/builds/notebook-pro01-native-718d21f-20261201/revisions/e1377cc/` — final application build, initial UI3 result and XCResult.
- `/Users/m1/builds/notebook-pro01-native-718d21f-20261201/revisions/9c7df14/` — test-only compile, targeted failed startup, attachments, environment observation and owned-simulator shutdown receipt.

Google:
- `/mnt/development/projects/evidence/pro-01-native-acceptance-20261201/native-gates/` — bounded S07/diagnostic copied raw receipts and manifest.
- `/mnt/development/projects/evidence/pro-01-native-acceptance-20261201/build-{718d21f,e1377cc,9c7df14}/` — source-bound native build/UI raw logs and transfer manifests.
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

## Final simulator disposition

The final owned simulator `ACBF9137-D9FD-4037-99AE-7ECAA474C4DE` was safely shut down at 16:43:25.497704 UTC, exit 0, with device state 3 → 1. Its completed test process PID was absent before shutdown. Other simulators were not touched. See `Final-App/9c7df14/park-simulator.json`. No further test run or product workaround was performed after the host-pressure/bootstrap failure.

## Closed e137/9c7 archive: locally verified, remote offload pending

The distinct source-scoped iOS evidence object was packaged with macOS bsdtar `--acls --xattrs --fflags` and restored into a new local directory. Every one of its **833 entries / 649 regular files** matched the recorded regular-file SHA-256, symlink target, permission bits, file flags, all extended-attribute hashes and ACL entries. The original source artifacts remained unchanged. Extended attributes were observed through the Darwin SDK's `listxattr/getxattr` APIs with no-follow/compression visibility; ACLs were read through the native CLI. An earlier preparation failure caused by Python's unavailable `os.listxattr` is retained. The global archive helper/verifier was not changed.

- Payload: **268,458,777 logical bytes**; artifact: **103,756,552 bytes**.
- Artifact SHA-256: `0b69f3120c59f85d5fe31a3fe9ad90ea0e78d64e70f27f242a463d744806ef16`.
- Mac artifact: `/Users/m1/builds/notebook-pro01-ios-e137-9c7-20261201/pro-01-ios-e137-9c7-20261201.tar.gz`.
- Independently verified Google copy: `/mnt/development/projects/evidence/pro-01-native-acceptance-20261201/ios-e137-9c7-archive/pro-01-ios-e137-9c7-20261201.tar.gz`; exact size/hash verified at 17:03:13.240622 UTC.
- Intended encrypted destination: `dev_archive_crypt:evidence/Notebook/pro-01-ios-e137-9c7-20261201/pro-01-ios-e137-9c7-20261201.tar.gz`.
- **Remote status: not verified.** The single `archive-object.py put` ended at 16:57:59.666890 UTC, exit 2, because Google Drive returned HTTP 403 `RATE_LIMIT_EXCEEDED` for the shared client's query quota. This was not an observed exhaustion of the user's storage capacity.
- The source-scoped archive contains native build/UI receipts, XCResults and closed ad-hoc simulator Products. It does not reupload the separately verified 10,000-note/S07 object, include credentials, or claim a new distribution build.
- Local originals, the portable object, local restore proof and verified Google copy were retained. No space reclamation is claimed.

The adjacent `Final-Archive` directory preserves the exact failure, copy receipt, manifest reference, restore recipe and scoped archive driver. When the archive owner resolves the query quota, reuse this immutable object and verify the helper's readback result; there is no reason to rerun a native test or rebuild this closed source scope for that transfer. No new OAuth configuration or quota-changing action was performed.

The lightweight host observation at 16:59:54.012126 UTC recorded load 446.7764/360.0952/331.1582 and 178,038,280,192 free bytes, with this worker's simulator already shut down. Later SDK source changes require their own source-bound compile receipt; the e137/9c7 results remain attributed to their original sources.
