# Original Notebook editor + Hanlin input: isolated native acceptance

**Source preparation only. All 14 prospective XCTest cases are NOT_RUN.**

This separate fixture combines two explicit ledgers: the entire unchanged original eleven-method `NotebookInlineMiniAppsTests.swift`, and three new whole mounted-editor cases in `NotebookMountedEditorMiniAppsTests.swift`. It preserves the failed C11 attempts at cb026/78da and never converts those attempts into a pass.

## Actual source and boundary

The fixture was originally prepared on Notebook `80630aa1c4f958004445bf492bfed22c3c5218a3` and recovered on `f206f7a9747022e76d00fe34d374fc3ef12efb11` on 2026-12-10. The historical `notebook_base_sha` in generated INPUTS.json records that preparation base. Original Hanlin remains `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. The recovery changes only this Verification directory; original implementation, package manifests, public factory and original eleven tests are unchanged.

The test bundle uses `@testable` to call the existing internal `NotebookInlineMiniApps.presentation` through the existing Workspace renderer seam. This is isolated qualification, not a public activation switch or a product media/permission bypass. The unchanged eleven-case suite still requires the public factory to reject before mount. No privileged action handler is supplied; the synthetic input document requests no filesystem, network, model, conversation or external-document capability.

The native surface is the original `NoteEditorHost` / `EditorContainer` containing the same Workspace's original EditorController. The fixture requires the real foreground UIWindowScene, actual EditorContainer/editor identity, original delegate, actual NoteDocument binding and mounted descendants. It never uses a second renderer, a state-store substitute or a standalone screenshot to assert interaction.

## Presentation helper correction, 2026-12-10

The mounted fixture passed `host.workspace.editor` to a helper that requires `UIViewController`. The original `EditorController` is an `NSObject`. Remove only that invalid fallback and retain the existing recursive traversal starting at the actual window root controller. The original embedded-content mount attaches its `UIHostingController` as a child of the real UIKit parent, so that existing traversal remains the route to the genuine presented sheet. No replacement controller or presentation is added.

All fourteen original test method bodies and assertions are byte-identical to the recovered fixture. EXPECTED.json and INPUTS.json reflect the changed helper file hash. `Evidence/Presentation-Helper-20261210.json` records the declarations, exact before/after file hashes and per-case body hashes. This is a source-proven type repair with an independent review; compilation, native execution, fullscreen presentation and visual acceptance are still NOT_RUN.

## New mounted cases

1. **Two inline instances between real paragraphs, Hebrew RTL, disk reopen.** Insert through the original editor API, activate the original presentation, locate each actual Hanlin UITextField below its own native TextKit mount, enter marked input, await Workspace.flushEmbeddedContent, inspect the original persisted envelope/identity/revision, then retire the editor and open the same file with a new Workspace/controller/NoteDocument. Both fields must recover their different values. This is native editor teardown/reopen, not a full process-relaunch or AI-generation claim.
2. **Two native documents/windows, English LTR, independent state.** Distinct document and instance UUIDs use the same original app/input variable. Draining the first window while marked input is focused in the second must leave that second responder and its marked input intact. Each native file must contain only its own original document state.
3. **Existing product full-screen and return route.** Invoke the actual original `NotebookEmbeddedContentSession.expand()` and `returnToNote()` actions. The existing SwiftUI sheet must appear as an actual UIKit presentation containing the original Hanlin input; its input must persist before the original inline instance returns and after disk reopen. No fixture full-screen controller, navigation substitute or direct state injection is added. A missing or broken original route fails this case.

Within the three new mounted cases, all document mutations after setup come from actual UIKit input callbacks through the original renderer and native writer. The separate original eleven-method suite retains its original model/lifecycle controls unchanged. There is no call to `session.receive`, direct snapshot mutation, assignment to a text field's text, or replacement document injection. Test setup creates synthetic temporary Markdown files only. Any recorded XCTest assertion or unexpected failure retains every synthetic Markdown fixture and attaches its exact on-disk bytes. Diagnostics also attach the original current editor source, actual UIKit field/marked-input observations and an image only when fresh foreground/key/visible/attached-window requirements hold. Diagnostics never throw or inject state. A failed original close additionally retains its actual host authority until the isolated test process exits, before normal per-test ownership is cleared. This is explicit process-lifetime retention, not a claim of durable unsaved renderer state.

Native window images are attached using XCTest's actual UIKit hierarchy rendering and must be visually reviewed after a real run. Their source code is not evidence that any image or layout has yet passed.

## Exact dependency graph

The fixture links the same four original products as the C11 fixture: NotebookInlineMiniApps, NotebookKit, HanlinPresentationKit and HanlinRichUI. It preserves the already resolved 24-pin lock `819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f` from the original isolated C11 graph. Every one of its structured pins exactly matches the main806 27-pin lock `eaff266c5d9f37a388e8923c22011a2f990285eb0845957d2785f462e3c32a4c`; the full app additionally links maktabah, torahinspectorkit and zstd through its Torah integration. This fixture does not import that unrelated provider graph. Both original lock identities and the subset comparison are recorded in INPUTS.json.

Before any compiler, use the original strict resolver flags, capture any discrepancy, and verify actual checkout identities and unchanged source/lock. Do not silently regenerate a lock, downgrade a parser or alter an original manifest.

## Native host and future acceptance

`prepare.py` imports the original Hanlin project parser/renderer and original Composer host graph. It references the unchanged original SwiftUI host source, keeps the real app dependency and TEST_HOST/BUNDLE_LOADER, and aligns to the original LLDB TestAction. Automatic simulator signing stays enabled. The test app copies ENABLE_USER_SCRIPT_SANDBOXING=NO from the exact original Config/Shared.xcconfig solely for Notebook's existing framework/resource copy phase. The actual app build-settings receipt must confirm that same value before compilation; no runtime sandbox, entitlement, media policy or original script changes. It preserves Notebook's original resource/AppIntents shell phase and NotebookKit CodeSignOnCopy phase; the one PBX newline normalization from the frozen C11 correction is retained.

Run generation on the canonical source, freeze/publish the new commit, export immutable Git objects and original pinned dependencies, then stage/verify with an owned native lease. The intended target is `NotebookMountedMiniAppsNativeTests`. Build-for-testing must pass with strict complete app/framework/test signatures; then execute the generated xctestrun unchanged under the original Aqua/gui501 route. Expected identities come from EXPECTED.json and must reconcile separately as original11 and mounted3, with zero skipped, missing or substituted cases.

Native work requires fresh combined capacity and an explicit allocation with the current Mac owners. The 2026-12-10 recovery is holding resolver and BFT while that allocation is joined; actual mounted14 execution also waits for original59 acceptance and a dedicated device handoff. Current preparation does not establish a successful build, signature, simulator launch, mounted input, screenshot, process restart, release or physical-device gate.

## Failure-evidence API references

Failure retention reads Apple's [XCTestRun.totalFailureCount](https://developer.apple.com/documentation/xctest/xctestrun/totalfailurecount). Exact fixture bytes use Apple's [XCTAttachment data initializer](https://developer.apple.com/documentation/xctest/xctattachment/init(data:uniformtypeidentifier:)). These are ordinary test diagnostics; original acceptance assertions remain unchanged.


## Current product transition continuation — 2026-12-11

This source point uses current product base `5169c4496e867a2b3910012620d0ed1bc9440f77`. It restores the original verification directory from `bf17a6822d3dd2967bad902ff174fa8ac744f4ba`, preserving all eleven adapter and three mounted test bodies. The installed-SDK preparation now binds the exact original accepted Close/Expand/Return controller (SHA256 `5a0c6005811c7659989d236b1646af7f0420a9af258511ecff7504855a728508`). The existing b318 installed profile, original helpers, signing, generated graph checks and original app20 seed remain unchanged.

The original b032 controller has actual eleven-case NotebookKit/AppKit evidence in commit `8f0c0d20f4fe6becb3b280ae11073f31c3248a0c`, recovered without duplicate execution. That scoped transition evidence does not accept these mounted UIKit/Hanlin cases or the current combined product.

All checked-in generated INPUTS, EXPECTED, PBX, scheme, old24-pin lock and earlier evidence retain their historical source and result. In particular, actual b318 preparation RESULT `3f4371ea7c3210be636296dcb705f770c3c8cfd5cec66db213d4c621499b2fc7` used the older controller. Its pending heavy resolver was never entered and is superseded for future acceptance. Generate a fresh sibling output with this original prepare before resolving or compiling the current vector; never relabel those historical files. Current mounted14 resolve/build/native acceptance remains NOT_RUN.

This source point retains the original public-factory refusal control and internal mounted presentation route. A separate public-consumer successor changes that behavior and carries its own one positive adapter plus three whole mounted identities; it cannot reuse the negative control as a positive pass.

## Public consumer on the same corrected product

The preceding original14 source point is immutable commit `0d3892b1ff5149685481bbb9155431460bf29cf0`. This descendant carries the previously reviewed public-consumer implementation from `d1302d1f704674cf4981fe35f85d9b70cc75dbb4`, with byte-identical production, positive adapter and whole mounted test source. Its controller is the accepted current transition source above. Public preparation now records that current base and keeps the strict controller assertion.

The public negative-refusal case is retired here. One positive construction/revocation case and the three public mounted identities are separate NOT_RUN gates; all ten unchanged controls need authenticated exact-input prior passes or execution. The original14 source point and all old generated evidence remain distinct. The original b318 media SDK and e5d707 producer session factory still have separate source and acceptance contracts: no combined export, catalog compatibility or native acceptance is inferred. See `Evidence/Public-Consumer-Source-20261211.json`.
