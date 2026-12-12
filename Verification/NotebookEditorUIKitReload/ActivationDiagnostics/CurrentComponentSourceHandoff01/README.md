# Original editor SDK and UD source handoff

## Decision boundary

**The final Notebook integration target has not been selected.** Frozen P2 release `57f8ff693807700e6dc9f177a845c5f1ebc38a91` is unchanged. This handoff neither modifies it nor attaches component test passes to it. Hanlin source `5eed` is a separate SDK-side source; it is not a Notebook integration commit.

The source recipe below is proven against the common original base `b6469d3937d213eafa5618fd9180812e746b6ccc`. Its exact Git object/mode preimages were checked in memory against each original contribution. No merged worktree, index, branch, product composition, tests or Mac phase was created for this audit. A future selected target must preserve its independent contributions and establish its own preimages.

## Minimal ordered component source

For the editor component alone, the order is:

1. `a9123dc1e41cc1429c2976aa7429b8d75c6f5692` — original editor, SDK and NoteDocument foundation; 49 NotebookKit production/test paths, with its three separate provenance documents.
2. `5169c4496e867a2b3910012620d0ed1bc9440f77` — the accepted original embedded-content close controller and test; two scoped paths.
3. `2a3ad789e022124a1b7ff75d588f42dbda95638d` — same-document reload completion, exact-controller Session/View fencing and five new AppKit tests; four scoped paths plus separate proof files.

The declared NotebookKit + NotesSyncKit scope has **420 entries**, exactly equal to the accepted `2a3` component. NotesSyncKit and the original package graph inputs remain unchanged. See `MINIMAL-SOURCE-VECTOR.json` for every preimage/postimage and mode.

For SDK plus UD, insert **only the nine original UD inputs** from `77973955509d8f3f6aa677d1480e69e3410f3e5d` between steps1 and2. The combined scope then has **429 entries**, exactly equal to `2a3`. The full779 commit also carries app/PBX/Hanlin/Torah/MiniApps/Vendor work; it is not a wholesale minimal SDK/UD cherry-pick. `SDK-UD-SOURCE-VECTOR.json` and the four exact scoped patches make the projection reviewable.

The nine UD paths are:

- `Packages/NotebookUnifiedDocuments/Package.resolved`
- `Packages/NotebookUnifiedDocuments/Package.swift`
- `Packages/NotebookUnifiedDocuments/Sources/NotebookUnifiedDocuments/NotebookUnifiedClient.swift`
- `Packages/NotebookUnifiedDocuments/Sources/NotebookUnifiedDocuments/NotebookUnifiedEditorStorage.swift`
- `Packages/NotebookUnifiedDocuments/Sources/NotebookUnifiedDocuments/NotebookUnifiedOperationProvider.swift`
- `Packages/NotebookUnifiedDocuments/Tests/NotebookUnifiedDocumentsTests/NotebookUnifiedEditorStorageTests.swift`
- `Packages/NotebookUnifiedDocuments/Tests/NotebookUnifiedDocumentsTests/NotebookUnifiedScopedOperationTests.swift`
- `Packages/NotebookUnifiedDocuments/Tests/NotebookUnifiedDocumentsTests/OriginalSDKFixtures.swift`
- `Packages/NotebookUnifiedDocuments/Tests/NotebookUnifiedDocumentsTests/QueuedSDKFixture.swift`

The original22-contribution chain is retained verbatim in `ORIGINAL-A912-SOURCE-CLOSURE.json`. It includes the embedded NoteDocument atomic/CAS foundation, pending-input and native Undo paths, and original test-only setup contributions. The a912 receipt preserves the current product's provider-file chooser and precise localized file/folder explanation in Workspace; it does not erase that independent change. Evidence-only496d is not a code prerequisite. The separate public MiniApps contribution9a8 and Runtime/Application work are outside this minimum recipe.

## Dependency vector

The unchanged NotebookKit four-pin lock is `35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660`.

| Dependency | Version | Exact revision |
| --- | --- | --- |
| beautiful-mermaid-swift | 1.0.4 | `6a23a29e91af8f5b3e9fc09945332ca193bd69ec` |
| elk-swift | 1.0.2 | `32f8042e3509a4819f00ff9cd46e829ec2b26da0` |
| SwiftMath | 1.7.3 | `fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7` |
| SwiftSoup | 2.14.4 | `8397a860c6955924b584c50c5265c6aac0970015` |

The original local products remain NotesSyncKit, NotesRichImport and NotebookCapture. There is no opportunistic lock update.

NotebookUnifiedDocuments uses the explicit `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` when supplied, otherwise its original `../../Vendor/UnifiedDocuments` path. The original provider Gitlink is `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`, source URL `https://github.com/davidpovarsky/anytype-swift.git`, version0.1.6 for the historical native21 graph. Its original UnifiedDocumentsSDK, PinkhaAnyEngine and PinkhaAnyHost module roles are preserved. This provider is distinct from the HanlinSDKb318 profile. Current producer acknowledgement and shared-writer activation remain ungranted. Exact package/lock hashes, URL and root-selection contract are in `DEPENDENCY-VECTOR.json`.

## Existing native evidence and overlaps

The original ledger is copied byte-for-byte as `ORIGINAL-COHORTS.json`; its SHA256 is `a5a02be050989a3e1a23e4037c36e374211f81a20998aecfbf5357d43f1b5b42`. `ACCEPTANCE-SCOPE.json` includes every selected identity, exact tested source, native log, raw result, later physical closure and overlap list.

| Original cohort | Actual selected/passed | Identities already in earlier rows | New identities in the historical ledger | Exact source prefix |
| --- | ---: | ---: | ---: | --- |
| UD native21 | 21/21 | 0 | 21 | 74a7d49 |
| AppKit native31 | 31/31 | 0 | 31 | 4c71add |
| AppKit native7 | 7/7 | 2 | 5 | 1d7b2d5 |
| AppKit native24 | 24/24 | 8 | 16 | aaedca7 |
| AppKit native10 | 10/10 | 4 | 6 | e268a93 |
| Original UIKit2 | 2/2 | 0 | 2 | 154bdf1 |

The95 historical selections and81 identity union are bookkeeping, not a current aggregate test pass. Raw native21 wrapperFAIL and native10 final Git-metadataFAIL are retained exactly beside their original, independently accepted qualifications; neither was converted into a fresh run. UIKit2's original result was emitted before closure and keeps that pending wording; the later genuine closure082cf476 remains a separate receipt.

Later component evidence is kept separately:

- **AppKit rich export11 on a648:** nine new plus two directly affected cases; acceptancea0b06a11.
- **UIKit rich export3 on49242:** the three new original host cases, original UIKit2 bodies not rerun; acceptance91e1f550.
- **AppKit reload5 on2a3:** exactly five new cases, 5PASS/0FAIL/0SKIP, oldfive and PDF4 excluded; acceptancec41170a0, fullc6f65447.
- **Embedded close11:** originalb032 source and8f0 evidence, original11PASS; the5169 replay preserves production bytes and every accepted test body inside only the current macOS guard. This is a distinct controlled-renderer cohort, not the rich-export11 or a whole-product recount.

No accepted historical case was rerun for this audit. Seven UD production/fixture Git blobs are identical between native21's74a7 source and2a3; that exact source-impact proof supports retention of the existing evidence without claiming a current provider-graph or cross-application acceptance. `SOURCE-IMPACT.json` also proves all declared NotebookKit/NotesSyncKit/UD production objects and modes are unchanged between accepted2a3 and the currentd2 UIKit fixture; platform-specific native execution is still required.

## Current UIKit four-case gate

The existing original UIKit host now has fixture source `d2ee3e5d2551456a9737f31f5397073d60a223e8`, fixture SHA256 `f92e943c98b0448b3333d5aea4d089ea056f7999d6812209ba1c265910594df1`. Its source order is8a06 → b217 →5e870 →d2ee: four missing cases, failure diagnostics, two diagnostic formatter corrections, then read-only public automationElements traversal.

**BFT03 actually passed**: result65bdec2e, full849eab86, immutable evidencef913c9c57b94342487172a29ecb08c1d2fc56c77. **Native4 on d2 is NOT_RUN.** The earlier5e diagnostic1PASS/3FAIL is preserved; no final native acceptance is inferred.

The four original selectors remain same-document reload retirement, direct same-byte native reload, synchronous activation/reload refusal, and reentrant load-completion mapping. Exact identifier/button/enabled/frame/unique-match checks, real accessibilityActivate, the five-second wait and all lifecycle assertions are unchanged. Known incomplete traversal refuses. The five previously accepted UIKit method bodies are retained and unselected.

## Open contracts and integration work

The original source recipe does not authorize a shared writer or complete the three user tasks. Exact account/scope/document/projection/owner/session identity, current producer ACL/capability, registration before mount, durable committed receipts, CAS/idempotent recovery, synchronous revocation/cancellation/drain, foreign retained targets, and real shared open/edit/reopen acceptance remain explicit integration obligations.

`recoverQueuedEdit` is an operation-specific recovery route that can mutate a queue; it is not a generic lookup. `resolveCommittedSave` publishes an already-retained committed acknowledgement; it does not invent a producer acknowledgement or a storage write.

P2 should use this ordered, source-bound handoff when selecting a separate integration target. Frozen57f8 remains unchanged and retains only its own release evidence. Current independent product contributions, including accepted PDF and upstream editor fixes, must be preserved at that later target. No final target, merge, release, Runtime/Application acceptance or task completion is asserted here.
