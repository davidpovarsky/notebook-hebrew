# Existing iOS callback tests — prepared execution, not run

## Scope and immutable inputs

This is one dedicated package build-for-testing followed by one serial execution of the two existing iOS-only NotesSyncLiveControlTests methods. No product, test assertion, handler fixture or package pin changes are proposed. The existing source has @MainActor isolation, saves/restores process-global handlers with defer, checks exact session/lease forwarding, and checks the existing missing-handler/stale-lease errors. No real Notes, outbox, ledger or iCloud data is needed.

The earlier app BFT contains only NotebookUITests. It cannot supply this package's missing NotebookKitTests bundle. metadata03 actually observed NotebookKit-Package; no historical successful iOS package command or hard timeout was recovered. The commands below are a new execution of the original existing tests, composed from the accepted managed BFT/native runner patterns. Their bounds reuse those proven patterns; they are not represented as a previously executed package recipe.

All710 frozen inputs stay bound to source f0b1de974750e5430bdfc747a3568e60aaba4f57 and manifestb2e476b749f904d50e25bca91324a32c5acb82d58bff59fb4f4a8d2bd69c6b21. Package root is /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit. Its manifest89b15635 and four-pin lock35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660 remain exact. The parent application's five-pin lockb72ff2f3 and adjacent NotesSyncKit lock521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77 also remain unchanged.

The four dependency revisions are listed verbatim in PLAN.callbacks.prepared.json: beautiful-mermaid-swift6a23a29e, elk-swift32f8042e, SwiftMathfa8244ed and SwiftSoup8397a860. iTorahShortcutsKit is not added to this four-pin package graph.

## One package BFT

Use the unchanged managed build tool612cb6b3 /launcher7c44295d and finite observer6b57d12a, Xcode27.0/27A266a, normal m1/Aqua. No compiler, resolver, simulator or test was launched during this GCP preparation.

```text
/Users/m1/.local/bin/mac-storage build
  --workspace /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit
  --project NotebookKit --profile ios-livecontrol-callbacks-3ffe18bd
  --dependency-file /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit/Package.resolved
  --need-gib 3 --margin-gib 1 --
  -scheme NotebookKit-Package -configuration Debug
  -destination generic/platform=iOS Simulator
  -disableAutomaticPackageResolution -onlyUsePackageVersionsFromResolvedFile
  -skipPackageUpdates -jobs 2
  -resultBundlePath /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-bft-01/result.xcresult
  -showBuildTimingSummary build-for-testing
```

The JSON plan stores exact argument boundaries; the displayed command is line-wrapped for review. Working directory is the package root. The managed tool supplies its own derived/source/package-cache arguments. Any direct Xcode cache argument uses the actually validated spelling -clonedSourcePackagesDirPath.

Reserve3GiB new disk and3GiB additional RAM, plus current peers and the original1GiB disk/1GiB RAM operating margins. Keep the original1500-second build command,1800-second whole phase and180-second artifact/closure reserve. These are conservative forecasts, not enforced allocations or historical package measurements.

The package is a distinct managed workspace/profile. Its exact new keys have not been observed and are not invented. The unchanged managed plan command, recorded in JSON, is a pure preflight step within the admitted BFT phase; it binds the actual new owned lock, derived, sources and package paths before copying or compilation. Reject a path collision with the original app derived key8e53126f8ff60a0ba4da64cf. Keep the app's original/preserved Products and xctestrun intact.

## Cache reuse and custody

The proven owned app source cache8e53126f8ff60a0ba4da64cf and package cache7395facf8adaf75d2e6598e8 already contain all four revisions. After acquiring the Notebook operation lock and the original cache workspace lock, copy only those four clean checkouts and their eight self-contained bare repositories into the new package-owned managed paths. Use the existing bounded independent-copy/alternate-relocation procedure; do not write a foreign cache, borrow peer objects, copy the31-dependency peer graph, or add a fifth pin. The prior full five-pin materialization67,784,704B is an upper bound for this four-pin subset and is included in the3GiB forecast.

New keys and directory absence are verified before any copy. Existing partial or completed target contents require reconciliation rather than overwrite. Exact HEADs, clean tracked source, independent usable objects and actual copied alternate/origin paths must qualify before build. Source caches can be reused; a compiled-object hit is not demonstrated. The new workspace/scheme identity may compile its own objects, so no disk/time saving is assumed from the original app derived cache. This is the reason for retaining the full3GiB forecast.

BFT acceptance requires exit0 plus the actual iOS Simulator NotebookKitTests.xctest and a real generated xctestrun whose enabled NotebookKitTests target resolves to that bundle. Resolve emitted framework/resource and test-host paths from the descriptor; do not substitute NotebookUITests or guess a runner filename. Verify emitted signed products normally and preserve complete Products plus an independent verified copy, byte/link manifests and the actual xctestrun hash. No UI or runtime pass is credited at BFT.

## One focused native execution

Use the same package workspace/profile and actual BFT descriptor, after BFT's external physical closure and a separate current root native allocation. The two receipt-bound values below come only from the verified BFT and one fresh owned device creation:

```text
/Users/m1/.local/bin/mac-storage build
  --workspace /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit
  --project NotebookKit --profile ios-livecontrol-callbacks-3ffe18bd
  --dependency-file /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit/Package.resolved
  --need-gib 2 --margin-gib 1 --
  -xctestrun ${verifiedBft.xctestrun.path}
  -destination platform=iOS Simulator,id=${ownedDevice.udid}
  -parallel-testing-enabled NO
  -maximum-concurrent-test-simulator-destinations 1
  -test-timeouts-enabled YES
  -default-test-execution-time-allowance 240
  -maximum-test-execution-time-allowance 300
  -resultBundlePath /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-native-01/result.xcresult
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence
  test-without-building
```

Reserve2GiB new disk and3GiB RAM plus current peers and the same1GiB margins. Retain the existing1080-second command,1500-second whole phase,60-second closure reserve and240/300-second per-test bounds. The two existing methods execute serially on MainActor. Do not create another test, alter a callback expectation, add a skip, rewrite a test plan or fall back to macOS.

Create at most one uniquely owned Notebook-PRO02-Callbacks-iPhone-3ffe18bd-01, iPhone18Pro on the verified iOS27.0/24A434 runtime, only after native admission. An existing same-name device or uncertain creation is a reconciliation boundary. No borrowed device, erase or automatic replay. Retain the device data and confirm its Shutdown after the run.

Acceptance is actual xcresult total2/pass2/fail0/skip0/expected-failure0, plus both exact completed case names in the result/log and source/product identities still intact. Exit0 alone or target enumeration is insufficient. Preserve the xcresult, raw output, exact invocation and actual test descriptor. A failure remains a failure.

## Coordination and practical limits

No phase self-releases resources: use the existing finite observation rules, explicit ESRCH evidence, null for unavailable memory, bounded own-group termination, two external closure samples, source/workspace lock checks, actual device shutdown and root handback. Admission always joins current peers; the late-Niv qualification from metadata03 remains separate and cannot serve as a future allocation.

Original UI4 stays first in its separately agreed queue. The package BFT/two-callback phases follow PRO01's agreed native59 slot unless root establishes a genuinely independent current fit. This document and JSON do not grant either phase.

These two callback cases close only the direct iOS intent-handler assertions if they pass. Full Live Activity appearance/taps, app sync, Notes import/ACK/outbox, original UI4, physical S11 and TestFlight retain their separate acceptance evidence.
