# Changes to the code

Every fix, addition or adjustment in this fork, so that a later change doesn't undo it unknowingly. For developers and
agents. [CHANGELOG.md](CHANGELOG.md) tells users what they would notice, and
[docs/FORK_DECISIONS.md](docs/FORK_DECISIONS.md) holds the major choices and what was ruled out. This file adds what must
not break.

- Add the entry in the same commit as the change.
- Before changing an area, read its entries here. Don't undo or revert what is recorded without the owner's approval.
- A bug fix comes with a test that fails if the bug returns, where that is possible. Name the test in the entry.
- Entries are grouped by area, newest first within each. Add a heading for an area that has none.

An entry looks like this:

```
### 2026-12-26: What was changed, in one line

- **Before:** what it did, or what went wrong.
- **Now:** what changed, and in which files.
- **Why:** the reason.
- **Don't break:** what has to stay true, and the test that checks it.
```

Changes made before 2026-12-26 are in the Git history, the changelog and the fork decisions.

## Apple Notes import and sync

### 2026-12-26: Restore twelve preserved regression tests

- **Before:** The package tests covered parts of cancellation, replay and rich import, leaving gaps at the app
  boundary, across process exits and after reopening stored notes.
- **Now:** NotebookKitTests adds six Apple Notes service and writer cases, a macOS XCTest child-process helper,
  two rich archive suites and two cases in RichNotesImportTests. NotesSyncRestartRecoveryTests adds two
  fresh-engine cases in NotesSyncKit. The previously opt-in concurrent writer and interrupted cancellation
  cases now start their own child XCTest processes automatically on macOS.
  AppleNotesTestHost starts and stops only its own children, gives each five seconds to exit, and keeps their folder
  and settings if an exit isn't confirmed. Product code is unchanged.
- **Why:** Exercise the real commit lock, permission loss, cancellation and restart while checking file bytes,
  receipts, outgoing claims, formatting and conflict copies together.
- **Don't break:** Only the current writer can commit. Preserve prior ACKs, uncertain sends, local edits, links
  and original assets.
- **Missing pictures:** On 2026-12-26 the project coordinator chose to keep the existing behavior. David
  has not yet reviewed this choice. RichNotesMissingResourceTests now checks that both notes enter the
  completed batch receipt, the affected note keeps its text and original archive, and its companion file
  records `missingEmbeddedResource`. Preparing the same manifest again must leave the files unchanged
  and request no new export. The alternative was to leave the affected note unacknowledged so sync
  would retry it. That could repeat on every sync if the picture never arrives.
