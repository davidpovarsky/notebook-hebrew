# PRO01 component QA assembly — 2026-12-10

This isolated branch combines the existing PRO01 source fixes for coordinated review. The combined tree has **not been compiled or run natively**. Individual component results below remain evidence for their exact original inputs.

- Branch: `qa/notebook-pro01-components-20261210-010da439`
- Immutable recovery base: `f206f7a9747022e76d00fe34d374fc3ef12efb11`
- Assembled source commit: `00438527d241497cb056cb9a869f577390497817`
- Worktree: `/mnt/development/projects/notebook-pro01-components-010da439`
- Machine-readable source mapping, blob comparisons and gate references: [ASSEMBLY.json](ASSEMBLY.json).

## Included changes

| Component | Original source tip | Resulting behavior |
| --- | --- | --- |
| Editor authority retirement | `4c71add73b4da76477b59b8d1b276cce346b3e60` | Revokes editor authority, fences late callbacks and keeps drafts, pending operations and verified late acknowledgements available for recovery. |
| Editor presentation retirement | `1d7b2d517f8972a8ee4a9afe1b22c785102d840b` | Dismantles active embedded presentation when authority retires; prevents activation transfer across session, owner or projection changes. |
| Embedded content close/expand/return | `b5d41fe60839714dd082d965fac645dd0d970f07` | Uses the original throwing flush and durable write path before closing or moving a live presentation. Preserves instance identity and saved payload; rejects stale commands and stale completion/error publication, including synchronous cleanup or factory replacement. |
| Torah UIKit fixture | `7e17a1bdbe85cb736704b3875643e9d70745d080` | Mounts the original editor view in an actual UIKit controller; all six original scenario bodies and assertions remain unchanged. |
| Mounted MiniApps fixture | `c2236bc60c754a4c05504dbbbe76b267183c763e` | Removes the invalid NSObject presentation fallback; retains traversal from the real UIKit root and all fourteen original scenario bodies and assertions. |

Ten source commits were applied with `git cherry-pick -x`, without conflicts. Presentation includes its required `bae59dec3931fe9b717f41b6bbffc27ff2b1836d` and `76bd9ff52f7a78e40154c557ab810675a6521eb7` ancestors before `1d7b2d5`. Close/reopen includes `d9ba27cdf7e8af0aa4366ad536531a35a5f50d9c`, `18ab4b2f744446e614c4418cd8b4041083ba783d`, then `34a9eb2`. The reviewed two-file `b5d41fe60839714dd082d965fac645dd0d970f07` follow-up adds the same authority fences to Expand and Return. The manifest maps every original commit to its assembly commit; prior delivery `251dc40e528ecc9a16c1a9144f00428494b049ae` remains immutable.

All nine affected production/test blobs match their respective original tips exactly. The four production files are `NotebookEditorSession.swift`, `NotebookEditorStorage.swift`, `NotebookEditorView.swift` and `EditorController+EmbeddedContent.swift`. Supporting component documents and fixture metadata retain their original provenance.

## Acceptance and pending gates

| Gate | Verified original outcome | Exact receipt / remaining work |
| --- | --- | --- |
| Editor authority | **31 PASS, 0 FAIL** at `4c71add` | [Original receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/9aea6724fd9a0a1255db843fd5e946f06174451b/Documentation/Validation/Editor-Authority-20261210/RESULT.json); 433 source inputs unchanged. |
| Editor presentation | **7 PASS, 0 FAIL** at `1d7b2d5` | [Original receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/cfd8f388230753ca4a1244f2bc161f4bd97146af/Documentation/Validation/Editor-Presentation-20261210/RESULT.json); 434 source inputs unchanged. |
| Close/Expand/Return | **Build and native11 NOT_RUN** | `b5d41fe` retains the original seven Close test bodies and adds four transition cases. One eleven-case cohort is prepared on Mac2. The earlier `18ab4b2` compiler failure and unexecuted `34a9eb2` preparation remain recorded. |
| Torah fixture | **Build-for-testing PASS; native6 NOT_RUN** | [Original receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/06ddeff337362e8201bdce6b958e7e12e1d9d950/Packages/NotebookTorahIntegration/NativeTests/iOS/NATIVE-ACCEPTANCE-20261210.json). Original app installation/handshake reached a debugger launch stall; zero cases executed. |
| Mounted MiniApps | **Compiler/native14 NOT_RUN** | [Source repair receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/c2236bc60c754a4c05504dbbbe76b267183c763e/Verification/NotebookMountedMiniAppsNativeHost/Evidence/Presentation-Helper-20261210.json). Original generator output verified for the component input; native gates remain open. |
| Combined assembly | **Source scope/blob checks PASS; compiler/native/visual NOT_RUN** | No extra Mac jobs were allocated for assembly. Freeze and validate the actual assembled inputs before claiming combined acceptance. |

The two Editor runs contain **36 distinct cases**, because `testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping` and `testNativeSwiftUIHostAndEmbeddedContentIdentity` occur in both. Existing valid component evidence is retained; it is not promoted to a pass for this combined tree.

The eleven Close/Expand/Return tests exercise the original NotebookKit/AppKit harness with controlled renderer callbacks. They do not establish live Hanlin runtime acceptance. The earlier failed compiler attempt remains recorded in `ASSEMBLY.json`; it has not been replaced by a source-review result.

## Prepared component execution

Mac2 now contains exact source `b5d41fe60839714dd082d965fac645dd0d970f07` at `/Users/m1/builds/notebook-miniapp-close-010da439/source`, with 433 inputs and manifest SHA256 `9bbd26696e94bc52e2f6c58517009ab7eb6da480bbcde42b14a2b1fdad3d3f6d`. A controlled two-file overlay preserved the actual old file images and unchanged `34a9eb2` manifest; the complete original snapshot remains on GCP and the original source/cache remains on Mac1. All 431 other input blobs remain identical.

The original build-only and test-only recipes are staged under `native11-01`, using Xcode 27.0/27A266a, jobs2, the same four dependency pins and the existing compatible warm cache. Independent review confirmed unchanged commands, build-artifact checks, discovery and exact-case result parser. No execution allocation, GUI launch, compiler, discovery or native case was started. The component cohort will execute once after coordinated admission; the combined QA branch remains separately unexecuted. Detailed receipts and literal commands are referenced by `ASSEMBLY.json`.

## Ownership and integration boundaries

Compared with the recovery base, `Packages/NotesSyncKit`, the Notebook app, Config/signing, Xcode project, release/workflow trees, Vendor, Unified Documents production sources and the MiniApps package remain identical. Hanlin stays pinned at `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. The existing guarded factory and original capacity limits remain in place. No shared writes or alternate runtime/store were enabled.

The root owns the separate original Hanlin59 candidate `6b32cc043d3742effa757b25cbf348e525796258` and its acceptance. Actual original host composition/drain adoption and the genuine shared AppGroup remain owner-coordinated dependencies. PRO02 owns final integration, global QA, signing and release.

Before a combined compiler/native run, use the original applicable fixture generator to produce a fresh input manifest from the frozen assembly and approved dependencies. The preserved component INPUTS files describe their historical component snapshots; they are not proof that this assembled tree was executed. Component guides may likewise retain their earlier preparation status; the linked immutable receipts and this gate map identify the verified outcomes.

This branch is a reviewable component assembly. No product merge, upstream PR or TestFlight action was performed.
