# Package scheme discovery — actual three-attempt history

Owner: /root/asana_quality_storage, conversation conv-3ffe18bd91cf4ed6903e9176b701739a. All observations used the frozen f0b1de974750e5430bdfc747a3568e60aaba4f57 source and normal Mac1 m1/Aqua. No build, test or simulator action was requested.

## Actual outcomes

| Attempt | Outcome | Command dispatched | Physical closure |
| --- | --- | --- | --- |
| ios-package-schemes-01 | Entry refused: root's temporary metadata criterion required pressure1; actual pressure2 | No | 02:36:47Z; controller26646/group26637 absent twice, locks free |
| ios-package-schemes-02 | xcodebuild exit64: invalid option '-clonedSourcePackagesDir' | Once, PID28639; approximately2.28s | 02:40:16Z; controller28629 and command/groups absent twice, locks free |
| ios-package-schemes-03 | PASS: xcodebuild exit0, actual three schemes | Once, PID29685; approximately11.20s | 02:42:39Z; controller29679 and command/groups absent twice, locks free |

Each controller and external closure finished within its separately admitted60-second phase. Root explicitly admitted each corrective step and accepted each subsequent handback. There was no automatic retry. Attempt01 was preserved when root removed only its extra metadata pressure1 requirement; accepted finite-observer critical-pressure and actual RAM/disk checks remained. No original native/product acceptance gate was relaxed.

All710 frozen inputs and both Package.resolved hashes were unchanged before/after every attempt. Package lock35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660 has four pins; application lockb72ff2f3099c6b4b8ace60565deaa68753fa6a30a8449c8c474a549f9ca56732 has five.

## Observed scheme identity and exact CLI correction

The actual successful output is workspace NotebookKit, schemes NotebookCapture, NotebookKit and NotebookKit-Package. ACTUAL-SCHEMES.json SHA-256 d5d4dc9d06402af78baab1277bb6bee364236086ba4dd8625d6654636d0dec95.

The supported option was established by Xcode27.0's own error/help output and then accepted in attempt03:

```text
/usr/bin/xcrun xcodebuild -list -json
  -clonedSourcePackagesDirPath /Users/m1/caches/managed/sources/8e53126f8ff60a0ba4da64cf
  -disableAutomaticPackageResolution
  -onlyUsePackageVersionsFromResolvedFile
```

Working directory: /Users/m1/builds/notebook-sync-quality-d2f85ca0/source/Packages/NotebookKit.

This corrects the option spelling in retained source-only release-gate command examples, including the earlier conditional package-lane examples. Use -clonedSourcePackagesDirPath in future commands. Historical failed receipts and controller source retain their actual earlier argv unchanged. The successful stderr warning about an empty supported-platform set was emitted during an unselected-scheme list; actual iOS package build/test support remains to be established by the separately admitted BFT/native phases.

## Late peer qualification

Root disclosed Niv's additional3GiB disk/3GiB RAM archive commitment after attempt03's controller and external closure. The original entry forecast included the earlier512MiB disk/2GiB RAM peer allowance, not that additional commitment. Original receipts remain unchanged. The separate LATE-PEER-QUALIFICATION.json SHA-256 b653f6782a8f469bc04e09b1e5456cb1f672fd1ba3b6a36611be82b24481edb0 records this limitation. No retrospective admission, native acceptance or full-build resource measurement is claimed from this metadata result.

## Durable evidence

Full byte/mode-verified GCP mirrors are under /mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/:

| Directory | Mirror SHA-256 | Original files/bytes |
| --- | --- | --- |
| ios-package-schemes-01 | f0acd6fb7b2b53477fa6f3acb83e20b3c71ff3651b960f9d1967a0b904799161 | 3 /4,859 |
| ios-package-schemes-02 | 119eceea41a0cdb5498716e43ac3af45b1dc803957967f32396d576983dc75f8 | 12 /34,516, including all5 error-xcresult files |
| ios-package-schemes-03 | f522c23a32002aa8e122d4b36477775f792aa27640f948ed2598d9948c743a05 | 8 /26,758 |

Original Mac directories remain under /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ with the same attempt names. Selected exact receipts/raw text are committed in actual-package-schemes/. The error xcresult itself remains on Mac1 and in the GCP mirror. These are mirrors and retained local artifacts, not an encrypted-archive claim.

The actual scheme identity permits preparation of the existing two callback tests. It does not execute them or close original UI4, full Live Activity, Notes import/ACK/outbox, physical S11 or TestFlight acceptance.
