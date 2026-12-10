# Native Notes v4: one creation, guard refusal before Append — 10 December 2026

## Outcome

The actual native v4 run created exactly one new Apple Notes note in the explicitly selected synthetic folder, with the requested title and one CREATE marker. The workflow then stopped at its pre-append marker-count guard. Append was not reached. V4 therefore **failed the combined create-and-append acceptance gate**.

The original three-card authoring carrier, v3, shipping Sync172, Resume4, and manual175 were not run. No Notebook App Intent, ledger, ACK, outbox, or original S07 operation was used. This result establishes the narrow native text-creation capability; it does not establish append, rich creation, current-app import, or end-to-end sync.

| Boundary | Actual result |
| --- | --- |
| Native v4 import and field review | One new UUID; 70 actions; exact Text/Create/Append bindings and scope guards displayed |
| Whole exact probe folder before run | Zero notes, including any misnamed partials |
| Native folder prompt | Exact fresh Probe folder selected; Done pressed once |
| Native Create | One new note p67, exact requested title and CREATE marker |
| Pre-append content check | Refused: `QA_SCOPE_REJECTED: Before append create marker count verified` |
| Native Append | Not reached; independent native body contains zero APPEND markers |
| Automatic retry | None; p67 and the failed workflow are preserved |
| Physical closure | Own controller and CLI absent twice; native Run enabled; folder prompt absent |

## Source and native identity

- V4 source commit: `2a3cd7e1742e666c8b3e4972d026b0fcd9a1f9b0`.
- Signed artifact commit: `887e98c112bacb5ef5e4a31f79e984d56d5c0a00`.
- Exact canonical basename: `Notebook QA edd324e7 create append v4.shortcut`.
- Signed artifact: 28,660 bytes, SHA-256 `e017dfc3892b0767dad06e0983fd1cf96486787c0e39d17d3829f656d3a92323`.
- Approved Cherri source: `174bddee87313445c3ce16e2e27af696bbe118f5`.
- Native UUID: `BA7B7A2A-C40C-43E0-A354-0799C1B6AD54`.
- Native name/action count independently read at 19:25:50 UTC: exact v4 name, 70 actions.
- Actual run: `job_6f5d98a44170`, 19:34:09–19:36:39 UTC, one dispatch, exit 0, 150.42 seconds including the native folder selection.
- Exit 0 is only process completion. The actual returned text is a guard refusal, not acceptance.

The native carrier source and UUID mapping remain documented in [the native carrier record](Notebook-Notes-Native-Create-Append-20261210.md). The v4 review did not modify its signed source or its imported action parameters.

## Native field gate

The first and final Find Note cards displayed Contains over the full unique title `NBQ edd324e7 04 Outbound text`. The preexisting-note refusal reads Name and Folder metadata only, then stops. The created and final note guards compare count 1, the exact title, and the exact fresh folder before reading note content.

The Text card contains the title, a newline, and the full CREATE marker. Create Contents visibly points to that Text output. A fresh native context menu showed an actual checkmark beside **Ask Each Time** for Folder. The Append card displayed the full APPEND literal and its target as the Create Note result.

All four Match cards displayed the full corresponding marker and their intended created or final readback input. The pre-append guards require CREATE count 1 and APPEND count 0. The final guards require both counts 1. The native representations and checks were qualified; the runtime behavior of the content conversion and Match chain still failed the first marker guard.

[Native field gate and hashes](Evidence/Notes-Native-V4-Run-20261210/NATIVE-GATE.json), SHA-256 `dfed42635021f4afb8b462eb08e81c03cfba66d6bdb57d7fc47fa37dffa6e834`.

![Actual Ask Each Time checkmark](Evidence/Notes-Native-V4-Run-20261210/FOLDER-CONTEXT.png)

![Native Append literal and Create result target](Evidence/Notes-Native-V4-Run-20261210/NATIVE-STABLE-064.png)

A virtualized AX read during scrolling returned invalid index once. The original failed receipt is retained; subsequent stable reads and screenshots qualified the fields. During execution, an overly broad read of the shared view service timed out after 18 seconds. The actual prompt was then read through its bounded Notes window, without re-running the workflow or changing the selection spec.

## Exact scope and one-write journal

Fresh scope UUID: `edd324e7-2d29-453a-8f02-740d0aff92e7`.

Exact folder ID:

`x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p42`

Folder name:

`Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7`

The whole exact folder was empty at 19:32:58 UTC and was checked again immediately before the one dispatch. [Pre-run folder read](Evidence/Notes-Native-V4-Run-20261210/PRE-RUN-WHOLE-FOLDER-AND-CAPACITY.json), SHA-256 `05c2bfcddaf7a0622861de32cf3134e3165cb459a0d488a05caa81fd2223b971`.

A durable [one-write intent](Evidence/Notes-Native-V4-Run-20261210/ONE-WRITE-INTENT.json) precedes execution. The actual native picker exposed the entire exact Probe name and On My Mac account label. The correct row was selected, selection and enabled Done were read back, and Done was clicked once at 19:36:38 UTC. No default-folder path or guessed entity identifier was supplied.

![Exact native Probe folder selection](Evidence/Notes-Native-V4-Run-20261210/RUN-FOLDER-SELECTED.png)

The finite runner allowed 180 seconds and recorded 73 pressure/swap samples. Observed pressure remained 2; recorded own CLI RSS remained below 8 MiB. No timeout or forced stop occurred. The system-wide swap measurement declined from 3115.81 MiB to 3083.81 MiB during the run. These observations apply to this bounded native phase, not to a general host capacity guarantee.

## Independent native readback

At 19:36:58 UTC, an independent read of every note in the exact Probe folder returned count 1:

`x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p67`

Its title was exactly `NBQ edd324e7 04 Outbound text`. The folder/title/identity were checked again before reading only this new note's body.

At 19:37:30 UTC the public native Notes body was:

```html
<div>NBQ edd324e7 04 Outbound text</div>
<div>NOTEBOOK_SYNTHETIC_edd324e7-2d29-453a-8f02-740d0aff92e7_CREATE_PROBE</div>

```

The original captured AppleScript stdout, including its final transport newline, is [preserved as a separate file](Evidence/Notes-Native-V4-Run-20261210/INDEPENDENT-P67-NATIVE-BODY.html): 122 bytes, SHA-256 `0c83456dc86a5d3155d22a96fa67f73738f43e8e19509061e6ad64aad7c24515`.

The native HTML contains the full CREATE marker once and the APPEND marker zero times. A separate HTML text extraction used only for analysis gives the same occurrence counts. The raw file was not normalized or represented as a WebArchive.

[Independent p67 readback](Evidence/Notes-Native-V4-Run-20261210/INDEPENDENT-P67-NATIVE-READBACK.json), SHA-256 `f5429d4ad31953adf6fdef6c636ecce4c569b624d2b3cb203d0b9ef864cf6fda`.

This distinguishes preserved creation content from the failing shortcut guard. It does not establish whether the failure comes from Markdown conversion, entity conversion, or Match transport. A new read-only diagnostic must capture the actual native representation before any separate append-only proposal. V4 will not be re-run or relabelled.

## Process completion and output custody

[Raw runner result](Evidence/Notes-Native-V4-Run-20261210/NATIVE-RUN-RESULT.json), SHA-256 `7a87739be19bb16cc4c5459d8de023251007877b70f88a4d8f24a63c9107fa3b`, records exit 0 and the 61-byte native output hash `72018b5ccf71156bc2d63022e654c86c13940c5b3793b52e5ccecf1c1d1035b6`.

The exact output was independently read into the post-run structured receipt while the CLI output file still existed. A later file inventory found the original output path absent. No cause is inferred. A distinct retained file was restored from the already captured string only after its exact UTF-8 SHA-256 matched the original runner's measured hash. The original path was not recreated or altered. [Output custody record](Evidence/Notes-Native-V4-Run-20261210/NATIVE-OUTPUT-CUSTODY.json); [hash-identical retained output](Evidence/Notes-Native-V4-Run-20261210/NATIVE-RUN-OUTPUT-RETAINED.txt).

At 19:38:38 and 19:38:39 UTC, independent process checks found both the recorded controller and CLI absent. Native v4 Run was enabled, and the Notes folder picker was absent. The background runner was absent in the additional check; no system service was terminated. [Physical closure](Evidence/Notes-Native-V4-Run-20261210/NATIVE-RUN-PHYSICAL-CLOSURE.json), SHA-256 `7ee5d4997aa8e5e834093bab226569b1bc1327b673b00abb2655d609bb8e6acd`.

## Preservation and open gates

All 67 closed proof files, 4,142,166 bytes, were copied through the existing pinned Mac1/GCP route into the existing evidence tree. The transfer independently verified every file's bytes, hash and mode and retained source uid/gid/mtime metadata; the Mac sources were not changed. Transfer receipt SHA-256: `a917833d35f161eb1c13262a95f97edaea47bb65a74da6de036527d4830b25b8`.

The full mirror is under:

`/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/shortcuts-createappend-v4`

This record does not claim a new encrypted remote archive upload. Current-app WebArchive import/ACK/replay, actual Append acceptance, notification/Live Activity execution, physical-device acceptance, and release remain open and separate.

## Later representation reconciliation and separate Append result

The later JSON-decoded Notes body is121 bytes, SHA-256 `b19f9214c6085a199ca98bc766f1a20608fd5ece30d68ed820147225e6d99f80`; the original122-byte stdout above equals those bytes plus one osascript output LF. Both raw files remain unchanged. The separate read-only comparison30 and one Append-only67 result are documented in [the later native record](Notebook-Notes-Native-Comparison-Append-20261210.md). They do not change V4's original guard-refusal status.
