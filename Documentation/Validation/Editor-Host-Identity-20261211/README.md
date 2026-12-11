# Original editor host identity and Undo acceptance

## Accepted component

Code commit `e268a938424ad64960ef159407f1ddba854a2a58` passed **10 actual
AppKit XCTest cases, zero failures and zero skips**, in the original Aqua user
session on Mac1 on 11 December 2026. The six new mounted-host cases and four
directly affected existing cases each ran exactly once. The accepted component
uses the original Notebook editor, controller, SwiftUI host and native field editor.

The production change is `264f2d429624e26fd0cdce8a4e4c3cdc696bdb76`; e268
strengthens the original title field editor regression. The source descends from
accepted checkpoint source `aaedca7efa0bf908dd0b9de62a10316e9d863ba5`.
Branch: `fix/notebook-editor-host-identity-20261211-5d1c1ec6`.

The original runner's final result remains **FAILED**. Its ten native cases all
passed before a final dependency Git metadata check failed. The original result
and error are preserved without rewriting. The exact original dependency check
was subsequently completed after repairing four stale local Git alternate
paths, with every dependency file and mode independently verified unchanged.
This qualified acceptance consists of the original native result plus
`DEPENDENCY-POSTCHECK.json` and `CLOSURE.json`; it does not turn the failed raw
runner receipt into a successful one.

## Product behavior

Replacing `NotebookEditorSession` at the same SwiftUI position now replaces the
original native controller because `NotebookEditorView` binds native view identity
to the session object. A retained old session keeps its original draft, selection,
controller and native history; the host can return to it without reloading.

Each AppKit SDK session owns a standard Foundation `UndoManager`. The original
`MarkdownTextView` and original `TitleFieldEditor` use that session owner. Two
SDK panes in one `NSWindow` therefore keep independent histories. Loading another
document clears only that session's history. The ordinary Notebook controller
keeps its original window/file history. This change adds no storage, renderer,
runtime or Undo engine.

The existing checkpoint target begins its own history when mounted in the same
window. Retiring or replacing one pane preserves its retained draft, the peer
pane's history, and unrelated window actions.

## Actual acceptance

Environment: Xcode 27.0 (27A266a), Swift 6.4, arm64 macOS 27, Aqua uid501.
The original SwiftPM build used jobs2 and the existing warm cache with the original
four dependency pins. It performed no dependency resolution or simulator boot.

| Phase | Actual elapsed time | Exit |
| --- | ---: | ---: |
| Original build with tests | 109.409 s | 0 |
| Original test discovery | 8.987 s | 0 |
| Original filtered native command | 8.840 s | 0 |

The XCTest cases themselves took 1.520 seconds. The execution began at
03:55:05 UTC and the runner ended at 03:57:14 UTC. The raw logs use the Mac's
local timestamp; UTC receipts identify the actual phase consistently.

### Six new mounted host cases

| Case | Behavior exercised |
| --- | --- |
| `testReplacementAtSameSwiftUIPositionUsesNewOriginalController` | Same logical document/projection, new session at the same SwiftUI position; old controller detaches and its draft/selection remain. |
| `testMountedCheckpointTargetStartsFreshHistoryAndRetainsRetiredDraft` | Original accepted checkpoint target mounts with fresh Undo, retains source draft/selection, supports Undo/Redo and one explicit later Save. |
| `testReplacingOnePaneKeepsPeerAndWindowUndoWhileRetainedSessionCanReturn` | Two original SDK panes in one NSWindow, replacement and return of a retained session, peer history and unrelated window action preserved. |
| `testOpeningAnotherDocumentClearsOnlyCurrentSessionNativeHistory` | Explicit document replacement clears one session's history while preserving its native view and the peer/window histories. |
| `testOriginalTitleFieldEditorUsesTheCurrentSessionUndoOwner` | Real original field-editor focus, Hebrew/English insertText, Undo/Redo and focus switch; both bodies and unrelated window action remain intact. |
| `testLegacyNativeEditorKeepsWindowUndoAuthority` | Ordinary original EditorController still uses the real window UndoManager. |

### Four affected existing cases

| Case | Reason for selecting it |
| --- | --- |
| `EditorSDKCheckpointTests/testCancelledTransferPreservesOriginalNativeUndoRedoAndSelection` | Session-owned history must survive cancelled nonterminal capture. |
| `EditorSDKCheckpointTests/testCompleteRichCheckpointRetainsExactOriginalContentBeforeRetirement` | Fresh target history must preserve the complete original checkpoint content. |
| `EditorSDKPresentationRetirementTests/testRevocationDismantlesActiveContentAndKeepsOriginalDraftAndUndo` | Session identity and Undo ownership affect original retired presentation lifecycle. |
| `EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity` | Original native host and embedded identity must retain their previous behavior. |

The previous native24 cohort was not rerun. The four reused cases overlap earlier
acceptance, so these cohort totals must not be added as unique new test counts.
The prior native31, native21, native7 and native24 records retain their own source
identities and scope.

## Final Git metadata check and provenance recovery

The native runner reached its original final four-checkout pin/status check after
all ten native cases passed. Each checkout's `objects/info/alternates` still
referred to the old `55bc72f51ba5154daa176d47` cache, which no longer existed.
Git could read the pinned HEAD value but could not access its commit object,
and `git status --porcelain` exited128.

The same owned warm cache already contained complete, self-contained local
repository objects for all four original revisions. Before any repair, all
1,019 tracked dependency files, executable modes and symlink contents were
independently checked against the exact pinned Git trees. Under the closed
workspace and derived locks, only four alternate metadata files were redirected
to those already-existing owned repositories. The same full content/mode check
then passed again, and all four original HEAD/status checks succeeded. All
436 source files and their recorded modes also matched the frozen source
manifest. No source file, dependency pin, test, assertion or object payload was
changed, downloaded or rebuilt. No native case was rerun. The old cache and
foreign stores were not recreated or modified.

| Dependency | Exact revision | Verified tracked files |
| --- | --- | ---: |
| SwiftMath | `fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7` | 108 |
| SwiftSoup | `8397a860c6955924b584c50c5265c6aac0970015` | 328 |
| beautiful-mermaid-swift | `6a23a29e91af8f5b3e9fc09945332ca193bd69ec` | 144 |
| elk-swift | `32f8042e3509a4819f00ff9cd46e829ec2b26da0` | 439 |

The complete pre/post-bound content inventory is in the encrypted raw packet.
Its SHA-256 is `378402cabeccffe594473cdd4a2fb5e5018896ad1bb930bd4ad461a17f7495d8`.
The supplementary original postcheck is
`43b15a5ddfe822062ae639a962bf7108a2113f586c141bec5f9d21b8111dc661`.

## Reproducible evidence and closure

- Original raw `RESULT.json`, preserved FAILED:
  `c3b508b3830c4e4eaad823abaf6d01463c8737448a61ca3219b133b888dd08a4`.
- Complete original `native.log`:
  `8b2fd8b8997e6b3a14573e31b6ee7fe1ac544864ad0b52bc75c9ba8d13ab8535`.
- Frozen source manifest:
  `8d0ac4dedc94594988c608165d1aefac1d6375c36b9446bec14add536045ce7d`.
- Physical closure:
  `d8e1f2dbfbf53bc62f79477c22d45639c51638a80308c2864ab84a28807eccba`.
- Qualified acceptance closure:
  `3fc883b18f3f74bc6d3321510449cefd7d03bccaf50bfc9e2dfaed73fe2cbb2d`.

All four known runner/child process groups were absent in independent snapshots
at03:58:13 and03:58:14 UTC. The original run, workspace and derived locks were free.
The GUI job was not running. The finite 1GiB new disk/3GiB RAM execution forecast
was returned, and the next owner received the physical handback.

`RESULT-SANITIZED.json` removes only the unrelated host resident-process snapshot.
Every acceptance field, the original FAILED status, the postcheck error and
native case results remain unchanged. It identifies its raw source hash and is
not presented as the original receipt. `SOURCE.json` and `STAGING.json` are the
unchanged pre-run records; their historical NOT_RUN wording is not a current
acceptance status. `INDEX.json` binds all public evidence files.

Raw evidence location on GCP:
`/mnt/development/projects/evidence/notebook-editor-host-identity-5d1c1ec6/host10-01`.

The 23-member raw packet, 223,718 bytes, is preserved at:

`dev_archive_crypt:evidence/Notebook/editor-host-5d1c1ec6-native10-01/EDITOR-HOST10-01-RAW.tar.gz`

SHA-256:
`88421374117e7fcdf456af462283368c0bd10d2b7466f33dab6b6a4d1aafd2af`.

The authorized archive helper reported VERIFIED_OFFLOAD_OK. A separate fresh
restore reported VERIFIED_RESTORE_OK; all restored member bytes and modes
matched. The GCP copy was independently verified against the same packet.
No unique source, product or original evidence was deleted.

## Scope and remaining gates

This accepts the original mounted AppKit Notebook-to-Notebook component using
an explicit in-memory storage boundary fixture. It includes actual original
title, body, focus, lifecycle and Undo behavior. It does not establish a live
managed shared provider, three installed application transitions or Hanlin
runtime acceptance.

The original UIKit product compilation for the changed session `.id` body
passed at e268 in 36.285 seconds. See [the exact UIKit evidence and resource
qualification](UIKit/README.md). The earlier accepted UIKit compile for aaed
is preserved at its original source. UIKit runtime and physical-device
acceptance remain distinct.

Shared writes remain disabled until the actual producer/factory, permissions,
session lifetime/drain and retained-target contract is available. The isolated
experiment without E2EE remains isolated. No alternate store/runtime or
unsupported producer composition was introduced. PRO02 owns final product
integration and release; this component handoff performs no release merge or
TestFlight action.
