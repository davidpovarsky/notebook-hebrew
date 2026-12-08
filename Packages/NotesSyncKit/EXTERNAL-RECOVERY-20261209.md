# NotesSyncKit external destination recovery — 2026-12-09

## Recovered source and scope

This recovery restores the original external-destination subsystem to the current product-based NotesSyncKit. The base is `23e903105346c197da650958f2d97019fed7eedd`; its NotesSyncKit implementation is the shipped `8cd13b0615b518b6c94afe83f7ff478a07c76187` product implementation. The donor is `7162a75e0c8d5783959aac69b7e049fea2c61165`. P2 `022276248f25c4041483f8219d73e379e2ec737a` predates the original-source-ID correction in three affected files and is not substituted for it.

Recovery commit `3defbb09861a9067cf55c816bfc72be0dd1f711b` preserves these three complete original files byte-for-byte:

| File | Original Git blob |
| --- | --- |
| Sources/NotesSyncKit/NotesSyncExternalCommit.swift | `89062b4329f2ab700d1851e4f08e6da13d88464f` |
| Sources/NotesSyncKit/NotesSyncExternalDestination.swift | `77c89ba5d27ecb8ee9270fd00d4e334c06d4a511` |
| Tests/NotesSyncKitTests/NotesSyncExternalDestinationTests.swift | `911e513222d2e61a2c00aa4afa4355c7da6c3901` |

The required original integration hooks are reconciled into NotesSyncEngine.swift, NotesSyncBatches.swift and NotesSyncModels.swift. The existing concurrency test explicitly unwraps the now-optional local destination. No package dependency, manifest, lock, production route, host importer, Shortcut, app settings or existing user ledger is changed.

## Existing acceptance and original ownership

The existing [source-binding task](https://app.asana.com/0/0/1221060790677031) remains the canonical task. Historical PRO-01 component ownership and its completed handoff are recorded in comment `1221142461995069`. PRO-02's explicit source-ID contract ACK is comment `1221142458934546`. Publication and five-case native acceptance of 7162 are comment `1221142475996278`. Root conversation `conv-f19b6fc77c8943949985c2d70c6f8cf0` assigned this isolated consumer/package recovery; original native authority and shared release ownership remain with their existing owners.

Historical component cohorts are retained at their original source and scope:

- Initial original seam: 23 controls (12 external and 11 local) at `5351d5c6fca28207906757d40f28210ff282afac`.
- Checkpoint-size guard: 15 controls (13 external and two local) at `8b56f848117f6cb5d540922a0e42cabfb8b7a694`.
- Exact UTF-8 guard: 14 external controls at `daf111ecfe6649a5608ae200405486e7211590ec`.
- Original source-ID correction: five affected controls (three new and two existing), source tree identical to 7162, log SHA-256 `fd9c2443585903aabc995908968e998e6cd47aef9ae9c68cba0b69464472f00b`.

These cohorts overlap. The current donor contains 17 distinct original external tests; the above counts must not be added. The external authority in those tests is a deterministic test fixture, not a live Unified Documents native provider. [Original source handoff](https://github.com/davidpovarsky/notebook-hebrew/blob/7162a75e0c8d5783959aac69b7e049fea2c61165/Packages/NotesSyncKit/Evidence/external-destination-20261201/HANDOFF.md).

## Preserved product behavior

The current local state-v1, entry-window-v2 and session-v2 paths remain available with the original state folder and ledger. External metadata uses its original distinct schema-v3 marker and requires a separately selected fresh state folder; it cannot adopt or reset an existing local store.

The restored seam reuses the same claim, lease, batch scheduler, cancellation, checkpoint, durable ACK and outbound queue. External preparation persists exact operation identity, input hash, prior CAS reference and asset metadata before provider dispatch. Its existing network/async awaits do not hold the filesystem lock. Uncertain work remains pending; recovery and explicit old-run-ended confirmation retain the exact original operation. Cancellation cannot discard uncertain writes.

Current product protections remain present: WebArchive-first capture format and bounded rich batches, start-request validation, obsolete-trigger read-only wait, immutable capture format in the local ACK, exact outbox retry, never-claimed Undo, claim generation, guarded interrupted-send recovery and withdrawal tombstones. The shared batch finisher preserves the original claim's capture format while adding an optional external receipt.

The package manifest and lock remain unchanged: NotesRichImport and exact SwiftSoup 2.14.4 at `8397a860c6955924b584c50c5265c6aac0970015`. The external seam itself uses Foundation/CryptoKit and an injected NotesSyncExternalDestination protocol; no Anytype, Hanlin, replacement runtime, second document store or new synchronization engine is introduced.

## Source identity and native admission contract

`NotesSyncExternalItem.sourceID` is the existing computed ledger key. It is not a raw native Apple Notes identity. `originalSourceID` carries the optional original opaque source identifier with exact UTF-8 bytes, independent from the ledger key. A new contract-v2 operation is formed only when genuine source IDs are present; legacy contract-v1 operation encoding, hash and replay remain unchanged.

The original protocol's historical summary uses `item.sourceID` in a binding tuple. Native source-v1 consumers must follow the later explicit PRO-02 ACK: use the original account/network/Space and provider/workspace/sourceNamespace/**originalSourceID**. Absence of a genuine original ID must refuse native source binding before dispatch. A ledger hash, filename, timestamp or replacement UUID cannot substitute for it.

The provider remains responsible for authenticated session fencing at mutation time, atomic source binding, durable idempotent native recovery, CAS, rich/opaque preservation, asset receipts and the actually proved acknowledgement level. localDurable, verifiedReadback and remoteReplicated are distinct. This recovery does not advertise or activate a live provider, E2EE capability, shared storage, or cross-app route.

## Current validation

At this source-only recovery and compatibility follow-up, the integrated native gate is **NOT_RUN**. The follow-up adds only captureFormat equality at the two external cached-receipt return guards. The original destination contract file and 17-test file remain byte-identical to 7162. A separate two-case compatibility file verifies nil/WebArchive capture format across initial dispatch, durable ACK, cold replay and read-only recovery, plus current outbox Undo and claim-generation guards in an external schema-v3 state folder.

The planned bounded gate runs 49 controls: 17 original external, two compatibility, 22 current batch/outbox/stale-trigger, five cancellation and three entry-window controls. It does not repeat the accepted 10,000-note actual writer or unchanged WebArchive parser tests. Frozen source, source hashes, actual commands, raw results and acceptance limits will be appended after execution.

Actual native provider composition, original owner drain, full batch/attachment mapping across Notebook/Pinkha/Otzaria, production authorization/E2EE, physical Apple Notes/Shortcuts/background behavior and complete app acceptance remain separate open gates.
