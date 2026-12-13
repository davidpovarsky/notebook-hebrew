# Native UIKit caret geometry — CI02 exact nine passed

Frozen source: 78f6e90fe032407b426de4b8a57951aeb89b8ca1.
Retained-build control: 7c59a558dae25dea1ea10e774897ce70376f18ab.
GitHub run 49163688708, attempt 1; job 151238206138; runner 1000033873.

## Actual native acceptance

Exactly nine selected methods started once and passed once. There were zero failures, skips, expected failures or unexpected cases. The original strict qualifier was executed again against the unmodified XCTest log and xcresult summary/test tree, and its result equals the original EXACT9-QUALIFICATION.json. XCTest ran on the original iPad (A16) simulator, iOS 27.0, build24A434, arm64.

The accepted methods are the original requested-position caret and selected-grid caret cases, the corrected physical point-entry arrow case, the three original selection cases (writing direction, logical endpoints across mixed runs/cells and wrapped lines), RichTableLayoutTests.testVerticalAlignmentKeepsHebrewCaretsAndHitTestingInTheDrawnText, and the two original RichTextDirection cell-direction cases. Other suites were not selected.

The original xcodebuild process PID2845, process group2845, Darwin birth[1797196052,63550] exited naturally with code0 after262.19433925 seconds. Its original360-second deadline was unchanged; no termination signal or timeout was used. The startup diagnostic did not sample because the native command had already produced output.

Original native result SHA256 fe274de2679db9f1afa7f3e0727581fd85a3345b84bc1217c98ea5349cd3a1a6.
EXACT9-QUALIFICATION.json SHA256 db4d967b071940ad4637d26548a2a1eea7207294df50e7b491a30a1872cc69cb.
The native log is139,743 bytes, SHA2567682eda66a1ec655e9f15059dbff6580d7fdb82c7690cf44b50c4ef5eca2be33.

## Twelve measured physical entries

All12 original native-caret-entry JSON records parsed without error. Every actual logical offset equals the independent UITextView expected offset, and all four components of each actual caret rectangle equal the independent native rectangle exactly. Maximum measured CGRect delta is0; the original test tolerance remains0.5.

This includes Hebrew with automatic and explicit LTR direction, English with automatic and explicit RTL direction, entry from either physical side, and next-row entry. The Hebrew/LTR entries now agree with the native positions that contradicted the old script-derived0/4 expectation. The earlier Arrow CI03 failure and its twelve diagnostic records remain preserved in proof7497289; they were not retroactively converted to passes.

NATIVE-CARET-ENTRY-RAW-READBACK-01.json SHA2560976e28bbaa58eaf9af564d241633f3831762ef5eb2fc466d1cc45b6267c2560 retains the full records and computed deltas. This is Notebook's existing physical point-entry contract. It does not assert UIKit keyboard-navigation semantics.

The product uses the already accepted private UIKit measurement cache for caret rectangles and horizontal navigation. The arrow fixture takes both offset and CGRect from the same independent opaque native position. The original0.5 tolerances and all other14 host methods remain unchanged.

## Original retained build and exact custody

No compilation was invoked in this continuation. The original graph resolved with exit0 in29.074688875 seconds, and the retained Products were extracted in1.010608166 seconds. The same original Xcode27/SDK27/runtime24A434, four dependency pins, generated unmodified xctestrun, framework resources and four signatures were requalified.

Donor run49160604486 is preserved separately in CI01, proofb768fd5. It had an actual439.740588-second fresh BFT pass but zero native starts before its360-second timeout. Its391.644575-second process lifetime and15.874344-second diagnostic timeout remain recorded as failures of that attempt.

All139 producer files,15 control hashes and449 source inputs/9,047,601 bytes were independently verified. All319 Products, totaling253,865,699 logical bytes, match the donor by content, mode and manifest; ZIP CRC was checked and the two original AppleDouble entries were recorded separately. The unchanged Products manifest SHA256 is44917aa646c04c5957f36e3b46b294f56d16d744a4f2056e63fe21b2defc03c4.

The repacked Products.zip is81,403,768 bytes, SHA256d13897558e7ba36db49160998e9bda5ec1325833f9381fd10c93199f20f8e194. Archive metadata was repacked; individual Products and the source were unchanged. Artifact16697038868 is83,524,016 bytes, SHA256dcbb1a7bdf76a6a7e898adc78a014e0850afd2dfc6f8ccbd19e1b4d1accee340. Full job raw is2,901,079 bytes, SHA256e3ba634086ece954bcdc714f8dd7191128aafdf6c74ce406096006c2c5da96c8.

The artifact and exact Products remain protected under /mnt/development/projects/evidence/notebook-uikit-native-caret9-ci-ilan-3ebed39c/reuse01/artifact-16697038868. Retained evidence was not deleted.

## Physical return and preserved observations

QUALIFICATION-01.json SHA256fb3a30e0a6be04ea514cecfeceef96423ecf5025371487c56d16c8fa67afe1d7 establishes NATIVE9_PASS_WITH_ORIGINAL_STRICT_QUALIFIER_AND_PHYSICAL_CLOSURE.

All eight original phase children were reaped naturally with closed groups. Both actual GUI labels and ProgramArguments join their submitted property lists. Original build/test worker identities were absent before terminal readback; simulatorShutdown, original lock availability, unchanged source and independent absence samples before and after native-state return all passed.

PHYSICAL-CLOSURE.json SHA2562a2b693b21cc78ee210ce295c59053080c742521766e96eb5b2bfd3952ec4cb7. Its native status isPASSED and next owned allocation is0. GCP custody worker1297711 and its five groups were independently absent twice, receiptfbd7f67c749e075a211b286cc8fa9d38dff5584fe749ec8f113b5bc92c9bd02e. Finite watcher1292889 was independently absent twice, receipt25a9d95eed521b4ceddecae990a289f98c1dae83d50f5a379abbc383bd379fcf. Shared Mac allocations remain0.

The full raw log retains12 appearance-transition warnings,115 lines mentioning the missing simulator haptic library, and2 CoreUI catalog lines. The xcresult summary reports an empty runtimeWarnings array. No warning was removed or converted into a test result. One later read-only transport request returned an Internal error; its unchanged record is retained, and the exact read-only retry succeeded. It caused no native rerun or source mutation.

The superseded cfee controller was never triggered. The sole pre-trigger correction in7c59 updates ADAPTATION.runtimeHashes to the actual ten runtime files while preserving the original ca7 map as freshControllerRuntimeHashes. No runtime source, selector, assertion or timeout changed for that correction.

## Acceptance boundary

This accepts the exact nine listed UIKit methods on source78f6 and the original simulator/runtime. It covers the original selection regression and directly affected table/direction consumers of the changed shared geometry. Empty or hidden-only UIKit cells, exhaustive mixed-bidi affinity, device behavior, complete application behavior and release readiness remain outside the claim. The existing empty-cell geometry assertions are in a macOS-only source file. No broader acceptance or release is inferred.
