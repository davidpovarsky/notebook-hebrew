# Notebook 1.5.2 / 2026120302 — superseded candidates

**Build number 2026120302 was superseded before final delivery.** Its validation reservation and signed candidate are preserved here. The delivered build is documented in the [1.5.2 / 2026120303 release record](Notes-Sync-1.5.2-2026120303-Release.md).

At **14:52:59 UTC on 3 December 2026**, the read-only App Store Connect check found no build for 2026120302, but did find upload record `1efc37e0-4144-4def-8772-17aae4449e64` in **AWAITING_UPLOAD**, with `uploadedDate: null`. It was created at **13:12:40 UTC** during the earlier `8cfa90a` preflight validation, which reported validation success at 13:13:43 UTC. This is an upload reservation, not proof of a delivered or processed build.

The release owner retained this record and advanced the new attempt to 2026120303 without weakening the duplicate-upload guard. The corresponding 2026120303 build/upload queries were empty at that observation. Subsequent native acceptance, successful upload and App Store Connect processing observations belong to the linked 0303 record.

## Preserved signed candidate

Source `55978de03b6e0eab7792c0c507baaf633be12a2f` was signed as 1.5.2 / 2026120302 but not uploaded. Its IPA was **34,304,908 bytes**, SHA-256 `5aa34b077f17be8ccd73f582e7014275aecc98765e9364e4623399f0d86a3bf9`, with five signature/profile checks passed.

Native acceptance found that tapping a regular-row preview dismissed it without opening the selected note; its explicit Open action passed. Source `d513d0e40eca32c9704e2839bcab57dc829e7aca` implements the corrected native commit path. The first 0303 candidate, `10df74a0b2e0f919d2d32057720a1ab2febf3386`, changed only the build number and documentation relative to `d513d0e`. These remain historical candidate stages; the current signed product is `97c77a1405870f3ae97950983a885b95ba262b06`, with acceptance and delivery tracked in the 0303 record.

The superseded IPA's encrypted readback was reported verified at **14:36:52 UTC**, with the same SHA-256, receipt `validation/55978de03b6e/archive-storage-20261203.json`. Preserve its archive/export/validation directory prefix `55978de03b6e`. These receipts do not validate or archive the replacement IPA.

The current native test, signing, Apple processing and device-acceptance status belongs in the [0303 release record](Notes-Sync-1.5.2-2026120303-Release.md).
