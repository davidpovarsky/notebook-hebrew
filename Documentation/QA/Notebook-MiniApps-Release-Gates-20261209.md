# Notebook MiniApps — current release acceptance, 9 December 2026

This records the current source/test boundary for the running implementation campaign. It does not mark MiniApps, the full app or the project complete. Original research is retained; this update assesses the changed original media-policy and native document integration.

## Actual implementation and evidence

| Boundary | Current concrete state | Required next evidence |
| --- | --- | --- |
| Original native note/editor authority | Native190/190 at d91f55c and affected116/116 at eb753bf; document CAS, multiple instance identities, atomic persistence/reopen, stale callbacks, duplication, native Undo admission | Real Hanlin renderer mounted inside that editor; original iOS path |
| Original Hanlin media policy | Original contribution composed at4391d7f2; native and WebKit implementation retained; bundled-only media acquisition, explicit host-action denial | Original five UIKit suites/ten new cases, actual loopback controls and screenshots |
| Original SDK native environment | Xcode27.2 original4c metadata fixture now passed20 actual UIKit invocations with strict sealed app/test signatures. Prior media-native07 zero-case failures retained | Run the original media suites using the qualified normal-signing fixture; no permission/debug bypass |
| Notebook inline adapter | Exact Hanlin identity: appID notebook, conversationID documentID, messageID instanceID; original encoded document/snapshot; callback generation fences; failed staging remains pending | Eleven original-adapter methods plus real mounted input/ACK/reopen; factory remains closed while unqualified |
| App composition | Original RichDocumentEditor uses the native scene/selection/save queue; ee50ae3 adds access to original note recovery after a failed inserted save; EN/HE labels retained | Full app401 compiler PASS with all four extensions; generated multiple-scenes finding requires review. Normal signed app, iPhone/iPad/Mac visual and interaction evidence remain open |
| Dependency graph | Original Hanlin4391d7f2 requires exact2.14.4/8397; actual20-pin resolver changed onlySwiftSoup, retaining19 other pins. Previous old-parser selection is preserved as rejected | Original20 metadata/parser invocations PASS; full-app24-pin resolver and401 compilation PASS. Current reviewed-Main source alignment and runtime acceptance remain open; no Notebook downgrade |
| Missing original dependency | Exact uim-swift c430 Git history recovered read-only; encrypted archive, fresh clone/tree/three original hashes verified | Reuse exact pin through scoped mirror; do not substitute another implementation |
| Original shared AI/chat | Source consumer recovered; actual shared canonical context/UUID/factory/revoke/drain remains owner-gated | Current original owner API and full streaming/tool/save/reconnect UI evidence |
| Shared documents and Apple Notes seam | Original UnifiedDocuments21 and externalNotes49 component tests passed, original source IDs/ledger/0702 safeguards retained | Genuine provider, cross-app same-document/revision, multi-device/offline/recovery acceptance |

The 116 cases partly rerun the earlier190; counts must not be added as unique tests. Current full-app source has not been accepted for distribution. No product/main/release branch was moved and latest verified internal TestFlight remains1.5.2/2026120702.

## Seven required scenarios remain real application gates

| Scenario | Acceptance in the original Notebook editor | Current result |
| --- | --- | --- |
| Calculator | AI creates working arithmetic; input changes the result; independent second instance; close/reopen retains state | NOT_RUN |
| Interactive form | Actual input, validation and durable field state; no unauthorized note/network/secret access | NOT_RUN |
| Chart | Data edits change the actual original chart, with preserved data and identity after reopen | NOT_RUN |
| Task board | Create, move, edit and complete actual items; native Undo/Redo and isolated persistence | NOT_RUN |
| Study flashcards | Edit cards, flip/review, preserve review state and duplicate without identity collision | NOT_RUN |
| Data tracker | Append/edit records, update calculated views, recover interrupted save, retain historical revisions | NOT_RUN |
| Calendar | Create/edit actual local events and navigation, retain dates/time zones/state, no device-calendar access without grant | NOT_RUN |

All require natural-language creation through original Hanlin AI, inline placement between paragraphs, multiple independent instances, whole-note use, real full-screen transfer/return, AI revision/preview/fix, native version history and export/import/Markdown/AsciiDoc readable fallback. Original template cards, static images, external Hanlin links and fixture-provider results cannot stand in for these gates.

The original HanlinMiniAppDataStore accepts an injected root and app-bound storage context. That alone does not prove document/instance versioning, captured ownership, atomic asset+document CAS, or shared-editor recovery. Do not manufacture app IDs or expose the global store to scripts. The existing native document/UnifiedDocuments authority remains the source of truth. Original per-instance storage/runtime integration requires its own reviewed contract and tests before enabling engines beyond the qualified document consumer.

## Apple distribution check for this changed candidate

Primary source checked9December2026: [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/), sections2.5.1–2.5.2,4.7–4.7.5,5.1. [Apple policy clarification](https://developer.apple.com/news/?id=ey6d8onl) clarifies HTML5/JavaScript scope and native API/age requirements.

Apple permits specified externally supplied software under4.7, subject to its additional conditions. Native platform API exposure needs Apple's prior permission. Each offered software needs explicit user consent before receiving data or privacy permissions. The guidelines also call for software metadata/index and universal links, age controls, moderation/reporting/blocking, relevant commerce rules and privacy compliance. General requirements retain public APIs, application-container boundaries and restrictions on downloaded executable functionality.

Engineering consequences for this source: keep original bundled engines and default-denied privileged actions/media; do not inherit a global privacy grant into an embedded instance. Qualified data-only authoring is not evidence that arbitrary generated/downloaded runtimes, a public catalog or shared AI satisfy4.7. Those routes need an explicit classification, original metadata/consent/moderation implementation and complete review notes. Local encoded document state does not establish Apple approval. Internal upload is not a substitute for these product checks. No platform restriction or entitlement is changed to enable a test.

## Reviewability and continuity

See [actual integrated app compiler](Notebook-App-Compilation-20261209.md), [native lifecycle/Undo evidence](Notebook-Embedded-Lifecycle-20261209.md), [host integration](../../Packages/NotebookHanlinMiniApps/HOST-INTEGRATION-20261209.md), original NotesSync external recovery report and original UnifiedDocuments native gate. Owner requests remain in existing Hanlin PRO03/task1221075810967698 and UD-G7/task1221057340948111. Full historical MASTER comment coverage remains incomplete: the connector caps retrieval at50 comments and the fallback browser requires a separate signed-in session. Current task/source/owner work continues through the authorized connector.
