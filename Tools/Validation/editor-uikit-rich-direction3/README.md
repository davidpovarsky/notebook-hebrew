# Original UIKit rich text direction acceptance: 3 cases

This candidate adopts owner source c9092c1b on the accepted c808 native host
source. The original RichTextDirectionTests.swift file is referenced directly
by the existing NotebookEditorSDKNativeTests target. No Swift test body or
assertion is copied, replaced or weakened.

The 448-input closure is the accepted 447-input host closure plus that one
original test file, with current source hashes. The product change preserves
automatic paragraph writing direction, resolves table alignment from displayed
text after removing rich metadata, and retains explicit rtl/ltr precedence.
The three methods cover Hebrew and English start/end alignment, explicit
overrides, both inline render paths, actual native caret edges and original
HTML import through EditorController.load.

Only those three new methods execute. Already accepted UIKit Table3,
FileOpener2, reloadXCUI3, serializedUIKit3, Mac table4 and Kit141 cohorts remain
separate and are not selected. Prior fixtures stay byte-identical.

The original unit driver run_uikit3.py from b8b10baf is preserved byte-for-byte
as original_uikit.py. Its strict resolve/build commands, four signature and
framework-resource checks, unchanged generated descriptor admission, source
snapshot, simulator admission and Darwin child lifetime are called directly.
The external adapter binds only this source closure and exact three selectors.
It requires three cases exactly once in both raw XCTest starts/passes and the
xcresult tree, with zero failures, skips, duplicates or unexpected cases.
Native test, boot, extract, shutdown and cleanup deadlines are unchanged.

The existing public-repository xcode-27 route provides a unique standard VM.
This changed source requires a fresh build, serial jobs1, with the established
2GiB work and separate 512MiB RAM reserve. The four pins are unchanged.
The existing shutdown iPad uses the installed iOS27 runtime. No shared Mac
allocation, cache, device or permission change is involved.

The proven unit5 coordinator waits on original Darwin worker identities and
exit receipts. It observes each GUI label before submit and after actual
worker disappearance. Independent closure verifies owned groups, labels,
source, pins, Products and the selected simulator. Product inventory does not
repeat SDK admission. Full logs, xcresult, receipts and Products are retained
and must be copied to GCP before the one-day Actions artifact expiry.

The prepare branch does not trigger CI. After review, one guarded normal
push to test/notebook-uikit-rich-direction3-ci-20261213-ilan starts this cohort.
Source and synthetic checks alone do not claim Apple or native acceptance.
