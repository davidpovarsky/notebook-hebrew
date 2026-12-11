# Original UIKit SDK host identity acceptance

Status: **SOURCE ONLY — native2 NOT_RUN**. This gate covers the UIKit branch of
the existing `NotebookEditorView` session identity change at source
`e268a938424ad64960ef159407f1ddba854a2a58`. Its production code is unchanged.

The accepted macOS native10 and prior native24 remain source-bound evidence.
The actual original UIKit library compilation is a separate compile result;
it does not establish these runtime assertions.

## Two actual-runtime cases

1. `EditorSDKUIKitHostIdentityTests/testSamePositionReplacementMountsNewOriginalUIKitEditor`
   replaces two sessions with the same logical document/projection identity at
   the same SwiftUI position. The caller adds no `.id()`, changes no root view,
   and does not manually mount the editor. The original first UIKit view must
   detach and the second must attach. Native `UITextView.insertText` edits the
   current session while the retained first draft and selection remain intact.
2. `EditorSDKUIKitHostIdentityTests/testRetainedUIKitSessionReturnsWithOwnDraftSelectionAndUndoRedo`
   returns the exact retained first original view without reloading, and proves
   that each original UIKit undo manager replays only its own draft. The second
   session and its retained history must remain intact during the first undo/redo.

Both require the real host application's active foreground scene, a genuine
key window and native first responder. A missing host/scene or failed attachment
fails within the existing five-second native fixture wait; it is never skipped.
The two stores are explicit in-memory test boundaries. These cases do not
claim a live ManagedDocumentsAdapter, shared writes, three-app persistence,
MiniApps runtime, physical iPad, or release acceptance.

## Original host and dependency scope

This SDK-owned XCTest app target follows the original
`Packages/NotebookTorahIntegration/NativeTests/iOS` host/project pattern.
The Inspector target, source, tests and active files were not modified.

The target links the existing dynamic `NotebookKit` product and its original
resource packaging script. Unneeded Torah integration/core dependencies are
absent from this SDK-only test target. Its lockfile is copied byte-for-byte from
`Packages/NotebookKit/Package.resolved`, with the same four original dependency
pins. The existing product Package.swift and original AppKit tests are unchanged.

Host: `NotebookEditorSDKNativeHost`.
XCTest bundle: `NotebookEditorSDKNativeTests`.
Test ledger: exactly the two selectors above, each once, zero skips.

## Apple execution requirements

Use the existing owned Apple build/test workflow with fresh capacity and peer
admission. Run build-for-testing, verify original dynamic framework/resources/
signatures and the generated xctestrun, then test-without-building for the
two exact selectors. Preserve source/mode/pin manifests before and after.

Use a real foreground simulator application under the existing Aqua session.
No detached command-line XCTest substitution, foreground-state fabrication,
assertion weakening, automatic retry, pin change or duplicate accepted cohort.

Keep stdout, stderr, full xcresult, case ledger and owned PID/group/lock/device
physical closure. A build result or pre-run staging receipt is not native2.

Independent source review: accepted conditionally on actual Apple compilation and
the two runtime cases. Exact reviewer receipt: `SOURCE-REVIEW.json`, SHA-256
`b90eeea9dc414649371f4d8ff4df8e6c911adbddda057e8aeba341e029d2a02d`.
The reviewer executed no test and made no Mac or source change.
