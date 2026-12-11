# Manual175 first batch02: cancelled before import; actual permission prompt retained

The isolated QA1001 app and current installed175-action shortcut were invoked exactly once. The native run reached its first QA checkpoint action and waited at a normal Shortcuts permission prompt. No permission button was pressed. The original60-second native deadline was retained; the native result is FAIL, with no imported files or ACK.

## Actual scope and result

- Source: frozen app f0b1de974750e5430bdfc747a3568e60aaba4f57, QA1.5.2/2026121001, bundle com.davidpovarsky.NotebookHebrew.QA.d2f85ca0.
- Shortcut: F6041994-99B3-4FC9-BFDA-F5500C6CB23A, Notebook QA edd324e7 scoped manual v2, current175 actions, all11 Notebook actions previously inspected with both route namespaces equal to QA.
- One invocation only: job_32f4893a91f1; native04:57:59.127432 UTC to deadline04:58:59.125039 UTC. Provider exit0 reports completion of the diagnostic controller; native exit−15 is not success.
- RUN-RESULT SHA7945e7454e0a44d6201501a7765a8523d7cae122f9e1ff128234f63dbfffbe11 retains OBSERVER_OR_ENTRY_ERROR_UNCERTAIN. The final observer’s bounded global ps read timed out as the deadline approached; no native time limit was extended.
- Actual prompt: “Allow ‘Notebook QA edd324e7 scoped manual v2’ to run actions from ‘Notebook’?” Window5368, ShortcutsViewService PID49292. Its public AX buttons expose Allow / Don’t Allow as AXDescription, without AXTitle. Screenshot and full public AX observation are retained.
- The operator’s planned visible QA-suffix precondition failed. Installed English/Hebrew app names are Notebook Sync QA d2f85ca0, but the prompt displays Notebook. This assumption belongs to the helper, not the user’s authorization. No click, keyboard input or permission change occurred.

## Terminal and durable reconciliation

Owned BackgroundShortcutRunner32731 executed one QA WFLinkAction object0x79d184c500, identifier com.davidpovarsky.NotebookHebrew.QA.d2f85ca0.AppleNotesSyncIntent, at04:58:00.572298 UTC. This is the first checkpoint action43 in the independently reviewed current graph. The same action returned NSCocoaErrorDomain3072 at04:58:57.909357; cancellation and workflow completion were logged at04:58:57.910823 and04:58:57.911136. No later prepare/commit or Notes write action ran.

The app closed normally. Independent physical closure905aec3f confirms six recorded PIDs and five process groups absent twice at04:59:17.871/18.427. All84 resource samples show no owned ledger or managed destination. Independent readbackddfa98e8 confirms both roots lexically absent twice and exact unchanged configuration; it did not create or claim a sync lock. There is no durable import or ACK to accept.

The raw owned-process diagnostic log is2,147,474 bytes. Its original2MiB output-size guard failed by50,322 bytes. That failure is preserved; the existing raw file was inspected without repeating the query or changing the cap. Full raw log and RUN-RESULT remain at the owned GCP evidence directory; this commit includes their SHA-bound reconciliation and selected relevant events.

## Next authorized correction

The current graph’s11 QA routes, the exact live signed QA app PID/path/source, and the actual runtime QA action bind the permission target more strongly than a visible suffix. Root requested a narrow independent identity review, then one separately admitted03 attempt using the same workflow/app/source and120/80/40/60 timing limits, with one normal Allow only after actual prompt/image qualification. No new native invocation is authorized by this report.

Original01/02 failures remain intact. ShippingSync172, Resume4, successfulAppend67, production outbox17F90528, source Notes, all existing ledgers and user data remain untouched. There is no automatic next batch, reset, replay or permission-settings change.
