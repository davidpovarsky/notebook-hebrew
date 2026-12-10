# Nextcloud and local storage: remaining acceptance — 10 December 2026

## Decision

The accepted Nextcloud source is recovered unchanged. No further product change or repeated component run is justified by this audit. The useful independent next work is a small **local application picker/document cohort**, using fresh writable copies of the four existing F-FILES fixtures. Actual Nextcloud File Provider and WebDAV acceptance remain open.

This was a GCP source/evidence review only: no Mac or GUI access, provider configuration, network connection, native test, archive operation or user-content change. The machine receipt is [SOURCE-AND-GATES.json](Evidence/Storage-Acceptance-Recovery-20261210/SOURCE-AND-GATES.json).

## Exact recovery

Original fix: `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1`. Frozen tested application: `f0b1de974750e5430bdfc747a3568e60aaba4f57`. Reviewed root snapshot: `9b6cad6c07eb1a78414e12e8e46bd3e7a6bd2703`.

All seven engine, manager, WebDAV client, settings view and test blobs match d729 exactly at f0 and the reviewed root snapshot. d729 restores one owned synchronization task, cooperative pause without early ownership release, forwarded parent cancellation, persisted pause, suppressed automatic restart and explicit resume. The WebDAV engine and its file/checkpoint contract are unchanged.

The separate file-picker restoration `54516abc460df9fd648e22d966d6072d1accdd30` is integrated as `39d6a0b0e54afe8dd9c49bd071d71b15d979cf57`. A supported document returned by the folder picker reaches the existing `openChosen` path; the original picker URL's scope is retained, and folder bookmarks/renewal remain. The current Workspace blob is `7d87da4de494f3ae73aabf7efbb3343972f2ef3d`.

## Evidence to retain without rerunning

| Evidence | Accepted scope | Boundary |
| --- | --- | --- |
| Original d729 two native lifecycle methods; raw log `930b8425bacda975b20b4f0483bd1a7fbc2dc375d07ece1fc4ba392e0920e174` | Owned pause/cancellation, explicit resume and persisted pause. Original recovery receipt and verified archive remain referenced. | Component tests; no live account or GUI. |
| Current f0 native suite: 10 passed, zero failed/skipped; result `a352f4708bd95635197f16282d4de944c1c05dd895216b6a40f6e751f5d7bbb9` | Four Location tests and two Nextcloud manager tests are included. The raw log/result/closure were independently read from the retained `2dcefb54…` capsule in this audit. | Not a new execution. Other four cases are Live Activity component tests. |
| Original 13 Nextcloud engine + six WebDAV tests | Historical unchanged-source fixture evidence for conditional transfers, conflict preservation, interruption, paths, bounds and HTTP parsing. | Mock DAV/URLProtocol fixtures, not a real server; no new raw restoration or execution claimed here. |
| Mac windows, 18:10:55–18:22:00 UTC | Four genuine windows, distinct/same-name documents, edit/save/readback and cold reopen. | Open dispatch used DebugRemote, not the native multi-selection picker; same-file conflict and bookmark authorization not established. |
| Mac PDF/scale, 18:43:54–18:59:29 UTC | Real 3/16/64-page PDFs and zoom, 24 PNG resources, exact 25,205,373-byte PDF import, 1,000-note search/edit/save and cold reopen. | Local app only. Sidebar gap remains open; no provider, offline/reconnect or endurance acceptance. Its encrypted upload failed quota; local/GCP custody remains verified. |

The early recovery document's `NOT_RUN` label for the four Location methods is a dated preparation state. The later actual f0 result above supersedes that execution gap. Recovery200 attempts 01 and 02 each verified zero cycles; they do not add document lifecycle coverage.

## Platform boundary that controls the next test

The actual Debug QA app has no `com.apple.security.app-sandbox` entitlement, as documented by the closed Mac QA build receipt. No entitlement or signing change is proposed.

On macOS, `FileWindow.choose()` creates `NSOpenPanel`, enables multiple selection, and sends selected notes directly to `FileWindow.open`; folders go to `Workspace.openFolder`. On iOS, `FileOpener.choose()` uses `UIDocumentPickerViewController` with `asCopy: false` and multiple selection, then calls `Workspace.openChosen`. That path records individually kept files and their bookmarks, and `resolveKeptFiles` restores them later.

Consequently, a successful local Mac picker/reopen run can qualify the Mac application path. It cannot prove the iOS File Provider or security-scoped bookmark contract. A DebugRemote open also cannot establish that the original system picker granted access.

## Small independent app checks available from existing fixtures

All entries below are **proposed, not executed** by this audit. They require a new finite GUI/resource allocation and exact app/PID ownership. Existing goldens and previously accepted writable evidence remain immutable; copy only the needed fixture files into a fresh owned namespace.

| New check | Concrete action and evidence | Coverage limit |
| --- | --- | --- |
| Native Mac multi-selection | Use File → Open to select fresh copies of `he.md`, `en.md` and `mixed.adoc` together. Capture the real panel selection, exact resulting document paths/bodies and distinct identities; include `sub/he.md` through a second explicit selection if the panel cannot select across folders. | New native-picker coverage; not FP-01. Do not count tabs as separate OS windows. |
| Native picker cancellation | Open the same real panel and Cancel. Compare the pre/post owned document set and fixture hashes. | Local cancellation only, no server operation. |
| AsciiDoc save/Undo/Redo | Open the fresh `mixed.adoc` copy via the native picker, insert one unique token, perform the visible Undo/Redo route, save once, then qualify exact disk and cold UI readback. If a write outcome is uncertain, read back before any retry. | Adds uncredited AsciiDoc/edit-command coverage. Coordinate with PRO-01 for editor behavior; no same-file conflict contract is inferred. |
| Local folder removal without deletion | Add only a fresh synthetic folder through the original UI, then remove that location with the existing command. Verify file bytes remain and already opened documents remain the intended local files. | Local location metadata/content preservation only. This unsandboxed app cannot qualify revoked authorization, independent grants or provider unavailability. |

The four original F-FILES total **420 bytes**. Their recorded and freshly read GCP SHA-256/size values all match manifest `129e741303f5a5471f2e0bbe3b014915e493be31540a73f74745ee3b2c8402cd`. GCP golden root: `/mnt/development/projects/evidence/notebook-sync-quality-d2f85ca0/local-fixtures-01`. Existing Mac2 golden copy: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/fixture-custody-mac2-01/fresh-extraction/local-fixtures-01`. These paths identify retained fixtures; this audit did not query the Mac.

The prior library under `fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library` is already accepted evidence and must not be reused as a mutable new test area. No preparation or new app run was dispatched.

## Gates still external or separately owned

| Canonical gate | Required acceptance | Present status |
| --- | --- | --- |
| FP-01 | Real configured Nextcloud provider, multiple selection and supported-file fallback. | Open. Mac1's earlier configuration audit found no Nextcloud app in the inspected application directories and no saved connection in two inspected domains; its failed pluginkit query does not prove global provider absence. |
| FP-02 | Individually granted file and folder, relaunch/reboot, same identity and successful provider-backed save. | Open. Current local unsandboxed Mac evidence cannot close it. |
| FP-03 | Provider folder unavailable while independent file grants survive, explicit error/draft preservation and reconnect readback. | Open. Removing a local sidebar location is only a narrower preliminary check. |
| DAV-01 | Existing authorized synthetic WebDAV collection: conditional round trips, offline edits, concurrent server edit and explicit conflict resolution. | Open. No test account/collection was supplied or configured by this lane. |
| DAV-02 | Pause an actual WebDAV operation, retain the writer until cancellation ends, relaunch paused, resume from real checkpoints and recover from unavailable server. | Open. Manager tests remain valid but do not exercise a live operation. |

Task [1220973374452024](https://app.asana.com/1/1219597879016953/project/1220940805360104/task/1220973374452024) was reread with both comments and zero subtasks using the supported comment limit 50; it remains incomplete, modified at 2026-12-10T18:53:40.439Z. Its later PRO-02 text agrees with these boundaries. Use the existing [full acceptance matrix](https://github.com/davidpovarsky/notebook-hebrew/blob/9b6cad6c07eb1a78414e12e8e46bd3e7a6bd2703/Documentation/QA/Notebook-Full-App-Physical-Acceptance-20261210.md) for FP/DAV IDs, rather than creating another broad checklist.

Existing component campaigns, four-window acceptance and PDF/scale acceptance need no repeat. Offline/reconnect, hundreds of lifecycle cycles, 2/8/24-hour full-app workloads, iOS/Split View, same-file conflicts and physical-device acceptance remain separate coordinator-owned gates.
