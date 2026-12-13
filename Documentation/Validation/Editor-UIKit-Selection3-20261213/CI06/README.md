# UIKit native selection endpoints — CI06 Native 3 passed

Frozen source 783493cf6230b55a321b36184f65264fb8e2e669; retained-build control 392a14ff083895c8efad8d5b57caa70d007100ec. GitHub run 49154481301, attempt 1, job 151208701130, runner 1000033803.

## Actual native acceptance

Exactly the three original methods started and passed once each, with zero failures, skipped cases or unexpected cases:

- testUIKitTableSelectionKeepsLogicalHandlesAcrossMixedRunsAndCells — raw duration 4.270 seconds.
- testUIKitTableSelectionPreservesNativeWritingDirection — raw duration 2.324 seconds.
- testUIKitTableSelectionTracksWrappedNativeLines — raw duration 1.042 seconds.

The unchanged strict qualifier was executed independently on the retained raw XCTest log, xcresult summary and xcresult test tree. Its result equals both the producer qualification in RESULT.json and EXACT3-QUALIFICATION.json. The last raw pass record is interleaved with a system haptic warning; its complete case identity and Passed result are still present, and the original qualifier and xcresult agree without any log rewrite or qualification change.

The original xcodebuild process PID 2965, birth [1797191478, 4239], exited 0 naturally in 201.395069541 seconds, within the original 360-second timeout. It was reaped and its group closed without a signal. The startup sampler did not run because native output was already present.

## What this proves

The tests use the original foreground Notebook editor, original HTML importer, original table source/display mapping and an independent UITextView selection oracle. The first method covers Hebrew and English with automatic and opposite explicit paragraph directions, rich metadata and original cell padding. The second covers partial mixed-direction selections inside two cells and a selection spanning both cells, preserving the exact original whole-cell highlight rectangles. The third proves that the native text wraps across distinct lines before comparing the logical selection endpoints.

The original assertions and 0.5 tolerance are unchanged. Selection, Markdown source, load generation where checked, store write count, foreground session and first-responder state remain unchanged by the measurement.

The source fix preserves original glyph highlight geometry and obtains UIKit endpoint metadata through a separate private TextKit 1 measurement view. It does not reparent the original CellText stack. The retained view uses the exact attributed content and explicit current container width, with one query for the cell/range and at most one cached cell.

This acceptance is scoped to those three methods. Empty or hidden-only cell fallback, table-arrow navigation, device behavior and whole-app acceptance are not established by this run. The earlier selection failures and zero-start attempt remain unchanged.

## Reused original build, exact custody and closure

No new compiler invocation occurred. The exact 319 Products from run 49150539650 were requalified with the same Xcode 27/SDK 27/runtime 24A434, original four dependency pins, unmodified generated xctestrun, four signatures and original resources. The prior BFT passed in 419.588169 seconds; its Native 0-start timeout remains separate.

All 127 producer-index files, 15 exact control hashes and 449 source inputs (9,042,873 bytes) were independently verified. Every retained Product was checked by mode, size and SHA256, including ZIP CRC. The 319 Products contain 253,765,662 logical bytes. The two original AppleDouble entries were accounted for separately.

The unchanged Products manifest SHA256 is 8c3e0d94dced9b3cb7919ebde0fcc871fef188d8a87c1034f03dd3d54e499553. The newly packed ZIP is 81,389,439 bytes, SHA256 25d9cc9bdca327bebcd8086248803fbf1fe8a1b584300c22a0c907ff0e65dccf. Changed ZIP metadata does not change the verified original Product contents.

QUALIFICATION-01.json SHA256 e3d097b9e2ea3da97a27a0287e0ff5a64b688c038c27399f05f2f709a73fd8f3 joins all eight original phase children to natural zero exits, reaps and closed groups. Both actual GUI labels and program paths match the coordinator and independent closer. The owned simulator returned Shutdown, the original lock is available, source is unchanged, and absence samples before and after native-state return are empty. Physical closure SHA256 is 5aa6b254af706fa5027044545e788a5238a95730ec7ea94345beea8e78831040. Next owned allocation is zero.

The raw log retains six appearance-transition warning lines, 53 lines mentioning the unavailable simulator haptic library and two CoreUI catalog lines. These were not rewritten or presented as absent. The original XCTest and xcresult acceptance contains no assertion failure.

## Retention and handoff

Artifact 16694260774 is 83,359,721 bytes, SHA256 332df3807ac2b714f0509fac0f062e169578e3140dfd787cdde8f275efdecfec. Full job raw is 2,766,973 bytes, SHA256 6f0b8b53f0d6a1ce0aa1edf805417908567102705c50e196a1bfb212b91c2ed7. The test log is 78,773 bytes, SHA256 8b870e63d232c88e8629ddce9f7245e89bb10722cc7d93808b91e9ea2001ae09.

Archives and exact Products remain protected under /mnt/development/projects/evidence/notebook-uikit-selection-endpoints3-ci-ilan-3ebed39c/reuse01/. Every original producer receipt and full job log is included in this Git proof. The GCP custody worker PID 1247608 and five child groups were independently absent twice, receipt 37b2a3ad; the finite watcher PID 1229772 was also independently absent twice, receipt 64d22291. Retained data was not deleted and shared Mac allocations remain zero.

Arrow source 14050 is a separate frozen diagnostic cohort. No accepted cohort was rerun here, no old 301 custody restoration or release result is claimed.
