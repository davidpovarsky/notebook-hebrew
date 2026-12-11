# Additional native iOS Torah ownership fixture

This application-hosted XCTest project compiles the same six
`NotebookWorkspaceTorahOwnershipTests` methods as the Mac fixture. Its UIKit
fixture requires a real foreground `UIWindowScene`, creates a genuine
`UIWindow`, and mounts the original `Workspace.editor.view` inside a real
`UIViewController`. It waits for the original `NoteDocument` and editor to
load, establishes the text view's first responder and selection, and invokes
the unchanged native binding. The six scenario bodies and provider fixtures
are byte-identical to the frozen Mac source
`847d31a73696479fda32db93e10becb34721da60`.

The application, foreground scene, Workspace, editor and binding are real.
Provider responses remain explicit data fixtures. The fixture restores the
previous key window when its own window retires.

## Current acceptance evidence — 10 December 2026

Tested source: `7e17a1bdbe85cb736704b3875643e9d70745d080`.

| Gate | Observed result |
| --- | --- |
| Original iOS package graph | PASS: all seven literal pins match; all seven checkouts clean |
| Build for testing | PASS, exit 0, 139.9 seconds |
| Signatures | PASS: strict app, embedded NotebookKit framework and XCTest; deep strict app |
| Original resources | PASS: generated AppIntents, NotebookKit/SwiftMath bundles and privacy manifest |
| Immutable inputs | All 600 exported source entries unchanged |
| Post-run products | All 152 app manifest entries and the emitted xctestrun unchanged |
| Six UIKit ownership scenarios | **NOT_RUN: 0 executed, 6 still open** |

The complete receipt is `NATIVE-ACCEPTANCE-20261210.json`. Archive identities,
verified readback and restore receipts are recorded in
`EVIDENCE-20261210.json`. The signed products remain available in the owned
Mac workspace for an authorized retry.

The first boot of the dedicated iPad timed out during the system's
AddressBook migration before any test began. A subsequent orchestration
attempt requested a desktop Simulator.app path that does not exist on this
host; that extra viewer command was removed. The original XCTest route does
not require that viewer.

The retained device then completed migration in 17 seconds. XCTest connected
to the original test manager, installed the original host, and requested its
normal debugger launch. The launch did not return before the 360-second
deadline, and no TestCase output was emitted. The result bundle remained
incomplete; its reader reported a missing Info.plist. The raw staging
diagnostics are retained. The third driver's secondary JSON parsing error is
recorded separately from this native launch stall.

The root coordinator subsequently enabled and verified Apple's normal
developer-tool authorization for the existing developer-group build user.
A fourth run used the same source, signed products, descriptor and device.
It again reached the launch deadline before any test case: exit -15 after
controlled timeout, no readable test summary, and no TestCase output.
That environment change alone is not an established fix. No signing,
foreground, permission, test or debugger flags were overridden by the fixture.
The device was shut down and handed back to the root coordinator.

This additional UIKit coverage does not close the independent Mac gate.
The Mac app-host result at `847d31a` remains FAIL: 0 passed / 6 failed /
0 skipped before scenario execution because the real application did not
become active. The original nine session tests remain separately reusable.
This fixture does not establish live corpus, online source-service, Inspector
visual, physical-device, shared-AI, full-app or release acceptance.

## Source correction and original failure

The original iOS build at
`a1539322bfd05381e6d0f4455a1159b38b8898cb` ran on 9 December 2026
and failed with exit 65 before test execution. It attempted to assign
Notebook's `EditorController` (an `NSObject`) to
`UIWindow.rootViewController`. The exact result and seven-pin admission
are retained in `BUILD-FAILURE-20261209.json`.

The correction mounts the same original editor view through a
`UIViewController`. It preserves all six scenario bodies and all native
foreground, window, document, first-responder and binding assertions.
`FIXTURE-CORRECTION-20261210.json` records the source comparison.

## Running the original fixture

Use the shared `NotebookTorahNativeHost` scheme and an actually coordinated
iOS 27.0 simulator destination. The target supports iPhone and iPad.
`NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` must name verified original
anytype-swift source `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`,
including the genuine PinkhaSharedTorah relative links and PinkhaKit targets.

Resolve the exact seven accepted dependency pins. Use the original managed
storage and GUI launch workflow with an isolated workspace/profile, check
current ownership and measured phase capacity, and retain the emitted
descriptor. Before test execution, verify source/dependency manifests, strict
signatures and original resources. Reconcile all six actual xcresult
identities and outcomes. A build or an installation is not runtime acceptance.

The project preserves normal automatic local simulator signing,
`TEST_HOST`/`BUNDLE_LOADER`, the real application host and original shared
LLDB scheme route. Do not replace the binding, synthesize activation state,
alter acceptance assertions, disable debugger/signature checks or edit the
emitted xctestrun to make a result pass.

## Original dynamic framework and resources

The fixture follows the original main app's NotebookKit resource phase and
CodeSignOnCopy Embed Frameworks phase in that order. It invokes the same
`Config/notebookkit-resources.sh` bytes with only the project-relative path
rebased. The original script copies real generated AppIntents metadata,
moves the actual NotebookKit and SwiftMath resource bundles, and copies
the original privacy manifest before the embedded framework is signed.

The app target uses the original resource-script setting from
`Config/Shared.xcconfig`. It does not import production bundle identifiers,
App Groups, runtime entitlements or signing exceptions. The serialized phase
command was decoded and compared with the original after path rebasing,
including its trailing newline. All these build/resource checks passed for
the tested source; six runtime scenarios remain unaccepted.
