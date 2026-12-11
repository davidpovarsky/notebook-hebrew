# Native Apple Notes Create and Append carriers — 10 December 2026

## Current outcome

The current macOS Shortcuts editor produced a three-action carrier with the exact synthetic creation text, an explicit Ask Each Time folder token, and an Append action whose target is the preceding Create Note result. The action files and both output references were copied from the native editor and independently preserved.

The three-card carrier has never run. The separately signed v4 probe later ran once: native text creation was independently verified, but its marker guard refused before Append. V4 therefore failed the combined create-and-append gate, and no retry occurred. See [the exact v4 run and independent readback](Notebook-Notes-Native-V4-Run-20261210.md). Current-app WebArchive import, durable ACK, and replay remain separate open gates.

This follows [the native routing record](Notebook-Notes-Native-Routing-20261210.md), including the preserved failed v3 field gate and earlier empty native carrier.

## Exact native graph

Carrier name: `Notebook QA edd324e7 Notes carrier`.
Native shortcut UUID: `2562A239-70EA-4E09-95D8-F5CE946582B1`.
Native action count: 3.
Final native copy: 19:04:43 UTC.
No Notes query or write was triggered by these editor operations.

| Native action | Observed parameters | Actual reference |
| --- | --- | --- |
| Text | `WFTextActionText` is the exact title, newline, and CREATE marker | UUID `83857D13-1C84-4A0E-8A8C-B2984CC4205A` |
| Create Note | `WFCreateNoteInput` is a `WFTextTokenString` containing one action-output attachment; `folder` is the native Ask token | Text output → Create UUID `1281D941-7667-4BBA-939A-29DA19CBC231` |
| Append to Note | `WFInput` is the exact APPEND marker; `WFNote` is an action-output attachment | Create output → Append UUID `FCE28463-A0A3-4E18-970B-A7CCF6656E0F` |

The exact Text contents are:

```text
NBQ edd324e7 04 Outbound text
NOTEBOOK_SYNTHETIC_edd324e7-2d29-453a-8f02-740d0aff92e7_CREATE_PROBE
```

The Append text is:

```text
NOTEBOOK_SYNTHETIC_edd324e7-2d29-453a-8f02-740d0aff92e7_APPEND_ONCE
```

The native editor visibly displayed the Append operation. Its target came from the actual Create Note output in the native variable menu. No note lookup, entity identifier, default-folder substitution, or existing note was used for that target.

![Native Text, Create and Append bindings](Evidence/Notes-Native-Create-Append-20261210/APPEND-LITERAL-COMMITTED.png)

### Native field representations

The copied Create action uses identifier `com.apple.mobilenotes.SharingExtension`. Its descriptor is `CreateNoteLinkAction`, bundle `com.apple.Notes`, name `Notes`, team `0000000000`.

Its input uses the observed legacy field `WFCreateNoteInput`. The token string contains U+FFFC and an `attachmentsByRange["{0, 1}"]` attachment of type `ActionOutput`, with the exact Text UUID and output name `Text`.

The actual folder context menu offered Ask Each Time. The committed copied field is:

```json
{
  "folder": {
    "Value": {"Type": "Ask"},
    "WFSerializationType": "WFTextTokenAttachment"
  }
}
```

The copied Append action uses identifier `is.workflow.actions.appendnote`. Its descriptor is `AppendToNoteLinkAction`, with the same native Notes bundle/name/team. The literal is in `WFInput`. The target is in `WFNote`, serialized as `WFTextTokenAttachment` with `Type: ActionOutput`, output name `Create Note`, and the exact Create UUID.

These are observed carrier fields. The previous v3 artifact paired legacy action identifiers with different content fields and displayed an empty Contents placeholder. V3 remains preserved and unrun. The approved Cherri compiler and shipping Sync172 were not changed by this native authoring work.

## Native authoring observations retained

An earlier attempt to paste into the Create Contents field inserted a native Text card instead. That observation was preserved with action count 2 and the exact text. The Text card was moved before Create using a normal native drag. The Create Contents context menu then offered that actual Text output, and selecting it produced the visible connection and copied input token.

Adding Append by an initial double-click selected its catalog row without adding an action. Native count remained 2. The actual row context menu exposed Add to Shortcut; choosing that item once produced count 3. The initial automatic connection placed Create Note in Append's text input. The target was explicitly bound to Create Note, the incorrect text token was cleared through native Clear Variable, and the exact APPEND literal was typed into the focused native field and committed with Tab. Native readback and copied fields confirmed the final result.

No workflow run was used to diagnose these authoring differences.

## Copy and byte provenance

Only the three selected owned cards were copied. Native Edit/Copy advanced the public pasteboard change count from 10 to 11. Metadata then showed exactly three pasteboard items, each with only type `com.apple.shortcuts.action`. Each item's bytes were saved only after checking the expected count, item count, type, and size, with another count check before completion. Prior clipboard contents and private Shortcuts databases were not read.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Text | 320 | `92078d2e38de2db988eeb89c11b27040d98b6d9411969d19d5a21962d0ae94ae` |
| Create | 687 | `7a4451b7866608c8f0121e82f95cc5e1f536ff0872a5cf6f3b62c79b596dc80f` |
| Append | 643 | `b62ae8f2204daed3b71a403360ab21d86592de0ff571aa0e098b6d5ced0ca32a` |

[Copied graph receipt](Evidence/Notes-Native-Create-Append-20261210/NATIVE-CREATE-APPEND-GRAPH-RESULT.json), SHA-256 `0ddeaced547f05cd155da02dacc752c3692a704a30a7ae775a4e41d3f662a492`, binds these three representations. [Reference validation](Evidence/Notes-Native-Create-Append-20261210/NATIVE-GRAPH-REFERENCE-VALIDATION.json) checks the exact literals and both output UUIDs.

An earlier Copy of two cards exposed two public pasteboard items. The general `dataForType` method returned only item 0. That first 320-byte result was retained, and the actual item count was subsequently inspected before both items were saved separately. It is not presented as a whole-graph export. Repeated native Text copies have equal parsed action dictionaries but different plist key ordering; their original bytes and hashes remain distinct.

## Separate QA app binding boundary

The root's local Team-signed QA copy passed independent deep/strict signature and metadata verification, then launched normally as exact PID 77103 at 18:40:48 UTC. The isolated typed configuration remained `importOnly`, integer batch size 1, UUID `edd324e7-2d29-453a-8f02-740d0aff92e7`, and automatic sync false. No workflow or App Intent was invoked.

A newly reported peer allocation invalidated the initial joined resource estimate. One normal termination request closed only that QA app. Two independent checks at 18:41:58 and 18:41:59 confirmed PID absence and QA application count zero; the fresh ledger and managed import root were still absent. [Physical closure](Evidence/Notes-Native-Create-Append-20261210/QA-PHASE02-PHYSICAL-CLOSURE.json). The guardian finished with reason `owned_app_closed`; the earlier admission and raw receipts were preserved.

Public NSWorkspace enumeration at 18:44:20 returned two URLs for the same QA bundle: the retained original ad-hoc app and the distinct Team-signed app. Both had the same version and App Intents metadata bytes. [Public registry receipt](Evidence/Notes-Native-Create-Append-20261210/PUBLIC-QA-REGISTRY-AFTER-SIGNED-LAUNCH.json). This establishes registration multiplicity; it does not establish why Shortcuts resolves an action to another provider.

One normal Shortcuts quit/reopen was coordinated after preserving all ten windows and all nine editor UUID/name/action-count triples. The old process exited normally. All nine identities/counts and all ten window positions/sizes were restored. The new catalog still showed only the ambiguous name Notebook Hebrew QA and did not expose the unique QA name. [Restored window state](Evidence/Notes-Native-Create-Append-20261210/NORMAL-REFRESH-WINDOW-POSITIONS-RESTORED.json); [observed catalog](Evidence/Notes-Native-Create-Append-20261210/AFTER-REFRESH-CATALOG.json). No registry deletion, cache reset, permission change, or further blind refresh was performed. Manual175 remains unrun.

## V4 acceptance boundary established before execution

The separate signed v4 probe must preserve the existing metadata refusal and readback guards. Before its one execution, inspect its native fields and output references, read the whole exact synthetic probe folder to prove it is empty, and record a one-write intent. Select only `Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7` in the genuine Ask Each Time folder picker.

Acceptance requires independent readback of one new note in that exact folder, the exact expected title, and exactly one occurrence of each CREATE and APPEND marker. An unexpected partial creation, title, folder, prompt, or timeout must be retained and independently inspected before considering any further action. The old S07 operation and all original ledgers remain untouched.

## Preservation

The closed native and binding receipts were restored in the existing GCP evidence tree with exact byte/hash/mode verification: transfer 04A contains 59 files / 34,524 bytes; 04B contains 14 files / 11,208 bytes. Five original cropped screenshots, totaling 207,565 bytes, were separately restored and hash checked. These receipts do not claim a new encrypted remote archive upload.

GCP evidence root:

`/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence`
