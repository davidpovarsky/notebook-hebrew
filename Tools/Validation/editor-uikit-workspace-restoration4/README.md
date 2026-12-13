# Original UIKit Workspace restoration Native4

Frozen source da7e7ef2c1d76240a8fb0082cead699d3595707b, parent b922efd91a2bf50784d95cd1d8d0b60086d3ba20.
Fresh original BFT required; no retained Products or earlier PASS is reused.

The four named Workspace tests execute the original NoteDocument/open/goBack/
closeFile and NoteEditorHost paths. Public transitions are asserted before the
real main-queue barrier. Geometry follows the original visibleTop/Place contract
with tolerance 0.5. The 11 UIKit product lines do not change AppKit or in-window
restoration. Prior b922 fixture issues were corrected before this freeze.

The original 450 paths contain all 21 host methods. Stripping this new section
reconstructs all 17 prior methods/helpers, then the unchanged existing 15/14
historical preservation checks are applied. Only the four new methods run.
Separate ScrollRestoration3 sourceb533/control1938/run49167631516 is untouched.

Runtime derives from reviewed 1938. Build0807/driverae9/diagnosticd694 are
byte-identical; process_rows and GUI regular expressions are unchanged. Strict
raw + xcresult exact-once/zero-skip acceptance and original 900/360 deadlines
remain. Exact label, program path and sparse-checkout joins are verified.

Only source/preparation and Linux syntax parsing exist so far. Apple compilation
and Native4 are NOT_RUN. Shared Mac allocation is 0. Public existing xcode-27 CI
executes only after one reviewed trigger: test/notebook-uikit-workspace-restoration4-ci-20261213-ilan.
