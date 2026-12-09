# Original Notebook inline-adapter UIKit qualification

This isolated application-hosted unit-test target references the whole, unchanged
NotebookInlineMiniAppsTests.swift at Notebook 401b4711605f8b98896b1261cdc45e6c4fb14e61.
It contains exactly eleven original methods. It links the real local
NotebookInlineMiniApps, NotebookKit, HanlinPresentationKit and HanlinRichUI products
with the original Vendor/Hanlin pin 4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0.
No implementation or test body is copied into this fixture.

The main Notebook project has an existing UI-test bundle, not an app-hosted unit
test target for this exact suite. This separate verification project adapts the
original Hanlin Composer native app/test graph using its original parser and
serializer. The original SwiftUI host source, app dependency, TEST_HOST,
BUNDLE_LOADER, LLDB TestAction and iOS 27/Swift 6 requirements remain intact.

## Source and dependency boundaries

Run prepare.py from this checkout only after initializing the exact original
Vendor/Hanlin source. It generates this project, its source-hash manifest and the
eleven-method expected inventory. It references the unchanged original host and
test files by path. All package manifests remain original.

The host links the original dynamic NotebookKit and uses Notebook's original
resource script and CodeSignOnCopy framework embedding. Only the source paths are
rebased for this isolated project. The script itself, its resource and App Intents
metadata checks, and the framework signature route are unchanged.

The initial fixture lock is a byte-identical copy of the admitted Notebook
24-pin lock, SHA-256 819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f.
Admission must verify actual locked checkouts and preserve any resolver mismatch
before a compiler starts. Do not update dependencies opportunistically or alter
original manifests to satisfy this fixture. The existing exact uim mirror may be
used through a run-scoped SwiftPM mirror configuration only.

## Native execution gate

Use the supported signed-in user's Aqua/gui/501 runner, process-scoped Xcode 27.2,
an owned iOS 27 simulator, a separate managed cache and jobs=2. First inspect
Test-action build settings for both targets at the actual simulator destination.
Both must resolve arm64, Debug ONLY_ACTIVE_ARCH=YES and normal Xcode Automatic
simulator signing. Do not use signing-disable flags for a native host.

Run build-for-testing through the existing mac-storage wrapper. Before launch,
strictly verify the generated application, embedded NotebookKit framework and
test bundle; inspect the original generated app-hosted xctestrun and retain its
exact bytes. Run test-without-building against that unchanged descriptor and the
whole NotebookInlineMiniAppsNativeTests target. Preserve every failure and
compare actual result identities with EXPECTED.json. The exact original two-second
continuation assertion and all other test assertions remain unchanged.

## Scope

Generation is NOT_RUN. A compiled or installed host is not a native pass. All
eleven original methods must execute with no failed, skipped or replaced case.

This qualifies adapter identity, opaque preservation, imported capability limits,
staging/replacement/revocation behavior, action fencing and the original factory's
closed admission boundary. It does not enable the factory or prove mounted inline
rendering, real user document persistence, full Notebook UX, physical devices,
shared storage, network providers or release acceptance. The existing source test
that requires originalMediaPolicyUnavailable remains unchanged and must pass.

## Preserved fixture build failure

The first actual BFT at cb026046 exited65 before any original case executed. The original PBX parser preserves a quoted newline escape; the fixture serialized that escape again and produced a shell path ending in resources.shn. The generator now normalizes only that copied command escape before using the original serializer. Its resulting serialized PBX command is byte-identical to the original main-app command after the required source-path rebase. The resource script, all original resource/App Intents checks, signing route, implementation and eleven test methods remain unchanged. The raw failure and generated-script digest are recorded in Evidence/Fixture-Shell-Newline-20261209.json. A native retry remains required; source correction alone is not PASS.
