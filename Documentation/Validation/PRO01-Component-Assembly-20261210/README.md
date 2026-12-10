# PRO01 component QA assembly — 2026-12-10

This isolated branch combines the existing PRO01 source fixes for coordinated review. **The assembled tree has not been compiled or run natively.** Individual component results below apply to their exact original inputs.

- Branch: `qa/notebook-pro01-components-20261210-010da439`
- Immutable recovery base: `f206f7a9747022e76d00fe34d374fc3ef12efb11`
- Assembled source commit: `349e6274273dccd4c7ff752aeb62b4ab8a408333`
- Worktree: `/mnt/development/projects/notebook-pro01-components-010da439`
- Exact source mapping, blob comparisons and gate receipts: [ASSEMBLY.json](ASSEMBLY.json).

## Included changes

| Component | Original source tip | Resulting behavior |
| --- | --- | --- |
| Editor authority retirement | `4c71add73b4da76477b59b8d1b276cce346b3e60` | Revokes editor authority, fences late callbacks and retains drafts, pending operations and verified late acknowledgements for recovery. |
| Editor presentation retirement | `1d7b2d517f8972a8ee4a9afe1b22c785102d840b` | Dismantles active embedded presentation when authority retires; prevents activation transfer across session, owner and projection changes. |
| Embedded content Close/Expand/Return | `b032809446cb046d011f75062256b1eb9068168a` | Uses the original throwing flush and durable write before closing or moving a presentation. Preserves instance identity and payload; rejects stale commands and stale completion/error publication, including cleanup or factory reentrancy. |
| Torah UIKit fixture | `7e17a1bdbe85cb736704b3875643e9d70745d080` | Mounts the original editor view in an actual UIKit controller; original six scenario bodies remain unchanged. |
| Torah Workspace Inspector ownership | `032c228157c5d70ca80ad7c3d1384a7f4118e75c` | Binds the original Sheet setter, close and insert actions to the actual native owner; a completed draft receipt or queued observation cannot dismiss a successor. |
| Torah Session and Sefaria authority | `0e9d25695cf784a193430e249d9b6714ce7d616c` | Captures context and source for original Sheet callbacks, revalidates after owner callbacks, and retires only an obsolete queued action while preserving the original active-write busy guard. |
| Mounted MiniApps fixture | `c2236bc60c754a4c05504dbbbe76b267183c763e` | Removes an invalid NSObject fallback; retains real UIKit-root traversal and all fourteen original scenario bodies and assertions. |

Fifteen source commits were applied using `git cherry-pick -x`, without conflicts. Presentation includes `bae59dec3931fe9b717f41b6bbffc27ff2b1836d` and `76bd9ff52f7a78e40154c557ab810675a6521eb7` before its accepted tip. Close includes its full `d9ba27c → 18ab4b2 → 34a9eb2 → b5d41fe → b032809` chain. The final Torah chain is `032c228 → 7a39880 → 07dcb95 → 0e9d256`; each immutable full SHA and corresponding assembly commit is in the manifest.

All fourteen affected production/test blobs match their original component tips exactly: eight production files and six test files. In particular, the accepted b032809 production and tests remain unchanged. Earlier assembly deliveries, raw failures, source snapshots and component receipts remain preserved.

## Acceptance and pending gates

| Gate | Verified original outcome | Exact evidence and remaining work |
| --- | --- | --- |
| Editor authority | **31 PASS, 0 FAIL** | [Original4c71 receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/9aea6724fd9a0a1255db843fd5e946f06174451b/Documentation/Validation/Editor-Authority-20261210/RESULT.json); 433 inputs unchanged. |
| Editor presentation | **7 PASS, 0 FAIL** | [Original1d7 receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/cfd8f388230753ca4a1244f2bc161f4bd97146af/Documentation/Validation/Editor-Presentation-20261210/RESULT.json); 434 inputs unchanged. |
| Close/Expand/Return | **Build PASS; native11 PASS, 0 FAIL, 0 skipped** | [Originalb032 acceptance and raw proof](https://github.com/davidpovarsky/notebook-hebrew/tree/8f0c0d20f4fe6becb3b280ae11073f31c3248a0c/Documentation/Validation/MiniApp-Close-Transitions-20261210). Each case ran exactly once; no unexpected or missing case. |
| Torah Session | **Compiler/native15 NOT_RUN** | Final0e9d256 changes shared availability validation. All fifteen cases, including nine original cases, require a fresh run on that exact candidate. Historical Session9 does not accept this final source. |
| Torah Workspace host | **Compiler/native11/mounted UI NOT_RUN** | Original six cases plus five ownership regressions require the genuine UIKit host using final0e9d256 inputs. [Historical7e17 receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/06ddeff337362e8201bdce6b958e7e12e1d9d950/Packages/NotebookTorahIntegration/NativeTests/iOS/NATIVE-ACCEPTANCE-20261210.json) has BFT PASS and zero native6 cases; it does not qualify the changed host. |
| Mounted MiniApps | **Compiler/native14 NOT_RUN** | [Original source-repair receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/c2236bc60c754a4c05504dbbbe76b267183c763e/Verification/NotebookMountedMiniAppsNativeHost/Evidence/Presentation-Helper-20261210.json); actual native acceptance remains open. |
| Combined assembly | **Source scope/blob checks PASS; compiler/native/visual NOT_RUN** | No additional Mac job was allocated for this assembly. Freeze and validate actual assembled inputs before claiming combined acceptance. |

The two Editor runs contain **36 distinct cases**, because `testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping` and `testNativeSwiftUIHostAndEmbeddedContentIdentity` occur in both. Those component results are retained without promoting them to a pass for this combined tree.

## Actual Close/Expand/Return execution

The root executed immutable source `b032809446cb046d011f75062256b1eb9068168a` in the original NotebookKit/AppKit harness on Mac1. Fresh build passed in 21.609 seconds; discovery and the native command passed, with eleven cases, zero failures and zero skips. Native completion was 2026-12-10 at 18:58:16 UTC. Xcode27.0/27A266a, Swift6.4, jobs2, all four original clean dependency pins and all 433 source inputs were verified.

The root independently verified physical closure at 19:00:03 UTC: original build and test GUI services had no active PID, process groups were absent, the owned lock was free and source inputs remained unchanged. Closure SHA256 is `9f95662b7aa74e38f3ac79479790abfdd52cc47e9384f9f62b32a1beacd63b6c`; original native RESULT SHA256 is `246a9eca7717bb06bc758dcd512b2c0c60c91e2e85c4cd55221878a26e4149ab`.

The immutable evidence commit includes full original build/discovery/native logs, runner recipes, source manifest, dependency checks, closure, both previous compiler failures and a compact raw archive. The b032 correction addressed the actual test helper's actor boundary; all eleven scenario bodies and the production controller were unchanged. The older implicit-error-shadowing failure and the later b5 fixture-autoclosure failure both remain preserved with zero executed cases.

These eleven tests exercise the original editor with controlled renderer callbacks. They do not establish mounted Hanlin runtime acceptance or combined assembly acceptance. No rerun is needed to preserve this exact component result. Mac2's earlier b5 preparation remains unexecuted; no duplicate execution is authorized by this assembly.

## Ownership and integration boundaries

Compared with recovery f206, `Packages/NotesSyncKit`, the Notebook app, Config/signing, Xcode project, release/workflow trees, Vendor, Unified Documents production sources and the MiniApps package remain identical. Hanlin remains pinned to `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. The original guarded factory and capacity limits remain intact. No shared writes, alternative runtime or document store were enabled.

The root owns original Hanlin59 candidate `6b32cc043d3742effa757b25cbf348e525796258` and its acceptance. Actual original Host/Session composition and throwing drain, canonical document/receipt mapping and genuine shared AppGroup are owner-coordinated dependencies. PRO02 owns final integration, global QA, signing and release.

Before any combined build/native run, use the original applicable generator to freeze a fresh input manifest from the actual assembled source and approved dependencies. Historical component INPUTS files describe their original snapshots; they do not prove this tree was executed. This branch is a reviewable component assembly. No final product merge, upstream PR or TestFlight action was performed.
