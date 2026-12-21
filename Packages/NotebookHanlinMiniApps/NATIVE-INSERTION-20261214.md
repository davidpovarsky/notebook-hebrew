# Initial MiniApp insertion records the observed native effect

## Product change

The public initial-insertion method previously trusted the Bool returned by the
original whole-source restore. AppKit's nested shouldChangeText gate can refuse
that edit while restore itself returns true. The method then manufactured a
staged receipt for content absent from the native note. The composer could mark
it inserted and lose the original same-owner insertion retry.

Only EditorController.insertEmbeddedContent changes. It now installs the
existing NotebookEmbeddedContentStageObservation around the original restore,
just as the existing staging path already does. The original TextKit refresh
observes the exact document/reference/operation/payload and records its receipt
before the host callback. No new receipt store, writer, renderer or public API
is introduced. All existing validation, source construction, anchor calculation,
Undo and original durable flush remain unchanged.

An observed effect returns its original draft receipt even if a synchronous
callback retires its owner. A reentrant newer operation retains its own receipt:
the outer insertion never overwrites the binding after the callback. View update
runs only while the original binding and load generation remain current.

When no effect was observed, a refused restore or unchanged exact native text
under the same owner throws readOnly. Unknown reentry throws staleRevision.
Neither case reports success from a prepared commit alone. The returned receipt
continues to mean applied draft only; NoteDocument's original flush is still the
disk acknowledgement boundary.

## Original native regression fixtures

NotebookInlineNativeInsertionTests adds three cases on the real AppKit
EditorController, NSTextView, NSWindow, original Hanlin bound factory and
NoteDocument writer. It uses the same native fixture pattern as the already
accepted NativeStaging5, but starts from a note without an embedded document.

1. An actual NSTextViewDelegate refuses shouldChangeText once. Native source,
   original file and staged ledger remain unchanged. The exact same owner and
   content are retried successfully; there is one original block, and only the
   original outer flush writes it to disk.
2. The native text-change callback retires its owner after the real insertion.
   The applied draft and old binding's receipt survive. The original file is
   unchanged, so no durability acknowledgement is inferred.
3. The callback activates the original bound presentation and uses its real
   native capability to stage a newer revision. The outer insertion returns its
   own effect receipt without replacing the newer staged receipt. The original
   flush persists that newer content exactly once.

The third case tests the public native capability and receipt sequencing; it
does not claim end-to-end UI authoring, mounted web-runtime or full application
acceptance. None of the existing Action5, Composer3, NativeStaging5, Access8 or
Mounted7 bodies is edited or rerun for this source check.

## Provenance and verification

- Base: d2425e53ea8b2687d55fd81036e2919456c744dd.
- Separate worktree and branch owned by Yoav; active composer8 a068 remains frozen.
- Product file: a858c2228f05a3f896e5c49c7f7da8bbf1b0fc401ae127ff671a8506ae373535.
- Fixture file: 4229bd3632d87e83fa78577e7dae68873e5214dcbde4d1d5decf3f6ea27a33e4.
- INSERTION-SOURCE-CHECKS-20261214.json preserves both syntax commands and exits,
  exact product/fixture hashes, and unchanged original source comparisons.
- INSERTION-ORIGINALS-READBACK-20261214.json adds the correctly located original
  ActionOwnership file; the initial source-read lookup used the wrong class
  filename and did not find it. It was a locator error, not a test execution.
- Swift 6.4.3 Linux frontend parsed the product for macOS and iOS target branches.
  The macOS fixture was parsed in its enabled branch. This is syntax evidence
  only: Apple module typechecking, build and all three Native cases are NOT_RUN.
- The worktree was created successfully before an exploratory type lookup
  searched for a struct instead of the existing final class. That read raised
  ValueError; no product edit or Apple command occurred in that preparation call.

A future native run requires a fresh source manifest/build and selects only
these new cases or still-unaccepted cases appropriate to its original host.
It must not relabel accepted results from another source cohort.
