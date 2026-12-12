# Sidebar rename corrected run 01: four passes, one unmet fixture precondition

Source 3e1a0eaff58ae93aa6854031015053a6a917544d executed all five selected native cases. The newer-edit regression, deferred refresh, duplicate-name rollback and ordinary rename passed. The reused-row case failed while establishing actual AppKit reuse of the original field for another FileNode; its stale-write assertion was not reached. Complete Sidebar5 acceptance is withheld.

XCTest records five cases with two failures and zero unexpected failures: the unmet reuse wait and the following required FileNode unwrap. No skipped or extra cases. The preserved baseline had observed the required real reuse and the intended stale-write failure.

Build, discovery, command logs, built executable reuse, 425 unchanged source rows and four unchanged clean dependency revisions are retained. The separate close step observed both GUI jobs absent, two empty process samples and the original lock available, returning all owned allocation without signals.

Inherited coordinator/closure nativeStatus remains NOT_RUN after the failed gate; detailed RESULT and native.log establish the five executions. Original reports were not edited.

github-job.log retains the complete retrieved transport. Original emitted files were recovered by removing timestamps and group delimiters while preserving the captured final newline. Recorded command, build-result and coordinator hashes match. GITHUB-JOBS, FAILURE-DIAGNOSIS and this README are reconciliation documents. A diagnosed fixture correction is required before the next run.
