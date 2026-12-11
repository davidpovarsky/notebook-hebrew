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

The separately named [ZIP55 experiment](Notebook-Notes-Native-ZIP55-20261210.md) also timed out without retained bytes and was physically closed. At that checkpoint, export61 had not been run again. A later separately authorized attempt02 is recorded below. The separate [comparison30 and Append67 results](Notebook-Notes-Native-Comparison-Append-20261210.md) concern only the Probe note and do not qualify WebArchive export.

## Separately authorized attempt02: picker reached, no destination confirmation

A new attempt used the **same immutable 61-action shortcut** and a new empty directory. It was not an automatic retry: the parent reviewed the frozen runner and fresh native converter/Save gate, issued a new resource admission, and authorized one dispatch. The first attempt's directory and evidence were unchanged.

| Boundary | Actual attempt02 result |
| --- | --- |
| Native job | job_e3f21c53cebc, 21:49:04–21:52:04 UTC |
| Controller / CLI | PID 37752, group 37751 / PID and group 37765 |
| Bound | 180 seconds; original deadline 21:52:04.898 UTC |
| Native picker | New front Open window 5190, exact Apple ShortcutsViewService PID 49292 |
| Destination | New empty notes-fixtures/raw-webarchive-export-v1-output-attempt02 |
| Native destination actions | No Go To Folder, path entry, Return, or Open confirmation dispatched |
| Raw result | CLI **-15**, OBSERVER_ERROR_UNCERTAIN, elapsed 179.686 seconds |
| Final observer error | A final helper refused to launch because its remaining-deadline budget was exhausted |
| Files / returned text | None; original output directory remains empty |
| Independent closure | Own PIDs/groups and desktop runner absent twice at 21:52:38/39; picker 5190 absent |
| Notes / app / ledger | No mutation, App Intent, ACK or ledger action; fresh ledger and managed root absent |

[Original attempt02 result](Evidence/Notes-Native-Export61-Attempt02-20261210/RUN-RESULT.json), SHA-256 **44b8f1c133fbf48c51ecd7de8ab57e972914924016ac311098317ed3ab1bc8bb**, retains the exact error classification. The Sentinel wrapper completed with exit 0 because it recorded the embedded native failure; that wrapper status is not a successful export.

[Fresh native gate](Evidence/Notes-Native-Export61-Attempt02-20261210/NATIVE-GATE.json), SHA-256 **6ffbe176b64499fc693b62dd6e415a22749116a37932af371eb0f31fc62634bd**, requalified the original converter, count3 and Save inputs, Ask Where To Save and disabled overwrite. The unchanged source scope still contained only p43, p45 and p46.

![Actual attempt02 native destination picker](Evidence/Notes-Native-Export61-Attempt02-20261210/RUN-NEW-OPEN-01.png)

The current picker was distinguished from four surviving historical Open windows by its fresh window ID and exact public process identity. Context transition and tool latency consumed the available UI interval before destination navigation. No late action was submitted. This is an execution/observation failure at the picker boundary; it does not establish a WebArchive conversion defect or a content-fidelity result.

The file named PRE-DEADLINE-OBSERVATION.json was named before its dispatch, but its embedded timestamp is **21:52:07.213899 UTC, after the original deadline**. It performed only read-only observation. This naming/timing distinction is preserved in the separate [qualification receipt](Evidence/Notes-Native-Export61-Attempt02-20261210/OBSERVATION-QUALIFICATION.json), rather than rewriting the original file.

[Physical closure](Evidence/Notes-Native-Export61-Attempt02-20261210/PHYSICAL-CLOSURE.json), SHA-256 **9ee37e29edaeca63b3b759639657ef41ba16166c9b5e3c4e79a39ea39e6a25da**, independently records absent original PIDs/groups twice, no desktop background runner, no current picker, and no output files. [Output custody](Evidence/Notes-Native-Export61-Attempt02-20261210/OUTPUT-CUSTODY.json) explicitly records that there were no returned bytes to retain.

All 26 closed Mac files, 886,642 bytes, were restored into the existing GCP evidence tree with byte/hash/mode verification. [Transfer receipt](Evidence/Notes-Native-Export61-Attempt02-20261210/NATIVE-SAVE61-ATTEMPT02-TRANSFER-11.json), SHA-256 **4d794005a17d895e9c37995b5e55336a61554c37d9949f90e05abda28840274f**. The complete mirror remains at:

/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/shortcuts-raw-webarchive-v1-attempt02

A source-only successor prepares the original public CG observation, native Go To Folder, exact full-path readback, and a single reviewed Open confirmation **before** any future run. That preparation is not execution evidence or authorization to replay this attempt. Current-app import, ACK, replay and rich WebArchive fidelity remain open.
