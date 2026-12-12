# Sidebar rename: focused native acceptance completed

## Release candidate validation accepted

PRO-02's exact release candidate 6cb65d7d70bb8aeca235afa1932c117d862cbc3c, based on fae81f7f7a22e3ffdeb2509c756f5f39cb9fbb5f, passed the same five original Sidebar cases: 5 PASS, 0 FAIL, 0 SKIP, no missing or extra cases. Each case ran once. This is the integration check of the delivered Sidebar component; these repeated cases do not add new distinct coverage.

- CI commit: 5a9d599edbacbfa8d7d5b7c050e45d9d035a8b3d.
- Actual GitHub run: https://github.com/davidpovarsky/notebook-hebrew/actions/runs/49000389041 ; job 150715462400.
- All 395 real source files and the four original dependency revisions remained unchanged. The corrected original fixture is 8907fb3354d349ca62964abc0a5af4ec1c49aaa5785aec0af14219064f408693.
- Build 514.307686792 seconds, discovery 6.526243875 seconds, native execution 9.679409042 seconds; all exited zero.
- Original RESULT: 4217d1e06981f0dfbb17acfee7a2aee45a22afc13d9e4cec539f0632ef72473b.
- Independent physical closure: 97d6c33ade7259e41fad28522eba7b21c4e560fea175040b04e96dc80fba8618. Two absent process/private-group samples, owned GUI jobs absent and the normal owned lock available; no signals were sent. The provider job also reached successful terminal completion. Allocation returned to zero.
- The complete byte-verified original output and raw job log are in actual-release-run-49000389041; INDEX 981a4b46d525a8a3964b6ce139dcb41a8d2c1dbeccf517b472ae7c3334d79570. Immutable candidate, manifest, original-control comparison and dispatch bindings are in release-candidate-6cb-01.

All earlier failures and original-source comparator evidence remain below and in their original folders. PRO-02 owns product merging and release. This five-case result does not accept MiniApps, whole-app behavior, iPad interaction or a release build.


The corrected five-case macOS AppKit gate is accepted at source1dee80c236b70b531312575b044e8f1aced80a92. The revised fixture reproduces the original recycled-row defect, while the corrected source passes all five exact cases. These runs are distinct comparisons; their overlapping case counts must not be added into a product-wide total.

## Production delivery

- Production fix: 3e1a0eaff58ae93aa6854031015053a6a917544d, directly based on3cf412b029096683e97e4bf7f0fb6e935770941d. It changes SidebarController.swift, the focused FileChangeTests and one changelog entry.
- Fixture correction: 1dee80c236b70b531312575b044e8f1aced80a92, directly based on3e1. It changes only the recycled-row test's actual AppKit eligibility/visibility preparation.
- The original source comparator06dd2b19f01dbbde2274e5c76685d06a9e796360 carries that same fixture8907fb33 against unchanged production9faf5f33. Among all425 source rows, only SidebarController.swift differs from the corrected run (df48b145).
- Final product integration and release remain owned by PRO-02. This acceptance concerns the five selected macOS Sidebar cases; it does not accept iPad UI, all inherited source, MiniApps, shared writing, or a release build.

## Actual executions

| Run | Exact source | Actual outcome and meaning |
| --- | --- | --- |
|48991719000|2ee95d597d4b11753afaaf0139b87620a21b7fd8|Original first fixture: 1 pass/2 failures. Both newer-edit and genuinely recycled-row stale writes reproduced.|
|48992890688|3e1a0eaff58ae93aa6854031015053a6a917544d|Corrected first fixture: 4 passes/1 failure. Recycled-row eligibility was not established; the original production assertion was not reached. This failure remains preserved.|
|48995673694|06dd2b19f01dbbde2274e5c76685d06a9e796360|Revised-fixture baseline: the exact recycled-row case reached its genuine witness, then failed only assertion312 because Draft replaced Entry14. Zero unexpected failures, skips or extras.|
|48995677141|1dee80c236b70b531312575b044e8f1aced80a92|Corrected revised fixture: all5 exact cases passed once, with zero failures, skips or extras.|

The revised preparation displays the existing window, ends actual editing, clears selection, observes real field detachment and performs one fixed viewport turnover. Both waits share the original patience deadline. It does not manufacture a field, promise AppKit cache order, extend the timeout, skip missing reuse or change the original stale-write/file-content assertions.

## Evidence and physical return

Both final runs retain425 unchanged source rows, the same4 clean original dependency revisions and authenticated executable/build reuse. Baseline FULL253ba730 and corrected FULL3c73353a record both GUI jobs absent, two empty process samples, the original lock available, no cleanup signals and next allocation0.

The per-run directories contain complete original transports, emitted command/result/closure files, exact GitHub job statuses and indexed reconciliation documents. Original reports remain untouched, including the coarse NOT_RUN field after failed coordinator gates. Detailed child results establish actual executions. The first corrected run's later independent review and the final paired acceptance are included in Reviews. No further run is required for this focused accepted scope.
