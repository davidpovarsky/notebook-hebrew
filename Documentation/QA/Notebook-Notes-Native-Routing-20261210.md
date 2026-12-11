# Native Notes inventory and QA App Intent routing — 10 December 2026

This follows [the original synthetic Notes acceptance receipt](Notebook-Notes-Synthetic-Native-20261210.md). It records actual native results through 18:35 UTC, without replacing earlier failed receipts.

## Outcome

The separately named inventory v2 shortcut passed once in native Shortcuts: exactly three distinct allowed titles in the exact synthetic folder. The current `f0b1de974750e5430bdfc747a3568e60aaba4f57` Mac QA app was built by the native QA lane, transferred with verified metadata and signatures, launched with isolated typed preferences, and physically closed after the bounded 600-second phase.

The 175-action scoped manual workflow was **not run**. The selected checkpoint card's newly copied native representation contains the original product action identifier, while the authored/compiled artifact contains the QA identifier. That copied representation does not establish the eventual dispatch target or the cause of the difference. The original application received no action from this test. The fresh ledger and managed imported-notes root remained absent. WebArchive export, current-app import, ACK, replay, Shortcuts creation/append, and the PDF capability gate remain open.

## Inventory evidence

Artifact source: `65ae7a34a476c65b2a9236d8336ec09dc99ba414`.
Signed inventory SHA-256: `983dccb37e4ee864421c8e68dd93d1b4cf2e4b1d5d3fb05831cf950af64c0aa5`.
Native shortcut UUID: `01BF72BF-0B8E-4DEB-9DCF-B62C7764E3AE`; 42 actions.

Native inspection established **Any**, **Name contains**, and all three complete fresh title literals. It did not establish a native equality query. The workflow separately checks count 3, exact folder, equality of each returned title to one allowed title, and all three Seen values equal 1. Combined with count 3, those checks establish the three distinct titles before any body export or application call. The inventory workflow contains metadata operations only.

An independent native read at 17:48:08 UTC inspected every note in the exact known synthetic folder `ICFolder/p41`; it returned only `ICNote/p43`, `p45`, and `p46` with their exact recorded titles. The real Shortcuts run at 17:48:49 UTC returned this exact 102-byte result:

```text
QA_INVENTORY_SCOPE_PASS edd324e7-2d29-453a-8f02-740d0aff92e7 count=3 distinctTitles=3 exactFolder=true
```

Output SHA-256: `4f295870101b08f9ba7cd51348c8f45cea7e8059fea960cf48dd096b5a39e051`.
The single run exited 0 without timeout. The result was verified from the output bytes, not inferred from exit 0. [Result](Evidence/Notes-Native-Routing-20261210/INVENTORY-RUN-01-RESULT.json); [native scope gate](Evidence/Notes-Native-Routing-20261210/NATIVE-SCOPE-GATE.json).

The failed v1 artifact and native installation are retained unchanged. That version displayed All and blank values and was never run. V2 was a distinct signed artifact and native shortcut, not an in-place repair of failed evidence. Shipping Sync172 and Resume4 were not changed.

## Current app isolation and finite runtime

Exact bundle: `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`.
Actual transferred app:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-from-mac2-01/verified/Notebook.app`

Typed defaults were established by the native QA lane only after resolving an empty `defaults export` result conservatively, without clearing an existing domain. Immediately before launch this lane independently re-exported and parsed the actual preferences:

- `AppleNotesSync.configuration.v1`: NSData containing JSON, identifier `edd324e7-2d29-453a-8f02-740d0aff92e7`, `automatically: false`.
- `AppleNotesSync.direction.v2`: string `importOnly`.
- `AppleNotesSync.batchSize.v2`: integer 1.
- A fresh, explicitly supplied UUID library and empty managed destination; no production defaults or old S07 ledger.

The root authorized a separate small GUI phase after the earlier compiler/data pressure admission had refused. Those earlier refusals were preserved. The new phase used fresh capacity evidence, a 600-second limit, own resident-memory cap of 768 MiB, own state-growth cap of 256 MiB, and stop conditions for critical pressure or material swap growth. It did not alter any build/test admission or another owner's resources.

Actual launch: 17:54:51 UTC, PID 59397, exact app path and bundle confirmed by AppKit and the process command. Thirty monitor observations recorded peak own resident memory 144,113,664 bytes, zero new owned state bytes, and pressure level 2. No workflow was invoked. The deadline was 18:04:49 UTC.

The original termination receipt reports a JXA bridge TypeError: reading the zero-argument `terminate` selector produced boolean true before an attempted function call. That raw receipt remains unchanged. No termination retry occurred. Two independent checks at 18:05:57 and 18:05:58 found PID 59397 absent and AppKit's QA application count 0, establishing physical closure. [Independent closure](Evidence/Notes-Native-Routing-20261210/PHYSICAL-CLOSURE-VERIFIED.json); [raw closure](Evidence/Notes-Native-Routing-20261210/PHASE-CLOSURE.json).

A separate UI instrumentation guard also prevented name aliasing: materializing a System Events process reference for QA PID 59397 resolved the duplicate display name “Notebook” to original PID 7447. No UI action was performed through that reference. Direct numeric process-index access with an immediate unix-ID check returned PID 59397 and the correct QA bundle. This is an automation-reference finding, not a product bundle-identity failure.

## Native imported action discrepancy

Signed manual v2 SHA-256: `af39dc9862bd8d23f14a705233934890a05c5e5370a1437f9f21e37e61ca97e3`.
Native UUID: `F6041994-99B3-4FC9-BFDA-F5500C6CB23A`; 175 actions.

Its native scope guards were inspected. Prepare and pending-changes labels resolved, but the first checkpoint card displayed the placeholder **Action**. The captured picker viewport showed 12 visible rows. No complete menu enumeration or scroll-extent proof was obtained, so this does not establish that the two other cases were globally unavailable. No picker item was selected. The later [comparison and Append record](Notebook-Notes-Native-Comparison-Append-20261210.md) preserves the exact closed screenshot and qualification.

The delivered application's actual `Contents/Resources/Metadata.appintents/extract.actionsdata`, SHA-256 `a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80`, contains all 14 source enum cases, including `checkpointSync`. Source inspection alone therefore did not establish the native imported action's identity.

Only the selected owned checkpoint card was copied through native Edit → Copy. Before Copy, only the public pasteboard change count was read. The immediate post-Copy metadata was still count 4; a later metadata read confirmed count 5 and exactly one type, `com.apple.shortcuts.action`. No second Copy, prior clipboard content, Notes database, or private framework read was used.

A count-5 and exact-type guard saved the newly copied 534-byte public action data. SHA-256: `8038bb0b8f433b79de1958bbc068e1bd615136aca7005da822499c48e18a066d`. Parsing that own copied plist established:

| Field | Authored/compiled manual | Native copied checkpoint |
| --- | --- | --- |
| WFWorkflowActionIdentifier | com.davidpovarsky.NotebookHebrew.QA.d2f85ca0.AppleNotesSyncIntent | **com.davidpovarsky.NotebookHebrew.AppleNotesSyncIntent** |
| AppIntentDescriptor.BundleIdentifier | com.davidpovarsky.NotebookHebrew.QA.d2f85ca0 | Same QA value |
| AppIntentIdentifier | AppleNotesSyncIntent | Same value |
| action | checkpointSync | Same value |
| UUID | 9395A055-C1D9-5DB5-90BE-FD7736A0C064 | Same value |

[Native copied action receipt](Evidence/Notes-Native-Routing-20261210/CHECKPOINT-NATIVE-ACTION-RECEIPT.json) and [source/native comparison](Evidence/Notes-Native-Routing-20261210/CHECKPOINT-SOURCE-NATIVE-COMPARISON.json) bind the exact bytes. The action-identifier difference in the newly copied native representation is directly observed. Its relationship to import, registration and actual dispatch remains unproven; a cache collision is only a hypothesis. No cache reset, original app removal, metadata patch, AppEnum change, or shared SDK alteration has been performed.

The scoped manual workflow remains blocked until the actual native action is proven to target the current QA app. The app's Sync Now, Resume, recovery-resume and widget routes are not substitute triggers: original code routes them to the preserved shipping shortcut name.

## Independent create/append probe

A separately named v3 probe was installed as native UUID `F911665F-D09E-48CF-8A8B-11009DB263CC`, 69 actions. Source `21d2dc7abbda45d40ba54cd9dcd42e3b5ca6915b`; signed SHA-256 `2465e35197113e64af85b45ba221c03f837277405bf7e13959d01ad919fa9f65`.

It has not run. At 18:14 UTC the native Create Note card displayed an empty **Contents** placeholder, even though the authored artifact contains the synthetic title and marker. The native Folder label did not establish Ask Each Time semantics. The field gate therefore failed before execution. [Observed Create card](Evidence/Notes-Native-Routing-20261210/V3-NATIVE-CREATE-CARD.json) and the bounded native reads retain this mismatch. The original signed v3 bytes and native installation remain unchanged. This result does not establish an Apple create/append limitation: it establishes that this authored probe did not qualify in the native editor.

A separate authoring-only shortcut, `Notebook QA edd324e7 Notes carrier`, native UUID `2562A239-70EA-4E09-95D8-F5CE946582B1`, was created through normal File/New and renamed in the native title field. One Create Note action was added from the actual Notes catalog. Native action count remained 1, and the carrier was never run. The attempted synthetic Contents edit did not persist: readback still showed an empty Contents button; an AX field reference also returned invalid-index. These failed authoring observations are preserved, and no creation/append capability is inferred from them.

At the clean boundary, only that single selected action was copied through native Edit/Copy. The public pasteboard count advanced from 6 to 7 and exposed exactly `com.apple.shortcuts.action`; count and type were checked before saving the new 377-byte action. SHA-256: `eda39ee0443f538cf8a170f9cf8f8a40709eacc26b233063d89ef6b5d553a1ad`. [Native copied carrier](Evidence/Notes-Native-Routing-20261210/NATIVE-EMPTY-CREATE-COPY-RESULT.json) establishes:

- Action identifier: `com.apple.mobilenotes.SharingExtension`.
- AppIntentDescriptor: `CreateNoteLinkAction`, bundle `com.apple.Notes`, team `0000000000`, name `Notes`.
- Native action UUID: `1281D941-7667-4BBA-939A-29DA19CBC231`.
- No Contents or Folder parameter was committed. This empty action does not establish their supported serialization or returned-note binding.

Explicit native folder selection, a fresh whole-probe-folder emptiness read, a one-write intent, and independent create/append marker readback remain required. No guessed field/entity keys or default-folder fallback have been introduced. No PDF/attachment success is inferred from the probe or carrier.

## Preservation

The closed 12-file inventory receipt set was restored on GCP with exact byte/hash verification. A further 23 files (45,093 bytes), including the native action bytes, actual app monitor/closure, and raw routing failures, were restored and verified in the existing evidence tree. Transfer receipt SHA-256: `a413f1521e5f50820edadd6dd56bd6c5b3a66ef85df5c9cdf9925824ea41f03c`.

GCP evidence root:

`/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7`

Original native screenshots remain in the corresponding owned Mac `notes-evidence` subdirectories; their hashes are in the raw receipts. This receipt does not claim a new encrypted archive upload or full end-to-end acceptance.

### Further closed carrier evidence

The v3 field-gate and native carrier observations were restored on GCP at 18:35 UTC: 49 closed files, 34,634 bytes, with exact byte hashes and modes checked. [Transfer receipt](Evidence/Notes-Native-Routing-20261210/NATIVE-CARRIER-TRANSFER-02.json), SHA-256 `bf1f638a62e05028cb797c27998484fb6d50bf15024c8601cbd1c7d273a216f1`. Original Mac files remain preserved. This checkpoint adds no workflow run, Notes mutation, app import, ACK, replay, or release acceptance.

## Later native carrier qualification

The subsequent [native Create and Append carrier record](Notebook-Notes-Native-Create-Append-20261210.md) preserves the actual three-action graph, its output bindings, and the separate signed-QA discovery boundary. It does not replace the failed empty-carrier observations above or claim a probe execution.
