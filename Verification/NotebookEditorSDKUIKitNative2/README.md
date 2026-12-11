# Original UIKit editor SDK host acceptance

The frozen product/test source is `154bdf102ab878ee8d76ac4b405a958143fb06df`. It contains the accepted e268 original editor product plus two actual UIKit host regression tests. The 445-file manifest preserves all 436 previous product/test inputs.

`run_uikit2.py` reuses the original Workspace11 GUI, managed build, signature/resource, generated descriptor, process ownership, freshness and exact XCTest qualification path. The recorded diff changes only this SDK scope: two declared cases, four original pins, host names and owned paths. Independent review is conditional on actual native execution. Eight inert qualification checks passed; these are not native cases.

The strict dependency resolver actually passed on Mac1 in 18.171 seconds on 2026-12-11. All 445 inputs and all four pinned clean checkouts remained unchanged. Result SHA256: `6144c1bbd989b6246a3cf4efef86a788b11473dd614dd5700d41d313f1636139`. Physical closure SHA256: `4834e29502b8ddff2ab5b56c5996a7f0b6a361fe5286cf6ee5937efc804acfac`. Raw evidence is in `Documentation/Validation/Editor-UIKit-Host-20261211/resolve-01`.

**Build-for-testing and the two native UIKit cases have not run at this checkpoint.** Each original phase requires a fresh joined resource forecast and the previous phase's physical closure. No automatic successor, alternative test host, rewritten descriptor, separate runtime/storage layer or shared Unified Documents writer is introduced. Original accepted AppKit native10/native24 and UIKit library compile evidence remain separate.
