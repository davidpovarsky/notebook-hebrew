# Sidebar rename: focused native acceptance completed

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
