# Corrective rich-fixture producer — source only

This candidate handles the one documented compiler failure in the original folder creation. It preserves the original producer, all 30 staged inputs (42,161 bytes), manifest, and the five failed journal records. It does not execute a Notes operation.

## Exact change

The original AppleScript failed to compile at its local `offset` loop variable. The separately named corrected script changes only its two references to `attachmentIndex`. Its subsequent read-only execution compiled the whole script and returned zero exact-name folder matches in the qualified account. The accepted result, independent physical closure, aggregate closure and genuine provider terminal are pinned by their complete raw hashes.

The derivative verifies those receipts, the original compiler error, all original inputs and the corrected native script before using a fixed `folder-main-corrective-02` attempt in the **same** canonical journal. All 13 original Python helper bodies, including `call`, `write_once` and `record`, are unchanged. The original single-write and 34/32/25/120-second limits remain.

It first appends `folder-main-RECONCILIATION-01.json`, with the prior failure, absence proof, actual source hashes, execution-plan hash and future authority. An existing corrective link, intent, result, error, canonical success, or unexpected journal member refuses another folder attempt. The old `folder-main-INTENT.json` and `folder-main-ERROR.json` are never removed, replaced or reset.

Only an observed successful corrective attempt can append a previously absent `folder-main-RESULT.json`. That canonical receipt keeps the original value shape and adds `NotebookCorrectiveFolderLineage.v1`, linking the corrective result and reconciliation record by hash. A later original producer mode validates this lineage first. An uncertain write or interrupted append remains a stopped attempt; there is no retry or automatic successor.

## Files and reproducibility

- `synthetic_notes_reconciled.py`: separate derivative, SHA-256 `ca653d0bbd1dcc1b237a442ddd8c56aef3457223b8b36c8203550e1207b1e248`.
- `CORRECTION-PLAN.prepared.json`: actual failure and absence proofs are bound; execution fields are unset.
- `CORRECTIVE-PRODUCER.diff` and its inverse: exact transformations from and back to original 8d12.
- `OPERATION-PLAN-PATH.diff` and its inverse: the isolated pre-execution immutable-plan-path correction against the first reviewed derivative.
- `LITERAL-DELTA.json`: eight ordered replacements, each requiring exactly one occurrence. This permits the execution owner to construct only the new control copy from the pinned original producer without resending or modifying the original input.
- `SOURCE-PROOF.json`: exact source, receipt, helper and readback checks. Python and native execution are explicitly NOT_RUN.

## Execution interface, currently unadmitted

The future invocation is the original Python command with two additional required arguments:

```text
/usr/bin/python3 <Q>/synthetic_notes_reconciled.py create-folder
  --fixtures <cohortRoot>/inputs
  --evidence <cohortRoot>/rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c
  --account-id <the pinned explicit account ID>
  --deadline-utc <original active deadline>
  --correction-plan <Q>/CORRECTION-PLAN.actual.json
  --correction-plan-sha256 <exact actual plan SHA-256>
```

`cohortRoot` is the existing fixed UUID cohort root. `Q` is its new `create-folder-corrective-control-02` directory. The native script is reused at the verified `folder-reconcile-control-01/native-notes.corrected.applescript` path. The original `inputs/native-notes.applescript` remains 06bb, and the original manifest remains 4e26; neither is overridden.

The current create-folder plan keeps the exact `CORRECTION-PLAN.actual.json` path. Later original operations use a separate immutable filename in the same Q, for example `CORRECTION-PLAN.create-note-F-RICH.actual.json`. The mode and fixture are CLI-enumerated; an asset must be in the pinned manifest, and simultaneous fixture/asset identifiers refuse. The 62 valid original operation identifiers map to distinct leaf paths. The actual create-folder plan is never overwritten for a later command. A later command still needs complete matching operation/deadline fields and its own authority.

At a later authorized dispatch, only `runtimeAdmission`, `rootAuthority` and `operation` are filled in the correction plan. `operation` must exactly match the command's mode, fixture, asset and Python-normalized active deadline. The execution owner supplies a fresh no-prompt permission check in the same no-H Aqua 501 Python chain, then same-PID execs this derivative. It also owns the unchanged resource, producer, protected-state, private-process-group and independent closure controls.

This publication has `runtimeAdmission=false`, `rootAuthority=null` and all operation fields null. It has no writer grant, current capacity claim, new folder ID, fixture acceptance or Notebook acceptance. Each later producer operation requires its own scope and actual evidence; no additional operation is admitted here.
