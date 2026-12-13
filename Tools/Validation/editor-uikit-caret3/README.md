# Original UIKit caret bidi regression — three cases

This fresh cohort binds source df604230ac3c15e2ffcc1f65206211b4702bd241 and its
449 original source inputs to the existing NotebookEditorSDKNativeTests host.
It follows the actual caret3 result of one passed and two failed cases. The
shared insertion-point helper changed, so regression of all three cases is
required. The original requested-offset, logical 0/4 edge, row transition and
non-mutating-selection assertions remain. The reviewed selected-grid fixture
first activates the original collapsed cell before selecting a nonempty range;
the native UITextView oracle independently compares the physical caret edge.

The source retains all15 host methods, reconstructs the original9 fixture
exactly, and preserves the selection3 section byte for byte. Only caret3 runs.
Selection3 on source20df and FolderAccess2 on source4f4 remain separate frozen
test-only runs. Already accepted cohorts are not invoked.

A fresh build-for-testing is required for the changed TableModel and fixture.
No prior Products archive is admitted. The original ae9 driver, build0807,
four pins, host, unit scheme, resources, signatures, descriptor, Darwin process
birth/exit checks, and native360 deadline are unchanged. The reviewed bounded
diagnostic remains byte-identical d694. Failure of a sample is diagnostic only.
The small coordinator reporting correction preserves executed-but-failed
counts before the original failure assertion; it cannot qualify acceptance.

Acceptance requires three raw XCTest starts and passes exactly once, the same
three xcresult identities, zero failures/skips/unexpected tests, and independent
physical closure. Native status is NOT_RUN before actual execution. Source
review and Linux syntax parsing are not Apple compilation or acceptance.

TextKit chooses both insertion positions; glyph geometry only selects their
native affinity. Empty/hidden-only fallback is retained. Exhaustive mixed-bidi,
wrapped and ligature behavior is not claimed. Historical failure labels remain
unknown where the original log omitted word/direction information. Every old
failure, retained product and source receipt stays intact.
