# Native synthetic Create/Append probe v4

This separate **70-action QA workflow** replaces the two rejected v3 Notes action payloads with three actual native-authored cards: Text, Create Note and Append to Note. It adds one preceding Text action and retains every other v3 preflight, metadata-only retry refusal, exact title/folder guard and independent marker readback. Shipping Sync172, Resume4, all old QA artifacts and the public catalog are unchanged.

## Native source of truth

The source cards were authored in the owned native workflow `Notebook QA edd324e7 Notes carrier`, UUID `2562A239-70EA-4E09-95D8-F5CE946582B1`. They were copied together at 19:04:43 UTC on 10 December 2026, with fresh pasteboard change count 11 and exactly three items of the actual `com.apple.shortcuts.action` type. Each item was saved separately. The earlier single-item general pasteboard read and failed authoring attempts remain in raw evidence. The unguarded native three-card carrier **must not be run**.

The copied files are byte-pinned in `native-carriers/`; [native-carrier-receipt.json](native-carrier-receipt.json) is the original native receipt, SHA-256 `0ddeaced547f05cd155da02dacc752c3692a704a30a7ae775a4e41d3f662a492`. Native authoring qualified these fields, with no workflow execution or Notes mutation:

- Text contains the exact synthetic title, newline and CREATE marker.
- Create `WFCreateNoteInput` is the real token string referencing that Text output. Its `folder` field is the actual Ask Each Time token.
- Append `WFNote` is the actual reference to this Create action's output. `WFInput` contains the exact APPEND marker literal. The native card visibly names the Append operation.

The generator changes only the three action UUIDs and their observed `OutputUUID` links to deterministic QA UUIDs. Native descriptor fields, parameter families, output names and Ask token remain intact. It rejects foreign output references. No AppleScript CoreData identifier or guessed FolderEntity is serialized.

## What changed from v3

The v3 graph paired the legacy Notes action identifiers with newer `contents`, `name`, `entity` and `text` parameter names. Its real native Create Contents was empty, so it was never run. The compiler had preserved the authored values; this was a QA authoring mismatch, not an established shared-compiler or shipping172 defect.

V4 uses the observed `WFCreateNoteInput`, `WFNote` and `WFInput` fields. The v3 source SHA-256 remains `def018614ecdc09af65517ee2361824a1601f55d1696bfa4706cee0f3d99d774`; the generator refuses a different predecessor. The earlier v2/v3 structural receipts are retained without repeating their test suites. The three new focused checks cover the changed native carriers, stable source/guard retention, foreign-output rejection and actual compiled graph parity.

## Required native acceptance before one run

1. Copy the signed file with the exact basename **Notebook QA edd324e7 create append v4.shortcut**. Import as a distinct new workflow. Do not replace v3, the native carrier or shipping shortcuts.
2. Verify the native name, UUID and exactly 70 actions. Inspect the complete fresh title in both Contains queries; no blank filter may be accepted. Query equality support is not claimed.
3. Inspect Text before Create, the actual Text token in Create Contents, Ask Each Time for Folder, exact APPEND text and the created-note output token in Append. Inspect the inherited count/refusal/exact title/folder guards and marker checks.
4. Before **each** attempt, independently read the entire exact fresh probe folder by its already established native ID and require zero notes. A partial or misnamed note blocks another attempt; no automatic retry.
5. In the real folder picker choose only **Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7**. Capture the actual selection. An absent/unknown/default folder or unresolved variable blocks Run.
6. Run only this guarded v4 once under the native GUI owner's allocation. Independently verify the created native note ID, exact title/folder and one occurrence of each marker. The expected response begins `QA_NATIVE_CREATE_APPEND_PASS`; exit 0 alone is insufficient.

This probe contains no Notebook intent, ACK, outbox, ledger, notification, shortcut launch, deletion or settings change. It proves only supported native Notes Create/Append behavior after the actual run and independent readback. It does not prove rich-content outbound replacement or end-to-end Notebook import.

## Reproduce the artifacts

Use only the approved Cherri source `174bddee87313445c3ce16e2e27af696bbe118f5`, verified binary SHA-256 `a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7`, with the original SDK pin `927141c25475f99a0f2a5e1b4e2318005bc99fa1`.

Generate with `python3 -B generate_probe_v4.py`, compile the generated source using `--skip-sign --no-ansi --derive-uuids` into `artifacts/unsigned/`, then run `python3 -B -m unittest -v test_probe_v4.py`. The actual signed and unsigned artifact hashes, tool exit codes and test receipts are recorded only after those operations complete. Signing an artifact does not establish native field acceptance or runtime success.

## Actual build receipt

Source commit `2a3cd7e1742e666c8b3e4972d026b0fcd9a1f9b0` was compiled, checked and signed in actual GCP job `job_29d4c2b2ee95`, exit 0, ending 19:11:05 UTC. All three focused checks passed. No existing accepted v2/v3 suite or native inventory was repeated. The native v4 workflow has not yet been imported or run. See [receipt.json](receipt.json).

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Unsigned70 | 59741 | `dbd55e6409e66b5cf9056d3e256aef6c56717e3bcafada82e991e4758438b039` |
| Signed70 | 28660 | `e017dfc3892b0767dad06e0983fd1cf96486787c0e39d17d3829f656d3a92323` |

The signed file is an actual signer output. Its signing result does not substitute for the native importer, field, scope, folder-selection or execution gates above.

## Actual first native attempt — guard failure preserved

The distinct70-action workflow BA7B7A2A-C40C-43E0-A354-0799C1B6AD54 ran exactly once in job6f5d98a44170 at19:34:09–19:36:39 UTC. Native fields/picker were qualified first. The CLI returned0, but the semantic result was QA_SCOPE_REJECTED: Before append create marker count verified; Append was never reached. This is **not** a passing Create/Append probe. Independent native readback confirmed one new synthetic note with the exact title, CREATE marker once and APPEND zero times. No retry, Notebook call or ACK occurred. The native run/controller closed. Full hashes and source-bound pointers are in native-observation-01.json; original raw evidence remains with its owner rather than being duplicated.

The original CLI output path was later absent. The already independently captured61bytes were retained with the same SHA256 and an explicit custody record; the cause of disappearance is unproven. Source inspection then identified a concrete distinction: shipping172 explicitly projects Note.Body into Make Markdown, while v4 uses the whole Note. That is not yet a proven cause. Separate read-only comparison30 will observe both exact paths without changing v4 or the new note. Original172/Resume4 remain unchanged.
