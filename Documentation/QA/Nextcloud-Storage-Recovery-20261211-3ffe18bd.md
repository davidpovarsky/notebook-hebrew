# Nextcloud and storage recovery — 11 December 2026

## Decision

The existing Nextcloud fixes and accepted component evidence remain reusable. This read-only recovery found **no authorized live QA endpoint or ready isolated Nextcloud server** in the checked records and known GCP runtime locations. No product fix or repeated component test is justified by this finding. Actual provider and WebDAV application acceptance remain open.

The source snapshot was `ab224c2073c46ffb983faa042f499ea92ba2aae6`. Observations were made on GCP between 08:47 and 08:54 UTC. No Mac query, native run, account/Keychain read, endpoint request, install, download, service start, cleanup or shared-provider activation occurred. Root owns the separate release and native scheduling. The task is [Nextcloud 1220973374452024](https://app.asana.com/0/0/1220973374452024).

## Source and evidence to retain

All seven Nextcloud engine/manager/client/settings/test Git blobs match original fix `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1` exactly. The precise mapping is in [OBSERVATIONS.json](Evidence/Nextcloud-Storage-Recovery-20261211-3ffe18bd/OBSERVATIONS.json).

| Existing evidence | Accepted scope | Limit |
| --- | --- | --- |
| f0 native10: Location4 + Nextcloud manager2 | Original picker-URL/bookmark logic and pause/cancellation writer ownership | Component methods, not a real provider picker or server |
| Historical NC13 + DAV6 | Engine and DAV transport fixtures | Mock/in-memory transport, not a Nextcloud account |
| d729 native2 | Real native manager test execution at original source | No new run needed while blobs remain exact |
| native49 at 3cc84a82 | 49 distinct SDK external-destination/recovery methods | Separate isolated provider fixture; not current shared-provider activation |

The accepted f0 component RESULT is `a352f4708bd95635197f16282d4de944c1c05dd895216b6a40f6e751f5d7bbb9`; physical closure is `7154cd07d5269bb4ae75577bebb716c7537244d98ffe1172a20b0589f842c205`. Its retained capsule is `/mnt/development/projects/notebook-native-evidence-d2f85ca0/notebook-native-1436-f0b1de97-d2f85ca0.tar.gz`, SHA-256 `2dcefb54fff2b814c4cdd387e3fcc62e832f4d7d80dd4cc00b3402127183e91b`. The earlier preparation document's Location4 NOT_RUN is superseded by that actual result.

Existing restoration and remaining scope are documented in [Notebook-Storage-Acceptance-Recovery-20261210.md](Notebook-Storage-Acceptance-Recovery-20261210.md) and [Nextcloud-Provider-Feasibility-20261210.md](Nextcloud-Provider-Feasibility-20261210.md). Prior four-window, PDF and scale acceptance is not repeated. A DebugRemote-opened document is not evidence of a real multi-select picker; an unsandboxed Mac app does not establish iOS security-scoped provider access.

## Actual endpoint and server readiness

The current Nextcloud task was read with its two comments; last modification is 2026-12-10T18:53:40.439Z. It retains BLOCKED_EXTERNAL and supplies no scoped QA account/endpoint. See the [saved task snapshot](Evidence/Nextcloud-Storage-Recovery-20261211-3ffe18bd/ASANA-NEXTCLOUD.json).

The scoped search covered current root/storage source, the two historical Nextcloud directories, relevant configuration filenames and three archive indexes. It found documentation/test placeholders, not an authorized QA endpoint or cached real server. `Tools/readme-images/compose.py` is an image-composition script, not a container deployment. This is a bounded finding, not a claim about every file or account.

At 08:47–08:49 UTC, GCP had no Docker, Podman, PHP, SQLite CLI, MySQL/MariaDB, Redis, nginx, Apache or Caddy executable in the inspected path, no matching server/container process, and none of the checked standard runtime sockets/storage/Nextcloud directories. Python alone does not provide a real Nextcloud server. Official [Nextcloud system requirements](https://docs.nextcloud.com/server/stable/admin_manual/installation/system_requirements.html) require a PHP/webserver/database stack; SQLite is documented for testing/minimal instances. No runtime or image size was measured, so no installation resource forecast is asserted.

The one requested mount check at **08:54:20 UTC** found `/`, `/tmp` and `/mnt/development/projects` on **the same device 2049**, each reporting **1,080,389,632 available bytes**. Moving staging to `/tmp` would not add capacity. This is a dated observation, not a new fixed disk threshold. No installation/download/service proposal is made.

The existing app requires an HTTPS base URL, actual user ID, existing accessible folder and app password. It preserves normal certificate validation, refuses redirects and uses `/remote.php/dav/files/<user>`. It stores credentials in Keychain with `AfterFirstUnlockThisDeviceOnly`; the preference name is `nextcloudConnection.v1`. No credential values were inspected. See [Nextcloud-Sync.md](../Nextcloud-Sync.md) and the official [authenticated DAV namespace](https://docs.nextcloud.com/server/stable/developer_manual/client_apis/WebDAV/basic.html).

## Smallest next actual application cases

These cases await an existing authorized HTTPS QA endpoint, a dedicated synthetic collection, secure account provisioning and a fresh root native allocation. A real File Provider must also be configured on the target device for FP cases. A WebDAV server alone cannot close FP acceptance.

| Gate | Bounded application action after prerequisites | Required observation |
| --- | --- | --- |
| FP-01 | Use the actual picker for multiple files and file/folder fallback, with fresh copies of F-FILES | Selected URLs and distinct document identities/content; no substitution by programmatic open |
| FP-02 / FP-03 | Preserve separate file/folder grants through cold reopening; make only the dedicated provider fixture unavailable and reconnect | Durable bookmarks/provider save, separately granted files still accessible, draft preservation and truthful errors |
| DAV-01 | In the original app settings, connect only the dedicated QA collection; import/export a small synthetic note, then a local edit and an independently prepared concurrent server edit | Actual conditional HTTP success/readback and ETags; conflict sibling preserves both versions; offline/reconnect retains data |
| DAV-02 | Pause one real in-flight fixture transfer, wait for its writer to drain, relaunch while paused, then explicitly resume | No early ownership release, paused persistence, same checkpoint/identity and no duplicate or uncertain-write replay |

The four existing F-FILES goldens total 420 bytes. Their manifest is `129e741303f5a5471f2e0bbe3b014915e493be31540a73f74745ee3b2c8402cd`, at `/mnt/development/projects/evidence/notebook-sync-quality-d2f85ca0/local-fixtures-01`. A future admitted native case uses fresh writable copies; neither these goldens nor the already accepted prior app library is reused as mutable input. A specific real endpoint is required before selecting server-side mutation controls or final executable resource bounds.

## Native49 and the shared-destination boundary

Evidence commit `2a28dcf3210e95d1dd8c83144305016092f4f0b3` records the original 49/49 cohort at `3cc84a82fa04c40cb7994dc7e70bfa0c493b6344`. Original [recovery report](https://github.com/davidpovarsky/notebook-hebrew/blob/2a28dcf3210e95d1dd8c83144305016092f4f0b3/Packages/NotesSyncKit/EXTERNAL-RECOVERY-20261209.md) and its verified encrypted upload/restore remain evidence. Cohorts overlap and must not be summed. This is unrelated to the historical 49-action Shortcut failure.

Against the original 28-file manifest, current root retains **18 exact Git blobs/index modes, five changed files and five absent files**:

| Relation | Paths, relative to Packages/NotesSyncKit |
| --- | --- |
| Changed | Sources/NotesRichImport/NotesRichArchive.swift; Sources/NotesSyncKit/NotesSyncBatches.swift; Sources/NotesSyncKit/NotesSyncEngine.swift; Sources/NotesSyncKit/NotesSyncModels.swift; Tests/NotesSyncKitTests/NotesSyncBatchTests.swift |
| Absent | EXTERNAL-RECOVERY-20261209.md; Sources/NotesSyncKit/NotesSyncExternalCommit.swift; Sources/NotesSyncKit/NotesSyncExternalDestination.swift; Tests/NotesSyncKitTests/NotesSyncExternalCompatibilityTests.swift; Tests/NotesSyncKitTests/NotesSyncExternalDestinationTests.swift |

The initial byte-plus-filesystem-mode comparison is retained with its qualification: existing GCP working files are 0664 while their Git entries are 100644. Its zero combined matches was not zero byte matches. No permissions were changed. Historical native49 remains acceptance of its original isolated source, not current-root coverage or a reason to auto-merge a historical branch.

The canonical [NotesSyncKit task](https://app.asana.com/0/0/1221060790677031) retains source-ID handoff/ACK comments `1221142461995069`, `1221142458934546` and `1221142475996278`. Before isolated restoration or shared activation, PRO-01 must identify:

1. The current provider/host source SHA and entry point for account/network/Space + provider/workspace/sourceNamespace/**originalSourceID**, preserving exact UTF-8 and refusing absent genuine original IDs.
2. The current capability, durable ACK level, CAS, idempotent recovery and old-writer drain/ownership contract. The ledger's computed sourceID cannot substitute for native identity; localDurable, verifiedReadback and remoteReplicated remain distinct.
3. The separately selected fresh external schema-v3 state directory and isolated native fixture. Existing state-v1/session-v2/entry-window-v2 ledgers cannot be adopted or reset.

No SDK/product source, current release input, shared authority, ledger or user content changed. All remaining live gates are explicitly open.
