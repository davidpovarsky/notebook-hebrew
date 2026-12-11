# Native Apple Notes recovery evidence — 11 December 2026

This delivery is based on frozen application source `f0b1de974750e5430bdfc747a3568e60aaba4f57`. It contains diagnostic tooling and evidence only. It does not qualify rich export, Notebook import, a durable ACK, the original outbox, or TestFlight acceptance.

## Delivery and ownership

The original isolated carrier commit is `122842942cac31da01f5224487c18a56d7a33b0a`, whose parent is historical Apple work `39c4b94e6c20a32bde034c50f67d21db0f55f89f`. That historical branch must not be merged wholesale into the frozen product. The delivery branch cherry-picks only the 13 carrier QA files onto the exact frozen source, then adds this evidence. All non-QA files remain identical to the frozen source. Root retains release and native resource admission ownership; `/root/apple_notes_sync` owns this evidence lane.

The source manifest records every copied file's SHA256, byte count, and original GCP path. Existing results, signed shortcuts, native gate, runtime limits and failure receipts were copied without alteration.

## Observed outcomes

| Phase | Actual outcome | Evidence |
| --- | --- | --- |
| Save61 attempt03 | One native execution, exit1 after150.939s, zero output files. Native WFSaveFileAction failed with a WFFileRepresentation assertion; the private URL and deeper cause are not established. | `save61-attempt03/RUN-RESULT.json` SHA66472f228e46b7531bc3f4b5ffaaf4658da43d58feacdfc211189cd4b1f66a11; physical493021d7 and native-childb9384712 |
| Carrier preparation | New67-action diagnostic, independent from successful Append67. Same first41 scope actions and native WebArchive conversion; Base64 transports original bytes with fixed genuine IDs of the three independently checked synthetic fixtures. No Save picker, Notes mutation, Notebook call, or outbox action. | Original carrier commit1228429; signedc1c580f4; actual native field gate75530201; compiler174bd/a30caee |
| Carrier native-run01 entry | Pre-dispatch metadata observer timed out at8s. The durable intent and CLI output never existed; native dispatch count0. Provider job9cfe7d18f134 finished02:28:49Z. | `carrier-native-run01/ENTRY-FAILURE.json` SHA29e1592d; independent closure33e9e2dc at02:34:22/23Z |
| Standing Notes observation | Existing Notes PID80400 answered public AX window queries in0.30s. No body reads or GUI input. AXSheets was unsupported, so sheet absence is not inferred. | `carrier-native-run01/NOTES-PUBLIC-AX-OBSERVATION.json` SHAf78df514 |
| Separate scope probe01 | Identical folder/name/IDs/title reads completed in2.028s within the unchanged8s limit. The exact synthetic folder contains p43/p45/p46 and the expected titles. Helper28495 absent twice; no signals, writes, or native dispatch. Prior timeout cause remains unknown. | `carrier-scope-probe01/RESULT.json` SHAa08fc9a6 |
| Carrier native-run02 | Staged, not run as of this delivery. Only EVIDENCE and PHASE namespace strings differ from approved runner38f107; inverse substitution restores the original bytes exactly. Same60s native /110s whole envelope,8MiB/.25GiB limits and fresh root admission. | `carrier-run02-preparation/MANIFEST.json`; new runner14f09f01 |
| Discovery03 | Staged, not run as of this delivery. Exactly two namespace changes from originalc41969d; signed QA app1001, all source/signature/configuration/absence/resource/normal-close guards retained.300s phase. | `discovery03-preparation/PLAN.json` SHAff69052d; runner4c49beb4 |

The local iCloud signing failure is preserved separately from the subsequent exact-file signing route. Preparation evidence includes real native field screenshots; reused original scope evidence is explicitly identified. Static14-case AppEnum metadata and an earlier view with12 visible rows are not a completed catalog acceptance.

## Invariants and remaining gates

- Successful original Append67 SHA4d4f148ed0ea6b7c96d6f4f94b21e2d3cb936cb436e7a8e11f647d0c39d95f3e was not replayed. Original Sync172, Resume4, uncertain outbox17F and all existing ledgers remain untouched.
- The three synthetic originalSourceIDs are genuine Notes IDs checked before native dispatch; fixed diagnostic IDs are not a production ID derivation mechanism.
- Fixture p46 previously had zero actual attachments. Its title does not prove PDF attachment acceptance.
- The original WebArchive bytes and their embedded assets must be retained and inspected after an actual successful carrier execution. The strict decoder remains unchanged at626b3bfb.
- Native-run02 requires a fresh explicit resource admission and one execution. No automatic retry is active. Discovery03 is a separate resource/GUI window and cannot establish import or ACK merely by displaying a catalog.
- Physical device, live sync, UI, rich-fidelity, original-outbox and release gates remain open.

All execution times in receipts are UTC. Asana S12 comment1221400360027110 was created at02:37:44Z (04:37:44 Israel); its04:40 header was an inaccurate rounded label. The underlying event times are unchanged.

## Subsequent actual native evidence

The preserved preparation snapshot above is followed by [actual native results](ACTUAL-NATIVE-RESULTS.md): one real WebArchive export with exact PNG/PDF resource preservation, and the actual native checkpoint-menu mismatch. Earlier failed entry and all immutable artifacts remain unchanged.
