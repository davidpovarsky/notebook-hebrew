# iOS callback package: actual BFT02 failure and test platform adaptation

## Outcome and scope

Callback build-for-testing attempt 02 failed with Xcode exit 65 before producing a qualified NotebookKitTests bundle. No callback case ran. The first concrete compiler error is an unconditional AppKit import in a test target that is being built for iOS Simulator.

Test-source candidate `c220bde4c2043c4e8a34d4f7d34c50f958bbbd9f` fixes platform applicability within the existing NotebookKitTests target. It changes 51 test files using 300 added lines and no deleted lines. It does not change product source, package manifests, dependencies, architectures, the existing callback test file, or test execution limits. The candidate is source preparation; successful compilation and the exact two native outcomes remain open.

The earlier app BFT and four original UI cases remain accepted independently. Their app product custody is preserved. Neither their pass nor the following source review is counted as execution of these two package tests.

## Retained actual failure

| Item | Actual result |
| --- | --- |
| Provider job | `job_060af69f2d95` |
| Source | `f0b1de974750e5430bdfc747a3568e60aaba4f57`, original 710 inputs |
| Controller entry | 2026-12-11 06:04:35.603652 UTC |
| Build command start | 2026-12-11 06:04:38.686050 UTC |
| Actual managed/Xcode result | exit 65, TEST BUILD FAILED; no resource-stop reason |
| Wrapper result | exit 1 at 06:10:16.356900 UTC; 340.840674875 seconds |
| Native cases dispatched | 0 |
| Physical closure | 06:12:38 UTC; nine known PIDs and 46 process groups absent in two checks, 5.1523795 seconds apart; operation and workspace locks free |
| Source/custody checks | original 710 source inputs and accepted app products unchanged |

The first compiler error was:

```text
Packages/NotebookKit/Tests/NotebookKitTests/AsciiDocEditingTests.swift:1:8:
error: Unable to resolve module dependency: 'AppKit'
(in target 'NotebookKitTests-product' from project 'NotebookKit')
```

The original generic iOS Simulator destination emitted the failure on x86_64. Both original architectures remain in the plan; architecture removal is not used to bypass the failure.

Raw evidence remains at:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-bft-02`

| Retained file | SHA-256 |
| --- | --- |
| RESULT.json | `f3de5b2bce0d781ceec7f8deb9b769a98597574ca8937e1c85bf4fea08afb88e` |
| BUILD-RESULT.json | `0063c4b8ce1dedd5ded93ea816f1dbee8547bf1e892413f1f08635b380e076e9` |
| LAUNCH-RESULT.json | `2100544f4af372e01bca5a2a4d4bacba03a59f71027d27960d722e7ace465fd4` |
| BUILD.log, 1,776,002 bytes | `0b18125b5f988bf80afee5dd81387f720779b46831754b6734d2d95748bbef7b` |
| PHYSICAL-CLOSURE.json | `bc8153fbeda584fd6d01fddbed6727555e2be90e14faedeb4334ad72bbd11b2d` |

The exact listed raw files were subsequently mirrored byte-for-byte with their modes to /mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-callback-bft-02. The original build log remains there and on Mac; selected terminal/closure/source-diagnosis receipts are included in this QA directory. The mirror manifest is SHA-256 2fbac30368b3b2b9cdbcb7cbc30031d2025491fbe18aca0850e2bcb4eed13483. This is a verified mirror, not an archive/restore claim. No original output, failed attempt, warm product, intermediate, xcresult, or source directory was removed. The provider independently returned FAILED/exit 1, start 06:04:35.419606 UTC and end 06:10:16.422461 UTC.

## Why the test adaptation is needed

NotebookKit declares both macOS 27 and iOS 27. Several existing test suites were authored around AppKit-only editors, windows, sidebar controllers, pasteboards and rendering helpers. SwiftPM compiles the target before it selects individual test methods, so selecting only the two existing callback tests cannot make unconditional AppKit references in other files compile on iOS.

The change uses declaration-level platform guards where a file is mixed. Entire-file guards are limited to suites whose original fixtures and cases require genuine Mac-only types or behavior. All original source and assertion lines remain; their Mac branches preserve the original implementations.

The source provides iOS aliases for NSFont, NSColor, NSImage, NSBezierPath, NSRect, NSPoint and NSSize. Those names alone are not treated as evidence that a test is Mac-only. The existing CGRect.fill extension is also available to tests through @testable NotebookKit.

| Area | Preserved portable scope |
| --- | --- |
| AsciiDoc | Typing rules and file operations remain; only the EditorHarness class is Mac-scoped. |
| File/location/order/search | Pure file, bookmark, provider, ordering and search methods remain; window/sidebar/EditorHarness declarations are scoped. |
| New note, sharing, widgets | Shared intent and data methods remain. SharedNotes undo stays available through the existing shared undo manager. All 23 WidgetData methods remain. |
| PDF, ink, handwriting | Shared PDF/ink/page engine cases remain. UIKit image/color fixtures are supplied where AppKit encoders or colors were used. Genuine Mac PDFKit serialization and Mac canvas/view cases retain their Mac assertions. |
| QuickLook | Five shared preview/location/type/thumbnail methods remain; native bitmap/appearance and EditorHarness methods are scoped. |
| Rich notes and typography | Rich-table/import and portable sign/table methods remain. Platform color inputs use equivalent UIKit APIs while retaining the original Mac branches. |
| Version history | The Mac window/sidebar history class is scoped; all 12 independent VersionCopy methods remain. |
| Core sync and test support | NotesSyncLiveControlTests, other sync suites, Objective-C TestRun support and its header remain unchanged. |

For the HandwrittenNoteTests method that constructs a Mac-written PDF, the original assertion explicitly depends on Mac PDFKit adding MarkupDrawings.extrasKey to a newly written ink annotation. Its full Mac implementation remains. Other shared handwriting and PDF persistence cases remain in the iOS target.

## Exact source equivalence

The original manifest is SHA-256 `b2e476b749f904d50e25bca91324a32c5acb82d58bff59fb4f4a8d2bd69c6b21`.

The new manifest, `SOURCE-c220bde4.json`, has SHA-256 `a68d29d8446d2e7af80327ffe0fb284a5f160e0e3272f5cd0a0eac27d91be260` and binds:

- Source commit `c220bde4c2043c4e8a34d4f7d34c50f958bbbd9f`.
- Source tree `25f204d8b2b0ea078e861226641074f76bde1a87`.
- All original 710 input paths; 21,028,177 total bytes.
- Exactly 51 changed NotebookKit test inputs, 659 unchanged inputs.
- All 105 NotebookKit test/support inputs still present.
- All 605 inputs outside NotebookKit Tests byte- and mode-identical to f0.
- No mode changes or missing paths.

The complete new source is not relabeled as the original f0 manifest. Production equivalence is recorded separately in `PRODUCTION-EQUIVALENCE-c220bde4.json`, SHA-256 `f322407d98392f4ed6e83fc7cd54e1550316c0775100dea359a20ce70316d88d`.

| Unchanged input | SHA-256 |
| --- | --- |
| NotesSyncLiveControlTests.swift | `4f0350c9e15055f92d35a1c5ff5b8902af7e3fd6dc01eecc87dc2c195a3a3c13` |
| NotebookKit Package.swift | `89b15635e5c066fb348fcb7ff489329e1aabf9cfd8f0778c94c56acf89c7706b` |
| NotebookKit four-pin Package.resolved | `35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660` |
| App five-pin Package.resolved | `b72ff2f3099c6b4b8ace60565deaa68753fa6a30a8449c8c474a549f9ca56732` |
| NotesSyncKit Package.resolved | `521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77` |

The source-only scan and git diff check are retained. They establish balanced conditional regions, no detected active direct Mac-only markers in the iOS branches, and no whitespace errors. They are not Swift parsing, type checking or runtime acceptance. No swiftc is installed on the GCP source host; no substitute compiler result is claimed.

The independent N–Z review of all 25 affected file hunks returned GO as source preparation only. Its received statement and exact diff are included. Root's corrections to the AskBeforeDeleting complete-method boundary and the LinkFollowing documentation boundary were applied before this commit. Root then completed its final A–M source review and granted SOURCE GO for c220bde4 and full diff fe020dd5, combining the independent N–Z verdict. The received statement and stage-only authorization are recorded in REVIEW.callback-execution.json. This does not grant actual BFT or native admission.

## Next bounded execution

The controller's executable behavior, observer and test assertions are unchanged. Only the prepared source/manifest, isolated source path and fresh BFT evidence namespace are rebound.

- New source: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-test-platforms-c220bde4/source`.
- New controller stage: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-source-v4-platforms03`.
- New BFT evidence: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-bft-03`.
- BFT: original 1,500-second command and 1,800-second whole bound, 180-second closure reserve, 3 GiB new disk and 3 GiB RAM forecasts, 1 GiB operating margins, jobs 2, generic iOS Simulator and exact four pins.
- Native phase: a separate fresh root admission after actual successful BFT, actual enabled NotebookKitTests descriptor/bundle, product custody and external physical closure.
- Native selection: exactly the existing pause and cancel callback methods, serial; 2 passes, 0 failures, 0 skips and 0 expected failures.
- Native bounds remain 1,080 seconds command and 1,500 whole, with the original 240/300-second case bounds and closure reserve.
- The RAM estimate remains a forecast. Client process-group RSS is not a proved aggregate cap for all launchd-owned simulator services.

The admitted file-only stage completed with all 710 inputs and nine bound script/plan files, 21,376,340 bytes written, owner 501:20. Original f0 inputs were verified before and after; no cache copy, compiler, simulator or app action occurred. STAGED.json is SHA-256 6bb948a541e94206f4fe43389a29f221bc014a2c0474276ab0168c0b12578ea3. The actual read-only managed plan exited 0 (PID 43307): source/derived key 7fec781977a66bc34826bd0f, workspace lock 99074a1e7ec1b0aa0ee751ef.workspace.lock, package key e4c21eb7ee12213e52f381db. The controller will obtain and qualify its actual managed plan again within fresh BFT admission. Existing exact immutable dependency sources can be reused. No compatible compiled-cache hit or qualified callback bundle is inferred from the failed BFT02 products. Original source, accepted app products, old attempts and retained caches remain preserved.

Root separately authorized and accepted the completed file-only source stage. No BFT, compiler, simulator, app install, or native callback execution is authorized by this report itself. Root owns actual current resource admission and finite queue handoff.
