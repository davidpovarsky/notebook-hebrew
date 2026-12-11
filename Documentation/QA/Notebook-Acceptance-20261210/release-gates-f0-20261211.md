# Frozen-source release gate reconciliation — 11 December 2026

Evidence snapshot: 2026-12-11 02:28:03 UTC. Later lane results require an additive receipt; they are not assumed here.

## Scope and decision boundary

This is a source/evidence reconciliation for product baseline `8cd13b0615b518b6c94afe83f7ff478a07c76187` to frozen application source `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The existing frozen build manifest contains 710 inputs. The prior GCP comparison found **36 files, 680 additions and 53 deletions outside Documentation**; this includes tests, localizations and shortcut distribution documentation, not only application Swift.

The evidence supports the focused component fixes and a complete simulator build. It does **not** yet establish current app UI acceptance, execution of the two iOS-only callback regressions, actual discovery in the system Shortcuts editor, the current Apple Notes → Notebook → durable ACK chain, or a new signed distribution upload. Do not call the entire synchronization feature accepted from these component receipts.

No tests or Mac workloads were dispatched for this reconciliation. Existing test receipts were reused. Current BFT terminal information below was supplied by its sole owner, `/root/asana_quality_storage`. This document does not change source, test assertions, release ownership or acceptance thresholds. It applies to the frozen source; the release owner must separately bind the final merged source and the actual archive.

## Original pre-release contract and the physical boundary

The repository's [AGENTS.md](../../../AGENTS.md) explicitly requires **actual App Intent discovery, focused durability/concurrency/boundary tests, and signed archive validation**. It separately requires upload completion, ASC processing VALID, and availability to the existing tester group. It preserves framework App Intents metadata packaging and the Siri phrase guard against 90626. Physical iPad, background and locked acceptance must remain separate.

The retained S09 audit classifies automated/simulator/system Shortcuts/signing checks as pre-release; S11 is physical acceptance after TestFlight. [The 54-scenario guide](../Notebook-Full-App-Physical-Acceptance-20261210.md) expressly preserves that distinction and rejects a circular dependency. [The 1.5.0 release clarification](../../Notes-Sync-1.5.0-Release.md) records delivery of a qualified device-test candidate while the full S09 matrix and S11 physical acceptance remained open. This is a historical scope clarification, not permission to turn a failed current regression into PASS.

**Evidence limit:** the complete original S09 description and comment `1221057690127902` were read during the earlier audit but their verbatim text is not retained in this worker's recovered checkpoint. The reuse index preserves the reference/read count, not a per-cell release map. The exact mandatory categories above are present in retained primary repository instructions; this report does not invent a universal pre-upload requirement for every one of the 54 cells, all 2/8/24-hour runs, or genuine iCloud URLs.

| Requirement or decision | Current frozen-source evidence | Status and consequence |
| --- | --- | --- |
| Focused changed durability, concurrency and fence behavior | SDK 10/10, current macOS host 10/10, rich-table parser 9/9; source bindings below | Accepted for their recorded scopes. Two new iOS-only callback cases remain unexecuted and are a concrete gap in the changed iOS path. |
| Current complete application build and test-product custody | Original f0 BFT PASS; new Mac1 BFT also terminal PASS with physical closure | Build accepted. The new product permits four UI tests; BFT ran zero tests. |
| Current automated/simulator UI behavior | Four existing UI selectors are preserved; their current execution is still pending at this report's cutoff | Keep UI acceptance open. A build, metadata copy or debug fixture cannot replace execution. |
| Actual App Intent discovery | Current signed Mac QA app launched, but Discovery02's Shortcuts traversal hung; no successful discovery/dispatch | Open. The existing system-editor UI test can establish its stated discovery/insertion scope if it actually passes. |
| New distribution archive, signing/export and Apple validation | This lane has no current f0 distribution receipt | Root-owned, open until the chosen release source, provisioning, Archive, IPA and validation are bound to actual results. The signed Mac QA copy is not an iOS distribution archive. |
| Upload and internal delivery | Last historical accepted build is 1.5.2/2026120702, ASC 774ac6cb-438f-4932-b331-c7320f935ccb | A new release still needs independent COMPLETE / VALID / IN_BETA_TESTING and membership in ״בדיקה״. These are delivery checks after upload, not prior successes inherited from build 0702. |
| S11 physical iPhone/iPad and device-only behavior | Not established by simulator or macOS receipts | Remains open after a qualified TestFlight candidate is supplied. Missing device evidence is never PASS. |
| Full 54-scenario coverage and QL-04 long runs | Existing narrow evidence is reusable; full application 2/8/24-hour runs and several other cells remain open | Continue these assigned obligations. Retained sources do not establish that every cell is a universal upload prerequisite. |
| Genuine iCloud shortcut installation/update | No verified iCloud URLs; explicit signed-file fallback exists | Feature acceptance remains open. Absence of a share URL alone is not a universal upload blocker under the existing distribution contract. |

Root retains the coordinated integration/release decision. Release ownership ACK and capacity are outside this read-only gate audit and are not inferred from another worker's silence.

## Accepted component evidence and its limits

| Changed area | Existing accepted result | What it proves; what stays open |
| --- | --- | --- |
| Batch pause, cancellation and stale/foreign fences | SDK native 10/10 at `4a4ac82fa4177f6df64256035cff1f815b4dfd34`; raw log SHA-256 `699dc3f11c228071b66cc7acf229a25a546fbf8aa5406eeccde7c6b133af246f` | Foreign/old lease rejection, active claim retained for pending pause, committed ACK count, cancellation and compatibility behavior in the selected component tests. Source and tests are unchanged in f0. No system Shortcut execution is implied. |
| Current app host controls, activity publication, provider ownership and location | f0 macOS native 10/10, zero failures/skips; RESULT `a352f4708bd95635197f16282d4de944c1c05dd895216b6a40f6e751f5d7bbb9`; log `c7df9ed63e27dd17404c62be85224e39c1c03a875ac5062e4a511ec695c9acb7`; closure `7154cd07d5269bb4ae75577bebb716c7537244d98ffe1172a20b0589f842c205` | Two host/control tests, two Activity publication tests, two Nextcloud ownership tests, four Location tests. The original missing pause overload compile failure remains in history; the fix is in f0. The two `#if os(iOS)` callback bodies were excluded on macOS. |
| Rich tables | Parser 9/9 at `e36ad0599d5a82e9190416a08109fa82a71731fb`; RESULT `e5055031c3468275e7e46b3334bea57fd73a7530097a0dcd4fd48a4c5d2e2e25` | Paragraph/inline/RTL data and source asset preservation in fixtures; explicit refusal beyond 64 columns. Parser and test blobs are identical in f0. This is not real Notes export, current native import/ACK or app rendering acceptance. |
| Nextcloud | Original `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1` manager/settings/test blobs equal f0; current host two tests also pass | Owned pause/cancel/resume and retained engine/WebDAV fixture scope. Real configured provider/WebDAV account, grants, unavailable-provider recovery and network reconnection remain separate open work. |
| Location/picker | Original `54516abc460df9fd648e22d966d6072d1accdd30` Workspace/Location test blobs equal f0; current four native controls pass | Selected Markdown routing, rejecting file-as-folder, original bookmark URL and unreadable location handling in unit/native scope. The prepared actual picker cancellation/three-file run and iOS sandbox/provider grants remain unaccepted. |

Primary receipts are [Live Controls](../Notebook-Live-Controls-20261210.md), [Native Sync Quality](../Notebook-Native-Sync-Quality-20261210.md), [Rich Tables](../Notebook-Rich-Tables-20261210.md), [Storage Acceptance Recovery](../Notebook-Storage-Acceptance-Recovery-20261210.md), and [Reuse and Native Gates](../Notebook-QA-Reuse-And-Native-Gates-20261210.md). Exact reference hashes and the ten previously verified source-blob equalities are in the companion JSON.

Retain the existing 10,000-note/100-ACK, 90,048-operation and component 24-hour receipts at their original scopes. The four real Mac windows and PDF/attachment/cold-readback runs are likewise accepted narrow evidence. They do not become physical-device acceptance or a continuous full-application leak/soak run. Recovery200 remains staged and unentered under the fresh owner; no old uncertain write was replayed for this review.

## Current BFT and the four UI cases

The new Mac1 BFT terminal directory is:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-bft-01`

Its owner supplied these actual receipts:

| Receipt | SHA-256 |
| --- | --- |
| RESULT.json | `eaaec5ebdb10d5b72abb47fd84568fd2453286df378057e9b3556cfb06e03519` |
| ARTIFACT-CHECKS.json | `3235fbd2e63b46f7d0012646a37683173d5d7fe7b6ce42ab7b5e5659ba9983ec` |
| PHYSICAL-CLOSURE.json | `1c50deae080435c6e37580983b1699c70311b8235cfe835c730d28ced88dc391` |
| ACTUAL-TEST-TARGETS.json | `5f00cb98503e011c30c342748d6535f557fdf2628822e36b9c6ba2788e69dd68` |
| Generated xctestrun, 5,704 bytes | `4e8162ad20921d86d00bf78fbf8c99659a997917bc55f421f6b131eadd5f3137` |

The actual descriptor contains one TestConfiguration with BlueprintName **NotebookUITests**, `IsUITestBundle=true`, and bundle `__TESTHOST__/PlugIns/NotebookUITests.xctest`. Its runner is `__TESTROOT__/Debug-iphonesimulator/NotebookUITests-Runner.app`; its app is `__TESTROOT__/Debug-iphonesimulator/Notebook.app`. The only discovered test bundle under Products was the runner's NotebookUITests bundle. **No NotebookKitTests bundle exists in this product.** No tests were dispatched by BFT.

The four preserved UI cases are:

| Existing selector after `NotebookUITests/` | Actual acceptance scope |
| --- | --- |
| `NotesSyncWave3UITests/testEnglishSettingsAndCommittedProgress` | English settings and progress UI against DebugNotesSyncFixture states. |
| `NotesSyncWave3UITests/testHebrewSettingsAndRecoveryControls` | Hebrew layout/control availability against synthetic running/paused/completed state. |
| `HebrewLocalizationUITests/testMixedHebrewEnglishNoteSurvivesEditingAndReopening` | Real edit/save/reopen behavior in the tested UI fixture. |
| `ShortcutsDiscoveryUITests/testSyncActionIsDiscoverableInSystemEditor` | Actual Apple Shortcuts editor search/insertion; reject unknown/missing action. |

These tests do not execute the two LiveActivityIntent callbacks, perform real Notes import/ACK, test every light/dark/locale cell, or establish physical lock-screen/background controls.

## Two existing iOS callback tests: smallest conditional route

The frozen source already declares `NotebookKitTests` in [Packages/NotebookKit/Package.swift](../../../Packages/NotebookKit/Package.swift), with dependencies on NotebookKit, NotebookCapture, NotebookTestSupport, NotesSyncKit and NotesRichImport. The package declares iOS 27 and macOS 27.

[NotesSyncLiveControlTests.swift](../../../Packages/NotebookKit/Tests/NotebookKitTests/NotesSyncLiveControlTests.swift) contains these existing cases under `#if os(iOS)`:

```text
NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure
NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence
```

Pause checks an absent handler, exact session/lease forwarding and propagation of a stale-lease failure. Cancel checks one exact forwarded request and an absent handler. Both save and restore their static callback. They are serial MainActor callback semantics, not physical Live Activity taps or proof that the shipping host registered its callback at runtime.

The root project's Notebook scheme has no Testables; its NotebookUITests scheme names only NotebookUITests.xctest. No checked-in package scheme or retained actual iOS NotebookKitTests product has been established. Therefore **do not invent a generated scheme name**, and do not run the selectors against the existing UI-only xctestrun.

The unchanged frozen repository source contains the declarations and test source needed for this route. Before using the admitted 710-input copy, bind these package/test hashes to that source copy. Actual iOS compilation/execution of this test module remains unproven. No new source or test target is required at the declaration level. A build of the existing package test target compiles its test module and dependencies; the two selectors limit execution, not necessarily compilation to two methods.

The package lock is distinct from the application's five-pin lock:

- `Packages/NotebookKit/Package.resolved`: SHA-256 `35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660`, four exact pins.
- `Packages/NotesSyncKit/Package.resolved`: SHA-256 `521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77`.
- Use owner-assigned compatible caches without changing either lock. A package listing can resolve packages or write metadata, so it also belongs inside the admitted owner's bounded controller.

**Prepared command templates, not executed qualification.** Fill every variable from observed owned paths, the admitted Xcode environment, the package listing, and an owned iOS 27 simulator. Do not reuse the completed BFT allocation implicitly. Use working directory `<admitted frozen source>/Packages/NotebookKit`.

First discover the generated package scheme with the pinned package cache:

```bash
/usr/bin/xcrun xcodebuild -list -json \
  -clonedSourcePackagesDirPath "$NOTEBOOK_PACKAGE_CACHE" \
  -disableAutomaticPackageResolution \
  -onlyUsePackageVersionsFromResolvedFile
```

If a separately retained, source-bound iOS NotebookKitTests xctestrun is found during the owner's normal product inventory, skip compilation and use it. Otherwise, after a new finite resource admission, build the existing observed package scheme:

```bash
/usr/bin/xcrun xcodebuild \
  -scheme "$NOTEBOOK_OBSERVED_PACKAGE_SCHEME" \
  -destination "platform=iOS Simulator,id=$NOTEBOOK_OWNED_SIMULATOR_UDID" \
  -derivedDataPath "$NOTEBOOK_UNIT_DERIVED" \
  -clonedSourcePackagesDirPath "$NOTEBOOK_PACKAGE_CACHE" \
  -disableAutomaticPackageResolution \
  -onlyUsePackageVersionsFromResolvedFile \
  -parallel-testing-enabled NO \
  -maximum-concurrent-test-simulator-destinations 1 \
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure \
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence \
  -resultBundlePath "$NOTEBOOK_UNIT_BUILD_RESULT" \
  build-for-testing
```

Inspect and hash the generated descriptor and actual bundle before testing. It must contain the iOS NotebookKitTests target. Then run the same two selectors without rebuilding:

```bash
/usr/bin/xcrun xcodebuild \
  -xctestrun "$NOTEBOOK_ACTUAL_PACKAGE_XCTESTRUN" \
  -destination "platform=iOS Simulator,id=$NOTEBOOK_OWNED_SIMULATOR_UDID" \
  -parallel-testing-enabled NO \
  -maximum-concurrent-test-simulator-destinations 1 \
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure \
  -only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence \
  -resultBundlePath "$NOTEBOOK_UNIT_TEST_RESULT" \
  test-without-building
```

These are the xcodebuild argument bodies for the owner's bounded execution/closure controller, not standalone permission to launch unbounded work. Acceptance needs exact source/locks/toolchain and descriptor hashes, **two actual executed cases, zero skipped/failing cases**, a result bundle/log, and physical process/simulator/lock closure.

The fixture needs no Apple Notes corpus, iCloud account, real outbox, permission dialog or existing user ledger. NotebookTestSupport already isolates test-run defaults and temporary files. Run serially in the owned test environment because the callbacks are process-global. This remains separate from later actual iPhone/iPad Live Activity button tests.

## Actual Apple Notes integration remains open

The current feature lane's recovered evidence establishes the following, without retrying uncertain writes:

- **Discovery02:** the exact isolated signed Mac QA 1.5.2/2026121001 on f0 was normally launched and its path/bundle identity verified. SystemEvents traversal of Shortcuts then hung. There were zero completed native CLI/Notebook calls. The app was closed. This is launch evidence, not catalog discovery or workflow execution.
- **Save61 attempt03:** the original helper ran once with one confirmed picker operation, exited 1 after 150.939 seconds and produced zero files. The native WFSaveFileAction/WFFileRepresentation assertion and self-abort are retained. This is a failure, not a rich-export pass.
- **Diagnostic67:** the isolated Base64/WebArchive diagnostic is signed/imported/field-qualified but NOT_RUN at the feature owner's latest handoff. That preparation does not close S12.
- **Manual175 / incoming chain:** no current-app Notes → Notebook → durable ACK result exists.
- **Original outbox17F:** retained untouched with uncertain state; no outgoing acceptance is established.
- The original standalone Create/Append67 success remains exactly once. It does not establish the Notebook outbox or ACK and must not be replayed.

Discovery02's GCP MIRROR is `c5abad2b77dda8431b10936151c3f4487494e598dd5f34d899dd9fca2be844e1`, terminal result `ad4992eb4e6c7a5173229888f5ff624a0f2bd9c7ce87f13869a4e748d3efac7e`, closure `d1badcf9f734e02bd7a7980d113978d2b7b5239bdbfacde18bd75eb19139d370`. Save61 attempt03's MIRROR is `e0f0403d51bc4f81e4052052701f7ea3842b084238a3f3f4de04a66887800559`, RUN-RESULT `66472f228e46b7531bc3f4b5ffaaf4658da43d58feacdfc211189cd4b1f66a11`. Full paths and closure hashes are in the companion JSON.

A qualified internal candidate can enable the physical acceptance described by the original release clarification. That does not close the incoming/outgoing feature tasks or justify stating that full sync now works. The release owner must state the actual candidate scope and retain these feature gaps explicitly.

## Remaining concrete work

1. Execute the current four UI cases once through their existing owner and preserve the actual system-editor discovery result.
2. Admit the existing package route above and execute only the two iOS callback cases; do not add new test source or rerun unrelated accepted component tests.
3. Bind the release owner's chosen merge/source and perform the required signed Archive/export/Apple validation and independently verified internal TestFlight delivery.
4. Continue the separate native Notes rich export/import/durable ACK and supported outbox acceptance, plus QL-04 and post-TestFlight S11. Preserve historical failures, original shortcuts, ledger and uncertain operations.

References: [S09](https://app.asana.com/0/1220940805360104/1220994928146599), [S11](https://app.asana.com/0/1220940805360104/1220975988582793), [release coordination](https://app.asana.com/0/1220940805360104/1221057340948111), [shortcut distribution contract](../../../Tools/Shortcuts/Distribution.md). The companion `release-gates-f0-20261211.json` is the machine-readable source/evidence binding and records which observations were direct GCP reads versus peer terminal handoffs.


## Later package qualification and command correction

This addendum preserves the original 02:28:03 UTC report snapshot and records later source/evidence qualification only. The direct Xcode cache option in both conditional templates is corrected to `-clonedSourcePackagesDirPath`.

The iOS owner subsequently observed `NotebookCapture`, `NotebookKit` and `NotebookKit-Package` through the existing package workspace. The selected existing scheme is `NotebookKit-Package`. Metadata discovery exited 0 in 11.20 seconds, with no compilation, simulator launch or test execution. The GCP receipt root is `/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-package-schemes-03`; ACTUAL-SCHEMES SHA256 is `d5d4dc9d06402af78baab1277bb6bee364236086ba4dd8625d6654636d0dec95`, physical closure is `9527a775d0edc1dae9d19278c30f33e9492baf575933ffea9791f085ec49a1d6`. The later qualification about the previously omitted Niv commitment remains part of the discovery evidence and cannot be reused as a future resource admission.

Peer source plan commit `76e8bb234189f19e9374797c39452445d6df68f5` preserves the exact two existing selectors and the four-pin package lock. `PLAN.callbacks.prepared.json` SHA256 is `bd0f1bd4f21233fc6a72ab79246de83dcf7470d7b7f1287951fb9a93ad63d739`; its report SHA256 is `97ac311442b8bc89b1cb8ef637db0529ba078c146afae21c4dd703414a1fa212`.

The narrow source review accepts that plan as preparation: actual generated NotebookKitTests descriptor/bundle/host/resource binding, serial exact two-case execution, two passes with zero failures/skips/expected failures, and actual physical closure remain required. No existing NotebookKitTests iOS product or passed callback execution is established by scheme discovery.

The native 3 GiB forecast is unmeasured. Process-group RSS does not necessarily include owned CoreSimulator services started through launchd. The execution owner must account for the whole owned simulator scope and current peers, or preserve that observation as unknown. The reviewed plan must not turn a client-group sum into a claim of a measured whole-simulator 3 GiB cap. No helper tests or Mac observations were run for this review.
