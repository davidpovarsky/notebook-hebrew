# Native presentation transitions

Source base: Notebook `47ca4ae37954901b3533c99eebbb6c2eeefb1377`.

## Contract

`NotebookEmbeddedContentPresentation` accepts
`transitionBehavior: TransitionBehavior = .recreate`. The default keeps the
existing RichDocument behavior: drain original input, await the native note's
coordinated save, revoke the old presentation, rotate its renderer generation
and create the next presentation.

An owner of one actual mounted renderer can explicitly use `.preserve`. Expand
and Return still capture the exact editor, binding, note, mounted session,
presentation and renderer generation before scheduling. They still complete
the original input and native-save barriers and revalidate that captured owner
after the await. Only then does the retained presentation change its
`fullScreen` route. Its factory is not called again, and its existing native
capability is not rebound or replaced. Status is cleared only while that exact
presentation still owns the session.

This option retains the actual presentation object and its factory-held mounted
handle. It does not promise preservation of arbitrary SwiftUI child
`@State`/`@StateObject`, first responder, focus or view-tree identity when a
view moves between an inline subtree and a sheet. The producer must own its real
runtime independently of that transient view placement.

## Boundaries that do not change

- The real producer input frontier and the original atomic NoteDocument save
  remain mandatory. A failed, held, conflicting or cancelled save does not
  authorize the move.
- No alternate runtime, store, replay table or rebindable authority object is
  introduced. The original full-reference CAS, operation receipts and native
  Undo remain authoritative.
- Close, explicit retirement, document/binding/load replacement and
  authoritative restore keep the original revocation and generation rules.
  The preserve option applies only to a successful inline/full-screen move.
- The original drain still includes every active instance in that editor.
  Identical instance IDs in another actual editor do not confer its authority.
- The producer must supply genuine commit, replacement, revocation and pending
  input callbacks. Keeping a presentation on a route change is not permission to
  substitute no-op lifecycle operations.

## Focused source coverage

The new `NotebookEmbeddedContentTransitionTests` contains ten XCTest methods
using the existing AppKit `EditorHarness`, real `NoteDocument`, bound native
access, original Undo manager and original coordinated writer:

1. Omitted-option default still recreates and closes the old access on both moves.
2. Opt-in roundtrip preserves one presentation/access/generation while both
   input frontiers are actually staged and persisted.
3. Rejected input preserves the route and pending input until an ordinary retry
   (Expand and Return).
4. A real `beginMove` write hold retains the same staged commit until durable
   retry (Expand and Return).
5. Replacement after command capture but before its Task starts cannot be moved,
   drained or have its status overwritten (Expand and Return).
6. Replacement while the old input frontier is suspended cannot be moved or
   have its status overwritten, even if the old empty frontier returns normally
   (Expand and Return).
7. Cancellation of the actual transition task after staging retains the
   original applied/saved effect and refuses route movement.
8. The same reference in a new native binding does not admit the old suspended
   command or revive its access.
9. The original native Undo/Redo entry points and Close still retire access;
   reopening creates a fresh generation.
10. Two actual windows showing the same NoteDocument and an additional instance
    retain their independent presentation and draft authority.

The four two-direction methods contain both control variants within each
XCTest method; they are not counted as separately executed XCTest cases.

Fixture cleanup releases its own controlled input gates and move holds, joins
the actual session commands and original native Undo coordinator, retires the
native editors, closes their notes/windows, then awaits `NoteDocument.allWritten`.
Failed fixtures retain their draft/file evidence and owned folders using
`totalFailureCount`.

## Evidence and limits

All existing test files, including the original eleven-method
`NotebookEmbeddedContentCloseTests`, are unchanged. The accepted historical
native11 result remains **11 PASS / 0 FAIL / 0 SKIP** for source `b0328094` and
its original AppKit controlled-renderer scope. It is not a new run of this
option and does not establish a Hanlin mounted-runtime result.

The new ten-method cohort is **NOT_RUN**. No compiler, Mac, CI or visual
acceptance is claimed by this source delivery. The original default fixture
must not be relabeled as opt-in coverage. Actual Hanlin handle adoption and
mounted inline/full-screen interaction need their own source-bound acceptance;
UIKit, browser/media behavior and visual/focus continuity remain separate gates.
