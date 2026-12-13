# Original UIKit caret bidi regression — retained build, three cases

The frozen source is df604230ac3c15e2ffcc1f65206211b4702bd241.
Its original build-for-testing in run 49145564343 passed in 450.877604458 seconds,
but native cases never started before the unchanged 360-second deadline.
The complete failure, process return and immutable Products remain in CI05.

This separate run requalifies artifact 16690143331: 319 Products, all 98 producer
evidence entries and 15 pinned receipts. Source 449, Xcode 27, SDK 27, runtime 24A434,
four dependency pins, four signatures and the generated xctestrun are required.
No compilation is invoked and no descriptor or Swift assertion is changed.

The selected methods are exactly the same three original caret tests in the
frozen expected ledger. Existing serialized, reload, direction, table, FileOpener
and FolderAccess accepted suites are not selected. All 15 host methods remain
present. Regression of these three cases is needed because the native TextKit
insertion-point helper changed after the actual CI04 failures.

The original native process driver, strict raw/xcresult qualifier, 360-second
deadline and independently bounded diagnostic remain unchanged. Physical return
requires absent owned groups/GUI, the owned simulator Shutdown, unchanged source,
available local lock and next allocation zero. The old 301 custody is not restored.

Native and CI status are NOT_RUN before the single reviewed trigger. This is
test-only reuse, not a new BFT receipt or a claim of whole-app/release acceptance.
