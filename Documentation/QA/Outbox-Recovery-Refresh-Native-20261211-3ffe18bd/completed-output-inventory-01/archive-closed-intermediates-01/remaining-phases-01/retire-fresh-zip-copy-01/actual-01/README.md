# C846 duplicate transport ZIP: actual retirement and closure

The one authorized phase removed exactly the independently restored transport copy at
`/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd/archive-closed-intermediates-01/transfer-only-01/FreshArchiveRestore/C846-INTERMEDIATES.zip`.
The worker reported one file and zero directories removed. The source packet was commit `f8d0c3a9da3d1c321097e032d82302e0230a4bd7`; all executable bytes remained unchanged.

## Actual result

- Native entry: 2026-12-12 07:57:08.253573 UTC; outer PID 93215 / PG 93208; worker PID 93231 / PG 93230.
- Worker outcome: `EXACT_FRESH_ZIP_DUPLICATE_RETIRED`; RESULT SHA-256 `585236500c74a6c5fb981b01feee66ec2a7fa8c57f6bd2448e8c3349fb146c6e`.
- Independent physical closure: 07:57:20.744477 UTC; SHA-256 `5d412631d6300ac35dbe9b18dd8d0be391faff9d6e59d4d3b445ef1e2f914622`.
- All 35 recorded PIDs and 34 process groups were absent in both observations; all three original lock identities were free.
- Outer provider `job_21961ac4dcc7` naturally exited 0 at 07:57:20.949448 UTC, 14.55 seconds after provider start. Both GCP SSH process/group inventories were absent twice.
- The original 60-second absolute deadline was 07:58:06.478965 UTC. The original 40-second work / 20-second closure limits and .25 GiB RAM / 16 MiB NEW allocation were preserved. All operation scope is returned.

## Preservation and capacity

The original local ZIP remains at its exact original path, hash and independent inode. Both metadata sidecars remain exact. Existing encrypted PUT, fresh GET and strict 5,517-entry filesystem restoration receipts are unchanged; no network archive operation occurred.

The worker checked the complete 710-file C846 source, four pinned clean checkouts, all 7,627 retained entries outside the previously retired subtree, local Products, seven matching finished leases (including actual native2 lease `f645f32d`), and immutable archive proofs before and after removal. No protected write occurred. Every directory was retained.

The removed file had 92,603,273 logical bytes and 92,606,464 allocated bytes. The worker observed a 92,397,568-byte increase in volume free space; shared-volume change is not exclusive reclaim. The later independent physical observation measured 5,747,699,712 bytes free. This evidence makes no claim that a later phase fits.

## Receipt custody

`CUSTODY.json` records all 18 exact retained control/output files. The worker JSON was reconstructed by the original persisted operator and its hash matched the independently read native worker evidence file. The physical receipt, native admission and entry were subsequently read as complete UTF-8 files and rehashed against the physical producer's announced hashes. Raw output, source bindings and prior history were preserved; whitespace checks apply only to authored prose and custody JSON, never to immutable raw evidence.

No retry, new test, app launch, simulator action, directory removal, remote object operation or successor ran in this phase.
