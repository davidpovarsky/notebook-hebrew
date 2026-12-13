# UIKit scroll restoration request lifetime

Owner: Ilan, Notebook PRO-01. Parent: Gilad. Source base:
`6c85b452857249e8438d9ab54a0826ea478dfc9c`.

The original `restore(_:)` keeps a place for 0.8 seconds while a note's navigation
bars and insets settle. Its expiry originally cleared the shared `pendingPlace`
unconditionally. A later restoration could therefore expire at the earlier
request's deadline. The original public `load` also left that place alive while
replacing the document, allowing an actual subsequent UIKit inset callback to
scroll the new load to the previous note's place.

The original implementation was checked against upstream commit
`8db16d4c02d53af31f088fb0fba5a43b12de8de9`; the 0.8-second dispatch, public API
and native scrolling path remain. This is a narrow repair of that original path,
not a replacement navigation or timer implementation.

The change assigns an internal UIKit-only request generation whenever
`pendingPlace` changes. Each existing expiry captures its generation and clears
only that request. The original `load` invalidates the pending restoration before
changing any content, title or inset. The existing drag cancellation also advances
the same generation through its unchanged assignment. AppKit and TableModel are
unchanged.

## Focused native acceptance still pending

Exactly three methods are proposed in the original
`NotebookEditorSDKNativeTests/EditorSDKUIKitHostIdentityTests` target:

- `testUIKitNewLoadRetiresPendingScrollRestoration` — two actual loads, including
  identical bytes, followed by real `UIScrollView.contentInset` changes in the
  mounted foreground UIKit editor. The new load must keep its own top, selection
  and source with no storage write.
- `testUIKitNewerScrollRestorationSurvivesEarlierTimeout` — overlapping real
  0.8-second dispatch timers, with both a different and an identical second place.
  The sample must be after the first expiry and before the second; a late fixture
  sample is an explicit failure. A real inset change must restore the newer place,
  which must then expire through its own original timer.
- `testReentrantUIKitLoadCompletionCannotRestoreSupersededScrollMapping` — the
  existing unchanged regression directly covering the affected load/scroll path.

All 15 existing host methods and all their helpers are byte-preserved: removing
the two inserted new methods reconstructs the prior fixture exactly
(`298b2e978f8ba6084f74a62a709eb61e36eb1fa352408d7ea9ed7931954a4011`).
The accepted Native9 geometry and three XCUI activation/reload methods are not
rerun because their code and behavior are unchanged by this request lifetime fix.
The parent explicitly accepted this focused three-case regression selection.

## Verification and limits

`PARSE-ONLY.json` records the actual Swift 6.4.3 Linux frontend syntax checks for
the iOS and macOS conditional branches. Both returned 0. These are not Apple
compilation, UIKit execution or native acceptance. Git diff whitespace checking
also returned 0. Source peer review and a fresh original Apple build plus the
three native cases remain required. Existing failures and accepted cohorts are
unchanged. No application, device, provider, release or TestFlight claim is made.

## Source peer review follow-up

Daniel's source review found no additional product issue. It identified one
missing fixture check: after the observed pending place expires, the later request
must have lived for at least its original 0.8 seconds. The native test now records
and asserts that actual elapsed duration. A delayed first callback cannot satisfy
the later expiry merely by running after the intermediate sample. No production
code or existing test body changed in this follow-up. The first parse receipt
remains intact; PARSE-FIXTURE-02.json records the new fixture's actual syntax check.
Native acceptance remains pending.
