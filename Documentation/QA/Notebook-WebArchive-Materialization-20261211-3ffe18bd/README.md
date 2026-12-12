# WebArchive file materialization: approved actions and bounded candidate

## Conclusion

The smallest supported candidate for the missing HE03 temporary file is the existing native **Base64 Encode → Base64 Decode** pair between original Get File of Type (161) and Set Name (163), retaining the exact reserved filename and the downstream batch/commit protocol. The Encode half already has a successful original native WebArchive witness. Decode is an original supported action, but its result category is AnyContent/public.data: **this source inspection does not prove a durable file URL, successful App Intent file decoding, or a new ACK**.

For explicit persistent storage, the original action is **Save File** (`is.workflow.actions.documentpicker.save`). Its native contract returns the saved files, supports a relative path, and can use the default Shortcuts folder with `WFAskWhereToSave=false`. This can avoid encoding a mandatory destination picker. It is not a proven workaround on the current Mac: a separately completed Save61 attempt03 reached one Save confirmation and then failed in native file-representation handling.

No shortcut, compiler, Mac, file provider, app, session, claim, ledger, or shipping control was changed. This packet is source-only preparation.

## Current boundary, without repeating the Apple owner's log diagnosis

The existing HE03 unsigned graph is `e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410`, with 175 actions. Source inspection confirms:

| Original index | Identifier | Relevant binding |
| --- | --- | --- |
| 161 | `is.workflow.actions.gettypeaction` | `WFFileType=com.apple.webarchive`; `WFInput=Repeat Item`; producer UUID `9A0E5762-597E-5C80-A032-D7E490A1FC6B`. |
| 162 | `is.workflow.actions.gettext` | Builds the original reserved basename plus `.rich.webarchive`. |
| 163 | `is.workflow.actions.setitemname` | Input is the 161 result; name is the 162 result; output UUID `125EB4B2-106F-552B-8B05-7A269EE1604A`. |
| 164 | `is.workflow.actions.appendvariable` | Appends that named result to `Batch files`. |
| 165 / 168 | Original Notebook intent | Existing heartbeat calls, unchanged. |
| 169 | Original Notebook intent | `action=commitSync`, `files=Batch files`, and the original prepare payload. |

The Apple owner established the actual 161/163/164 result counts and the missing-file ENOENT at 169. This task inspected the exact graph and source contracts; it did not redo log causation or session qualification. The successful English control also has the WFMultipleValue warning, so that warning alone does not justify changing the existing files-array carrier.

## What the original actions actually provide

These facts are bound to approved Cherri commit `174bddee87313445c3ce16e2e27af696bbe118f5`, its canonical declarations, generated registry, and its retained Apple macOS 27 native metadata. The complete five selected native records are preserved in `NATIVE-ACTIONS.json`.

| Action | Exact native parameters | Contract and limit |
| --- | --- | --- |
| Get File of Type | `gettypeaction`; `WFInput` attachment, `WFFileType` UTI | Native output is public.data and may be multiple. Cherri's File category is not proof of a persistent filesystem URL. This is already original161. |
| Set Name | `setitemname`; `WFInput` attachment, `WFName` text token | Renames content. Native input determines output type; there is no persistence or retention-duration guarantee. This is already original163. |
| Get File from Folder | `documentpicker.open`; `WFGetFilePath`, optional/default `WFFile` folder, `WFFileErrorIfNotFound=true` | Reads an existing relative path. It does not materialize an in-memory WebArchive. No generic `GetFileFromInput` API was established in the approved map. |
| Save File | `documentpicker.save`; `WFInput`, `WFFileDestinationPath`, `WFAskWhereToSave=false`, `WFSaveFileOverwrite=false`, optional/default `WFFolder` | Native description explicitly saves/copies files and returns Saved File/public.data. Pass the **Saved File output** onward, rather than the earlier temporary reference. |
| Base64 | `base64encode`; `WFInput`, `WFEncodeMode=Encode/Decode` | Native text/data conversion. Encode returns Text in Cherri; Decode returns AnyContent. This is a byte-carrier candidate, not a source-level lifetime guarantee. |

The native folder parameters have `DefaultsToShortcutsFolder=true`. Save's user-interaction resource is conditioned on `WFAskWhereToSave=true`, and its native record advertises both AppKit and UIKit interfaces. These establish the portable action structure and a default-folder route; they do not establish current provider availability, permissions, or an actual prompt-free iPhone/iPad/Mac result.

Avoid a hard-coded `/Users/m1/...` path, a macOS home-path shortcut, fabricated bookmark, or user-selected folder requirement in a portable product flow. A Save candidate must preserve the exact reserved basename, require an authorized available default/owned folder and an absent target, keep overwrite disabled, and retain saved bytes until the protocol's real outcome is known. Creation of a new folder and cleanup have not been added or authorized by this source packet.

## Minimal no-picker candidate

Preserve the original 175-action graph and installed control. In a separately reviewed successor, insert only two original native actions after 161 and before 163:

1. **Encode:** `is.workflow.actions.base64encode`, `WFEncodeMode="Encode"`, `WFBase64LineBreakMode="None"`, `WFInput` directly references original161. The approved canonical Encode declaration also emits `input="Encode"`; the already successful carrier67 specimen contains that same field.
2. **Decode:** same action identifier, `WFEncodeMode="Decode"`, `WFInput` directly references the new Encode result. Omit the optional encode-only line-break setting and the Encode static marker.
3. Rewire only original163's input to the Decode result. Preserve original163's action/UUID/filename expression, original164, heartbeats, original169 files binding/payload, and all SDK fences and acceptance checks.

The two new actions require fresh unique UUIDs when the sole Apple owner authors a candidate. This packet provides no executable graph or UUID allocation. The resulting native candidate would have 177 actions; no such compilation/import/run has occurred here.

Base64 is a byte encoding, not Markdown/HTML reconstruction. The accepted earlier Encode witness retained complete binary WebArchive bytes, including rich resources. That witness does not prove a new Decode/file-lifetime result or prove that HE03's current bytes equal the historical specimen. Encoding also expands the transient representation and can increase memory use; the existing native resource and batch bounds must remain effective.

## Existing evidence reused

### Carrier67: actual Encode and bytes, not Decode or app import

The existing unsigned carrier at `apple-notes/webarchive-bytes-v1/Notebook QA edd324e7 WebArchive bytes v1.unsigned.shortcut` is `f87aff1a8752c914770a940024ebd7f4dc0f0b64ef2b1ca530fa61a6dad78d44`. It has 67 actions. Action45 is the original WebArchive converter and action46 is the exact Encode representation above.

The retained native inspection `2083c7ad6892a13fe5da35e58c711155b43580c617bd62c997f963bdbb7ce4c4` records one dispatch, exit0, and three decoded valid WebArchives, totaling 7,677 bytes, from an 11,178-byte carrier output `6564718b78e6f95a56b264601188e5266a5122cf9d7706a39a019472c939313a`. The historical Hebrew/image archive was 2,883 bytes, SHA-256 `e4090ae919bad6e37fff16a45fcdccbdff5a3b5eaa6a968adc9b308f7ffb673a`. No new content inspection or conversion was run.

### Save61-02 and helper07cc

Attempt02 reached the new native picker but made no destination navigation or Open confirmation before its original deadline. It produced no files and ended with the retained observer error. Its result is `44b8f1c133fbf48c51ecd7de8ab57e972914924016ac311098317ed3ab1bc8bb`; physical closure is `9ee37e29edaeca63b3b759639657ef41ba16166c9b5e3c4e79a39ea39e6a25da`.

The original helper `07cc11734ed795b41522377b34088da6ab988ccb4f2ef8b60abfc10b22cab064` remains historical. Later helper03/04 changes corrected only the actual native picker observation/navigation boundary; they do not establish file transport.

### Later Save61-03: actual Save failure exists

A distinct later attempt did confirm Save once. `NATIVE-FAILURE-DIAGNOSIS.json` `aaf95718c4c29890ceb11933ce6b9e5910c14f5477284d02c749838458ea7d5e` records native exit1, zero files, and a security-scoped URL/file-representation assertion followed by WFSaveFileAction SIGABRT/XPC interruption. The record explicitly leaves the precise failing input-versus-destination URL and sandbox cause unproven. This is relevant prior failure evidence, not proof that the latest HE03 ENOENT has the same cause.

### ZIP55

Original result `bddeeccf770612c6841316880762ed30635d2205945e92792b1ae67a38384710` is a one-shot 60-second timeout, exit-15, no retained ZIP or WebArchive. Physical closure `48ee0776b9f57cf98442012ba34144c88047d4ed5979e090e26fe3528750a74f` is preserved. It does not locate conversion, archive, realization, or output as the failed stage and does not justify rerunning that experiment.

## Decision boundary

The source-backed choice for the next narrow candidate is the original Encode/Decode pair; its runtime claim remains open. If explicit persistence is required, Save File is the correct existing native action, but its previous native failure and provider prerequisites require their own qualified decision. Neither adding another GetType/SetName nor changing the batch-array schema is supported as an established fix.

The sole Apple owner/root must select and admit any actual successor after resolving the current claimed session. No replay, automatic next batch, ACK claim, new destination, provider activation, or ledger change is authorized by this packet.
