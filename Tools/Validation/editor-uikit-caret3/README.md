# Original UIKit table caret3 — exact retained-build continuation

The source eb9fd00f35a96b4775d5d25721c4a1aad9cee102 and its three original new
caret/arrow methods are unchanged from the closed BFT in run49132463867.
The exact448-source manifest, fixture62414d,
source-to-display/native-grid runtime, old9 reconstruction and all assertions
are preserved byte-for-byte. This namespace does not contain selection20df.

CI02 BFT passed in459.738500833 seconds, including four signatures/resources.
Its later native command timed out at the original360-second deadline before
any case or output. That failure and its independent physical closure remain
in proof fb6e3465bf35117194beeff8fa167148c54a47a9.

This wrapper reuses the already reviewed b4b19213 test-only continuation:
download artifact16685396988 from exact run49132463867; verify all89 receipts,
15 pinned admissions, exact319 Products (253149698 bytes), unchanged Xcode27/
SDK27/runtime24A434, descriptor, four signatures and resources; then invoke
the original three selectors and strict raw+xcresult qualifier. The fresh
four-pin resolver does not compile. BUILD-RESULT explicitly records retained
BFT qualification, never a new build or test acceptance.

The independent b4 startup diagnostic remains byte-identical. After180 seconds
with no output it may sample only the exact native xcodebuild PID/parent/PG/
birth and exact command once, for1 second under a15-second owned-sampler
deadline. It is not a wait callback, cannot signal the native target, does not
change the native360-second deadline, and cannot affect native PASS/FAIL.
The phase budget retains2GiB work plus128MiB diagnostic and a separate512MiB
reserve. The native driver and close/retention semantics are unchanged.

Only a reviewed guarded normal push to
test/notebook-uikit-caret3-reuse-ci-20261213-ilan starts this continuation.
The prepare branch cannot trigger it. No shared Mac, new simulator, runtime
installation, TCC mutation or accepted-cohort rerun is involved.
