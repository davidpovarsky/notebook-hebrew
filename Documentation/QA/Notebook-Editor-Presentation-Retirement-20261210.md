# Original editor presentation retirement

## Accepted native presentation gate — 10 December 2026

**All 7/7 selected native tests passed** at source
`1d7b2d517f8972a8ee4a9afe1b22c785102d840b`, with native exit 0 at 15:49:38 UTC.
The gate used the original macOS 27 arm64 SwiftUI/AppKit host, Xcode 27.0 and
Apple Swift 6.4 in ordinary Aqua user 501. Five new lifecycle controls and two
directly affected original host tests ran exactly once; no failures, skipped
or unexpected cases were reported. All 434 frozen input hashes/modes remained
unchanged, and the four original dependency checkouts stayed clean and pinned.

The earlier session-only native31 remains attributed to source
`4c71add73b4da76477b59b8d1b276cce346b3e60`, with evidence at
`9aea6724fd9a0a1255db843fd5e946f06174451b`. Its two affected host tests were
revalidated here; its other 29 controls and the separate Unified Documents
native21 were reused without rerunning them.

[Exact result](../Validation/Editor-Presentation-20261210/RESULT.json),
[native test output](../Validation/Editor-Presentation-20261210/native.log),
[frozen source](../Validation/Editor-Presentation-20261210/SOURCE.json), and
[verified raw receipt](../Validation/Editor-Presentation-20261210/GCP-INTAKE.json)
are preserved with the full raw archive. Native log SHA-256:
`8b41258f35e5b9f9fe001a1d4533e854bf28a5ef659049c94b2c8530d7f286b0`.
Raw archive SHA-256:
`1b6d4a9a24429b0ad74988b317f090440fe1abef221dbdf1ec31fd6e3f598e38`.

## Observed gap and bounded change

The original embedded host retained an activated reference while its session kept
the same document and projection. A retired session deliberately preserves that
document for recovery, so identity alone left already-mounted content alive.
A replacement session with the same logical identifiers could also inherit the
view's prior local activation.

The original host now reads the session's observable retirement/recovery state
when choosing its SwiftUI branch. Retirement removes the supplied content branch;
SwiftUI invokes that original view's normal dismantle/disappearance lifecycle.
It does not place an inert label over a still-mounted renderer. The retained
editor also rejects hit testing while its authority is revoked. The session's
existing read-only, draft, pending-operation and history rules remain unchanged.

Activation belongs to the actual session object and exact content reference.
Replacing a session cannot transfer its activation just because logical IDs are
equal. A synchronous activation callback that retires authority cannot mount
content on its return. Leaving a matching document clears local activation;
returning later requires a fresh explicit activation.

This introduces no runtime, document authority, scheduler or durable store.
Removing a SwiftUI child invokes its existing cleanup; it does **not** prove that
an actual Hanlin runtime or native workspace has completed its asynchronous
cancellation or drain. The original owner still owns those operations and retains
the recovery state. Do not close or unregister that owner merely because a view
disappears.

## Focused native gate

The new `EditorSDKPresentationRetirementTests` use the actual original SwiftUI
host and AppKit-owned windows. They send an actual press/release to the original
activation button and observe a supplied `NSViewRepresentable` content boundary
being created and dismantled. The probe is explicit test content, not a Hanlin
runtime or a replacement renderer.

| New control | Required observation |
| --- | --- |
| `testRevocationDismantlesActiveContentAndKeepsOriginalDraftAndUndo` | Active child dismantles, cannot reactivate, and original source, selection and undo survive |
| `testSynchronousActivationCallbackRetirementNeverMountsContent` | Callback runs but retired content is never created |
| `testRetiringOneSessionLeavesTheOtherOriginalInstanceMounted` | Only the retired session's instance dismantles |
| `testReplacementSessionWithSameLogicalIdentityCannotInheritActivation` | Owner replacement dismantles the old child and requires a new activation |
| `testReturningToFormerProjectionRequiresExplicitActivationAgain` | Switching away removes the child; switching back does not autoactivate it |

The two existing tests that directly mount these changed views also belong to
this gate:

- `EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity`
- `EditorSDKDraftLifecycleTests/testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping`

Observed total: **7 PASS**. Native31's other session controls and the separate accepted
Unified Documents native21 remain source-bound reuse, without another full run.

The exact selection for the existing owned original package runner is:

```text
EditorSDKPresentationRetirementTests|EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity|EditorSDKDraftLifecycleTests/testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping
```

The original native build completed in 135.066 seconds, discovery in 10.362
seconds and the test process in 18.688 seconds; XCTest assertions took 1.534
seconds. The separate new cache occupied 932,724,736 bytes, within its measured
1.125 GiB persistent forecast. The original compatible package cache was reused;
no previous accepted source directory was edited. Capacity coordination and
terminal process evidence are included in the raw receipt.

This is original native presentation acceptance with an explicit supplied
content boundary. Actual Hanlin cleanup, UIKit, the full application, the native
managed workspace and three-app acceptance remain separate open gates. Shared
writes remain disabled.

## Restored public documentation

The original public SDK guide, draft lifecycle guide and their two historical
validation receipts were missing from the recovery tree even though existing
task/adapter links still advertised them. They were recovered from original
Notebook `7162a75e0c8d5783959aac69b7e049fea2c61165`.

The JSON receipts are byte-identical to that source. The two guides add a dated
recovery note pointing to the current authority and presentation contracts;
their historical acceptance stays attributed to its original sources.
[The restore receipt](../Recovery/Notebook-Editor-Guides-Restored-20261210.json)
records original blobs and hashes. No historical native test was rerun for this
documentation repair.
