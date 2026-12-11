# Original AppKit reload acceptance

Exact product source: 2a3ad789e022124a1b7ff75d588f42dbda95638d. Native status: NOT_RUN.

This binds the existing accepted PDF4 AppKit runner and original fadb149 cache to the five new methods in EditorSDKPresentationRetirementTests. The source manifest covers all 420 tracked files in NotebookKit and NotesSyncKit, including every compiled source/test root; four dependency manifests/locks remain unchanged. Relative to the accepted b56 PDF4 input, eight files are replaced and its PDF4-only fixture is absent from this source point. The original PDF4 source/evidence and an exact 67,286-byte backup of replaced files remain preserved on Mac1. No prior pass is carried across the changed SDK input.

Original jobs2, build900s, discovery60s, test300s, Aqua bootstrap, strict exact-once result selection, zero failures/skips/unexpected tests, source modes/hashes and four-pin postcheck are unchanged. Five existing methods and PDF4 are excluded from this invocation. Actual source staging passed and physically returned fd5becb0 at 17:46:46 UTC; no native compiler or test was started by that phase. Each native entry still requires current foreground/resource ownership and fresh original admission.

## Actual AppKit acceptance — 11 December 2026

Source 2a3ad789e022124a1b7ff75d588f42dbda95638d passed exactly the five new original AppKit methods once: **5 passed, 0 failed, 0 skipped**, with no unexpected cases. Original five retirement methods and the accepted PDF4 cases were not selected or rerun. Build, discovery and native execution exited zero; all 420 source files and four locked dependency revisions passed postflight.

The independent physical closure at 17:57:54 UTC proves all four recorded PIDs and private groups absent in two samples, all three original locks free, the owned Aqua job removed, and the entire 3 GiB RAM / 1 GiB new-disk allocation returned. There was no simulator.

ACCEPTANCE.json gives exact test identities, commands, four product/test preimages and scope. actual-mac1/ retains all 29 original files. The closed raw packet was freshly restored on GCP and every original byte, mode and SHA-256 matched. Existing source and runner reviews were not rerun.

This accepts the original AppKit component reload fence, including same-byte public load and reentrant mapping protection. It does not accept UIKit execution of this new callback, live Unified Documents owner/session or permissions, foreign retained-target receipts, shared writes, a MiniApps runtime, or the full application. Apply the exact four-path product/test change after current-product preimage review; do not replace the full current product tree or discard independent PDF4 changes.

| Original method | Actual result |
| --- | --- |
| testDirectNativeSameByteReloadDismantlesContentWithoutSessionEditEvent | Passed once |
| testFailedSameDocumentReloadKeepsCurrentContentActivation | Passed once |
| testReentrantNativeLoadCompletionCannotRestorePreviousScrollMapping | Passed once |
| testSameDocumentReloadDismantlesPriorContentAndRequiresNewActivation | Passed once |
| testSynchronousActivationCallbackSameDocumentReloadNeverMountsOldContent | Passed once |
