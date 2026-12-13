# UIKit table caret — CI06: actual two passes, one arrow failure

Source: df604230ac3c15e2ffcc1f65206211b4702bd241.
Control: 583f42da257966f70c67c54d479790f51febe8ba.
GitHub run 49149329574, attempt 1, job 151192345426, runner 1000033762.
This is the reviewed test-only continuation of the closed CI05 build, run 49145564343. No new compile was invoked.

## Actual result

All three original selected methods started exactly once. Raw XCTest and xcresult agree:

- testUIKitTableCaretKeepsGridGeometryWhileTextIsSelected: PASS (0.887995 s).
- testUIKitTableCaretUsesRequestedPositionWithoutChangingSelection: PASS (0.721711 s).
- testUIKitTableArrowsEnterTheVisibleRichCellEdge: FAIL (8.921634 s).

The native xcodebuild process returned 65 naturally after 301.949509 seconds. No deadline or assertion was relaxed; no native process signal was needed. The frozen strict three-pass qualifier independently rejects this result. There is no overall Native3 PASS.

The labelled arrow failures concern שלום in an explicitly LTR paragraph: right entry returned shown offset 0 instead of the fixture's 4; left entry returned 4 instead of 0; the row-entry assertion also returned 0 instead of 4. A separate native endpoint comparison was 177.984375 versus 178.5 at the unchanged 0.5 tolerance. These are preserved observations, not a decision to change product offsets or the test oracle. The existing selection diagnostic records show that native endpoint affinity and glyph-run boundaries differ in this case; a separate read-only arrow diagnostic will resolve the contract.

RESULT.json retains the original all-pass-only testCountPassed default 0. The independent raw/xcresult receipt establishes the actual two passes and one failure without rewriting the producer result. Source locations in XCTest retain the original donor build directory because the unchanged Products were reused.

## Custody and closure

All 1,288 producer-index files, 15 frozen control hashes, and 449 source inputs were verified. All four package pins and before/after source snapshots remain exact. Retained donor build admission requalified the same Xcode 27.0, iOS runtime 27.0 / 24A434, generated descriptor and four signatures; the test host admission verifies its original three bundle signatures.

All 319 Products files (253,597,034 logical bytes) match the donor manifest byte-for-byte, including mode and SHA-256; archive CRCs pass. The two original AppleDouble entries are retained separately. Repackaged Products.zip SHA-256 is 20f0636e3a82ba0be534f635d63ea9d2e0c57ff5df2dcf5c5488a578e15366db, manifest 77de91b4896eba1e00913f5dbe93c87d27c859ba764e2171646e8f2e497fb5c2.

All eight original command children were reaped and their owned groups closed. The independently observed physical closure is 76c9c423e2fe6c72219e600f2b996ed5063863519326434696d264636483162b: both GUI labels absent, two absence samples before and after simulator return, owned simulator Shutdown, original local lock available, all 449 source inputs unchanged, and next allocation 0. No shared Mac allocation was used. The separate Linux custody worker also has an independent two-sample return receipt.

Artifact 16691113409 (109,836,891 bytes), SHA-256 5e377fcb07b4533aa500b3d5f8b23de10d835480dca3fa8e6b66de22828016e0, and Products.zip remain durably retained at:
/mnt/development/projects/evidence/notebook-uikit-caret3-ci-ilan-3ebed39c/bidi-reuse01/.
Large archives are not duplicated into Git. This directory preserves complete raw xcresult, test log, full job log, original provider/phase/custody receipts and the independent qualification.

## Scope

The accepted requested-position and selected-grid cases are separate from the failing arrow case. Prior CI01–CI05 evidence remains unchanged. Frozen selection source 783493cf and FolderWindow source 049abbce are separate cohorts and are not covered by this receipt. No app-wide acceptance, old 301-Products custody restoration, archive, signing or release is claimed.
