# Notebook native UI host inventory

Date: 2026-12-13. Owner: Gilad, Notebook PRO-01.
Source inspected: `ad26c885548c8e50f41baecb6afefa5f3336a8cc` (PR17).
Owner request: [NATIVE-UI-07](https://app.asana.com/0/0/1221445857096938/f);
[master](https://app.asana.com/0/0/1221445857060829/f).

## Current status and boundary

This is the source inventory for the Notebook consumer of the original Hanlin Native UI Bridge. No new registry, dispatcher, renderer, credential store, SDK contract or arbitrary navigation route is implemented here. Notebook owns its host adapter; the Hanlin owners supply the canonical discovery/request/result/resume contract and its explicit SDK revision. These rows are inventory entries, not registered component IDs or runtime permission grants.

The current Hanlin integration uses the original `HanlinApplicationContext`, `HanlinSettingsView`, `HanlinMiniAppsLibrary`, renderer and external bridge. The inspected Hanlin source `621ab8ce82f122063c0c879219cfa1b1d93fd229` has presentation-contract blob `77fc5f4932300b4d96c97510320a545fcb77fb87`, identical to the owner-reference revision `d048acdf816adc716eae1604cd382518b80c5f81`. Its existing embedded presentation descriptors and launch/route actions are not evidence of the newly requested typed native request/result/resume contract.

The full application remains pinned to its recorded integration cohort. The UIKit reload candidate, MiniApps native15 candidate and native Unified Documents 73ff fixture have separate frozen inputs. This inventory changes none of them. Native UI Bridge round-trip acceptance is **NOT_RUN**. Static source inspection and existing component acceptance do not establish native presentation, credentials, model resumption or product acceptance.

## Original host surfaces

Paths in this table are under the source root. The adjacent JSON records complete paths, Git blobs and SHA-256 hashes.

| Surface | Original owner / entry point | Current behavior and eligibility | Adapter work required |
| --- | --- | --- | --- |
| Workspace and document editor | NotebookScene, NotebookWorkspaceExtension; original Workspace and EditorController | Root-scoped actions capture the actual native editor window and selection. A scope is a routing witness, not document authority. Existing editor sessions and document revisions remain authoritative. | Bind the canonical request to the mounted root, current owner/document/revision and original admission. Return an allowed logical result; do not route arbitrary URLs or construct another editor. |
| Note navigation, sidebar and search | SidebarController, SearchSession / SearchResults, iOS DocumentScreen | Original sidebar/search own navigation and available files. PR14/9a493e64 is already an ancestor of this source. | Expose user-selected accessible notes only through the existing owner. Current internal navigation is not a public native picker result API. |
| Files picker | UI/iOS/FileOpener.swift, FilesPick, Workspace.openChosen | Existing UIKit picker opens selected files in place and handles Cancel. The entry point is internal, holds one static delegate and presents through FolderAccess. | Not yet eligible as a concurrent scene-bound bridge component. A consumer adapter needs an original-owner presentation/result seam and explicit per-request lifetime; no global-window guessing or raw filesystem path result. |
| Document export and share | NoteExporter / NoteExporter+UIKit; DocumentScreen ShareSheet | Existing original PDF/export/print and system share surfaces. iOS ShareSheet currently has no typed completion result. | Bind to the exact live document, preserve original export rendering and user share confirmation. Provide only the canonical minimal outcome; never report an exported effect from presentation alone. |
| Outline, formatting and PDF editing | iOS DocumentScreen and its existing FormatMenu / PDF menus | App-owned editor tools and outline are real native UI, with note/PDF eligibility. | Register only supported original actions after canonical contract handoff. Preserve the current document/controller and undo history; unsupported document types remain unavailable. |
| App appearance, text and sidebar settings | NotebookSettings, SettingsForms and NotebookSettingsContributionRows | Original settings stores and contributions; opening settings does not capture document authority. Contributions resolve their current identity while presented. | Use existing settings presentation and typed allowlisted options. Generic settings dismissal currently provides no semantic result for resuming a model call. |
| Hanlin model/provider settings and credentials | NotebookHanlinApplication.settingsContributions → HanlinSettingsView | Original SDK context and settings UI; available without an open note, but unavailable/failed/retiring/retired phases render unavailable content. The original SDK owns credentials and persistence. | P0 secret entry must use the canonical trusted credential surface and owner. The model receives only the approved minimal status, never a secret, clipboard value or settings snapshot. Existing onDone dismissal is not credential-success evidence. |
| Original Hanlin conversation and tools | NotebookHanlinRendererHost, NotebookHanlinExecutionScene, NotebookHanlinWorkspace | Original retained renderer and source scope; root observes scene phase, source replacement and retirement. | Reuse the exact run/call/scene binding from the canonical SDK. Never start a replacement run merely to display a requested surface. |
| External AI connection settings | NotebookHanlinWorkspace / OriginalBridgeRoot and original HanlinBridgeHostScene | Explicit Connect, original root owner, mount generation, visibility and context change handling. | Remain under original connection/account/credential ownership. Background and replacement-root requests must follow the canonical cancellation/resumption behavior. |
| MiniApps library and native picker | NotebookHanlinApplication.nativeMiniAppsLibrary; NotebookMiniAppsHost; NotebookEditorMiniAppsPicker | Original catalog/filter/library and MiniAppBridgeStore, current application checks and document-selection binding. Selection callback is revalidated before use. | Thin consumer registration only. Preserve original catalog validation and unsupported-item behavior. Do not claim mount or insertion merely because an item was selected. |
| MiniApps insertion, composer and mounted content | NotebookMiniAppConsumer, NotebookMiniAppActionRoute, NotebookTextStudioMountedPresentation / InstanceAccess | Original scope/document/projection/revision/instance identity, commit/recover/result receipt, pending-input flush, revoke/drain and late-handle rejection. | Reuse the original receipt before a successful result. Preserve scene/mount/generation and original cancellation. No second runtime or document store. |
| Torah source search and selection | NotebookWorkspaceTorahHost / NotebookTorahLookupPresentation | Original provider registry, original lookup presentation UUID and native scope; cancel/dismiss closures, source query/options, explicit network policy. | Adapt existing lookup and original source identity. Revalidate the live source/document binding after user interaction and before an effect. |
| Torah Inspector, study tools and insertion | NotebookWorkspaceTorahHost, original TorahInspector UI and NotebookHanlinRendererHost capability | Existing scoped inspector, repository/source-owner checks, explicit insertion authorization and original draft insertion. | Expose only eligible provider/tools and the current native selection. Return source/receipt metadata allowed by the canonical contract; do not manufacture write or cross-app access. |
| Reminder, date/time and place selection | ReminderPicker / TodoReminderPicker / ReminderForm; TodoSchedulePickers; PlacePicker; Workspace+Reminders | Existing user-facing controls own commits, permissions and notification/location behavior. Some APIs are internal. | Original owner must provide a minimal result seam. A model request is not permission to mutate a reminder, request location or change notification settings. Preserve explicit user confirmation and cancellation. |
| Apple Notes synchronization settings and recovery | AppleNotesSyncSettings and original NotesSyncKit | Existing sync/recovery/confirmation UI; PRO-02 owns active sync/release integration. | Coordinate only the presentation seam with PRO-02. Do not duplicate or bypass the existing batch, checkpoint, outbox, recovery or ACK engines. |
| Nextcloud connection, folder selection and conflict handling | NextcloudSettingsView and original sync owner | Existing connection, folder browser and conflict-confirmation surfaces; credentials belong to their original owner. | Coordinate with PRO-02. No direct credential result, forced connection, automatic conflict resolution or arbitrary remote path returned to the model. |
| Extensions and unsupported hosts | App-owned extension targets, when present in an actual host inventory | A full-app surface cannot be assumed available in an extension or inactive scene. | Report unsupported/unavailable through the canonical SDK. No forced cross-app UI, hidden navigation or authority escalation. |

## Host contract information still needed from Hanlin

The consumer needs the exact published SDK revision and original APIs for descriptor/discovery registration, typed request and result, user cancel/deny/error, placement, request cancellation, same-run resumption and source/account/scene capability checks. Component identities and schemas must be supplied or accepted in that canonical contract; this document deliberately creates none.

For the first Notebook round trip, prefer an existing user-selected MiniApps or Torah lookup surface, alongside the required trusted credential surface once the original credential owner exposes it. Both already have actual owner and scope boundaries, but neither is accepted as a new Native UI Bridge round trip by this inventory.

The original Workspace presentation scope must remain tied to the actual mounted native window. The existing settings contribution identity must be resolved at presentation time. A document/revision, account, scene, mount or capability change must not retarget an outstanding operation to a replacement owner.

## Acceptance to perform on the actual consumer

After the canonical contract is pinned explicitly, exercise the original host UI and backend: select/confirm/result/resume on the same run; cancel/deny/error; dismiss/reopen and background; two concurrent calls; document/account/scene replacement; retired result rejection; no duplicate effects. Verify Hebrew/English and RTL/LTR, light/dark, Dynamic Type and VoiceOver. Credential acceptance additionally verifies that secrets stay with the credential owner and never enter model results, logs or conversation history.

Record exact Notebook and SDK source, native test names, CI/xcresult and actual UI evidence. Keep NATIVE-UI-07 open until that evidence exists. PRO-02 remains Notebook's final coordinated product/release owner.

## Ownership and validation

Gilad: `agent-84692119a8ba45c7bc5b4f066c54a93d`, conversation `conv-3ebed39c804c4c5e8b9c540ddfb68003`, run `chat-28019205ba4249e9879047c637f456d1`.
[Personal mailbox](https://app.asana.com/0/0/1221445465070491/f).

Yoav verified the original MiniApps entries at Notebook `93c66cb2d009f300f512bfa633f1d8cb0a17cbc7`; their blobs are checked against this inventory's Notebook source. Daniel owns the original Unified Documents consumer work and does not change the Hanlin contract. Ilan owns current UIKit acceptance.

Validation for this commit: exact Git source/blob/hash inventory, matching owner-reference presentation-contract blob, existing PR14 ancestry and documentation diff check. **No native test or product acceptance is asserted by this documentation commit.**
