# Native Shortcuts acceptance boundaries — 10 December 2026

This snapshot records completed native observations through 18:26:30 UTC. **One metadata-only inventory passed. The full QA producer and Create/Append probe have not run.** Their native field and target checks found concrete blockers before any Notebook import or Notes mutation. Shipping Sync172 and Resume4 remain unchanged.

The machine-readable [receipt](Notebook-Shortcuts-Native-Boundaries-20261210-Receipt.json) binds all source, artifact, native identity, output and evidence hashes. This documentation commit can be integrated without merging the experimental QA tool branch.

## Observed results

| Native surface | Evidence-backed result | Accepted scope |
| --- | --- | --- |
| Mac1 inventory v2, 42 actions | One run passed at 17:48:49 UTC: count 3, distinct titles 3, exact folder true | Metadata scope only |
| Mac1 scoped manual v2, 175 actions | Installed; checkpoint action displays an unresolved Action placeholder; imported action identifier differs from the compiled target | No execution, import or ACK accepted |
| Mac1 Create/Append v3, 69 actions | Installed; native Create Contents is an empty placeholder and Ask Each Time folder is unqualified | No execution or Notes write accepted |
| Mac2 original Sync172 signed file | One native Add Shortcut press created the canonical entry; two subsequent native reads reported action count 0 | Import remains unqualified at the checkpoint |
| Mac2 Resume4 and iCloud sharing | Resume file staged; neither Resume import nor native sharing proceeded after the Sync integrity gate remained open | No iCloud URL or account-state conclusion |

The existing Mac1 shipping installation and public catalog checks remain recorded in [Notebook-Shortcuts-Installation-20261210.md](Notebook-Shortcuts-Installation-20261210.md). Installation does not establish execution of the original iOS-only notification actions on macOS. The catalog still has genuine signed-download fallbacks and no invented iCloud URL.

## Metadata-only inventory accepted once

Native workflow `01BF72BF-0B8E-4DEB-9DCF-B62C7764E3AE`, named `Notebook QA edd324e7 inventory v2`, ran once in job `job_ea832d7529e7`. Exit status was 0. Its independently read 102-byte output was:

```
QA_INVENTORY_SCOPE_PASS edd324e7-2d29-453a-8f02-740d0aff92e7 count=3 distinctTitles=3 exactFolder=true
```

The actual query uses **Any + Contains** over the three complete fresh synthetic titles. Native exact folder, count-three and three distinct exact-title postguards were qualified before Run. Equality support in Find Notes was not established. The exact query and guards are bound to source `65ae7a34a476c65b2a9236d8336ec09dc99ba414` and signed artifact SHA-256 `983dccb37e4ee864421c8e68dd93d1b4cf2e4b1d5d3fb05831cf950af64c0aa5`.

The result SHA-256 is `69af012a9dcc65caa2f1ad80c886f591481e9d7dafcac7c808ef96ca65807873`; the output SHA-256 is `4f295870101b08f9ba7cd51348c8f45cea7e8059fea960cf48dd096b5a39e051`. There was no body export, Notes mutation or Notebook call in this workflow. Do not rerun the unchanged inventory simply to recreate this valid evidence.

## Manual producer: compiled target and native target differ

The compiled manual175 artifact contains eleven Notebook calls. Every action identifier and descriptor bundle points to `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`. Its recursive audit found no old bundle target, `AppIdentifier` key, explicit enum carrier or `NotebookKit` target string. The action parameter is a plain string such as `checkpointSync`.

After native import, the checkpoint card has an unresolved Action placeholder. The actual picker exposes twelve choices and omits `checkpointSync` and `finishNotification`. A fresh native Edit → Copy of that selected synthetic card produced a 534-byte action plist. Only the newly copied, count- and type-qualified public pasteboard item was read; no prior clipboard content or private database was inspected.

The copied action changed `WFWorkflowActionIdentifier` from the QA bundle prefix to `com.davidpovarsky.NotebookHebrew.AppleNotesSyncIntent`. Every parameter is otherwise exactly equal to the compiled source: QA descriptor bundle, literal `checkpointSync`, action UUID, `OpenWhenRun` and descriptor team remain intact. The native Copy SHA-256 is `8038bb0b8f433b79de1958bbc068e1bd615136aca7005da822499c48e18a066d`.

The delivered app from source `f0b1de974750e5430bdfc747a3568e60aaba4f57` has fourteen actual compiled enum cases, including both missing native choices. Its `extract.actionsdata` SHA-256 is `a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80`. The native build receipt confirms the metadata processor and CodeDirectory use the exact QA bundle ID. That first app is ad-hoc signed with no team, while the retained workflow descriptor names team `NA6HPWARQ2`.

This establishes that the compiled and native-copied identifier representations differ, alongside a visible metadata mismatch. The exact transformation stage is unproven. It does **not** establish the cause, actual runtime dispatch destination or that the team mismatch causes the rewrite. The manual has not run. An app-browser row with a similar QA display name did not unambiguously identify the exact bundle and was not selected. A separately owned, genuinely signed-copy experiment must have its own native result before resolving this gate; no cache reset, SDK rename or guessed carrier replacement is justified by this snapshot.

## Create/Append v3: native Contents rejected

Native workflow `F911665F-D09E-48CF-8A8B-11009DB263CC` has the expected name and 69 actions. The native reads at 18:14:03 and 18:14:12 show Create Contents as an empty string, and the owned-window capture at 18:14:53 preserves the visible empty placeholder. Its screenshot SHA-256 is `9221eb17bac405747d08e1d5e3eea8580cf8180fa6e90f13be0a1ccbf97d0b1a`.

The v3 signed file is SHA-256 `2465e35197113e64af85b45ba221c03f837277405bf7e13959d01ad919fa9f65`. Its three focused structural checks established the metadata-only retry refusal and compiled parity; they did not establish native parameter semantics. The source pairs a legacy Create action identifier with newer parameter keys, but a current native-authored action is required to determine the supported serialization. The original v3 source, installed workflow and failed field gate remain preserved. A separate carrier workflow may be authored and copied without Run; any corrected generator must produce a separately named revision.

Before any eventual create attempt, the fixture owner must independently confirm the entire exact fresh probe folder is empty. A partial or misnamed note blocks another attempt. A valid native Create Contents field, explicit folder choice, binding Append to the returned created note, and independent exact marker counts are required. No retry, ACK or body replacement is inferred from exit status or a signed artifact.

## Mac2 installation and sharing remain open

During the finite Mac2 slice, the original signed Sync172 file passed strict HTTPS download and SHA-256 checks. Native Add Shortcut was pressed once. The new canonical UUID `32BE5ABC-7CC1-4E03-AB46-47BC0C5616E3` returned action count 0 at 18:01:00 and again by direct UUID at 18:01:52. The entry was retained, with no repeat import, deletion or run. This is a time-bound unqualified observation, not proof of a permanent product or signing defect.

Resume4 was staged but not imported. Native File → Share availability was observed; sharing and Copy iCloud Link were not invoked after the import gate remained open. Mac2 account state remains unqualified. The earlier Mac1 sign-in alert remains an external blocker. GUI ownership returned to the native QA owner at 18:02:00 UTC; the old QA132/74 workflows and their windows were preserved.

The closed Mac2 checkpoint SHA-256 is `fd53a9fb26db0fb7e3f78d2b7892518bc216d018430218580f7b13da8a8a18e3`. The exact native paths, hashes and scope limitations are in the companion receipt.

## Remaining acceptance and evidence boundaries

Actual current-app discovery, three one-note durable ACKs, replay/recovery, WebArchive fidelity, native Create/Append, genuine iCloud links and physical iOS Live Activity controls remain independent open gates. This metadata inventory cannot close them. Existing product ledgers, outbox work, original shipping workflows and old S07 recovery evidence remain untouched.

The already verified SDK and Mac1 shipping-installation archives are reused. Additional closed evidence capsules are prepared or queued through the root-owned encrypted development archive route. A prepared capsule is not reported as uploaded or freshly restored until the archive owner supplies those receipts.
