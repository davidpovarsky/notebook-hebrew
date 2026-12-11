# Manual175 first batch03: checkpoint completed, prepare cancelled, no ACK

The exact QA1001 app and current installed175-action workflow ran once under the original60-second native /120-second whole envelope. One normal Shortcuts permission was granted after review of the actual current window, full public AX text, image and signed QA identity. The QA checkpoint action then returned without error. The next QA prepare action waited and was cancelled at the original deadline, before any owned synchronization state appeared.

The native result remains FAIL (exit−15), with original reason OBSERVER_OR_ENTRY_ERROR_UNCERTAIN. Provider exit0 denotes controller completion. No import or ACK is accepted.

## Actual evidence

- job_7e8dcfdd3041; controller39169, QA app39195, CLI39200/39202, owned BackgroundShortcutRunner39203.
- Native entry05:18:05.330295 UTC; original native deadline05:19:05.328269 UTC.
- Actual first permission image791e3676 and observationd1b682e3 qualified the exact F604 workflow and QA target. AXDescription Allow was pressed once, result0eac991c reports AX success0.
- QA checkpoint object0x75ad82c500 finished error:false at05:18:33.749045 UTC. The intermediate output remains private in the native log; successful action completion is not an ACK.
- Next QA prepare object0x75ad82c780 began05:18:33.798234 and was cancelled05:19:04.179911. Workflow cancellation/completion followed at05:19:04.182721/.183543.
- RUN-RESULT ebccb0e2; independent physical d9b6b727 proves five recorded PIDs and four groups absent twice. Durable absence c5ff3d92 proves both owned roots absent and configuration unchanged; no lock was created.
- All84 samples show no ledger or managed destination. The narrowed native lifecycle log is635,892 bytes, within its original2MiB diagnostic limit.

## Corrections and limits

The after-response CG record retained Privacy window5391 with changed geometry402×99, instead of410×99. The old helper compared entire window dictionaries, so its false sameDialogWindowStillPresent value did not mean the window number disappeared. The after image captured the editor; the second prompt text was not captured. Both facts are preserved, with no invented text or later input.

Root reported that PRO01 native59 COMMIT05:17:18 arrived in its inbox only at05:20. The sealed03 resource forecast omitted that2GiBRAM/3GiBNEW-disk scope. Observed normal pressure does not retroactively make the reservation fully joined.

The normal per-workflow permission may persist. No permission reset occurred. The separately prepared04 uses the same native workflow/app/source and original limits, observes each actual Privacy prompt immediately, and handles only qualified ordinary permissions within the same single native invocation. It never clicks an unchanged or stale prompt. Unknown text is captured for actual image/semantic review; there is no generic Allow-all, Always Allow, TCC/auth/settings change or automatic next batch.

The full original failures and all source/closure evidence remain retained. ShippingSync172, Resume4, successfulAppend67 and production outbox17F90528 remain outside this invocation.
