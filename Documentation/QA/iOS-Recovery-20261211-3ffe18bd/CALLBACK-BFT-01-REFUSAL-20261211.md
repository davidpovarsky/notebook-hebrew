# Callback BFT01 pre-compiler refusal — 11 December 2026

## Actual result and closure

The sole admitted invocation, Sentinel job `job_26227ef96691`, entered Mac1 at 05:43:41 UTC and ended at 05:43:47 UTC. The provider reports FAILED / exit 1 / 6.6 seconds. Controller71597 and wrapper71596 reported failure truthfully; no compiler or native test was dispatched.

The error was `Existing package paths need reconciliation` in the adapter's cache setup. Source710 and retained app Products had zero mismatches. This is a QA adapter/cache prerequisite refusal, not a failed callback assertion or a package compiler result.

| Receipt | SHA-256 |
| --- | --- |
| RESULT | `5f357d5f893ac1a7818d968e79a4df7b99d97fc56c0db205bfb62127b399553d` |
| External physical closure | `7aa199046e42b6888327af937544144633479b7fd4929ed3010c8e4377313293` |
| Exact path diagnosis | `19c117d0718f02c9547d1dc664f9e3c82453ad5e79ebeb490cb390cca9484d67` |
| Shared cache pin/owner qualification | `a4aa9ee1f86afb246b2a3fe29fc8553fd062afe1d24b355109fb2aac5c7bfac8` |
| Existing cache comparison and leases | `47962c263ff5b95a4746628da03628bf437c0ff7089ad7193c65eb877a966c56` |
| GCP mirror manifest | `cd8e3b4963a412384beffc3891f749643c400c27e8664183e5e28c467ddec286` |

External closure at 05:45:53 confirmed all three known PIDs and five process groups absent twice, 5.043755916 seconds apart, and both operation/workspace locks free. No device existed for this phase. The observer exited naturally0. Free disk was19,383,504,896 bytes; reported free RAM43% of16GiB and pressure1. Root was notified to return the future3GiB/3GiB allocation; no unentered continuation window is claimed as a hold.

Original Mac evidence remains:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-bft-01`

The byte/mode-exact GCP file mirror contains27 original files /64,024 bytes, plus the independently captured provider terminal and manifest:

`/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-callback-bft-01`

This is a retained file mirror, not an encrypted archive/restore claim. A local provider-JSON serialization error occurred only after all source files had been copied and individually read back. Missing provider/manifest metadata was then finalized without another transport or Mac run; this is recorded in the manifest.

## Reproduced reason

The actual unchanged managed plan produced:

- Job/source/derived key: `4a082d080bd6d2bcca4bf647`
- Package key: `e4c21eb7ee12213e52f381db`
- Package workspace lock: `a48226a101d7d956aff26ab7.workspace.lock`

New source and derived paths were absent. The package path already existed with manifests and exactly four repository caches. The original managed tool deliberately derives its package key from toolchain/architecture/lock input, independently of workspace/project/profile; requiring every package path to be new was therefore incorrect.

The retained matching managed lease belongs to the completed NotebookEditorSDK UIKit run40468b72adab42877bc28607. It finished05:34:42 UTC with exit0; both recorded PIDs55546/55556 were absent in the current read. This is the same finished owner whose physical handback root used for BFT01 admission.

All cache entries are uid501/gid20, with no symbolic links or external object alternates. All four pinned commits and their trees are present. SwiftMath and SwiftSoup bare HEADs are newer upstream heads; they are not the checkout pin and must not be moved. Three repositories have differing packed-object bytes versus the separate owned donor cache; logical pinned Git-tree equality, not pack-byte equality, qualifies source identity. Existing refs/packs/manifests are retained.

## Small continuation correction

The single candidate retains source/test bodies, selected methods, observed scheme, dependency pins, managed argument contract, observer, original1500/1800/180 bounds and separate native admission. Only BFT result paths advance to the new `ios-callback-bft-02` namespace.

Before reuse it requires the actual qualification receipts, exact managed package path, uid/gid and no symlinks, exactly four repositories, finished matching leases with recorded PIDs absent and free existing owner workspace locks, and exact pinned Git-tree equality to the owned donor.

It copies only the eight owned checkout/source-repository trees. Four existing shared package repositories are reused without overwrite/reclone; their byte/mode snapshots must remain unchanged during staging. It preserves the original <=67,784,704-byte copy upper bound and original donor/readback checks.

The two native callback methods remain NOT_RUN. A fresh root admission is still required for BFT02, then separately for any native execution. No test, cache repair, deletion, compiler retry or native successor was run to prepare this correction.
