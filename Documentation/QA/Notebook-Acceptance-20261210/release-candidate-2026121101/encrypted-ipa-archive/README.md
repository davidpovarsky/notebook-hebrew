# Encrypted archival of Notebook 1.5.2 / 2026121101

The exact signed IPA was archived through the existing encrypted `dev_archive_crypt:` account and restored to a new owned path. The unchanged installed `archive-object.py` emitted `VERIFIED_OFFLOAD_OK` and `VERIFIED_RESTORE_OK`. Both full-file SHA-256 values equal the retained signed source. This phase did not invoke Apple validation, upload, or TestFlight publication.

## Immutable artifact

- Release source: `6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9`.
- Version/build: `1.5.2 / 2026121101`.
- IPA: `38,558,004` bytes.
- SHA-256: `e5bbf058427080f2a2d3dc261e082b36f22ebf879ca79169381c779c96a3d616`.
- Original retained path: `/Users/m1/builds/notebook-hebrew-release-20261127/export/6f7646b1b3cd/Notebook.ipa`.
- Verified encrypted object: `dev_archive_crypt:IPA/Notebook/6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9/Notebook.ipa`.
- Verified independent restore: `/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd/ipa-encrypted-archive-01/restore/Notebook.ipa`.
- Existing helper SHA-256: `349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe`.

The old 0702 object was never supplied to a mutating command. The source device/inode/size/mtime/ctime remained identical. The restored IPA has a separate inode. Neither IPA binary is copied into this Git evidence set.

## Actual execution and closure

The sole established execution was provider job `job_5c606e0d62e9`, 08:04:13–08:05:51 UTC on 2026-12-11, exit 0. The normal-m1 Mac1 controller entered at 08:04:14.857 UTC after checking the complete source hash, helper identity, host, exclusive evidence namespace and fresh disk/memory fit. The original helper ran status once, immutable put once, and get once. No outer retry occurred.

The parent-authorized envelope retained a 540-second whole bound, 128 MiB new disk and 0.5 GiB owned RSS. Observed peak owned RSS was 147,357,696 bytes. At the final physical observation the restore and evidence used 38,719,488 allocated bytes, before writing the closure receipt itself.

The controller finished with `PASS_ENCRYPTED_OFFLOAD_AND_RESTORE`. External observations at 08:09:05 and 08:09:10 UTC proved all eight observed PIDs and four process groups absent through ESRCH. The source and restored IPA were hashed again at closure. The owned allocation was then returned.

- Result SHA-256: `cb5628fdc023e2040c0e75aca2dc4340ec2e53303b053c71556f1c06fd0da538`.
- Physical closure SHA-256: `64e48389a0587da9bd826733f500fc2ff1642302d21d9a51def68fa543c785b1`.
- Native metadata mirror: 17 files, 110,561 bytes, byte/mode exact.
- Mirror SHA-256: `c8c2cf18f04de2cc924e3b4e6f04b5b7f1100a1190fc769c88ef7f275821ecb7`.
- GCP evidence root: `/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/release-candidate-2026121101/ipa-encrypted-archive-01`.

## Preserved prior uncertainty

An earlier read-only exact-target `rclone lsjson --stat` exceeded its 20-second bound. It did not invoke put or get and did not establish remote absence. The real immutable put subsequently verified the complete remote contents.

A separate dispatch response could not be serialized into the conversation store, so it was not counted as an established run. Before the established dispatch, exact read-only reconciliation found the Mac evidence namespace lexically absent, no local rclone process, no exact GCP archive script/process, and no provider job reported as running. Those observations and the response-loss limitation are retained. The actual envelope also required exclusive creation of the evidence directory before any archive operation.

## Publication state

The source-bound publication envelope remains staged and unchanged: controller `75974ba0`, execution plan `8692cfda`, original plan `d91b428e`. No actual publication admission was written. Real callback acceptance, coordinated merge facts and the root's final execution authority remain required.
