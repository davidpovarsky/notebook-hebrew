# Notebook main-app shared transport signing plan — 10 December 2026

## Current scope and ownership

This is a reviewable integration plan, with no production entitlement/profile/provider mutation. PRO-01 owns composition and the shared document contract; PRO-02 owns the Notebook signing preparation lane. The original Notebook release owner's explicit handoff is still pending, so production merges, Archive and upload remain gated independently.

PRO-01 target handoff `msg-49b3132afeff4c1498a48ddb5d7cfe16` is bound to Notebook `f206f7a9747022e76d00fe34d374fc3ef12efb11`. Its target/package files match the protected QA source `d2504b121d6b307f5cfd97bc01b01083480fc79a`. The proposed future consumer is the **main Notebook target only**, bundle `com.davidpovarsky.NotebookHebrew`.

No production call site currently constructs NotebookEditorMiniAppsPicker, NotebookMiniAppConsumer, MiniAppBridgeStore or HanlinMiniAppsLibrary. Existing component tests are not production composition evidence. The existing main NotebookMiniAppsHost rich-document route is separate from shared transport.

## Exact original contracts

Pinned Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0` declares `group.com.itorah.shared` in `Packages/HanlinMiniAppsBridge/Sources/HanlinMiniAppsBridge/MiniAppBridgeStore.swift`. The corresponding README requires that original group. It must not be silently replaced with Notebook's existing group.

| Target | Existing dependency relevant to this scope | Proposed shared-transport change |
| --- | --- | --- |
| Notebook | NotebookMiniAppsHost | Main-only adoption after original producer and durable commit contract |
| NotebookShare | NotebookCapture | None |
| NotebookWidgets | NotebookCapture | None |
| NotebookQuickLook | NotebookKit | None |
| NotebookThumbnail | NotebookKit | None |

Available but uncomposed original adapters are `NotebookEditorMiniAppsPicker.swift` and `NotebookMiniAppConsumer.swift` under `Packages/NotebookHanlinMiniApps/Sources`. They require the genuine bridge/context and a host atomic commit with a durable receipt. Provider authority, source/document/projection scope and storage semantics must be agreed before activation.

## Existing signing inventory

The read-only five-profile observation at 16:44:10 UTC found the main bundle and .Share, .Widgets, .QuickLook and .Thumbnail App Store profiles. Every profile allows only `group.com.davidpovarsky.NotebookHebrew`, and each expires on 7 September 2027. Their exact names and SHA-256 values are retained in the [original readback](Evidence/Release-Observation-20261210/APP-GROUP-PROFILE-READBACK-20261210.json). These are the observed installed iOS distribution profiles; they do not establish a new macOS provisioning configuration.

The original signing lane uses team `NA6HPWARQ2`. Current source configuration includes:

- `Config/Shared.xcconfig`: existing Notebook group.
- `Config/Notebook-iOS.entitlements`: original Notebook app group plus its existing iCloud and notification capabilities.
- `Config/Notebook-macOS.entitlements`: existing sandbox, user-selected access/bookmarks, location, iCloud and Notebook group.
- Original AppGroup and extension entitlement files remain unchanged.

## Concrete adoption sequence

1. Receive the canonical Hanlin producer's full SHA, exact group/team/platform contract, and its original provisioning route. Canonical producer owner: `agent-a029bb0e2cb24b98ab891d6d92ed2083`, conversation `conv-f0c3921f61a54a17bf01be2393d744fa`. Root coordination is `agent-2ce29d90badc4a2c8c90b62fdf24379f`. Intake request `msg-08b4a089d3d84c5da56af9ee85668644` supplies the current five-profile inventory and target boundary; no credentials were requested.
2. Receive PRO-01's original composition and atomic durable-receipt contract. Preserve the current storage authority until that contract is accepted.
3. Prepare a main-target-only change adding the original shared group alongside the existing Notebook group. Preserve all existing capabilities, all four extension group memberships and their target dependencies. Validate the separate platform-specific original signing requirements before applying changes; do not assume an iOS distribution profile covers macOS.
4. Through the existing authorized provisioning workflow, update only the profile actually required by the agreed main target/platform. Retain immutable originals and record before/after entitlement/profile digests. Do not replace signing identity, account, group identifiers or shared SDK APIs to make a local build pass.
5. Build the composed source with the original SDK and verify the main app's effective signed entitlements and embedded profile, plus all four unchanged extension identities. Obtain actual same-container producer/consumer behavior and durable commit/receipt evidence, including refusal, replay and local-edit preservation.
6. Only after explicit release-owner transfer, accepted source SHAs, applicable native gates and original signer validation, assemble the release candidate and use the original Archive/export/validation/upload flow. Independently verify COMPLETE / VALID / IN_BETA_TESTING membership in the existing internal group **בדיקה**.

No profile or entitlement change in this plan has executed. The separately signed local QA app does not establish shared-container access or distribution readiness. Independent synchronization fixes may proceed through their appropriate release gates without enabling an unready shared transport.

## Original corpus contract received and verified

The original Torah corpus uses an additional, distinct App Group: `group.com.davidpovarsky.itorah`. Root independently read `TorahInspectorKit` at `fc4b0aca347e6ad9f9172231b3f06d0fba184fea`, `Sources/TorahInspectorCore/TorahCorpusAccess.swift`, Git blob `1227d03fd415d124ca60cc18564e8743cb702b8c`. Its `resolveAppGroup` calls the original container URL and fails with `appGroupUnavailable` when unavailable; it has no private fallback.

| Group | Intended Notebook target | Contract and status |
| --- | --- | --- |
| `group.com.davidpovarsky.NotebookHebrew` | Main app and existing four extensions, as already configured | Existing installed profiles support this group. Preserve it. |
| `group.com.itorah.shared` | Future main app only | Original Hanlin bridge source identified; current producer contract/composition and provisioning still pending. |
| `group.com.davidpovarsky.itorah` | Future main app only | Original Torah corpus path contract independently verified; provisioning, same-host container access and paired native DB/index/provenance acceptance remain open. |

The corpus production paths remain `Otzaria/seforim.db`, `seforim-installation.json`, `Otzaria/Zayit/zayit-search-index`, `zayit-installation.json` and the index metadata file, together with original `.locks` and `corpus-generation-pending.json` fences. The received chain identifies `PinkhaSharedTorahService.appGroup` on Unified Documents `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`; that consumer link is a handoff claim until independently reviewed in the final composition.

This is a capability/profile mapping update only. No entitlements, profiles, App IDs, factory/provider activation, credentials or source of authority were changed. Extensions gain no new shared groups without an actual consumer requirement. The original final release-owner transfer is still required before promotion; component owners' acknowledgement of PRO02 coordination does not substitute for that transfer.
