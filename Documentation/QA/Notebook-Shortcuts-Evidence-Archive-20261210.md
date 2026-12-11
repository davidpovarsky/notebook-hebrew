# Shortcuts evidence archive — 10 December 2026

**All five additional closed capsules are verified in the existing encrypted Development Archive.** Every capsule has a real immutable upload result, a fresh remote download matching its expected SHA-256 and full member verification. All 81 members matched content and container metadata; fresh extraction matched each file's mode and modification time. Original local sources were retained.

The [machine-readable receipt](Notebook-Shortcuts-Evidence-Archive-20261210-Receipt.json) contains exact logical remote paths, native helper outputs, timestamps, source/restore paths, member hashes and physical closure. It updates the archive gate left open in the earlier [native boundaries snapshot](Notebook-Shortcuts-Native-Boundaries-20261210.md); the historical snapshot is preserved.

| Capsule | Bytes | Members | SHA-256 |
| --- | ---: | ---: | --- |
| Source coordination and catalog preparation | 1951310 | 20 | `2f5a630f9a62cb46d6b858d76e2e6aa2bcb957c12eb58cc5902fbed17c3ed7f8` |
| QA v2 predicate/compile/sign evidence | 45156 | 17 | `635230c78778f0871817e5236e4718a937a662452fec442078a5c950b8e106bd` |
| Native inventory and manual binding evidence | 16169 | 19 | `dcd56789cc618269e91c4b2eb4da2665f02ade4152fd952c035291daa5237cd2` |
| V3 native field rejection and documentation | 264714 | 9 | `2dad522b0e45b2d9b751bf3ef450eea1ee2cc91dd21d3de00687a60703044276` |
| Mac2 native import/sharing checkpoint | 149809 | 16 | `c0e92643ac3d24f1427cf40a7d703450b849482d8a4f97950990337b74a6cec9` |

The total is **2,427,158 unique archived bytes**. Previously verified SDK and Mac1 shipping-installation archives were reused without another upload.

## Execution and narrow recovery

The original authorized archive-object.py was verified against SHA-256 `349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe` and used with the existing m1 account and dev_archive_crypt remote on Mac2. No credentials, signing material, OAuth or crypt configuration were copied or changed.

Initial job `job_5b7d3ebea9f4` successfully uploaded and freshly downloaded capsule 1. Its local member verifier then failed because the extraction parent directory did not exist. The original failure, successful helper receipts, downloaded file and physical closure were preserved. The narrow fix creates extraction parents. A separate continuation reused the valid first put/get receipts and restored file; capsule 1 was neither uploaded nor downloaded twice.

Continuation `job_7726494d5c0e` completed all five capsules at **18:52:58.586471 UTC**, exit 0. The complete phase, including recovery, took **358.136 seconds**, within its original 600-second bound. No source capsule was deleted or overwritten.

## Resource and process closure

The highest sampled RSS of the controller and its current helper descendants was **118,800,384 bytes**, below the 0.25 GiB cap. Sampling was every 0.5 seconds; this is not a kernel-reported absolute maximum. Sampled combined workspace peak was **7,345,332 bytes** and final size after result writing was **7,525,122 bytes**, below 32 MiB. Host-wide free-space changes include concurrent peers and are not attributed entirely to this lane.

Fresh admission preserved positive peer declarations and separate conservative allowances. Stale heartbeats were not treated as proof that peers had stopped. After completion, all recorded archive processes were absent in two independent native snapshots, and the operation lock was reacquired/released. The queue was explicitly returned to root. No GUI, compiler, app, Shortcut producer or peer process was operated.

Final result SHA-256: `6ec43427aa93c3b27e7a559c7ccf065c3c33b09fef53af9af3ae735c4ebd7d56`.

Physical closure SHA-256: `db0c8d8e1a21779c421a1d02065b2086db499892ca9a85546675ad38fd9c5c1f`.

Forty-six closed evidence/runner files, 186,789 bytes, were copied back to GCP and independently checked for hashes and modes. Transfer manifest SHA-256: `fa6c2835e52231139719502ab51fbd9a8d4abb568367c17a264b741ff50474f4`.

## Acceptance boundary

This closes only the listed archive durability gate. The still-unrun manual175, native Create/Append, three durable one-note import ACKs, WebArchive fidelity, genuine iCloud sharing, TestFlight and physical-device controls retain their separate acceptance gates. Both successful and failed observations remain in the archive with their original scope.
