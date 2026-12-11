# Unified Documents consumer native gate — 9 December 2026

## Accepted scope

All **21 distinct NotebookUnifiedDocuments consumer controls passed** on Mac2 from assembled Notebook source `74a7d49cec5f31a6f19c5738fa394a790b7f28b6`, using the original Anytype modules at `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`. The original Swift process exited 0 and XCTest reported 21 tests with 0 failures. This includes all 14 affected original consumer regressions and the seven new scoped-operation controls.

The result covers the consumer with original SDK values and controlled transport/registry fixtures. It does not establish an actual AnyNativeManagedWorkspace host mount, native authority drain, three-app convergence, physical-device behavior, production encrypted enrollment or full-app acceptance. The shared-storage production route remains disabled.

## Exact source and dependency graph

| Input | Identity |
|---|---|
| Assembled Notebook source | `74a7d49cec5f31a6f19c5738fa394a790b7f28b6` |
| Original consumer recovery | `b1f04d9c068c287d9dabc948a6d8fc87a1467bfc` |
| Scoped-operation repair | `dd3c308a9bbe8562153bc16f0c4e8f9f7de93682` |
| Generated consumer lock | `8946369cd271b37895f2512b4c916abbfb6e5966` |
| Original provider | `davidpovarsky/anytype-swift@b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` |
| Toolchain | Xcode 27.0, build 27A266a; Apple Swift 6.4; arm64 macOS 27 |
| Inputs verified before and after | 418 Notebook files and 572 original provider files; 990 total, no changes |
| Frozen Notebook tar SHA-256 | `0a82311b919122bf711129c5d3031cd17ddf059a6d2e3c67326f95f2c145a3d0` |
| Frozen provider tar SHA-256 | `ed67bb265e3cc1b564d8d265327c846a37a5d68feb79fe6121a7085980fbad16` |

The headless graph is NotebookUnifiedDocuments → NotebookKit/NotesSyncKit and the original UnifiedDocumentsSDK, PinkhaAnyHost, PinkhaAnyEngine, PinkhaAnyIntegration and PinkhaKit. It does not import PinkhaAnyNative or a Hanlin runtime. Original producer manifests, locks and acceptance guards remained unchanged; all PINKHA acceptance environment flags were absent.

The retained Mac provider checkout had 14 differences, all in producer tests. Its original files were preserved. A fresh GCP snapshot restored those 14 exact b849 blobs, then verified every one of the 572 files before transfer. No native source edits were made.

The original resolver produced these seven remote pins:

| Package | Version | Revision |
|---|---|---|
| beautiful-mermaid-swift | 1.0.4 | `6a23a29e91af8f5b3e9fc09945332ca193bd69ec` |
| elk-swift | 1.0.2 | `32f8042e3509a4819f00ff9cd46e829ec2b26da0` |
| swift-asn1 | 1.7.6 | `811e7af3a1829600a9bc34e03ff70d2e849c28c7` |
| swift-crypto | 3.12.3 | `e8d6eba1fef23ae5b359c46b03f7d94be2f41fed` |
| SwiftMath | 1.7.3 | `fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7` |
| SwiftSoup | 2.14.4 | `8397a860c6955924b584c50c5265c6aac0970015` |
| TorahInspectorKit | pinned revision | `fc4b0aca347e6ad9f9172231b3f06d0fba184fea` |

The recovered historical lock had six pins. Torah changed from 6da2 to fc4 because the original b849 PinkhaKit manifest requires fc4. SwiftSoup was added because the unchanged current NotesSyncKit manifest requires exactly 2.14.4; its revision matches the existing NotebookKit lock. No other dependency changed.

## Command and native results

The working directory below is an immutable source extraction, despite its retained resolution-stage name. The resolved 198bce4 preparation directory was preserved separately before the final 74a7d49 extraction.

```sh
NOTEBOOK_UNIFIED_DOCUMENTS_ROOT=/Users/m1/builds/notebook-recovery-unified-f19b6fc7/original-b849 \
swift test --jobs 2 \
  --package-path /Users/m1/builds/notebook-recovery-unified-f19b6fc7/resolution-source/Packages/NotebookUnifiedDocuments \
  --scratch-path /Users/m1/caches/managed/derived/903ce49f51a1ce4ba5281cd7 \
  --cache-path /Users/m1/caches/managed/packages/708064d3fb7862dc75b268d4 \
  --disable-automatic-resolution --skip-update \
  --filter 'NotebookUnified(EditorStorage|ScopedOperation)Tests'
```

The native job was `job_d0629fd2adc2`. Build and test execution took 155.623 seconds; XCTest execution took approximately 0.585 seconds. The complete method inventory and every passed test line are retained in [the reconciliation receipt](NativeGate-Evidence-20261209/NATIVE-RESULT-RECONCILIATION.json).

The 14 original controls cover source/opaque preservation, exact native block edits, restricted admission, CAS conflicts, lost acknowledgements, receipt validation, reserved creation, retry identity, host registration, current-versus-committed state, and cold queue recovery. The seven new controls cover entry routing, cancelled admission, asynchronous preparation ownership, revocation during read, cancellation while a write is in flight, retention of a returned receipt, and revocation during creation registration.

The routing probe refuses before the SDK callback; it establishes correct routing and admission. The other new tests use original SDK value fixtures with controlled suspension. Actual host-native cancellation and drain still require the original host integration gate.

A returned receipt means one delivered to the consumer after its owner operation completes. If the original workspace rejects a late return because its owner was revoked or the caller cancelled, that receipt remains the original journal's responsibility; a missing local `lastAcknowledgement` is not evidence of a failed write. The component fixture does not prove delivery of such a late scoped native receipt.

## Preserved failures and reconciliation

Three different outcomes remain separately recorded:

1. `job_6c7c0dd5fcc7` failed before resolution because the existing mac-storage build wrapper always launches xcodebuild. The original helper source explicitly permits a necessary legacy invocation. The corrected command used the original SwiftPM CLI, the original storage plan, an explicit 3 GiB build budget plus 1 GiB margin, and an exclusive task lock.
2. `job_a343533a4438` ran the original resolver successfully, exit 0. Its outer comparison rejected seven actual pins against the historical six-pin expectation. The additional SwiftSoup dependency was verified against the unchanged source manifest and existing NotebookKit lock before accepting the generated lock.
3. The native command passed all 21 tests, but its outer wrapper returned 1 because an overbroad textual search matched an AppKit `naturallanguaged` service diagnostic containing “failed at lookup.” The full diagnostic and original wrapper FAIL result are preserved unchanged. Reconciliation uses the original process exit, all 21 distinct passed methods, XCTest zero-failure summaries and 990 unchanged input files. No tests were rerun or weakened.

Native raw log: 43,824 bytes, SHA-256 `035661d6c50b954dfae089ec0522c01c095c2921b67453d46996a62bedee499b`.

The root integrator independently inspected the log/results and rehashed all 990 inputs at 2026-12-08 23:30:38 UTC. Its observation is preserved in [the independent receipt](NativeGate-Evidence-20261209/ROOT-INDEPENDENT-OBSERVATION.json).

## Encrypted archive and fresh restoration

The closed evidence bundle includes frozen source archives, all raw failed and successful attempt records, the complete native log, source hashes and the independent observation.

- Encrypted object: `dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/unified-documents-74a7d49-native21/notebook-unified-74a7d49-native21-evidence.tar.gz`
- Size: 8,407,817 bytes.
- SHA-256: `57010615058015353f49d6a90d1952dcf3fcc4720fc738b7dfb4eb484e723bfe`.
- Upload `job_a48e5ce4d7b4`: original helper returned VERIFIED_OFFLOAD_OK.
- Fresh restore `job_7f7038a8212c`: original helper returned VERIFIED_RESTORE_OK. All 40 indexed payloads matched; the restored Notebook and original provider sources were extracted and all 990 file hashes/modes matched.
- Original local evidence, old source and the restored copy were retained. A GCP mirror was independently checked against the 40-payload index.

Mac evidence root: `/Users/m1/builds/notebook-recovery-unified-f19b6fc7`.

GCP mirror: `/mnt/development/projects/evidence/notebook-unified-recovery-f19b6fc7/native-evidence-74a7d49`.

The [archive package receipt](NativeGate-Evidence-20261209/ARCHIVE-PACKAGE.json), [upload receipt](NativeGate-Evidence-20261209/ARCHIVE-UPLOAD-RESULT.json), [restore receipt](NativeGate-Evidence-20261209/ARCHIVE-RESTORE-RESULT.json) and [restored payload verification](NativeGate-Evidence-20261209/RESTORED-PAYLOAD-VERIFY.json) preserve the exact commands and verification outcomes.

## Remaining ownership and acceptance

The original SDK owner remains responsible for the real managed workspace, native journal, permissions and production capability flags. The host must register consumer revocation before mounting, revoke the original presentation, and use the original owner's drain. The actual composed host, cross-app documents, encrypted storage, production route and physical lifecycle acceptance remain open.

The related 7162 Apple Notes original-source-ID fix is a separate integration dependency. Both product 8cd13b0 and this frozen source lack the external-destination subsystem to which that three-file patch applies. Its exact original diff and missing-file comparison are preserved in the closed bundle; no Apple Notes ledger, shortcut or current sync source was changed by this gate.
