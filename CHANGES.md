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

## Apple Notes sync

### 2026-12-26: Check what the Shortcut receives after a manual resume

- **Before:** AppleNotesAutomaticDestinationTests.swift treated any reply to an older notification as a new claim.
- **Now:** The test checks the empty `wait` reply, the live lease and the saved checkpoint before the fresh request.
- **Why:** Commit `e1f3d16b` made this the intended reply. The SDK test
  `NotesSyncBatchTests.testObsoleteNotificationWaitPreservesLedgerAndFreshContinuation` checks the strict engine
  rejection and the unchanged ledger behind that reply.
- **Don't break:** Only the fresh trigger may claim the next batch. Replay must leave exactly 338 distinct notes.
  See `testSavedBatchIsVisibleAndFencedManualResumeCompletes338WithoutDuplicates`.

## Saving notes

### 2026-12-26: Wait for the save queued behind the recovery copy

- **Before:** The suspension check could run after the copy callback while the original save was still in flight.
- **Now:** NoteDocumentTests.swift uses one bounded wait for exactly one report and an empty writer set.
- **Why:** The callback reports that the copy is safe. The queued save can finish later.
- **Don't break:** Keep exactly one notification, one copy with the exact text and no outstanding writer in
  `testANoteTriedAgainInFrontIsKeptAsNotebookGoesOutOfSight`.

## Links and file moves

### 2026-12-26: Restore a missing link target on quick Undo and Redo of a single note move

- **Before:** Redo could miss a note while Undo's two refreshes left both paths absent from the index.
- **Now:** Workspace.swift retains the known source entry with the move. Workspace+Links.swift and LinkUpdate.swift
  use it only if the source is missing from both the raw index and the settled snapshot, then apply recent link text.
  An arrival with no known or carried source clears the former occupant. SearchIndex.swift has a DEBUG refresh gate.
- **Why:** A destination can be reused, and settling can remove a newer indexed entry. Neither should revive old links.
- **Don't break:** Keep indexed targets, aliases and inverse edits. LinkFollowingTests.swift covers
  `testRedoFollowsLinksWhileUndoIsStillIndexingTheRestoredNote` and
  `testLinklessSourceDoesNotNominateAReplacementForLinkEdits`. LinkUpdateTests.swift checks candidate URLs in
  `testSettlingCannotReplaceAnIndexedSourceWithOlderLinkText` and
  `testUnknownArrivalCannotInheritThePreviousOccupantsLinks`.
- **Pre-existing cases left alone:** folder moves, a second same-named note also missing from the index,
  late older scans in `newestRefresh` and AsciiDoc `link:link[...]`.
