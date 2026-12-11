# Mac full-app soak observer 02: actual partial result

**Status: CLOSED_PARTIAL_NO_SUCCESSOR / NOT_COMPLETE.** The app completed 11 real workload bursts and 220 selected, dispatched and verified actions. It accumulated 3,428.013663 seconds of observed operation. It did not complete the required 7,200 seconds or 24 bursts. The 2h gate remains open; 8h and 24h were not run.

## Actual execution and stop

The original finite observer ran once on Mac2 from 2026-12-11 10:57:46.436864 UTC until 11:56:19.622184 UTC. Its wall duration was 3,513.193520 seconds, inside the unchanged 3,600-second bound. The provider job `job_bbb781e24f03` terminated normally with exit 0; the semantic result is explicitly partial, so provider success is not a soak PASS.

The same Notebook process, PID 40268 with start identity 1613478487391, remained under observation. The original 20-action burst performed document opening, editing, saving and exact reopen readback across four synthetic documents, real PDF opening/navigation and hide/foreground transitions. All failure, skipped and unhittable counters are zero. No write or edit was unresolved at closure.

At 11:52:46.522650 UTC the observer produced its real offer for observer 03. Root withheld successor admission because a separate Otzaria producer's future resource scope was not authentically joined before the original READY cutoff. Returned allocations from other projects were not substituted for that unknown scope. Observer 03 was never dispatched. The original runner recorded `SUCCESSOR_NOT_PRESENT_NORMAL_CLOSE` and normally terminated its own app. This is an incomplete duration caused by the coordination boundary; no app-action failure is recorded.

The app has now exited. This chain cannot resume with the same process, and its observed duration must not be carried into a new app process or a future campaign.

## Measured outcome

| Measurement | Actual result |
| --- | --- |
| Complete workload bursts | 11 of 24 required for 2h |
| Selected / dispatched / verified meaningful actions | 220 / 220 / 220 |
| Failed dispatches / verification failures / failed actions | 0 / 0 / 0 |
| Skipped / unhittable actions | 0 / 0 |
| Observed duration | 3,428.013663 seconds |
| Active action duration | 136.061261 seconds |
| Excluded observation intervals | 5 intervals, 78.526131 seconds |
| Recorded peak combined RSS | 418,398,208 bytes |
| Final runtime working allocation | 92,905,472 of 134,217,728 bytes |
| Retained campaign plus library at independent closure | 92,921,856 allocated bytes |
| Phase receipt | None; 2h / 8h / 24h incomplete |

The exact five gaps are retained in STATE.json and RESULT.json. One interval was resource or process-identity observation unavailability; the other four exceeded the original sampling interval bound. None received duration credit. No timeout, resource cap, workload, assertion or acceptance requirement was relaxed.

The original runtime allocation counts the entire campaign evidence directory plus its library. A successor would not reset that measurement. Dated samples forecast limited remaining headroom for 2h and insufficient space for the later 8h/24h campaign under the same 128 MiB cap. This was reported before any later-phase admission; no evidence was deleted, moved out to evade the cap or silently excluded. Any future budget/source proposal requires its own reviewed campaign contract.

## Source, data and physical closure

The application source is the frozen f0b1de974750e5430bdfc747a3568e60aaba4f57. All 710 source inputs and 134 app members remain exact. The observer is b04aa30d7b58f4431e79a641dee4f5e9b5b3bfb55edd6db71f4128486c69eda1 from 730f2a416a3187a73f19a9fc77501488190be53a; protocol c7325f78dc8cd7a3ba77e70e53997f4f9b0aef6735a2beb0f8e5826c127e3919 and original native helper cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381 remain unchanged. Campaign contract: 9436ab31fd9c3d3b2ca91578cc37883e5d305848128eb2bfce3df0f377de569e.

The independent closure observed all 47 actually recorded PIDs and the recorded controller group 40194 absent twice, at 11:59:02.879344 and 11:59:05.033375 UTC. The exact app executable was absent, runtime.lock was free and OWNERSHIP was PHYSICALLY_CLOSED. Historical groups and transient children that the original runner did not persist are not invented; the receipt states this coverage precisely.

The 1,043-file original golden is unchanged. Its isolated copy has exactly the four final edited bodies recorded by the run; all other files match the original hashes, with no unexpected files or shared source/destination inodes. The Mac2 Notes configuration 2780ea03 remains effectively disabled, with no sync state directory. Mac1's protected Notes ledger was not involved.

Root received the independent physical return and returned this observer's future 1 GiB RAM / 128 MiB disk / GUI allocation. Retained data is still charged on disk. The separate raw-preservation tar is 27,760,640 bytes and remains on the Mac; it was not retired or represented as freed space.

## Evidence and custody

| Artifact | SHA-256 |
| --- | --- |
| RESULT.json | 597c3db700d22d01fd5b05878387037916f0d199ec49fbd7b72812f5e6b5601e |
| PHYSICAL-CLOSURE.json | 38c49a3eadbdf03aca875ff08a238fa8a613b724f9ddb87146199afbf02b5742 |
| HANDOFF-OFFER.json | e3b6311a79e9d98841ae8919f0396e803e10931075da287b1e71821e184c85fc |
| Admitted plan | c64576526d1c56012887f5980c1c9ec2b00a18c9d90f0fc573327e7b2622d566 |
| Root execution receipt | 71a311f74b19aa90a0a514dc4cd242a67c3a5f004bf13453fdf76c391cdcac4a |
| GCP scoped preservation receipt | 5e5f6567623e719fcaa65731ad807f8999d8dac830b3efecaebc8f3c597f6db6 |
| Host full raw manifest | 37ac752de0c22f692357961443d3fcc05d9abadfc698472561bd816f129a059f |

The scoped GCP mirror contains 24 exact UTF-8 proof files, 2,784,772 bytes, with verified hashes, modes and ownership. These include the full action/resource journal, native event metadata, raw gaps, final synthetic bodies, offer and terminal/closure receipts. Git stores the scoped proof bytes and this report. The 23 PNGs remain host-private; only their inventories and hashes are recorded. Their pixels are not used to claim a human visual inspection.

Mac campaign root:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac2-soak-2h-3ffe18bd-02`

Mac full raw-preservation tar:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/soak-observer02-preservation/soak-observer02-raw.tar`

GCP proof root:

`/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ql04-next-native/soak-observer02-terminal`

The normal one-use download POST returned HTTP 403 before any archive was written on GCP. An oversized scoped receipt response was also truncated and was not treated as a valid transfer. The existing bounded receipt-read route then transferred five exact compressed chunks and verified all 24 restored text files. No access/trust setting changed, no GUI pixels were transferred, and neither failure was hidden.

Recovery200, prior four-window acceptance and the accepted component load results remain reused in their original scopes. This report does not claim a new Recovery200 pass, completion of all 54 scenarios, physical S11, a sanitizer run, a kill-during-save/pre-ACK fault test or an 8h/24h result.
