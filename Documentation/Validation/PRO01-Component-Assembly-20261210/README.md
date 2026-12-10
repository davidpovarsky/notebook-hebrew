# PRO01 component QA assembly — 2026-12-10

This isolated branch combines the existing PRO01 source fixes for coordinated review. The combined tree has **not been compiled or run natively**. Individual component results below remain evidence for their exact original inputs.

- Branch: `qa/notebook-pro01-components-20261210-010da439`
- Immutable recovery base: `f206f7a9747022e76d00fe34d374fc3ef12efb11`
- Assembled source commit: `b9f30461036cc2a159e7127c26b8957c186c025b`
- Worktree: `/mnt/development/projects/notebook-pro01-components-010da439`
- Machine-readable source mapping, blob comparisons and gate references: [ASSEMBLY.json](ASSEMBLY.json).

## Included changes

| Component | Original source tip | Resulting behavior |
| --- | --- | --- |
| Editor authority retirement | `4c71add73b4da76477b59b8d1b276cce346b3e60` | Revokes editor authority, fences late callbacks and keeps drafts, pending operations and verified late acknowledgements available for recovery. |
| Editor presentation retirement | `1d7b2d517f8972a8ee4a9afe1b22c785102d840b` | Dismantles active embedded presentation when authority retires; prevents activation transfer across session, owner or projection changes. |
| Embedded content close/expand/return | `b032809446cb046d011f75062256b1eb9068168a` | Uses the original throwing flush and durable write path before closing or moving a live presentation. Preserves instance identity and saved payload; rejects stale commands and stale completion/error publication, including synchronous cleanup or factory replacement. |
| Torah UIKit fixture | `7e17a1bdbe85cb736704b3875643e9d70745d080` | Mounts the original editor view in an actual UIKit controller; all six original scenario bodies and assertions remain unchanged. |
| Torah Inspector action ownership | `032c228157c5d70ca80ad7c3d1384a7f4118e75c` | Retains the original Sheet while binding close, insert and queued workspace observations to their real native owner. A completed draft receipt cannot cancel or dismiss a successor. |
| Mounted MiniApps fixture | `c2236bc60c754a4c05504dbbbe76b267183c763e` | Removes the invalid NSObject presentation fallback; retains traversal from the real UIKit root and all fourteen original scenario bodies and assertions. |

Twelve source commits were applied with `git cherry-pick -x`, without conflicts. Presentation includes its required `bae59dec3931fe9b717f41b6bbffc27ff2b1836d` and `76bd9ff52f7a78e40154c557ab810675a6521eb7` ancestors before `1d7b2d5`. Close/reopen includes `d9ba27cdf7e8af0aa4366ad536531a35a5f50d9c`, `18ab4b2f744446e614c4418cd8b4041083ba783d`, then `34a9eb2`. The reviewed two-file `b5d41fe60839714dd082d965fac645dd0d970f07` follow-up adds the same authority fences to Expand and Return. The test-helper-only `b032809446cb046d011f75062256b1eb9068168a` fixes the actual native compiler diagnostic without changing the eleven scenario bodies or production. The two-file `032c228157c5d70ca80ad7c3d1384a7f4118e75c` adds original Torah host ownership guards and five regressions. The manifest maps every original commit to its assembly commit; prior delivery `251dc40e528ecc9a16c1a9144f00428494b049ae` remains immutable.

All ten affected production/test blobs match their respective original tips exactly. The five production files are `NotebookEditorSession.swift`, `NotebookEditorStorage.swift`, `NotebookEditorView.swift` `EditorController+EmbeddedContent.swift` and `NotebookWorkspaceTorahHost.swift`. Supporting component documents and fixture metadata retain their original provenance.

## Acceptance and pending gates

| Gate | Verified original outcome | Exact receipt / remaining work |
| --- | --- | --- |
| Editor authority | **31 PASS, 0 FAIL** at `4c71add` | [Original receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/9aea6724fd9a0a1255db843fd5e946f06174451b/Documentation/Validation/Editor-Authority-20261210/RESULT.json); 433 source inputs unchanged. |
| Editor presentation | **7 PASS, 0 FAIL** at `1d7b2d5` | [Original receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/cfd8f388230753ca4a1244f2bc161f4bd97146af/Documentation/Validation/Editor-Presentation-20261210/RESULT.json); 434 source inputs unchanged. |
| Close/Expand/Return | **Corrected compiler/native11 receipts pending** | `b032809` keeps all eleven cases and production unchanged. At the recorded preparation readback, Mac1 `native11-02` had no execution allocation or cases; the root owns actual admission. Original `b5d41fe` build failed after 55.4165 seconds in its fixture helper, with zero tests. Both compiler failures and prior snapshots remain recorded. |
| Torah Inspector host | **Compiler/native11/mounted UI NOT_RUN** | `032c228` retains the original six cases and adds five ownership regressions. [Historical7e17 fixture receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/06ddeff337362e8201bdce6b958e7e12e1d9d950/Packages/NotebookTorahIntegration/NativeTests/iOS/NATIVE-ACCEPTANCE-20261210.json) records BFT PASS and native6 zero cases; it does not qualify this changed host. |
| Mounted MiniApps | **Compiler/native14 NOT_RUN** | [Source repair receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/c2236bc60c754a4c05504dbbbe76b267183c763e/Verification/NotebookMountedMiniAppsNativeHost/Evidence/Presentation-Helper-20261210.json). Original generator output verified for the component input; native gates remain open. |
| Combined assembly | **Source scope/blob checks PASS; compiler/native/visual NOT_RUN** | No extra Mac jobs were allocated for assembly. Freeze and validate the actual assembled inputs before claiming combined acceptance. |

The two Editor runs contain **36 distinct cases**, because `testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping` and `testNativeSwiftUIHostAndEmbeddedContentIdentity` occur in both. Existing valid component evidence is retained; it is not promoted to a pass for this combined tree.

The eleven Close/Expand/Return tests exercise the original NotebookKit/AppKit harness with controlled renderer callbacks. They do not establish live Hanlin runtime acceptance. The earlier failed compiler attempt remains recorded in `ASSEMBLY.json`; it has not been replaced by a source-review result.

## Prepared component execution

Mac1 contains corrected source `b032809446cb046d011f75062256b1eb9068168a` at `/Users/m1/builds/notebook-miniapp-close-010da439/source`, with 433 inputs and manifest SHA256 `803f33adcb9a035672db7ac3e6f182a4c3c98dcb1e4e884415d1f4a74370aa50`. After physical closure of the original b5 build, a controlled one-file overlay preserved its actual test-file preimage and immutable manifest. All 432 other input blobs, including the production controller, remain identical. The original34 warm snapshot and later b5 snapshots remain separately retained.

The original build-only and test-only recipes are staged under `native11-02`, using Xcode 27.0/27A266a, jobs2, the same four dependency pins and compatible warm cache. Normalization verifies that only the source/manifest identity and evidence directory changed. Commands, 900-second build, 60-second discovery, 300-second native limit, artifact checks and exact eleven-case parser remain unchanged. The preparation readback is timestamped in `ASSEMBLY.json`; actual build and test admission/results belong to the root.

The earlier b5 Mac1 build failed at the nonisolated XCTest autoclosure in the nested fixture. Its production controller compiled; no tests ran. The source correction explicitly isolates that real UI fixture to MainActor and eagerly reads the optional session before the XCTest autoclosure. It introduces no unsafe actor assumption, compiler workaround or assertion change. Raw build log SHA256 `054e2f946787d9a088f103beaa2575c6aa3823e98f6a85efe73b832de9a30d2c` and two-sample physical closure remain preserved.

Mac2 retains its separate b5 prepared copy, unexecuted. The current corrected cohort is staged only on Mac1; no duplicate execution is authorized by this assembly. The separate Torah11 source still requires its original generator/frozen inputs and actual compiler/native/mounted acceptance. Neither component's result would by itself qualify the combined QA tree.

## Ownership and integration boundaries

Compared with the recovery base, `Packages/NotesSyncKit`, the Notebook app, Config/signing, Xcode project, release/workflow trees, Vendor, Unified Documents production sources and the MiniApps package remain identical. Hanlin stays pinned at `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. The existing guarded factory and original capacity limits remain in place. No shared writes or alternate runtime/store were enabled.

The root owns the separate original Hanlin59 candidate `6b32cc043d3742effa757b25cbf348e525796258` and its acceptance. Actual original host composition/drain adoption and the genuine shared AppGroup remain owner-coordinated dependencies. PRO02 owns final integration, global QA, signing and release.

Before a combined compiler/native run, use the original applicable fixture generator to produce a fresh input manifest from the frozen assembly and approved dependencies. The preserved component INPUTS files describe their historical component snapshots; they are not proof that this assembled tree was executed. Component guides may likewise retain their earlier preparation status; the linked immutable receipts and this gate map identify the verified outcomes.

This branch is a reviewable component assembly. No product merge, upstream PR or TestFlight action was performed.
