# Original AppKit host for ActionOwnership5

This is a test host binding for the five original NotebookMiniAppActionOwnershipTests cases on product source 9a2a7bf01c66c597f3f6b7e3293199571227973b and original nested Hanlin source 621ab8ce82f122063c0c879219cfa1b1d93fd229.

The SwiftUI application host is copied byte for byte from the existing NotebookTorahIntegration macOS host. Its original type name and visible fixture label remain unchanged. The Xcode project and shared scheme change only target identities, the original test-file reference, local package linkage and bundle identities. TEST_HOST and BUNDLE_LOADER bind the XCTest target to the actual application executable. The test module remains NotebookInlineMiniAppsTests.

No product implementation or test assertion is changed. The fixture still requires a running regular NSApplication, activates its real NSWindow, checks visibility and active state, and uses the original Workspace/NoteDocument and capability ownership APIs. The previous Torah host result was not a full runtime pass and is not credited here.

The original SwiftPM attempt executed all 25 selected cases: 20 passed and these five failed application lifecycle/readiness. Its original nativeStatus NOT_RUN classification bug is preserved separately from the derived raw-test qualification. Accepted Native15, adapter14, component-set2 and remaining20 must not be rerun.

HOST-BINDING.json records exact source, host, test, products and donor-lock identities. The 23-pin seed is the genuine byte-exact Package.resolved retained from Native2; only the real Xcode resolver may change its root originHash, and every dependency revision, version and location must remain exact. Explicit bridge and presentation package environment paths must select the same original-hanlin root; no unified SDK selector or installed fallback is used.

A new bound host build, descriptor and signature validation, actual focused XCTest execution, and independent app/compiler/test process closure are required. Source parsing is not Apple build or runtime acceptance. The existing Products817 are not labeled as a host-compatible build.


## Composer lifetime successor (source only)

The historical Action5 binding is preserved in HOST-BINDING.action5.original.json.
HOST-BINDING.json now binds the same original AppKit application and test target
to the unchanged five ActionOwnership tests plus three new original-Workspace
composer lifetime regressions. The sole PBX change adds their source reference
and build membership; App source, scheme, SDK, lock23, products, resources,
TEST_HOST/BUNDLE_LOADER and signing settings remain unchanged.
Fresh resolve/build/signature/resource/descriptor and Native8 acceptance are
required. No previous Products or accepted20/15/14/2 result is reused as Native8.
