# SDK checkpoint bridge candidate — 1.5.2

This candidate contains **127 actions**. It retains the selected-note PDF/PNG,
outgoing create/append and commit actions from the accepted 134-action source.
The checkpoint reader now calls Notebook's read-only `checkpointSync` operation.
Seven external-checkpoint save/conversion/readback actions are removed.

Notebook's existing NotesSyncKit session ledger is the checkpoint owner. Commit
already durably saves that session before returning its ACK. The new reader
returns only its schema, session, manifest revision, cursor, lease and receipt
identifiers. It returns empty only for a destination without a session; an
invalid existing session fails explicitly. The original `continueSync` verifies
the committed envelope against the durable session before requesting any next
batch. The reader never consumes the outgoing queue.

This change addresses an observed native macOS case in which a saved external
checkpoint disappeared several minutes after a file-only Shortcut had finished.
Notebook did not participate in that reproducer. The exact cleanup actor remains
under diagnosis; this source does not assume its cause.

Export folders remain temporary transport for the selected batch. Notebook
copies and verifies their bytes before committing the imported content. Their
continued existence is not a checkpoint or recovery requirement.

## Installation and compatibility

Use the matching **1.5.2 / 2026120102** app built from the final integrated source.
Older 1.5.1 apps do not expose the saved-checkpoint action. Replace the older main
Shortcut and retain the name **Notebook Notes Sync**. Keep the Resume companion's
original name and disable duplicate older automations.

Choose the destination in Notebook first. If the system's default Shortcuts
folder is unavailable, edit the first Create Folder action to use a local folder
you can access. That folder is used only for export staging. Run once manually
and grant the ordinary Notes, Notebook and Files permissions.

The existing SDK session continues from the selected destination. A leftover
external `checkpoint.json` is no longer used; this source does not delete it.
Do not reset or manually edit Notebook's state files. If an old external run
might still be active, stop that run before using Notebook's confirmed recovery
control. A stale heartbeat alone never releases an uncertain writer.

## Verification status

`check_source_contract.py` checks the exact source delta, installed-intent
descriptor, retained output dependencies and removal of the external checkpoint
dependency. It does not compile, sign, import or execute a Shortcut.

Two focused Apple service tests passed on exact app source
`1e6abbfbd22de34eef7d9ee634ec7a50000662ba`: durable read/reopen/next selection
without an external file, separate outgoing state, destination binding and
corrupt-state refusal. They belong to the single seven-case host run in the
[combined 30-case acceptance](../../../Documentation/QA/Notes-Sync-Controls-Integration-20261201.md).
Actual signed 127-action import, matching-app execution and delayed replay remain
separate gates.
