# Original editor presentation retirement

## Source-only follow-up — 10 December 2026

**Native execution of this presentation follow-up is NOT_RUN.** It changes
`NotebookEditorView.swift` after the accepted session-only source
`4c71add73b4da76477b59b8d1b276cce346b3e60`. That source's native31 result and raw
receipts remain at `9aea6724fd9a0a1255db843fd5e946f06174451b`; they are not a
qualification of the changed SwiftUI presentation code.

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

## Focused native gate prepared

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
the next gate:

- `EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity`
- `EditorSDKDraftLifecycleTests/testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping`

Expected total: **7**. Native31's other session controls and the separate accepted
Unified Documents native21 remain source-bound reuse, without another full run.

The exact selection for the existing owned original package runner is:

```text
EditorSDKPresentationRetirementTests|EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity|EditorSDKDraftLifecycleTests/testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping
```

Before execution, freeze the source, verify actual capacity/ownership, use the
original compatible dependencies and owned managed cache, and preserve the raw
result. There is no simulator, full-app, three-app or actual shared-host PASS
claim in this document. Shared writes remain disabled.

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
