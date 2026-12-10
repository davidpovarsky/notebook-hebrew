# QA build 2026121001: first discovery admission refused — 10 December 2026

## Actual result

The first version02 discovery attempt **did not launch the app**. Its fresh resource guard refused before the normal-open intent or command. The original admission, runner and raw refusal remain unchanged. This record concerns only namespace qa-version02-discovery-01; any later admitted namespace requires its own outcome.

The prepared app was the existing, separately verified Team-signed QA copy at:

/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app

The runner was restricted to one normal exact-path launch and public native Actions/catalog observation. No Shortcut Run, App Intent, Sync Now, Resume, widget, manual registry/cache change, preference reset or ledger operation was authorized by this diagnostic.

| Boundary | Observed result |
| --- | --- |
| Exact bundle | com.davidpovarsky.NotebookHebrew.QA.d2f85ca0 |
| Diagnostic version | 1.5.2 / 2026121001 |
| Frozen runner SHA-256 | 3b6ec37aee6fb95fe27c9993df3a144cf242c29faa4c8ff839a70d50a82f56e7 |
| Actual job | job_17d14fc6390b, 21:34:36.598660–21:34:37.287041 UTC |
| Native launch count | **0** |
| Controller exit | 1, after 0.69 seconds |
| Actual free disk | 5,723,213,824 bytes |
| Required joined free disk | 5,823,449,600 bytes |
| Disk shortfall | 100,235,776 bytes |
| Estimated free memory | 6,700,148,981 bytes at 39% |
| Required joined free memory | 6,601,834,496 bytes |
| Pressure | 2 |
| Refusal boundary | Exact joined disk assertion before launch intent |
| Independent closure | Exact runner absent twice; public QA app list empty; normal-open files absent |

[Fresh observation](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/FRESH-ADMISSION-OBSERVATION.json), SHA-256 **3bf2207555a067cbcece578846bab3a38ce0c2ae277d2e04d2b52cf267f2d97c**, contains the actual measurements and the unchanged parent admission. The read-only observation passed the memory comparison but failed the disk comparison. This does not establish critical host pressure, app failure, or a product regression.

[Original dispatch result](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/RAW-DISPATCH-RESULT.json), SHA-256 **6cef2109fa63f1b3bb0ebbd6732b8d8550a4944e0b5b26b1043169c6c15f1403**, preserves the exact assertion and timestamps. [Original runner](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/RUNNER-03.py) and [admission](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/PHASE-ADMISSION.json) are retained byte-for-byte.

## Physical closure and continuation

At 21:35:37.789 and 21:35:38.930 UTC, independent process checks found the exact runner absent. Public AppKit application lookup returned no running QA app. Neither LAUNCH-INTENT.json nor a normal-open result existed.

[Refusal physical closure](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/REFUSAL-PHYSICAL-CLOSURE.json), SHA-256 **e5237927c40e9a5dca35650191617ad3c780d25f02f91abc205204b01e28a0f7**, establishes zero normal-open or App Intent dispatches and an unstarted resource forecast.

The already-established isolated QA preferences were not cleared or recreated. Original user data, S07 operation/ledger and original/ad-hoc/Team01 app copies remained preserved. This refusal supplies no additional native action-discovery, app-binding, WebArchive, import, ACK or replay evidence.

The six closed Mac files, 17,489 bytes, were restored into the existing GCP tree with exact bytes, hashes and modes checked. [Transfer receipt](Evidence/Notes-QA-Version02-Discovery-Refusal-20261210/NATIVE-QA02-REFUSAL-TRANSFER-10.json), SHA-256 **c660a71891eddb3a75dc67578cdf43f71048328c2e8bd2bf6434f19bf6d722bc**. This is a verified GCP mirror, not a new encrypted remote-archive claim.

Any successor must use a fresh evidence namespace and resource admission. It must preserve this refused attempt and independently establish its actual launch, native observation and physical closure.
