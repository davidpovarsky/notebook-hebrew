# Actual native results and remaining route failure

## Latest native discovery update — 2026-12-11 03:40 UTC

Discovery04 recreated the existing manual175 editor normally and observed the correctly bound checkpoint field plus all 14 live native enum choices. No workflow or AppIntent was run. See [the complete result and retained failure history](DISCOVERY04-RESULT.md). The earlier Discovery03 observations below remain preserved as history.

## Native WebArchive export

The first actual execution of `Notebook QA edd324e7 WebArchive bytes v1` completed on Mac1 at 2026-12-11 02:52:09–02:52:11 UTC. Root dispatched job `job_c63a730412a2` once. The approved namespace-only runner14f09f01 recorded one native dispatch, exit0, 1.321 seconds of native execution and a3.439-second whole envelope. This follows the separately preserved native-run01 pre-dispatch timeout, which had zero dispatches.

The original11,178-byte CLI carrier and retained copy have identical SHA256 `6564718b78e6f95a56b264601188e5266a5122cf9d7706a39a019472c939313a`. Exact genuine synthetic Notes IDs/titles/folder count were unchanged before and after. Result7dc18cf8 and independent physical closure896a7bbe preserve controller/CLI/native process identities and their absence twice. No Notes, Notebook, ledger or outbox write was requested.

The unchanged strict decoder626b3bfb recovered exactly three native WebArchives, total7,677 bytes. Inspection2083c7ad has zero decoding/resource errors. Original archive bytes and every embedded resource are retained in `carrier-raw-inspection02`.

| Genuine Notes ID suffix | Native archive bytes | Original archive SHA256 |
| --- | ---: | --- |
| p43 | 1,894 | 91591cfa16b12d915eda383b9f6fef0ad52eddf3a2446544acee011699faee20 |
| p45 | 2,883 | e4090ae919bad6e37fff16a45fcdccbdff5a3b5eaa6a968adc9b308f7ffb673a |
| p46 | 2,900 | 07e2b4d203de1e3d65815a3121db993b486710f0cd9018c5b72e58c1b6c08f11 |

The p45 native WebArchive contains an81-byte PNG matching original fixture SHAe3a5bdde9625acef6e340e9c288cd4c1d51717d1b14ada32dac765e092bb0f69. The p46 native WebArchive contains a677-byte PDF matching original fixture SHA6c8295e2c6b3d9b7aa0f10ce69d022f61917ca46387a6f03f7232c09f69f87ad. `RESOURCE-BYTE-COMPARISON.json` binds both comparisons to the original fixture manifest54ac7037 and the actual native output. The historical p46 Notes scripting attachment count0 remains preserved; actual WebArchive resource preservation does not retroactively qualify that earlier API or save operation.

HTML observations include the p43 two-row/four-cell table, multiple paragraphs in a cell, bold/italic and CSS style spans, and five RTL attributes in p45. The actual Notebook converter/import and UI still require acceptance; raw bytes and parser success are not app/ACK acceptance. Root's source inspection found the frozen converter already handles CSS class rules, so no speculative CSS fix is included.

## Actual native action mismatch

Discovery03 normally launched the exact signed QA app1.5.2/2026121001, PID35305, with isolated importOnly/batchSize1/automatically=false defaults and original absence/signature/resource guards. It inspected the unchanged existing manual175 workflow (`F6041994-99B3-4FC9-BFDA-F5500C6CB23A`) in long-lived editor window4966. No workflow or AppIntent was executed.

The first Notebook checkpoint action displayed the placeholder `Action`. Opening its field and targeting the actual native menu by public AX hit-testing proved14 direct children: Variables, a separator, and12 action choices. `Read saved note sync checkpoint` and `Confirm Notebook notification` were absent. Native menu geometry and every child extent were retained. A bounded scroll left the parent list unchanged and incidentally displayed the Variables submenu; no value was chosen. Escape dismissed all menus, and the final image70f77d61 still shows the original placeholder. Native UUID/name/actionCount175 remained unchanged.

The operator wrote durable `DISCOVERY-DONE.json` e4995b34 at02:59:07 UTC,27.43 seconds before the original observation deadline. The controller closed the owned app normally at02:59:12. Result52d711ed records247.391 seconds, max sampled app/controller RSS161,857,536 bytes and growth1,257,570 bytes. Independent physical closure528dee3e confirms all recorded app/controller/open/terminate PIDs and groups absent twice, without signals. Observer exit0 means completion of observation; the native enum acceptance result is a failure.

## Route and artifact diagnosis

Exact original unsigned manual175 e02ab295 from source65ae7a34 contains11 Notebook AppIntent calls. Every outer action identifier and every AppIntentDescriptor points to the QA bundle; index43 carries the plain string `checkpointSync`. Four other native AppIntents are Apple Notes actions, not Notebook routes. No serialized enum-choice/cache key was found in the artifact.

Both exact metadata files extracted from retained signed package966f6876 declare identical14-case NotebookKit.AppleNotesSyncAction definitions: app root a6b3fcd2 and embedded framework3e0e09bb. Their wildcard availability includes checkpoint and notification. Checkpoint is supported by the frozen Mac bridge; the notification operation is iOS-only in runtime behavior, but its static enum case is still present. Platform exclusion does not explain the missing checkpoint.

The root cause remains unproven. Discovery03 observed an editor already open before the new QA app was registered; it does not establish the result of a newly constructed editor/catalog view. Discovery04 is staged with the same namespace-only controller guards. Its separately approved operator scope is normal close of only the exact owned manual editor, proof of absence, one supported `shortcuts view` reopening of the same UUID, and fresh field/menu observation. It is not run at this snapshot and requires fresh root resource/GUI admission. A new catalog draft or any workflow dispatch is not automatically authorized by that plan.

## Release boundary

Only QA tooling and evidence changed relative to frozen productf0b1de97. Successful original Append67, Sync172, Resume4, uncertain outbox17F and existing ledgers were not replayed or reset. Native Notebook import, original outbox, durable ACK and physical/release acceptance remain open.
