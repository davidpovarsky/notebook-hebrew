# UIKit Workspace deferred restoration — original Native4 PASS

Frozen source: da7e7ef2c1d76240a8fb0082cead699d3595707b, parent b922efd91a2bf50784d95cd1d8d0b60086d3ba20.
Frozen controller: b08cc8eb010634802a7b03f4bd07540e028ca83f.
GitHub run 49169086429, attempt 1; job 151255416319; runner 1000033943.

## Actual acceptance

All four new original UIKit Workspace methods started and passed exactly once, with zero failures, skips or unexpected cases. The original strict qualifier was re-executed independently from the retained test.log and the original xcresult summary/tree; its output matches RESULT.json and EXACT4-QUALIFICATION.json exactly.

| Original method | Raw result |
| --- | --- |
| testUIKitWorkspaceBackRestoresOnlyItsCurrentDocument | Passed, 1.469 s |
| testUIKitWorkspaceClosingBeforeDeferredBackRetiresRestorationWithoutAnotherLoad | Passed, 0.210 s |
| testUIKitWorkspaceDeferredBackCannotRestoreAnotherDocument | Passed, 0.361 s |
| testUIKitWorkspaceDeferredBackCannotRestoreAnotherLoadOfTheSameDocument | Passed, 0.318 s |

The dependency resolve completed naturally in 18.162761625 seconds. Fresh build-for-testing completed naturally in 298.599666834 seconds. Original signatures4, resources, generated descriptor and four pinned dependencies passed. The original native process completed naturally in 153.383717166 seconds, exit0, within the unchanged360-second deadline. XCTest reports 2.358 seconds of case execution; this is separate from the complete xcodebuild lifecycle. Summary/test extraction and simulator shutdown also returned naturally with exit0.

## What the source fixes and what ran

When the original editor was temporarily outside a window, Workspace.restore queued an asynchronous restoration without retaining the identity of the note or editor load. Subsequent navigation, reloading the same note, or Close could retire that request before the block ran. Close is important because it closes and removes the NoteDocument without another editor.load.

The UIKit-only source guard captures weak self/document and the existing loadCount. The original block applies the Place only when the exact document is still current and open and the editor load is unchanged. It preserves the original main-queue scheduling, in-window path, public API and AppKit behavior. No private setter or alternate state mechanism was introduced.

The four tests use the original Workspace.open/goBack/closeFile, real NoteDocuments and files, NoteEditorHost, UIHostingController and own foreground window. They assert that the navigation/load/Close happened before a real main-queue barrier; they preserve original visibleTop semantics and0.5 geometry tolerance. All17 prior host methods and helpers are byte-preserved and were not selected in this cohort.

The retained raw diagnostics establish:

| Change before deferred restore | Queued/current load | Original note | Actual selection / visibleTop |
| --- | --- | --- | --- |
| None: valid Back | 3 / 3 | Open and current | {64,0} / 640 |
| Close | 3 / 3 | Closed and no longer current | {0,0} / 0, editor outside window |
| Navigate to another note | 3 / 4 | Closed and no longer current | {0,0} / 0 |
| Reload same note | 3 / 4 | Open and still current | {0,0} / 0 |

The fixture also checks original caret/pendingPlace conditions and unchanged file bytes. The earlier b922 fixture was syntax-only; da7 supplies the original required meta argument and measures Place using visibleTop rather than assuming zero topInset. This is the first Apple run of the corrected frozen fixture.

## Exact custody and physical closure

QUALIFICATION-01.json SHA256:
408b5efaaef91418c7a868ae6c35177f1ef96e65def2b44c5b3d6cb30dfae976.

All136 producer files were verified by size and SHA256, all13 control bindings against exact Git, and all450 source inputs by blob, mode, byte length and SHA256. Source bytes:9,077,172.

Every one of the319 retained Products was verified by byte count, mode, SHA256 and ZIP CRC. Products logical bytes254,604,790. Products.zip is81,562,887 bytes, SHA25630a5491225b296184de4444204564c1947ffa9826b2c8dd503487c44b48824f6. Manifest SHA2566b0075e27f89ae8160127b96729e835c909f2d5f2fadb1766b331e450c748788. Two original AppleDouble entries are recorded separately.

PHYSICAL-CLOSURE.json SHA256:
a51bae05192a839160582e1b6fa35f0e829b6b0129643675ce92de0ed005db9c.

All eight original phase children were reaped and their groups closed without timeout or cleanup signals. Both submitted GUI labels and programs join the original coordinator and original worker birth/absence records. The simulator returned Shutdown, the original lock was available, all450 source inputs were unchanged, and both independent absence-sample pairs were empty. Next allocation is zero. The startup diagnostic remained NOT_SAMPLED.

Artifact16699696209 is85,044,613 bytes, SHA2566b9d247b5a853dcd4582be7998081828c0a99a8271366eae39b15b7b027ba7b9. Full job raw is4,319,460 bytes, SHA256c98eb3d3fc0547fea08b513d871f7c63bf8badf778e10f4209501a0298aedb37. Native test.log is9,163 bytes, SHA256df5d4ad1b1c7afb3172dc1524da1741efe00260a7bc5417f50dcb9cdd364b5c3.

The protected original archive and Products remain at /mnt/development/projects/evidence/notebook-uikit-workspace-restoration4-ci-ilan-3ebed39c/ci01/artifact-16699696209. GCP custody worker1339704 and five known child groups were independently absent twice, receipt18b254a7b16b686daedb9a02dde6b5972f2e24c40fc4327460eeabbb34dc57c4. Finite metadata watcher1326872 was independently absent twice, receipt590185661797ade7abe852e82a91964f65f42af9784fe988ff3cbb142e04e85e. Mac1/Mac2 allocation remains zero.

## Scope and preserved warnings

The raw contains11 appearance-transition warnings around the original host detach/remount fixture, two CoreUI catalog lines, snapshot-before-render messages and launch-measurement/PointerUI messages. These are preserved without rewriting. All four original state/barrier/viewport assertions passed; this proof does not claim a clean whole-app presentation lifecycle, physical-device behavior, complete Sidebar/navigation coverage or a general timing guarantee.

ScrollRestoration3 is a separate frozen cohort: its first build passed but its native process never started tests and requires its own retained-build continuation. This Workspace4 acceptance does not replace those timer/inset assertions or any previously accepted unrelated cohort.
