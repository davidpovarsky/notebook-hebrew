# Isolated Mac QA signing and native discovery experiment — 10 December 2026

## Verified result

The local QA copy of source `f0b1de974750e5430bdfc747a3568e60aaba4f57` was signed with the already installed Apple Distribution identity from the original authorized keychain. Signing completed at 18:22:43 UTC. Main app, NotebookKit and all four extensions passed strict signature verification with team `NA6HPWARQ2`. This is a local diagnostic artifact, with no production Archive, export, upload or release acceptance.

- Exact output: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-01/Notebook.app`.
- QA bundle: `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`.
- Version remains 1.5.2 / 2026120702.
- Main display name and both localized InfoPlist.strings use **Notebook Sync QA d2f85ca0**.
- Original entitlements, all App Intents metadata and the original source app remain byte-identical. The metadata digest remains `a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80`.
- No keychain search list, account, profile, product source, shared SDK, user library or ledger changed.

The [original result](Evidence/QA-Team-Signature-20261210/RESULT.json) is 75,234 bytes, SHA-256 `753fcfd473294dfa122de118019c5615110e2647a38d72d657660184cc3f6a27`. The exact helper and [GCP custody receipt](Evidence/QA-Team-Signature-20261210/CUSTODY.json) are retained beside it. All 47 recorded signing processes/groups were absent twice at 18:32:23–24; [physical closure](Evidence/QA-Team-Signature-20261210/PHYSICAL-CLOSURE.json), SHA-256 `97acf4e13462c09277f77c5ff71f9465d09662898f4bc95ab66095ab26c5d83a`. Retained logical bytes are 79,446,913; no deletion or reclaimed-space claim.

## Native qualification remains open

The first ad-hoc QA app exposed fourteen compiled enum cases, while Shortcuts showed twelve choices and a copied checkpoint action with a different action-identifier prefix. Signing is a diagnostic variable; it does not prove the cause of this discrepancy or repair native routing.

The separately admitted signed-copy runtime launched exact PID 77103 at 18:40:48 UTC. After a newly received concurrent compiler claim made the prospective RAM join insufficient, the owner normally terminated only this QA app once. The guardian ended naturally at 18:41:49, after 63.62 seconds, with reason `owned_app_closed`. Independent ps and AppKit checks at 18:41:58–59 found the app absent. Agent-held physical closure SHA-256: `1c3713def92b4b8beaa781beb8ae5aa7eef59c62a3f16e7d2093348a4777946d`. Its detailed native receipts are a separate forthcoming evidence intake, not part of the earlier signing result.

No workflow or App Intent executed. The fresh synthetic ledger and managed root remained absent. The native catalog still showed an ambiguous old QA row rather than the unique new name; the owner did not select it. Public NSWorkspace observation at 18:44:20 subsequently listed both the retained original QA URL and the signed-copy QA URL, with the same bundle/version and matching metadata. This establishes two registered copies; it does not establish which executable a workflow would dispatch to.

The 175-action scoped producer stays unrun until exact native target qualification. No unregister, cache reset, private database edit or original app removal is authorized by this result. The shipping 172/4 workflows and unresolved S07 operations remain unchanged.

## Evidence interpretation

[Native routing evidence](Notebook-Notes-Native-Routing-20261210.md) establishes a difference between the compiled and native-copied action representations. The precise transformation stage remains unproven; the copied action alone does not locate that change to import, Copy or dispatch. A native end-to-end result must separately prove scope, rich-content transfer, durable ACK and replay.
