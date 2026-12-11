# Accepted editor component and remaining producer integration

## Release handoff

The original editor work covered by these six gates is **accepted and ready for PRO-02 integration**. The latest native delivery is evidence commit `35ef9ba08b208ad02d0df23a033997b30d486030`, on `test/notebook-editor-uikit-host-20261211-5d1c1ec6`. Its frozen test source is `154bdf102ab878ee8d76ac4b405a958143fb06df`; production remains `e268a938424ad64960ef159407f1ddba854a2a58`, including the host identity/history fix `264f2d429624e26fd0cdce8a4e4c3cdc696bdb76`.

The accepted editor lineage includes authority retirement `4c71add`, native presentation source `1d7b2d5` and handoff `cfd8f388`, checkpoint `aaedca7`, and host identity/history `264f2d4` / `e268a93`. All are actual ancestors of frozen UIKit source `154bdf1`. PRO-02 owns integration into the product branch and release; this handoff does not merge a release branch.

Remaining shared-document items are producer/application integration gates. They do not reopen already accepted editor component work. Shared writes remain disabled until the real original producer contract and owner lifecycle can be exercised.

## Source-bound native cohorts

| Gate | Actual tested source | Exact selected cases | Relationship to earlier rows | Evidence |
| --- | --- | ---: | --- | --- |
| native21 | `74a7d49cec5f31a6f19c5738fa394a790b7f28b6`, original provider `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` / 0.1.6 | 21 | 14 original adapter + 7 scoped-operation cases; separate adapter classes | [Original adapter gate](../../../Packages/NotebookUnifiedDocuments/NativeGate-20261209.md) |
| native31 | `4c71add73b4da76477b59b8d1b276cce346b3e60` | 31 | 8 authority + 17 SDK + 6 draft cases | [Original result](../Editor-Authority-20261210/RESULT.json) |
| native7 | `1d7b2d517f8972a8ee4a9afe1b22c785102d840b` | 7 | 5 presentation identities; 2 previous host/draft identities repeated | [Original result](../Editor-Presentation-20261210/RESULT.json) |
| native24 | `aaedca7efa0bf908dd0b9de62a10316e9d863ba5` | 24 | 16 checkpoint identities; 8 previous identities repeated | [Checkpoint acceptance](../Editor-Checkpoint-20261211/README.md) |
| native10 | `e268a938424ad64960ef159407f1ddba854a2a58` | 10 | 6 host/history identities; 4 previous identities repeated | [Qualified host acceptance](../Editor-Host-Identity-20261211/README.md) |
| UIKit2 | `154bdf102ab878ee8d76ac4b405a958143fb06df` | 2 | 2 distinct app-hosted UIKit identities; no previous gate rerun | [Actual UIKit acceptance](../Editor-UIKit-Host-20261211/NATIVE2-ACCEPTANCE.md) |

Every case in each listed original run started and passed once; there were no failed or skipped test cases. [COHORTS.json](COHORTS.json) contains every exact module/class/method identity, raw log/result hashes, accepted qualification and source. The historical selected-pass total is not a unique test total and is not a current-source full-suite result. The union in that JSON is bookkeeping only. No tests were run to produce this reconciliation.

Two raw-status qualifications remain visible. Native21's original wrapper says FAIL because an overbroad diagnostic-text classifier matched an AppKit service warning; native exit zero and all 21 case PASS lines are reconciled in original receipt `51cd994a…`, without a rerun. Native10's original raw result remains FAILED after ten real passes because a final Git status check encountered stale owned alternates. The exact 1,019 dependency files/modes, four pins and 436 source inputs were checked around a metadata-only repair; original postcheck `43b15a5d…` and closure `3fc883b1…` preserve that distinction. Neither raw receipt was rewritten.

## Exact overlap

The following eleven identities account for the fourteen repeated selections across these six rows. Every other identity appears in only one row.

| Original class / method | Cohorts containing that same identity |
| --- | --- |
| `EditorSDKAuthorityRetirementTests/testLateSaveRetainsOriginalOperationAndDurableRecovery` | native31, native24 |
| `EditorSDKAuthorityRetirementTests/testRevocationFreezesOriginalEditorAndFencesHostEntrypoints` | native31, native24 |
| `EditorSDKDraftLifecycleTests/testUnknownCreationRestoresFrozenRequestSeparatelyFromLaterDraft` | native31, native24 |
| `EditorSDKDraftLifecycleTests/testUnsavedOriginalFormattingCreatesOnlyOnExplicitSaveAndKeepsLaterTyping` | native31, native7 |
| `EditorSDKTests/testNativeProjectionPreservesOpaqueDataAndUnknownSource` | native31, native24 |
| `EditorSDKTests/testNativeSwiftUIHostAndEmbeddedContentIdentity` | native31, native7, native24, native10 |
| `EditorSDKTests/testOpaqueUnicodeIdentityAndEmbeddedActivationUseExactBytes` | native31, native24 |
| `EditorSDKTests/testReadOnlyAndRestrictedCommandsAreEnforcedByOriginalEditor` | native31, native24 |
| `EditorSDKPresentationRetirementTests/testRevocationDismantlesActiveContentAndKeepsOriginalDraftAndUndo` | native7, native24, native10 |
| `EditorSDKCheckpointTests/testCancelledTransferPreservesOriginalNativeUndoRedoAndSelection` | native24, native10 |
| `EditorSDKCheckpointTests/testCompleteRichCheckpointRetainsExactOriginalContentBeforeRetirement` | native24, native10 |

## What is accepted

| Obligation | Accepted behavior and boundary |
| --- | --- |
| Original SDK and mounted hosts | The original session/controller/view work in native AppKit and UIKit hosts. Replacing the session in the same SwiftUI position mounts its new controller. Retained sessions return to their original view and state. Storage/content fixtures remain explicit. |
| Session retirement | Terminal revoke fences edit, title, asset, activation and callback entry points. Late reads cannot replace drafts. Returned valid mutation evidence remains recoverable without publishing a live save. Native presentation retirement dismantles only the relevant supplied child. |
| Create/edit/save/reopen | Original storage-boundary tests preserve logical ID, revision, byte-exact source and newer typing. Unsaved creation occurs only on explicit first Save. Failed/cancelled replacement preserves the old draft. A malformed ACK cannot replace its baseline. |
| CAS and uncertain ACK | Original adapter tests preserve the expected revision and original operation/queue identity, distinguish definitive conflict from uncertain write, reconcile status without second apply, and recover cold pending state. These are component semantics using original SDK types with explicit transport/registry fixtures. |
| Editor switching | Original Notebook-to-Notebook in-memory checkpoint retains rich draft/title/context/selection before source retirement. Target context is independently validated; only one target can retain the capture. Cancellation preserves the source's native history. Unknown operations and unsupported external drain stay refused. |
| Native history | Two SDK panes in one NSWindow have separate native histories, including actual title typing and Undo/Redo after focus switches. Replacing one or loading another document preserves peer and unrelated window/file history; the legacy editor retains its original window behavior. UIKit retains its original per-controller stack. |
| Rich blocks and attachment references | Markdown/AsciiDoc, Hebrew/Unicode bytes, unknown metadata/blocks, opaque state, embedded payload/identity and image/PDF references survive the covered edit/transfer/reopen. Asset base revocation removes resolution authority without losing edits; target asset-write authority is not inherited. |
| Scoped shared-document consumer | The original adapter re-enters the provider for every SDK/registry await and fences cancellation/revocation while retaining original pending requests/evidence. Its three production files and four test/fixture files still match accepted native21 Git blobs. |

These obligations are mapped to exact cohorts in [OBLIGATIONS.json](OBLIGATIONS.json). The asset tests preserve references and authority; they do not upload/copy binary attachments, play media, or run Hanlin MiniApps. The storage boundary tests do not establish live filesystem/cloud persistence or multi-application CAS. Those are concrete limits, not reasons to rerun the accepted component cases.

## Why reuse is valid and where source changed

[SOURCE-IMPACT.json](SOURCE-IMPACT.json) records exact Git ranges and production diffs. Native31 changed session/storage authority fencing; native7 changed the original SwiftUI presentation; native24 added checkpoint state and the corresponding host fence; native10 added nineteen production lines across the original controller/text/title/session/view path. UIKit2 added only native host/test files and changed no production code.

All historical test files used by those gates have identical Git blobs in frozen `154bdf1`. The adapter's three production files and four fixtures are also byte-identical to `74a7d49`. This validates source-bound evidence reuse; it does not relabel all historical cases as executed at the newest SHA.

The adapter manifest is an explicit exception: commit `0aec7c4e9656e2a9393de6df77b0bdc9903b493a` added the default pinned `Vendor/UnifiedDocuments` path while retaining the explicit original-root override. The exact manifest diff is included. This routing change and the current whole producer graph are not retrospectively certified by native21. The original headless b849 gate and current product-host composition remain separate.

## Remaining producer and product gates

Actual shared writes require the original coherent producer modules/artifacts, authenticated owner/session composition, scoped identity, ACL/permissions, registration before mounting, synchronous revoke plus real cancellation/drain, native committed-receipt lookup, and Pinkha's retained-target receipt. Only then can the existing application owners execute real Notebook/Pinkha/Otzaria open/edit/save/reopen and external editor transfer. No raw borrowed service, journal, parallel store or new runtime is introduced to bypass these requirements.

Live MiniApps/media/attachment operations belong to the MiniApps acceptance gates. The full Hebrew/English, RTL/LTR, light/dark and accessibility matrix belongs to the UI owner. Real-device and final product integration/release belong to PRO-02 and the producer owners. NotesSyncKit/Shortcuts/Nextcloud acceptance remains with PRO-02.

The SDK component is delivered and its accepted gates are closed. The encompassing Asana tasks remain open only for the explicitly named external/application obligations. No shared-write activation, final product merge or TestFlight upload is included.
