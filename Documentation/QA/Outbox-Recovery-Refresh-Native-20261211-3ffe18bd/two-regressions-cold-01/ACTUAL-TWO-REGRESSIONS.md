# Actual c846 Mac NotebookKit regression acceptance

**PASS: exactly2 passed,0 failed,0 skipped.** The original Mac NotebookKit route ran once against the isolated c846 source snapshot on2026-12-12 UTC. Draft PR11 remains unmerged; frozen57 / signed1102 and all live Notes data remain unchanged.

## What actually ran

The original416bb runner, rebound by94ae4d, invoked the original SwiftPM resolve120s and test650s commands with jobs2, the original800s operation bound and860s whole/60s external closure. Xcode27.0 / build27A266a and normalUID501/Aqua were actual prerequisites. The cold scratch was absent at entry; no historical warm-cache acceptance was borrowed.

- AppleNotesSyncCheckpointBridgeTests.testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry — PASS,0.054s. This uses an isolated fixture and a real held sync.lock to exercise unknown failure, explicit retry, captured recovery visibility and unchanged state/session/note bytes.
- AppleNotesSyncCheckpointBridgeTests.testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions — PASS,0.013s. This exercises stale destination/revision, same-selection overlapping requests and cancellation; only the current request may publish its state.

The native command's parser required exactly these two names and no failed or skipped case. The tests themselves completed in0.067s; cold compilation accounted for most of the203.000496-second native phase. Resolve completed in6.477251s. Provider job_37458e0f055f exited naturally0 at00:43:55.001193 UTC after216.67s.

## Source and dependency custody

Actual source completion689e6335/FULLbfb8bc09 and managed-pland419dd65 bind the independent710-file c846 snapshot to derived65b99a3474ec5f2c7087f26a, packagee4c21eb7ee12213e52f381db and workspace42c74909af83b91c360bedc2. Source byte/mode mismatches were empty before/after. All four original resolved revisions and tracked/untracked checkout content were verified exact and clean before/after native execution.

The earlier source-stage failure6f42ce91 was the out-of-workspace metadata-plan argument, before any resolver/test. It and FULL7f6cc660 remain retained. The subsequent metadata completion copied0 source files; neither that failure nor this native run was overwritten or repeated.

## Bounds and actual handback

Entry00:40:18.431999 UTC had8,143,200,256B free against7,012,876,288B required, RAM49% and pressure1. The authentic UIKit75107 scope was joined. The allocation was an explicit cold2GiB NEW /1.5GiB RAM forecast, not measured warm use or a kernel hard cap.

Peak observed native-group RSS was684,081,152B. Maximum sampled working growth was909,742,080B. Both original commands exited0 with no resource or timeout stop. These are actual sampled observations, not assertions of an absolute system-wide peak.

Original external physical closureca1ac9fd at00:45:59.265554 UTC observed all9 recorded test/control PIDs and8 groups absent twice, and all3 operation/workspace/package locks free. Supplemente91b9d7a at00:46:04.686023 observed the3 short metadata-reader PIDs/groups absent twice and no current unique source/scratch process references. The physical provider exited naturally0, no signals were sent, and closure was within the original00:54:38.431999 deadline. All1.5GiB RAM and2GiB futureNEW ownership returned. Artifacts remain retained.

## Evidence and limits

Raw files are in actual/native. RESULTf1f7b77b and native.log6fb81d95 establish the two-test outcome; PHYSICAL-CLOSUREca1ac9fd and EXTERNAL-METADATA-SUPPLEMENTe91b9d7a establish handback. CUSTODY.json retains every original byte count/hash, the natural provider terminal, and the executed physical observer source.

This confirms native compilation and the two focused state/visibility regressions. It does not establish that the actual04b missing control was caused by snapshot failure, does not validate the changed app's Settings UI on a device, and does not recover/requeue/ACK the live claimed outgoing item. The existing in-app confirmation and a separately coordinated finite native app phase remain required for any real recovery operation. No other regression, full-app, iPad, lock-screen or long-soak acceptance is inferred.
