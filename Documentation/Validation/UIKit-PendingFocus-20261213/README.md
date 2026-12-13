# Original UIKit pending focus ownership

Source base76e16c60999f25b541bc09c790648478910476a2.

The original focusWhenShown takes pendingFocus and queues becomeFirstResponder
on the main queue. A public load clears pending/requested focus and ends editing,
but the previously queued callback formerly ignored that retirement. Likewise,
a newer original focusText/focusTitle call can focus another field before the
old queued callback runs.

The small UIKit-only change captures the existing loadCount, original UIWindow
and requestedFocus tuple. Immediately before the original responder call it
requires the same live window, load and request (target plus Date). The closure
keeps self and window weak. No focus counter, timestamp, responder mechanism,
public API or scheduling path is introduced. A nil requestedFocus remains valid
for the original current-responder fallback when those owners are unchanged.

## Original callers read before the fix

- makeTextFirstResponder and makeTitleFirstResponder update requestedFocus and
  use pendingFocus only while the view is outside a window.
- Public focusText/focusTitle keep those original paths.
- EditorContainer.claim/willMove in DocumentScreen performs original beginMove,
  remove/add, endMove and delayed finishMoveIfNowhere.
- MarkdownTextView.didMoveToWindow and endMove call focusWhenShown.
- beginMove prioritizes a recent explicit request, otherwise the actual title
  or text responder; finishMoveIfNowhere cancels when no window took the view.
- Public load clears pendingFocus/requestedFocus and ends editing, and may make
  a new explicit title request for the replacement note.

These callers and the original pendingFocus-consumption order are unchanged.

## Focused Native3 fixture

Three additive methods preserve all24 prior original host methods/helpers
byte-for-byte. The tests use the existing SDK session and foreground host,
then transfer that same original editor through the real EditorContainer
callbacks into another container in the same UIWindow. They assert that the
original departure retained pendingFocus, the destination consumed it, and
neither field is focused before the real main-queue barrier.

The selected cases cover:

- Valid title and text restoration, both explicit original requests and the
  existing responder fallback when requestedFocus is nil.
- Later same-byte/different-byte public loads before the barrier, including a
  new load that explicitly requests title focus.
- A newer original focusTitle/focusText request before the barrier, in the same
  load and window, in both target directions.

No private state setter or scheduling test hook is added. Source bytes and
store writes are checked. These tests establish same-window ownership only;
cross-window moves and the whole keyboard service remain outside this cohort.

## Validation

Linux Swift6.4.3 parsed the changed source and fixture for the iOS/macOS triples.
This is syntax only: Apple SDK compilation and Native3 are NOT_RUN here.
The separate source99ae writing-accessibility cohort remains frozen and active;
accepted scroll/Workspace/caret groups are not replayed by this fixture.
