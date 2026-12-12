# Sidebar rename: actual baseline and first corrected execution

Complete Sidebar5 acceptance remains withheld. These are two distinct original native executions; their case counts must not be added into a product acceptance total.

| Run | Source | Observed result |
| --- | --- | --- |
| Baseline 48991719000 | 2ee95d597d4b11753afaaf0139b87620a21b7fd8 | 1 pass, 2 failures, no skips or extra cases. The original Sidebar overwrote both a newer edit and a genuinely reused row. |
| Corrected 48992890688 | 3e1a0eaff58ae93aa6854031015053a6a917544d | 4 passes, 1 failure, no skips or extra cases. The reused-row fixture did not establish real field reuse, so its production assertion was not reached. |

Both executions retained all 425 original source rows and four clean exact dependency revisions and fully returned their owned process, GUI and lock scopes. No original native failures were masked. The inherited coordinator's coarse NOT_RUN field after a failed gate is preserved; the original detailed caseResults and native.log establish actual execution.

The same fixture167722f1 ran in both jobs. The baseline demonstrated sensitivity of the newer-edit and reused-row assertions. The corrected execution passed newer-edit, deferred-refresh, duplicate-name and ordinary-rename cases. A causal repair to the real AppKit reuse preparation is required before the corrected gate can qualify. Production protection must not be weakened and the actual same-field/different-FileNode precondition must remain.

The per-run directories contain complete raw transports, original emitted files, command/build/closure hash checks, exact GitHub job statuses and indexed reconciliation documents. Reviews and source/selector/controller bindings are included separately. This commit carries evidence only; PRO-02 owns product integration and release.
