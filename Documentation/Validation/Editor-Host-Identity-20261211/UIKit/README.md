# Original UIKit compilation for SDK host identity

**PASS — original UIKit product compilation.** This is compile evidence for the
same source `e268a938424ad64960ef159407f1ddba854a2a58` accepted by the separate
mounted macOS native10 gate. No UIKit runtime test was executed in this phase.

## Actual result

Mac1, Xcode 27.0 / 27A266a, Swift 6.4, original arm64 iOS Simulator 27.0 SDK.
The original command compiled the existing dynamic `NotebookKit` product in
**36.285 seconds**, exit 0, finishing at **2026-12-11T04:17:08.487951Z**.
The changed `NotebookEditorView.swift` was actually compiled. All **436**
source files/modes and the **four original dependency pins** remained unchanged.

| Evidence | SHA-256 |
| --- | --- |
| Original RESULT.json | `ccf38dc4753b3ab27d79f4291409f75f67182879a9eabcf6e865b9d75f7b567b` |
| Original build.log | `1f5e89c2d7fced8c303688aa1b1361ebd2dbe9e6d056293dd99ce29d64668045` |
| Original libNotebookKit.dylib, 56,525,680 bytes | `0a7acd6de2b2ec36f6e8499ff05c20d9c8037317b4916d922f8a498dfc317108` |
| Physical closure | `b46f1be467d75ba6d9a8523314ae379a442b887c3547f229a87bab9bc0015ddb` |
| Resource coordination qualification | `f50d20a157808c4ad99670d7cac3461a20220bfbea41a2fa9bc62cbbfe721316` |

The product is arm64 Mach-O, platform IOSSIMULATOR, minimum OS and SDK 27.0.
A separate native `codesign --verify --strict` check returned 0; the original
ad-hoc signature and empty xattr list were recorded before packing. No signing
identity, entitlement or security setting was changed.

## Source and cache custody

The original warm UIKit derived/cache keys `e1228f50be6d954d5616df41` and
`e4c21eb7ee12213e52f381db` were reused. Before compilation, the same four
closed dependency checkouts had obsolete Git alternates referring to an absent
old cache. Only their alternate metadata was rebound to the already-existing,
self-contained exact object stores in this owned cache.

Every one of **1,019 tracked dependency files**, including executable/symlink
modes, was checked against its exact pinned Git tree before and after.
No source change, new dependency pin, object download or foreign cache mutation
was needed. `CACHE-PROVENANCE.json` binds the full inventory retained in the
private raw archive. The old accepted UIKit product/archive remain preserved.

An initial staging-only closure-schema assumption was corrected before any
compiler was dispatched. The unchanged original staging receipt and
`STAGING-CLOSURE-SCHEMA.json` retain that distinction. The actual runner is
SHA-256 `388fa49cffb1dfa666d9666dd555b3ed9582d6eba8134663b8eb21bc1432da0c`.

## Physical closure and resource qualification

The actual runner/build leaders were PID/PG 17894 and 17986. Their recorded
processes/groups were absent twice at 04:18:52–53Z; the owned run/workspace/derived
locks were free, and the GUI job had exited 0. The owned execution lease was
finished and its 1 GiB new disk / 3 GiB RAM forecast returned.

The owned-process observation was first taken after the fast build had already
ended. It records the known runner/build leaders and an empty live snapshot;
it is not represented as an in-flight census of every temporary compiler child.

**The entry forecast missed a standing peer commitment.** A late Hanlin Gauge
notice documented a producer already preparing with 2 GiB RAM / 5,000,000,000
new disk bytes. The recorded 1.25 GiB peer RAM allowance did not explicitly
cover it. `RESOURCE-JOIN-ADDENDUM.json` states
`peerAggregateFullyCovered: false`; the original allocation/result remain
unchanged. This successful compile is not proof that the original aggregate
resource accounting was complete. No test or source rerun is required for
that coordination qualification.

## Archive and recoverability

The complete raw packet contains **21 original evidence files and the signed
product**, 22 file members:

`dev_archive_crypt:evidence/Notebook/editor-host-5d1c1ec6-uikit01/EDITOR-HOST-UIKIT01-RAW-AND-PRODUCT-COMPLETE.tar.gz`

16,214,758 bytes, SHA-256
`43005edae438b532b0f9c57e08e35102ae0f484dd89140f3e3e98ad0d9faa1d2`.

The original encrypted helper completed **VERIFIED_OFFLOAD_OK** at 04:34:43Z,
including its independent remote-byte hash readback. A separate copy to Google
Cloud was unpacked and all 22 members were verified byte-for-byte and by mode;
readback `32d02c6035360d0cef33e3df3be3d0402ef51cbc4515640e5082b24e17478ca0`.

**Fresh encrypted restore is still pending.** Its first independent download
timed out after 40 seconds with zero downloaded bytes; the raw failure is
retained. The recorded helper/controller PIDs and groups were absent twice
afterward, closure `920e123c6512bac87951abcdf56468a9ac0c5f2bc137b8fcfedcd68bbf0f18bc`.
A second proposed download was refused before creating a destination,
allocation or helper PID because the full current resource join did not fit.
No remote restore PASS is inferred from the successful upload or GCP copy.

An initial local-only packet omitted three GUI log/launch files. It was never
uploaded and remains untouched. The complete packet above includes all three.
No binary or private raw archive is committed to public Git.

GCP raw/product:
`/mnt/development/projects/evidence/notebook-editor-host-identity-5d1c1ec6`.
Mac original:
`/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6/uikit-host01`.

## Remaining acceptance

The macOS native10 result retains its original qualified postcheck and source.
Do not add overlapping historical native31/native21/native7/native24 as though
they were new independent cases. The new UIKit same-position replacement and
retained-return runtime cases are a separate SDK-owned native2 gate, currently
**NOT_RUN**. Live managed-provider composition, permissions/session authority,
shared three-app writes, physical-device/product integration and release remain
separate gates. Shared writes were not activated.
