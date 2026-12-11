# Native WebArchive export61: timed out before Save confirmation — 10 December 2026

## Exact outcome

The one native export61 run reached Apple's destination picker, but its 180-second bound expired before the Save destination was confirmed. The CLI was terminated with exit **-15** and reason **TIMEOUT_UNCERTAIN**. No Save confirmation was clicked, no raw WebArchive file was retained, and no retry occurred.

An initial post-timeout check at 19:54:04 UTC and independent closure checks at 20:11:34/35 found no own controller/shortcut CLI or desktop background runner. The owned destination picker was absent in fresh screenshots. The dedicated output directory remained empty. The later closure establishes that the attempt ended without retained output; it does not change the original timeout result into success.

| Boundary | Evidence/result |
| --- | --- |
| Native workflow | `35B80766-432A-4690-96C7-419AD7A90280`, exact name `Notebook QA edd324e7 raw WebArchive export v1`, 61 actions |
| Input scope | Exact known p43, p45, p46 in fresh p41 folder; metadata guards before content conversion |
| Native file chain | Original Get File of Type `com.apple.webarchive` → Set Name → Batch files; no text reconstruction |
| Save options | Ask Where To Save checked; Overwrite If File Exists unchecked |
| Actual run | `job_cacd86aac903`, 19:50:03–19:53:03 UTC, one dispatch, 180.321 seconds |
| Actual CLI result | -15 / TIMEOUT_UNCERTAIN; no returned text, no files |
| Native Save submission | Not clicked; a later submission guard refused after the deadline |
| Independent closure | Own processes absent twice, picker absent, output directory empty |
| Notes/Notebook mutation | None in this workflow; no Create, Append, App Intent, ACK, ledger or outbox action |
| Acceptance | Raw WebArchive persistence/content acceptance remains open |

The Sentinel wrapper reported that its controller script completed. The embedded native CLI result is the authoritative **-15 timeout** recorded here.

## Source and signed artifact

- Source commit: `a5a36f8539d60fe5223eaa7ba0e16ce24b2a9a71`.
- Artifact commit: `7cfe7984b7f3a2ae67b4d3f024f1278f808761b4`.
- Canonical signed basename: `Notebook QA edd324e7 raw WebArchive export v1.shortcut`.
- Signed bytes/SHA-256: 27,453 / `5ffbaa301926fa1fa94bb18368b0ec27120843f7f2ce6ecc16e519418fb86a07`.
- Unsigned SHA-256: `bb5928d6fbe5831f3fbe9385d1f62dff8e905c56f3acfa3da5ddae9f17cfe8f2`.
- Compiler source: approved `174bddee87313445c3ce16e2e27af696bbe118f5`.
- The three compile/graph checks and signing receipt are preparation evidence, not native file-content acceptance.

Shipping172, Resume4, the compiler, NotesSyncKit, the failed v4 create/append probe, and manual175 were unchanged.

## Qualified native scope and file path

The first 41 action dictionaries preserve the previously accepted inventory scope. Native import independently displayed Any plus Contains over each full unique title, count3, the exact folder, exact title comparisons, and all three Seen checks.

At 19:48:55 UTC the whole exact source folder independently contained only:

- p43 — `NBQ edd324e7 01 English table`.
- p45 — `NBQ edd324e7 02 עברית ותמונה`.
- p46 — `NBQ edd324e7 03 PDF`.

All IDs share prefix `x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/`. Their folder is `ICFolder/p41`, named `Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7`.

The separate p67 Create result is in Probe folder p42 and is outside this export's allowlist. No note body outside the three qualified inputs was read by the workflow. The PDF-titled source still has the previously observed zero-attachment limitation; this attempt supplies no new PDF evidence.

The actual imported converter card displayed `Get file of type com.apple.webarchive from Repeat Item`. Naming consumed File of Type and only used Text for filename metadata. Renamed Item outputs were appended to Batch files. The count3 guard preceded Save, and Save consumed Batch files directly.

![Original native converter and file chain](Evidence/Notes-Native-Export61-20261210/NATIVE-STABLE-078.png)

The native Save card was expanded for inspection. Ask Where To Save was checked, and Overwrite If File Exists was unchecked.

![Actual native Save options](Evidence/Notes-Native-Export61-20261210/NATIVE-STABLE-SAVE-EXPANDED.png)

[Native gate](Evidence/Notes-Native-Export61-20261210/NATIVE-GATE.json), SHA-256 `86eeca8b58de5dff90b8d373e7c22f0621ab7b56b18ac7456b84dc55878282df`.

## Destination and observed blocker

The dedicated directory was created empty and rechecked before the one run:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-fixtures/raw-webarchive-export-v1-output`

[Pre-run scope/destination receipt](Evidence/Notes-Native-Export61-20261210/PRE-RUN-SCOPE-DESTINATION.json), SHA-256 `7119faf94a2137959600cc187608e75460c5355a2cec4daa7e0ac1eb3277c0ec`.

The native Save action opened a new Open destination window. Its position differed from the three already retained historical Open windows, and only the newly observed front window was used. Normal Go To Folder was opened, its actual focused path field was observed, the exact dedicated absolute path was typed, and Return navigated to it.

A broad AX enumeration of the destination browser timed out after 15 seconds. A later shallow enumeration also timed out after 7 seconds. A screenshot showed the expected output-folder name in the native location control, but the final Open submission had not occurred. The next submission command first checked the original finite deadline and refused before dispatching any click. The original timeout and these inspection failures are preserved; no longer arbitrary timeout was substituted.

![Destination navigation before the deadline guard refused submission](Evidence/Notes-Native-Export61-20261210/SAVE-DESTINATION.png)

These observations establish a picker/inspection boundary for this attempt. They do not prove a defect in the converter, the application, Shortcuts, or system memory. All 88 recorded runtime pressure samples were 1, the peak recorded own CLI RSS was 10,064 KiB, and monitored destination bytes remained zero. Earlier system warning windows were not changed.

[Recorded tool failures and deadline refusal](Evidence/Notes-Native-Export61-20261210/TOOL-FAILURES-RECONCILIATION.json) preserve the exact returned diagnostics, separately from original native files.

## Raw result, empty output and physical closure

[Original native runner result](Evidence/Notes-Native-Export61-20261210/RUN-RESULT.json), SHA-256 `366c90eeca27b03ea52da1f37c19c24db9629216b6590a286a415d4032739b03`, records:

```json
{
  "exitCode": -15,
  "elapsedSeconds": 180.321,
  "terminationReason": "TIMEOUT_UNCERTAIN",
  "runCount": 1,
  "retainedCLIText": null,
  "currentOutputFiles": []
}
```

There are no raw exported files or member hashes to report. No empty placeholder WebArchives or reconstructed HTML exports were created. The output directory was not reset or deleted.

At 19:54:04, the original controller/own UUID and background runner were absent, the folder remained empty, and the new Save picker had disappeared. At 20:11:34/35, two independent process checks again found the own controller/UUID and desktop background runner absent. A fresh screenshot again showed the editor without the owned destination picker.

[Physical closure](Evidence/Notes-Native-Export61-20261210/PHYSICAL-CLOSURE.json), SHA-256 `17f423e5e8507142c4cef4fa4efa067efcdd5ed8af80a2e35ff109ba645378a9`.

![Closed native export editor with no destination picker](Evidence/Notes-Native-Export61-20261210/PHYSICAL-CLOSURE-SCREEN.png)

[Empty-output manifest](Evidence/Notes-Native-Export61-20261210/NO-OUTPUT-MANIFEST.json) binds the original result and later closure without inventing a file payload.

## Preservation and continuation boundary

All 55 closed Mac proof files, 4,099,263 bytes, were copied to the existing GCP evidence tree through the original pinned read-only route, with independent byte/hash/mode verification and source metadata retained. Transfer receipt SHA-256: `0b6a9e268750b85a47e0c4dd821182bb513ce715023add6c6013f75a53f665b7`.

Full mirror:

`/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/shortcuts-raw-webarchive-v1`

This does not claim a new encrypted remote archive upload. The previously failed native49 multi-file CLI sink and this Save-picker attempt remain separate retained failures. A separately authored native single-ZIP sink is a distinct pending experiment and requires its own actual native gates; this record does not authorize or claim a replay.

The approved read-only comparison30 of p67 is also separate. Its purpose is to observe native whole-Note versus explicit Body-property Markdown and Match results. It cannot change or relabel the preserved v4 one-Create/no-Append result.

## Subsequent distinct experiment

The separately named [ZIP55 experiment](Notebook-Notes-Native-ZIP55-20261210.md) also timed out without retained bytes and was physically closed. Export61 was not replayed. The separate [comparison30 and Append67 results](Notebook-Notes-Native-Comparison-Append-20261210.md) concern only the Probe note and do not qualify WebArchive export.
