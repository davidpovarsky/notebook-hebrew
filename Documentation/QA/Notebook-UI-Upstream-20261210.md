# Notebook UI and upstream handoff — 10 December 2026

## Source and ownership

This is a scoped recovery record for PRO-01, conversation
`conv-010da43911c748439d4d1c5e92a92114`, UI/upstream reporter
`agent-88a69ae0cc6047bd8404054444404ce7`.
The review reads existing source and evidence. It does not qualify a new application
build, change production code, or take PRO-02's release/overall UI acceptance.

- Live upstream `lukaskaibel/notebook:main`: `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`.
- Live fork `upstream-mirror`: the same commit.
- Live product `feat/hebrew-localization`: `8cd13b0615b518b6c94afe83f7ff478a07c76187`.
- Isolated recovery source read: `f206f7a9747022e76d00fe34d374fc3ef12efb11`.
- Git `merge-base --is-ancestor` returned 0 for upstream main in both the live-product
  remote-tracking ref at 8cd13b0 and recovery f206f7a.
- Recovery source was clean at inspection. Its local `feat/hebrew-localization` ref
  instead points at `bd8fdadc01c53f8fa13a41a775a69142ab43ab1e`; do not use that
  local name as the current product identity.

The live GitHub commit API established the upstream, mirror and product identities.
No source synchronization is missing relative to the observed upstream main.
There was no fetch, merge, rebase, upstream publication or TestFlight upload.

## Maintainer decisions checked live

Read GitHub #409, #410, #417, #421 and #425 and the matching Gmail notifications.
The newest matching maintainer notifications returned are from 3 December.
No new reply appeared on #417; its sole comment remains our request for ownership.
PR #425 remains OPEN, non-draft, mergeable, with zero discussion/review entries,
head `c9d4d4f3c534e844fb8fc74be780e39aeb685042`, base 705a1d3.

- Full localization and the two-way Apple Notes bridge remain fork-only.
- Wait for Lukas's reply before a #417 PR. Keep subsequent #418–420 contributions
  small, sequential and separately agreed; use EditorSmoothnessTests and before/after
  long-note typing recordings.
- #421 requires actual upstream iPhone Shortcuts discovery before a metadata proposal.
  Shortcuts acceptance belongs to the current PRO-02 lane.
- #425's three original consecutive reminder passes are retained; no redundant rerun.
- #170's import-progress/cancellation shape needs prior agreement; #153 remains backlog.

Sources:
[#410 maintainer reply](https://github.com/lukaskaibel/notebook/issues/410#issuecomment-7377287025),
[#409 decision](https://github.com/lukaskaibel/notebook/issues/409#issuecomment-7377287483),
[#417](https://github.com/lukaskaibel/notebook/issues/417),
[#421](https://github.com/lukaskaibel/notebook/issues/421),
[#425](https://github.com/lukaskaibel/notebook/pull/425),
[existing fork-maintenance contract](../Fork-Maintenance.md).

## Existing UI evidence and exact outstanding gates

The accepted original product source is
`97c77a1405870f3ae97950983a885b95ba262b06`.
Its [release evidence](../Notes-Sync-1.5.2-2026120303-Release.md) records these five
individual native passes, all in dark appearance:

| Original harness | Exact case | Accepted result |
| --- | --- | --- |
| 94ae923a3eec12ecb10d1dfe5489c33d1dc22f70 | NoteContextPreviewAcceptanceTests/testDraggingNoteIntoFolderMovesOnlySource | iPad, 80.503 s |
| 94ae923a3eec12ecb10d1dfe5489c33d1dc22f70 | NoteContextPreviewAcceptanceTests/testHebrewLongPreviewIsBoundedReadOnlyAndOpensExactNote | iPad, 279.914 s |
| 94ae923a3eec12ecb10d1dfe5489c33d1dc22f70 | SystemMenuTests/testPhoneRichNoteMenuScrollsToLowerActionsAndDuplicates | iPhone, 274.471 s |
| 94ae923a3eec12ecb10d1dfe5489c33d1dc22f70 | SystemMenuTests/testSlideOverAnOpenMenu | iPhone, 24.664 s |
| 3d0f7fd82d17baa52a52edda30b2a96b47787f3a | NoteContextPreviewAcceptanceTests/testFittingNoteMenuLongPressThenTapDuplicates | iPad, 223.277 s |

These are a valid baseline, not one clean suite. Continuous hold/slide failures in
the original phases remain failures. No native test was repeated for this review.

Current f206f7a retains unchanged `NoteContextPreview.swift` and direction helpers.
The editor, style renderer, Workspace, embedded lifecycle, native undo and host UI
composition have changed since the accepted source. Therefore unchanged preview
source alone cannot carry the five cases forward as current mounted-app passes.

PRO-02 owns final UI acceptance and should bind any required run to its chosen
complete application SHA, actual original lock graph and normal signed product.
The focused scenarios to carry forward are:

1. Original `HebrewLocalizationUITests`: Hebrew home/leading layout, mixed Hebrew/
   English save/reopen, and English editor availability, on iPhone and iPad.
2. The existing five preview/menu/drag scenarios above when the integrated editor/
   Workspace changes make those interactions part of the affected path.
3. Actual editor and extension-sheet visibility in light/dark and compact/wide layouts;
   review real captures for clipping and the correct note/selection identity.
4. Real cold launch and editor interaction. The single-scene 7328a6b proof covers
   compilation, signatures and generated nested plist `false` only.
5. MiniApps mounted14 and original-runtime media/lifecycle gates remain distinct;
   root owns their execution and failure correction.

The [single-scene record](Notebook-Single-Scene-20261209.md) explains that the iOS
roots share Workspace.shared and one native editor; the generated multiple-scenes
override was corrected to the original declared single-scene policy. This is not
a claim that independent simultaneous document windows are implemented. macOS's
original FileWindows ownership must retain its separate close/save/drain gates.

No new UI defect has been proven in the independent unchanged menu/preview
components during this read-only review. The prior original Hanlin screenshot's
clipped toolbar and React "Presentation closed" finding belong to the active
original-runtime correction lane; neither is cleared by this report.

## Coordination records

Asana tasks read for this scope: 1221127777563746, 1221302992104434,
1221057340829918, 1221057628470394. No attachments were returned for any of the four.
The Notebook project list returned 47 tasks, including the open shared SDK,
MiniApps, quality and device gates. Their existing ownership remains in force.
Shared-contract implementation belongs to the Editor/Unified Documents lane;
overall three-app acceptance remains G6 and final Notebook quality/release PRO-02.

All acceptance tasks remain open. This document adds no product, release or
runtime completion claim.
