# Discovery04: native checkpoint binding recovered

The existing synthetic manual shortcut now displays the checkpoint action correctly and its live native menu exposes all 14 declared Notebook enum cases. This was observed with the exact signed QA application 1.5.2 / 2026121001, built from frozen product source `f0b1de974750e5430bdfc747a3568e60aaba4f57`, without a product, metadata, registry, cache, permission, or shortcut-parameter change.

This is native discovery and field-binding evidence. No shortcut workflow, AppIntent, Notes write, Notebook import, ledger write, or outbox action was executed in Discovery04. Actual import, durable ACK, and original outbox acceptance remain open.

## Actual lifecycle

Root admitted the original 270-second observation plus 30-second normal closure at 2026-12-11 03:35:36 UTC. The sole background job was `job_cf07d4d371c0`. It launched the exact isolated QA application once: app PID 62979, controller PID 62957, controller group 62954. The observation deadline remained 03:40:23.202567 UTC.

The original manual shortcut was verified by native ID, exact name and 175 actions:

- ID: `F6041994-99B3-4FC9-BFDA-F5500C6CB23A`
- Name: `Notebook QA edd324e7 scoped manual v2`
- Unsigned original SHA256: `e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410`
- Signed original SHA256: `af39dc9862bd8d23f14a705233934890a05c5e5370a1437f9f21e37e61ca97e3`

The exact old editor window 4966 was closed through its public AX close button. Its absence was confirmed independently in the native AX window list and visible Core Graphics window list. Shortcuts itself and all other editors remained untouched.

The first requested `shortcuts view` invocation used the UUID and returned exit 1, “The requested shortcut was not found.” The actual command help states that `view` accepts a shortcut **name**. The failure, CLI help, exact native UUID/name/action-count recheck and root's narrow correction were retained. One corrected invocation used the exact name after a unique-name check resolved the same UUID and 175 actions. There was no further view retry.

The immediate observation after the successful name invocation was too early to see its asynchronously created window. That observer assertion is retained. A subsequent read, without another invocation, observed new editor window 5320 and proved old window 4966 absent.

## Native result

The fresh editor's checkpoint field displayed **Read saved note sync checkpoint**, replacing the prior unresolved **Action** label from Discovery03. One menu-opening click exposed the full native menu. The first observer expected one popup, but an automatically hovered Variables submenu was also visible; its failure is retained. The next read bound the parent menu by the original click point and used public AX hit-testing, without another click or a value selection.

All 14 action choices appeared, in metadata order:

1. Import exported notes
2. Import configured folder
3. Import completed manifest
4. Get changes for Apple Notes
5. Confirm completed changes
6. Prepare next note batch
7. Save note batch
8. Continue after saved checkpoint
9. Read saved note sync checkpoint
10. Get note sync progress
11. Pause note sync
12. Resume note sync
13. Update note sync progress
14. Confirm Notebook notification

The full AX parent menu had **18 children**, consisting of those 14 actions, Variables, two separators and Clear. This count is not confused with the enum-case count. Each child's native title, role and geometry was retained. One Escape dismissed both menus. A fresh final image showed the checkpoint field unchanged, and a final native identity read still reported the same UUID, name and 175 actions.

The result is consistent with the earlier discrepancy belonging to the long-lived editor's presentation/registration state. It does not establish a defect in product enum definitions or workflow serialization. No product fix is justified by the prior 12-choice observation alone.

The presence of the notification case in the menu does not mean that operation is supported on Mac. The frozen Mac bridge deliberately rejects `finishNotification`; iOS owns that operation.

## Durable evidence

| Evidence | SHA256 |
| --- | --- |
| Root admission | `7a62a0ccb42018211138eef00089bf6fe09af581068773e0201f10f1ab3e2075` |
| Unchanged namespace-only controller | `ed8371839c028bb6a28d3fa7bfab43cef195d5c04c42195ad255e09fdb570e9c` |
| Native CLI qualification | `4bd1f8ae96454b97c7fa59674d4c52396490118ce8c3f69eb7d8ec5dec41f263` |
| New editor observed | `f6587c8ef494226e1efa922ea2389b1f7cf0334bbbd05154f29cafd740372880` |
| Correct checkpoint-field image | `7f4d97f2934d3e454dc06051487da9575bb3223fe15d0c64869269c89a283987` |
| All native menu children | `f20c8346fc1fa2d8b393f9c89118e59411594bd158744ca5860521f873f6523a` |
| Final unchanged-field image | `ab1697a331924d9c2fc2dea77301b5e8bc6953664d9b38fdad96b05135eb3f5b` |
| Durable DISCOVERY-DONE | `3cd2a7d294993c03dd1ccc2b7c02254add980f6c007961643e77d335cf551270` |
| Controller phase result | `ce874c351f3918752aa6bee0c4b63b0a557e9b73b6c442b19340260ce273449d` |
| Independent physical closure | `0f27fc790d61e7cc5568ec1a3e1591ef97888e90fea74caae325021b1129f5a6` |
| Verified evidence mirror | `42bd8a04787660c43a7c92beacbcb63e037586ac58a4e049f9a1a70973b2c5c6` |

`DISCOVERY-DONE.json` was durable at 03:39:56 UTC, with 27 seconds remaining. The controller normally terminated the owned app at 03:40:00 UTC, before the original deadline. Provider exit was 0 after 247.73 seconds. The maximum sampled app/controller RSS was 161,366,016 bytes; observed owned state growth was 1,071,042 bytes.

An external observer proved recorded PIDs 62957, 62976, 62979, 63259 and 64464 and groups 62954, 62976, 63259 and 64464 absent twice at 03:41:05/06 UTC. No signals or GUI inputs were used for this verification. The fresh synthetic ledger and QA managed Imported Notes root were still absent. The foreground/resource scope was handed back; no successor execution was started.

All 33 original phase files, totaling 1,061,387 bytes, were copied from Mac1 and verified byte for byte. Provider output, all executed operator sources and the additional menu-observer failure are retained with the mirror. The parameter-vocabulary audit from the earlier source-only analysis is also preserved in this delivery.

## Next authorized preparation

The next phase is source-only preparation for real AppIntent → Notebook durable storage → ACK. The existing manual175 graph, source-derived destination and ledger paths, immutable checkpoint/ACK rules, and absence of the failed Save File/ZIP diagnostic routes must be reviewed before execution. The successful raw WebArchive carrier and this recovered menu are supporting evidence, not substitutes for that actual app acceptance.

Original Sync172, Resume4, successful Append67 and uncertain outbox 17F90528 remain untouched. No pending/unknown write is reset or replayed.
