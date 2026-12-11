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

## Current native validation — PASS, component scope

The frozen source **3cc84a82fa04c40cb7994dc7e70bfa0c493b6344** ran once on Mac2 in job **job_4c83406d0fc3**. SwiftPM and the evidence runner both exited **0**. XCTest observed **49 distinct passing methods, zero failures**, with 14.383 seconds of tests and 121.236 seconds for the recorded build/test operation. The raw test output, exact method list and commands are retained in [RESULT.json](Evidence/external-recovery-20261209/RESULT.json), [native.log](Evidence/external-recovery-20261209/native.log) and [RUN.json](Evidence/external-recovery-20261209/RUN.json).

| Registered XCTest class | Passing methods | Covered behavior |
| --- | ---: | --- |
| NotesSyncExternalDestinationTests | 17 | Exact original source-ID/v1 replay, durable receipt, unknown outcome, lease/cancel, CAS, limits, asset and scope refusal |
| NotesSyncExternalCompatibilityTests | 2 | nil/WebArchive capture format across dispatch, cold ACK replay and recovery; external-state Undo/tombstones and claim generations |
| NotesSyncBatchTests | 22 | Current local batches, claim fencing, outbox/replay/Undo, stale-trigger read-only wait and actual 1,000-note batch flow |
| NotesSyncCancellationTests | 5 | Current cancellation, interrupted retirement, explicit restart and legacy schema decoding |
| NotesSyncEntryWindowTests | 3 | Existing original entry-window/journal recovery, missing/mismatched checkpoints and local edits |
| **Total** | **49** | **No failures or missing selected methods** |

The original 17-test file remains blob `911e513222d2e61a2c00aa4afa4355c7da6c3901`; the destination contract remains blob `77c89ba5d27ecb8ee9270fd00d4e334c06d4a511`. Only the two capture-format comparisons differ from original7162 in ExternalCommit.swift. The new compatibility tests are a separate file. Historical overlapping cohorts are not added to this total. NotesRichImport's unchanged parser target reports zero selected tests; it is not counted as newly accepted. The accepted 10,000-note actual writer and unchanged parser tests were not repeated.

### Exact native graph and command

The original standalone NotesSyncKit manifest and lock are unchanged. SwiftSoup's actual isolated checkout was clean and exactly `8397a860c6955924b584c50c5265c6aac0970015` (2.14.4). All **28 frozen package/instruction source files**, including the manifest, lock and fixtures, matched their bytes, Git blobs and modes before and after execution. The exported source archive is 86,879 bytes, SHA-256 `32333c13c119312054e2bef6d4d73b7ec55d3f5d80f57878d05ce7725828fd5a`. [Source manifest](Evidence/external-recovery-20261209/SOURCE.json) · [post-run source verification](Evidence/external-recovery-20261209/SOURCE-VERIFY-AFTER.json).

Toolchain: Xcode27.0/27A266a, Apple Swift6.4 (`swiftlang-6.4.0.34.1`), arm64 macOS27. The gate used a new E-owned source/scratch/download scope; released D caches and foreign Notebook/Niv QA processes were retained. Preflight measured 24.31GB available and 50% memory free; the operation's 2GiB incremental budget plus 1GiB margin fit the actual host. Approximately 1.00GB additional disk was observed through completion. No GUI, signing, TCC, keychain or security settings changed.

```sh
swift test --jobs 2 \
  --package-path /Users/m1/builds/notebook-recovery-notes-external-f19b6fc7/source/Packages/NotesSyncKit \
  --scratch-path /Users/m1/caches/managed/derived/f963b114d7c25c7f1331e9b3 \
  --cache-path /Users/m1/caches/managed/packages/dc50e5251e3b5b2a950faa22 \
  --disable-automatic-resolution --skip-update \
  --filter 'NotesSyncExternalDestinationTests|NotesSyncExternalCompatibilityTests|NotesSyncBatchTests|NotesSyncCancellationTests|NotesSyncEntryWindowTests'
```

The original mac-storage plan supplied the isolated cache paths. Its build wrapper invokes xcodebuild only, so the standalone SwiftPM command used the documented manual path with explicit disk budget and a unique operation lock. [Storage plan](Evidence/external-recovery-20261209/STORAGE-PLAN.json) · [preflight](Evidence/external-recovery-20261209/PREFLIGHT.json) · [runner](Evidence/external-recovery-20261209/RUNNER.py).

The raw native log is **18,091 bytes**, SHA-256 **1948a4c399a9e496dc490d54f2d15b00bf5c4247608c66dd8d55b410ca7ecfc7**. No compiler/test failure or diagnostic reconciliation was required. The service initially reported `started_at=null`; actual PROCESS.json, live swift-test PID33673 and compiler output established execution before progress was reported.

### Independent source review

The source-recovery lane reviewed immutable3defbb0+3cc84a8 without editing or launching tests and found no blocking defect. Its review confirmed retained0702/start/capture/outbox guards, unchanged local mode, equivalent validated batch counts, both external cached-ACK capture fences, durable receipt ordering and retention of uncertain operations. [Independent review](Evidence/external-recovery-20261209/INDEPENDENT-REVIEW.json).

### Encrypted archive and fresh restoration

The closed evidence/source bundle contains 17 indexed payloads and is **141,794 bytes**, SHA-256 **7e9b88fdc82929ebf30c603571a6ad50c017e70b593081d4c5ac03b336934a79**.

Remote:

`dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/notes-external-3cc84a8-native49/notebook-notes-external-3cc84a8-native49-evidence.tar.gz`

One normal original-helper upload, job **job_3c6d5641940a**, returned VERIFIED_OFFLOAD_OK at **2026-12-09T00:05:45Z**, exit0. One separate fresh restore, job **job_8341adf3a69d**, returned VERIFIED_RESTORE_OK at **00:06:46Z**, exit0. All 17 restored payloads and all 28 nested source file bytes/Git blobs/modes matched. No native tests were repeated for restoration, and the original local source/bundle remain retained. The helper's shared-client retirement notice is preserved; no credentials/configuration were changed. [Upload receipt](Evidence/external-recovery-20261209/ARCHIVE-UPLOAD-RESULT.json) · [fresh restore](Evidence/external-recovery-20261209/ARCHIVE-RESTORE-RESULT.json) · [restored source verification](Evidence/external-recovery-20261209/SOURCE-RESTORE-VERIFY.json).

The independent review and final upload/restore receipts postdate the immutable closed bundle; they are retained separately in this evidence commit and in the verified GCP/Mac evidence paths. They are not falsely attributed to the bundle's earlier indexed payload.

Canonical Mac evidence: `/Users/m1/builds/notebook-recovery-notes-external-f19b6fc7/evidence-native-01/`.
Verified GCP mirror: `/mnt/development/projects/evidence/notebook-notes-external-recovery-f19b6fc7/native-evidence-3cc84a8/`.

## Remaining acceptance

These 49 controls qualify the restored NotesSyncKit component and its current local compatibility, using a test destination. They do not qualify a live original native provider.

Actual native provider composition, original owner drain, authenticated atomic binding/recovery, full batch/attachment mapping across Notebook/Pinkha/Otzaria, production authorization/E2EE, physical Apple Notes/Shortcuts/background behavior and complete app acceptance remain open with their original owners. No shared production route was activated, no existing sync ledger was reset, and task1221060790677031 remains open.
