# Actual native PDF import and durable ACK; final CLI output not delivered

## Result

On 2026-12-11, one invocation of the current native 175-action QA shortcut imported the synthetic PDF note through the actual signed Notebook QA application. The original commit action persisted the Markdown, the original WebArchive, the PDF attachment, the source mapping, and the receipt. The original continuation action also returned successfully.

The shortcut's final result-delivery privacy prompt was still unanswered when the unchanged 60-second native deadline expired. The native CLI was canceled, and its output file is absent. Preserve the run as `TIMEOUT_UNCERTAIN` / exit `-15`; this delivery failure is not reclassified as a complete round-trip PASS. The physically closed workflow and locked state resolve the write outcome: one durable commit exists and must not be replayed as an uncommitted note.

This is actual application and AppIntent evidence, not a parser test. It proves one local durable import and stored ACK, not all three notes, a complete CLI result, the shipping shortcut, remote replication, a physical-device acceptance, or the full sync matrix.

## Identity and preceding fence

- Frozen application source: `f0b1de974750e5430bdfc747a3568e60aaba4f57`.
- Signed QA bundle: `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`, version 1.5.2 / 2026121001, retained 134-member identity.
- Native workflow: `F6041994-99B3-4FC9-BFDA-F5500C6CB23A`, `Notebook QA edd324e7 scoped manual v2`; current graph SHA `3e38b2ec3103bb6604708d63b6a3f629adf3986d640fa7333e91c6ef5e4de044`.
- Original unsigned/signed/Cherri artifacts and all three local runner inputs were verified before invocation. The existing importOnly, batch-size-one configuration and exact three synthetic-source filter remained in force.
- The preceding original v3 recovery control ran once at 09:46:12 UTC and successfully changed only the original session fence from epoch 5/exporting/claim769 to epoch 6/waitingNext/no claim, retaining batch 3 and empty receipts/committed state. Result `6dc2b28079bf3f43cc7b18b5527d3e5ad8e2706403fecf3e86cd6fd90dfc2724`, physical closure `03b43ce9dffac7e5098f6437bc82560a4a3ee5f7c27e66045b56baa1e6202de3`, locked reconciliation `fdefcd97655a62610592dbd53c9c56962ed800caebae50d5f524bda1f49447a8`.
- The batch's exact before-state was `571a15eca29ec0681676388e2ce4e679b47ee44e7f37f022734ad2101f337ff4`. That recovery is complete and must not run again.

## Actual execution

Root coordination `4ac404603cff421eb0c8f8c168d6cd4d` admitted one run after catalogue physical handback. Admission SHA `d4b5e0a0cce6082a049fde17f896d00fca284c343fd240ec656b31178c454bfa` recorded normal pressure, 49% available RAM, and 9,930,571,776 free disk bytes. The original 128 MiB new-disk / 1 GiB RSS limit and 60 native / 80 active / 40 closure / 120 whole-second limits remained unchanged.

The run entered at 09:52:36.884740 UTC, native deadline 09:53:36.881804, whole deadline 09:54:35.482689. Controller job `job_328f9d3fc61e` used PID 40626 / group 40625; the CLI group was 40659, and the owned QA app was PID 40654. RUN-PROCESS SHA `f134519f47c8ce05589d57c9fee5015235a800a993690fa3c9830e8593064239`.

Seven observed ordinary permissions were handled by the accepted v4 driver. Prompt 08 showed the same three synthetic Notes plus the incoming checkpoint, current prepare envelope and returned commit ACK. Its actual screenshot and full AX text were reviewed; one standard Allow Once was performed in the same run. Prompt 09 then asked to output the single ACK text to the owned CLI result. That image and text were also reviewed, but the final helper reached its original entry guard only at 09:53:52, after the deadline; it refused before any input. No late click, Always Allow, TCC change, workflow rerun, or automatic next batch occurred.

The native lifecycle log proves these eight QA AppIntent calls completed without an action error: checkpoint43, prepare51, pendingChanges60, heartbeat144, heartbeat165, heartbeat168, commit169 and continue171. Commit169 returned at 09:52:48.312531 UTC; continue171 at 09:53:09.715632; final getvariable174 at 09:53:09.721527. The workflow logged finished-with-output at 09:53:09.721883. Its final CLI privacy handoff remained pending until completion/cancellation at 09:53:36.931485.

RUN-RESULT SHA `e6602d5f91501426f679f76df8192f54a8e136422674e07be5c897afe2da679a` retains dispatchCount 1, exitCode -15, and TIMEOUT_UNCERTAIN. The native controller closed its owned QA app normally. Independent physical closure `e073b0f758ef34c89c7b6c0244c83ae0a96516c3a380ab43810529a65907cf3f` proves 64 recorded PIDs and 63 process groups absent twice, plus the late refused helper's exact process marker absent; no external signals were sent.

## Locked durable result

Existing sync.lock was opened read-only with O_NOFOLLOW and a nonblocking exclusive lock. Two consecutive session, ledger and destination inventories matched. Reconciliation SHA `403ce56bd308acb3f3d1cd1ff5d5c86d49c7b59aca8d24e741a39debd59c2157`; content readback SHA `488a20db8fcc821a9ddcdbe18cfccd1e84f68188ee1f724cb8c30d1713327f98`.

- Session `6D04AF39-6A25-4729-A2F5-E22210403E3D`: epoch 7, batch 4, waitingNext, no claim, one committed source and exactly one receipt. Current session SHA `5d8507c8f9673bb1896cacddb0e11bac2e8fc010978227fa7d9241dc4e9d2949`.
- Batch/receipt `4271B593-FE94-446A-9F10-0C3A02F7FBEC`: created 1, updated/renamed/conflicts 0, replayed false, checkpoint cursor 1.
- Session receipt, lastReceiptID, checkpoint receiptID, state.completedRuns, and state.completedReceipts all bind that same batch. Content hash `8cbf84bc9bdd3ff0c0ff40e76e02bedd00f5befcd4eb1dd4f94f9976293066fd`.
- Exact source identity is `legacy:2a90802aa38dcc27bb50ed8d6ca584aa60795ec7c9568d1f088ccfa5f4870724`, computed by the original contract from createdAt + NUL + folder + NUL + title. This is metadata-derived legacy identity, not an Apple native UUID. Reserved basename is `nsync-dbb4e1bc4f78c829797ae0f77a3ab7a49fde00657d48f17fc363544e2f3f69d7`.
- State SHA `cbd2f82526a27090aedba945c361db945c0d6bb75fe22718736b54cdd48084f3` has one matching entry and empty outbox. No pending.json or entry-window.json exists.
- The only configuration difference is normal configuration.lastSync advancing to 818675568.301109. Source, destination, importOnly and batch size are unchanged.

The actual returned ACK shown in prompt08 equals the stored envelope after the original, documented Date serialization difference: persisted dates use reference seconds since 2001, while AppIntent JSON uses UTC ISO8601 seconds. The final output preview in prompt09 equals that same returned ACK. Both raw forms remain retained. Classification SHA `f3ca2c42841848f4ec37970d0cb32068694892f30d2feba950ed1737f2c5e8ef` records this equality and explicitly leaves CLI transport acceptance false.

## Actual file fidelity

| Stored item | Bytes | SHA256 |
|---|---:|---|
| Synthetic PDF note Markdown | 1,343 | 4a0714f7da14494d3dcce5ac8d4f8560648d59e61a84fb384837291af4626efa |
| Original PDF attachment | 677 | 6c8295e2c6b3d9b7aa0f10ce69d022f61917ca46387a6f03f7232c09f69f87ad |
| Preserved source WebArchive | 2,900 | a524cbae9f6d8d00a3344f3c0534648afab7e1b4e262910f25772f4c2a3d8787 |

The Markdown hash equals state.importedHash. The attachment bytes exactly match the original fixture and the native WebArchive subresource. Four PDF references appear in both the actual exported HTML and converted Markdown; the repeated references therefore are not evidence of a converter-created duplication. The whole WebArchive differs from the earlier diagnostic export and is retained as its own actual input, without claiming byte equality across separately generated archives.

## Retained evidence and next boundary

- `actual-recovery-v3-run04/`: 30 original Mac files, 103,245 bytes; mirror manifest `d2349e82d201c8b5caf3c13663f4339f0198667345648a516964d6ce169cb228`.
- `actual-recoveredbatch05/`: 81 original Mac files, 1,813,509 bytes, plus GCP classification/custody; mirror manifest `6f4e526aeb45e5dc69c89d045c0f7903ccd35b8a1f3cdaa1638797a1beeb0c2e`.
- `recoveredbatch05-preparation/`: exact reviewed runner, driver, plan, namespace/fence inverse check, all three original input artifacts, and complete staged-input proof.

No further workflow is authorized by this evidence commit. The committed cursor-one state must be preserved. Future receipt retrieval or the next bounded batch must follow the original SDK contract and fresh root admission; another epoch recovery or replay of the PDF is not needed merely because the CLI result handoff timed out. The newly observed commit-sharing and final-output grammar can be handled in a narrowly updated consent predicate for an explicitly admitted later phase, preserving all source, current-state, identity, per-window and deadline checks.

Protected Sync172, Resume4, Append67, production outbox17F and user content remain untouched. This commit changes Documentation/QA only.
