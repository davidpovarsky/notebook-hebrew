# Isolated native Notes QA — 10 December 2026

These QA-only workflows adapt the unchanged shipping 172-action Cherri graph. They do not replace `Notebook Notes Sync` or `Notebook Notes Resume`, publish a catalog entry, alter the original SDK, or touch a production sync configuration. All new actions have deterministic UUIDv5 identities in the fresh scope namespace. Existing manual-path actions keep their original stable UUIDs and payloads, except for the QA bundle/name and explicit native title filters.

## V1 blocked — do not run any v1 QA artifact

Native inspection at 17:11:21 UTC showed **All**, three **Name contains** rows and **blank values** in the imported inventory42 Find Note card. The workflow was **not run**. All three v1 QA artifacts reuse this unqualified predicate helper. Their signed bytes, source and original structural receipts remain preserved as rejected evidence. See [native-v1-rejection.json](native-v1-rejection.json) for the workflow UUID and screenshot hash.

Compiled payload parity established only that Cherri emitted the authored raw parameters. It did not establish native semantics. This failure does not by itself show a shared compiler or production172 defect. Correction requires the canonical schema of a genuinely native-authored synthetic Find action, a separately named v2 artifact, and native inspection of nonempty exact values and join logic before the metadata-only inventory may run.

## Scope and artifacts

The exact synthetic contract is in [scope.json](scope.json). Native Notes IDs are retained by the Notes worker; a scripting ID is not assumed to be a Shortcuts FolderEntity.

| Workflow | Actions | Intended acceptance |
| --- | ---: | --- |
| Notebook QA edd324e7 inventory | 42 | Native exact-title search; exact folder; count 3 and all three distinct titles. No Notebook call and no note-content export. |
| Notebook QA edd324e7 scoped manual | 175 | Current direct WebArchive handoff into the isolated QA app, with the same inventory guard before checkpoint/prepare. Nonempty outbox stops the workflow. |
| Notebook QA edd324e7 create append | 69 | Native Notes text creation and one append to the returned native note, with readbacks and retry refusal. No Notebook action or ACK. |

The signed and unsigned files are versioned under `artifacts/`; exact hashes and compiler/signing receipts are in [receipt.json](receipt.json). The selected 69-action probe starts its content with the exact title as well as setting Native Name. An earlier unrun probe artifact remains only in the evidence directory and must not be deployed.

## Native operator sequence

1. Keep the shipping 172/4 workflows and the preserved legacy originals untouched. Confirm Mac disk availability before copying the small QA artifacts. The native Notes worker owns the GUI; no compiler or archive job belongs on the constrained Mac1 volume.
2. Read back the three fixture titles and their exact fresh folder. After the v1 defect is corrected and native scope accepted, import the new **inventory** workflow by its separate versioned QA name and exact canonical filename; the native preview derives its name from the filename. Inspect every nonempty exact Find Notes predicate and join logic before running the metadata-only inventory gate. Its `QA_INVENTORY_SCOPE_PASS` result accepts scope metadata only; it says nothing about WebArchive fidelity or app writes.
3. Before the **manual** workflow, verify the actual isolated app's full source SHA, bundle identifier `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`, App Intent registration and separate destination/configuration. The planned baseline is `f0b1de974750e5430bdfc747a3568e60aaba4f57`; root must record any newer tested exact source. Configure and read back **batch size 1** and **syncDirection importOnly** only in that new QA configuration. The service default is both; the guard against a nonempty outbox does not replace this configuration requirement. Trigger only the separately named QA workflow. Do not use the QA app Sync Now, Resume, recovery or restart controls: their existing fixed-name URLs route to the installed production Notebook Notes Sync workflow. On macOS the optional continuation handler has no installed auto-dispatch implementation; do not infer iOS continuation acceptance. Never reset an existing ledger or clear an unexpected outbox to make the test pass.
4. Record each actual reservation and durable commit independently. Three notes in one batch do not establish three-batch acceptance. The manual graph retains checkpoint, metadata inventory, prepare, reservation mapping, heartbeats, native Repeat Item → original WebArchive → named IntentFile, commit ACK and continue ordering. No iOS notification Receive/Complete behavior is credited on macOS. A nonempty outbox fails before the retained outbound branch can create or append a note.
5. Before **each create/append probe attempt**, the native fixture owner must read the **entire exact fresh probe folder by its known native ID** and confirm it is empty. If any note exists, including a misnamed or partial result of an interrupted attempt, do not run the probe again. Read back and retain the partial result. No automatic retry is allowed.
6. Inspect the imported Create Note action. Native Name must be `NBQ edd324e7 04 Outbound text`; Contents must contain that title and the exact CREATE marker; Folder must visibly be **Ask Each Time**. If an action or field is unknown, missing or defaults to another folder, stop. When the native folder picker appears, select only `Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7` and capture that selection. No guessed FolderEntity, default destination, settings change or additional permission expansion is permitted.
7. The probe refuses a preexisting exact-title note after a readback, creates once, verifies its returned title/folder/body, requires exactly one CREATE marker and zero APPEND markers, appends only to that returned native note, then performs a fresh exact-title query and verifies both markers exactly once. Its final PASS string is emitted only after those readbacks. Independently record the actual native note ID and marker counts. A command exit code alone is not capability acceptance.

The probe uses the original approved compiler's native action support and the recorded macOS 27 Notes toolkit parameter schema (`CreateNoteLinkAction`: name/contents/folder; `AppendToNoteLinkAction`: operation/entity/text). It is a separate native capability probe. Its source does not establish that the shipping outbox, full-body replacement, rich outbound attachments, or iOS-specific APIs work. Folder binding and all runtime behavior remain open until the native editor, picker and readbacks are observed.

## Reproducibility and structural checks

Approved compiler source: `174bddee87313445c3ce16e2e27af696bbe118f5`. The GCP-only clean rebuild reports `v2.3.1-p10r15-trigger-preview.1`. Its new Linux binary hash differs from historical build hashes and is recorded separately. No compiler source or original iTorahShortcutsKit pin was modified.

From this directory:

```sh
python3 -B generate.py
python3 -B generate_probe.py
python3 -B test_scoped_qa.py
```

Compilation uses the real pinned Cherri CLI with `--skip-sign --derive-uuids`; signing uses its existing `--hubsign --share=anyone` route. Tests compare the actual compiled plist action payloads and disabled-trigger header with the authored graphs, verify scope gates before every app call, preserve the original ACK/file order, reject malformed filters, block a nonempty outbox and require append to the creation result. The 7 structural methods passed; the changed probe's 2 affected methods were revalidated after the title-content adjustment. Native import, execution, attachment fidelity, multi-batch recovery and device acceptance are not claimed by these checks or by signing.
