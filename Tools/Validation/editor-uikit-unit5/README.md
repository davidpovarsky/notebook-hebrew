# Original UIKit unit acceptance: tables 3 and FileOpener 2

This candidate compiles the original NotebookEditorSDKNativeHost scheme and
executes only five existing XCTest methods on an existing shutdown iPad
simulator with iOS27. The three table tests are direct PBX references to the
unchanged RichTableLayoutTests.swift file. The two FileOpener tests are direct
references to the original file from owner source9b7d3140. The original
NativeTests target now explicitly depends on the already existing local
NotesRichImport product, matching the original SwiftPM test target.

The 447-input source closure includes the exact original 446 harness inputs
plus FileOpenerTests.swift, with current file hashes. It includes the original
table implementation, the per-picker delegate retention fix, and the same
loadCount exposed public private(set) by owner05813172. It does not replace
any editor, synchronization, SDK or test implementation.

The original unit driver run_uikit3.py from b8b10baf is preserved byte-for-byte
as original_uikit.py. Its strict resolve/build commands, four signature and
framework-resource checks, unchanged generated descriptor admission, source
snapshot algorithm, simulator admission, and Darwin owned-child lifecycle are
called directly. The external unit_acceptance adapter binds the new source
count and five selectors across two classes. It requires five cases exactly
once in both raw XCTest starts/passes and the xcresult tree, with zero failures,
skips, duplicates or unexpected cases. The original 360-second test budget
and all boot/extract/shutdown limits remain.

Only the current five cases run. The macOS-only fourth table test and all
nine original host identity methods remain in source, with no repeat claim.
This run is separate from reloadXCUI3 and serializedUIKit3. The original
UIKit unit driver requires an application host, not XCUI automation.

The existing standard public-repository xcode-27 runner supplies a unique VM.
The compilation is fresh, serial jobs1, with the established2GiB work plus
512MiB RAM reserve. Four dependency pins are exact and unchanged. No shared
Mac path, cache, device, permission or allocation is used. No new simulator
or runtime is installed.

The coordinator uses the reviewed original Darwin worker lifetime and exit
receipts, with one GUI observation before submission and one after actual
worker disappearance. It does not poll launchctl while the simulator boots.
Independent closure verifies owned groups, labels, source, pins, Products and
the selected simulator. Retention inventories and archives Products without
a redundant SDK admission query. All raw evidence, xcresult and Products are
uploaded with one-day retention and must be preserved in GCP before expiry.

The prepare branch does not trigger the run. The sole trigger is
test/notebook-uikit-unit5-ci-20261213-ilan after source/control review.
No build or native PASS is claimed by this source preparation.
