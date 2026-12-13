# Original Workspace deferred restoration

## Concrete lifecycle defect

The original Workspace.show loads a NoteDocument and restores the place retained
by Back/Forward. If its original editor is outside a window, Workspace.restore
queues that action on the real main queue. The prior block captured only the
workspace: a later navigation, another public load, or closeFile could retire the
intended document before that block executed. closeFile does not perform another
editor load, so a load count alone cannot establish current ownership.

## Narrow source change

On UIKit only, the original deferred block captures the current NoteDocument
weakly and the original editor loadCount. It restores only while that exact note
is still current, is not closed, and the count is unchanged. There is no new
scheduler, mutable testing hook, or alternative editor. The in-window branch,
original AppKit branch, public restore API and timer behavior remain intact.
The source base is b533771df231b81d624708a005833854b558101c, whose separate
ScrollRestoration3 CI remains frozen at controller1938 while this candidate is
prepared.

## Four focused original UIKit scenarios

The added fixture uses a real Workspace, three temporary source documents and
the original NoteEditorHost in an actual foreground UIWindow. It first stores a
real selection and viewport through the public APIs, opens a second note, then
detaches that same retained original host through UIKit. Back must load the first
note while outside the window and queue its original restoration.

The four cases retain that document, open a third document, call the public
editor load on the same document, or closeFile without another load. Assertions
before the main-queue barrier prove the actual document, closed state and load
transition already occurred while selection, pending restoration and viewport
still have their initial values. A real main-queue continuation follows the
original queued block. The current request must restore its exact remembered
selection, caret state and viewport; retired requests must leave all three alone.
The 0.5-point geometry tolerance is unchanged. Each source file must retain its
original bytes. The helper closes its own documents, waits for original pending
writes and restores the two UserDefaults values touched by Workspace.open.

All 17 pre-existing host methods and helpers are byte-preserved, including the
separate pending-scroll cohort. SOURCE-PRESERVATION.json reconstructs the entire
prior fixture by removing only this new section. No previously accepted cohort
is selected for replay.

## Validation status and limits

Linux Swift6.4.3 frontend syntax parsing succeeded for the product's iOS and
macOS conditional branches and the current UIKit fixture. This is parse only:
Apple compilation and the four native scenarios are NOT_RUN until the separately
reviewed original native-host controller executes this source.

This candidate covers the deferred UIKit Workspace ownership boundary. It does
not claim full Sidebar navigation, multi-scene behavior, physical-device
acceptance or AppKit execution. No shared Mac allocation has been requested.

## Source-review fixture correction

Before any Workspace Native run, review of b922 identified the required meta
argument on the original public load API and the distinction between scrollTop
and Place.top. The added fixture now passes meta explicitly and measures
visibleTop, the original scrollTop + topInset used by Place. No zero-inset
assumption or geometry-tolerance change is introduced. The eleven product lines,
all four scenarios, the real queue barrier and all seventeen previous methods
remain unchanged. The earlier source and parse receipt are retained in Git;
no Apple compilation or Native result was attributed to that earlier fixture.
