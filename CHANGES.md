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

## Editor

### 2026-12-27: Keep typing in a plain Hebrew paragraph local

- **Before:** after TextKit handled an edit, the editor asked it to regenerate glyphs, lay out and redraw the
  restyled lines. In bidirectional text that second request could lay out the rest of a long note.
- **Now:** `EditorController` saves the character range before attribute fixing can widen it through the newline.
  It skips the extra request only for one restyled Markdown paragraph that was plain before and remains plain.
  It checks the edited line for stored controls, including hidden stars left by a horizontal rule. Replacing all
  the old content leaves no characters to check, so it refreshes. A line break, missing or repeated edit capture,
  marked input (including UIKit replacement commits), unsettled animation or pending work also keeps the refresh.
- **Why:** `daa8fc1f2` fixed a table whose source stayed hidden when Backspace reopened it. `964500df3` uses
  the same queue to hide marks when folding finishes. Both still need fresh glyphs.
- **Don't break:** lists, checkboxes, headings, lines with any mark or link, table source, embeds, metadata and
  AsciiDoc still refresh. Preserve queued ranges, Undo and Redo, composition and mixed-direction selections.
  `PlainParagraphGlyphTests` checks the edit decision and bounds glyph and layout calls in a 200-line Hebrew note.

## Assistant (Navon)

### 2026-12-26: Navon's fixes for the first message, for saving a provider and for too little address space

- **Before:** the first message after an install could freeze the app for good and be lost: 6 of 8 fresh installs
  froze. Saving a provider or a home server showed an error, changing a chat's look jumped to its first message, and a
  message failed when many tools were installed. The private Navon also lacked the public one's guard for too little
  address space.
- **Now:** the lock names Navon `71f75dfbb`, which has all of these. After the first fix, 13 of 13 fresh installs sent
  their first message.
- **Why:** two threads of the assistant waited for each other while it saved a setting.
- **Don't break:** don't move the lock to a Navon without these fixes, `integrate-1222` of 2026-12-26 among them: it
  lacks the address space guard. The tests are in Navon: `AgentDiagnosticsConfigurationLockTests` and
  `HanlinHostCatalogEffectRevisionTests`. The guard has none.

### 2026-12-25: Navon comes from its private repository, with prepared parts of its own

- **Before:** the lock named a public Hanlin revision with the old interface.
- **Now:** `Tools/Hanlin/HanlinSDK.lock.json` names `davidpovarsky/hanlin-ai-private` and
  `Tools/Hanlin/ORIGINAL-INSTALLER.json` the same revision. `install-original.py` and `native_artifacts.py` are that
  revision's own.
- **Why:** the new interface is only there. See `docs/FORK_DECISIONS.md`.
- **Don't break:** both files always name the same revision. Nothing of Navon's source goes into this public repository.
  A Navon commit can be locked only when its prepared parts match it: the 16 inputs in Navon's
  `Scripts/SDK/native_artifacts.py`, and the sources listed in `HanlinNodeHostSupport`. `prepare-app.py` refuses it
  otherwise, so don't get around that check.

## Opening

### 2026-12-27: The pencil writes on the icon's page when Notebook opens

- **Before:** a full launch on iPhone and iPad showed a white screen, from a generated launch screen.
- **Now:** `AppOpening.swift` draws the opening in a window of its own above the app and `AppOpeningArt+Notebook.swift` is
  Notebook's drawing. `AppOpeningDelegate` there hears what opened the app. The launch screen is in
  `Config/Info.plist` with the `LaunchBackground` colour.
- **Why:** the owner asked for an opening that suits each app. See `docs/FORK_DECISIONS.md`.
- **Don't break:** `UILaunchScreen` has to stay in `Config/Info.plist`: without it iOS runs the app in a small frame. The
  opening never plays when the app is launched with arguments, as tests do, and leaves after six seconds whatever
  happens. `AppOpening.swift` is the same file in every iTorah app. It has no automatic test.

## Release

### 2026-12-27: The release scripts ask which folder to use

- **Before:** they fell back to `/Users/m1/builds/notebook-hebrew-release-20261127`, which is no longer on the Mac.
- **Now:** `Tools/Release/Notebook/release_config.py` stops unless `NOTEBOOK_RELEASE_ROOT` names the build's own folder.
  The README there says what goes in it and how the last two builds were made.
- **Why:** an old folder can hold a profile that lacks an entitlement the app needs.
- **Don't break:** no default folder. It has no automatic test.

### 2026-12-26: Signing stops when an entitlement the app asks for is missing

- **Before:** the release scripts signed the app with the release root's `required-entitlements` alone. An entitlement
  added in `Config` and not there went missing from the build without a word, as the address space the mini apps' engine
  needs to start would have. The names of the profiles were written into the script.
- **Now:** `check_app_entitlements` in `Tools/Release/Notebook/release_config.py` compares that file with the app's own;
  `release_preflight.py` and `sign_and_export.py` call it. The names are read from the profiles.
- **Why:** without `com.apple.developer.kernel.extended-virtual-addressing` Notebook quits seconds after it opens on an
  iPad.
- **Don't break:** the check runs before anything is signed. It has no automatic test.

### 2026-12-26: A release build uses zstd 1.6.0

- **Before:** `Package.resolved` names 1.5.7, for the Maktabah revision the manifests name.
- **Now:** nothing in the code changed; `Tools/Release/Notebook/README.md` says why a build moves it.
- **Why:** the Maktabah revision in `Tools/Torah/TorahCorpus.lock.json`, which a build with the Torah library uses, asks
  for exactly 1.6.0.
- **Don't break:** don't force 1.5.7 on a build that uses `prepare-corpus.py`; the packages wouldn't resolve.

## Add-ons

### 2026-12-27: The add-ons open in a sheet, with only Close and Search on top

- **Before:** a full screen with Hanlin's own toolbar: add, a menu of actions, order and windows, and the close button
  in the middle of them.
- **Now:** `notebookMiniAppsSheet` in `NotebookHanlinApplication.swift` presents a sheet of a form's size, and the catalog gets
  `showsManagement: false` (new in the Hanlin SDK, pinned in `HanlinSDK.lock.json`). Close is at the leading edge and
  adding an add-on is a button below the grid. Selecting several, Photo Study, Shared Items and the order and windows
  of the MiniApps app are not offered here; each add-on's own menu still has its information and Delete.
- **Why:** David asked for a sheet without the menus, and for Close at the side. This replaces the full window of
  4e23bdb1 (2026-12-17), which a UI test had required.
- **Don't break:** keep the form's size; a page-sized sheet fills an iPad held upright, like the full screen it
  replaced. `showsManagement` is true by default, so Navon's and MiniApps' own screens keep their toolbar. An
  add-on itself still opens full screen. Test:
  `NotebookHanlinNativeMiniAppsTests.testTheAddOnsAreASheetWithOnlyCloseAndSearchOnTop`,
  `HebrewLocalizationUITests.testHebrewAddOnsOpenInASheetWithoutMenus`.

### 2026-12-27: Add-Ons on selected text and in the writing bar

- **Before:** add-ons opened only from the ⋯ menu and the toolbar, and never got anything from the note.
- **Now:** Add-Ons is last in the menu of selected text (`EditorController+UIKit.swift`) and a tool of the bar above the
  keyboard (`WritingTool.addOns`, after Attach; it joins a bar you changed too). Both go through
  `EditorController.openAddOns` and the window's `NotebookWorkspaceExtension.openingText` to the same screen of add-ons
  as before. With words selected, it shows the add-ons that open with a text, and the one chosen gets them.
- **Why:** David asked for it, with the add-on connected to the text selected.
- **Don't break:** the add-on gets a copy of the words selected, without their Markdown, and no more of the note, and no
  way to change it. The action in the ⋯ menu and the toolbar still passes no text. Which add-ons take a text is theirs
  to say (`acceptsTextInput` in the Hanlin SDK). Tests: `AddOnsTextTests`,
  `NotebookHanlinNativeMiniAppsTests.testTheAppsOfferedForSelectedTextOpenWithIt`.

## Apple Notes sync

### 2026-12-26: A failed read no longer empties the list of changes waiting to be sent

- **Before:** the sync settings cleared the waiting changes, their undo and an interrupted send before every read. If
  the read then failed, it looked as if nothing were waiting.
- **Now:** `AppleNotesSyncOutboxPresentation` in `AppleNotesSyncSettings.swift` keeps the last known state of a
  destination until a new read succeeds. When a read fails, the settings offer Reload Queued Changes. Carried over from
  PR 11.
- **Why:** a failed read is no evidence that a send has ended, and starting another one could send a change twice.
- **Don't break:** syncing, turning sync on or off, changing its direction, undoing and resuming wait until the queue is
  known. The outgoing read finishes before the incoming one starts, because both take the same lock. A late answer for
  another destination or an older read is ignored. Tests: `AppleNotesSyncCheckpointBridgeTests`.

### 2026-12-26: Check what the Shortcut receives after a manual resume

- **Before:** AppleNotesAutomaticDestinationTests.swift treated any reply to an older notification as a new claim.
- **Now:** The test checks the empty `wait` reply, the live lease and the saved checkpoint before the fresh request.
- **Why:** Commit `e1f3d16b` made this the intended reply. The SDK test
  `NotesSyncBatchTests.testObsoleteNotificationWaitPreservesLedgerAndFreshContinuation` checks the strict engine
  rejection and the unchanged ledger behind that reply.
- **Don't break:** Only the fresh trigger may claim the next batch. Replay must leave exactly 338 distinct notes.
  See `testSavedBatchIsVisibleAndFencedManualResumeCompletes338WithoutDuplicates`.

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

## Locations in the sidebar

### 2026-12-27: One location per folder after an update, and none blank without a reason

- **Before:** an update of the app moves its Documents folder. At launch the Apple Notes folder in it was looked for at
  its new address while its location still had the old one, so it was added again, once per update. Adding it also
  started a second lookup that read the other locations without following their bookmarks, which on iOS give the access:
  iCloud Drive could be read as empty. The iPad's sidebar showed nothing under a location that was still being read, was
  empty, or couldn't be found.
- **Now:** `followMovedLocations` in `Workspace.swift` moves the locations' addresses at launch, before anything is
  added, and `Location.merged` leaves each folder once, there and after every lookup. A lookup started before the
  bookmarks have been followed follows them too. `LocationSurvey` counts a folder that isn't there as one Notebook can't
  read. `PadBrowser.swift` shows the spinner, Empty or Choose Again.
- **Why:** David's iPad had six "Apple Notes" and a blank iCloud Drive (TestFlight, 2026-12-27).
- **Don't break:** merging changes the list only, never a file, and keeps the first location's ID and a bookmark. Tests in
  `LocationTests`: `testAFolderIsKeptAsOneLocation`, `testALocationAddedAtLaunchFollowsTheOthersBookmarks` and
  `testALocationNotebookCantReadIsMarkedUntilItIsChosenAgain`. The new address at launch runs on iOS only and has no test
  of its own beyond `MovedFolderTests`.

## Building

### 2026-12-27: Say which `beep()` is meant

- **Before:** A partial Mac build could stop at CalendarPanel.swift with "ambiguous use of 'beep()'". The SDK's
  curses.h has a `beep()` too, and it is only in sight when certain files are compiled together.
- **Now:** Calls that don't return the result say `NotebookKit.beep()`. The sound and when it plays are the same.
- **Why:** Ours returns nothing and the C one a number, so both fit a call on its own. `return beep()` in a function
  that returns nothing fits only ours and is left as it was.
- **Don't break:** Write `NotebookKit.beep()` in new calls. No test: only the compiler can meet this.

## Folder to-dos

### 2026-12-27: Keep row actions with the to-do that supplied them

- **Before** A different checkbox could inherit the check, Mac selection or title editor
  of one that moved. A second action could reach an older blank, a failed move's neighbour
  or an older completion. A partial Undo of Move to Note could offer a duplicating Redo.
- **Now** The list matches held rows by reference. A retained check and a live neighbour
  can occupy separate slots even when their original row IDs coincide. A new blank's
  dismissal ends Delete or Tick. An ordinary action needs a successful addition and its
  actual position. A predicted move destination refuses actions until read back. A partial
  Undo can leave a copy in each file, but cannot repeat the move. Reading a note with
  no open to-dos skips its digest.
- **Why** The position shown while a write is pending, and the words on a line after
  a refresh, can both belong to someone else's checkbox.
- **Don't break** Keep the existing new-title commits and the separate one-use check for
  dropping an empty addition. Never pass an ordinary Delete or Tick through after that
  drop. Follow the selected occurrence across a refresh or clear the selection. Only
  enable Redo of a move after both files are in the required state. Keep the full-file
  checks for both the source and destination.
- **Limits** If the folder index was already stale when a blank was added, the existing
  title session can still write an older blank at the estimated line. Keep the safeguard in
  `testTwoEditsToTheOlderTwinCannotTransferTheDrop`. A later shift must never transfer
  the title session. Hashing during editor writes and repeated scans of large notes
  still need measurement on a Mac.

### 2026-12-27: Check Undo and Redo for a repeat beside an older completion

- **Before** The test ticked and deleted in the same event but expected Undo to restore
  only the deletion. With an open occurrence already above, the earlier implementation
  also undid the tick on the older completion below. Both results had the same byte count.
- **Now** The test waits for the tick's Undo group to close before Delete. Undo must restore
  exactly the checked note and Redo must remove only that occurrence. Separate tests cover
  a single group, a plain tick without Delete, and two deletions that move matching rows.
- **Why** The three seconds keep the row visible. Undo groups follow events. The line
  tracking change already uses the actual completion for Undo and the starting row for Redo.
  Reopening the older completion instead put a done line between it and the open occurrence,
  so Redo used to insert another open occurrence.
- **Don't break** Compare the full bytes, including CRLF, the older row's details and
  the missing final line break. Undo of a deliberately grouped pair restores the original
  note. Undo of a separate Delete leaves the tick in place.

### 2026-12-27: Follow a listed to-do when an earlier edit moves its line

- **Before** Two quick actions could reach the wrong checkbox before the list caught up.
  For example, delete Start, then delete Call with Home under it. Another Call with Work
  under it could have moved onto the old line and been deleted instead.
- **Now** A listed row carries the note version it came from. After each successful file
  or editor change, Notebook records where lines went in or came out, including details
  and blank lines. At the next write it checks the words and traces both positions back
  to the same line in the same note. Undo in the editor and in the file both use the
  insertion point actually chosen, even if an anchor moved. If a listed row cannot
  be placed, the usual refusal leaves the note alone.
- **Why** The list can still show the earlier positions for a moment. Using the version
  each row came from lets old and freshly read rows share a remembered edit without
  applying a shift twice. Undo can return to an earlier version. Failed writes add no shift.
- **Don't break** A repeat can put its open successor on the old line. The checked row
  still uses the completion verified by its tick. Record the deletion at that verified
  line, keep the next occurrence and restore the exact deleted block on Undo. Keep the
  separate checks for dismissing a newly added blank. A failed write must leave no
  history even for the bytes it tried to write. Remember removals even when they return
  the note to an earlier version. Clear remembered edits with the history.
- **Limits** At the next new step after 512, history resets across all notes. Older
  versioned references refuse until replaced by fresh rows. Outside edits supply no
  shifts. A disconnected row can follow a unique line only if it had no known twin
  and the history contains no removal in that note. This can also refuse a valid action
  after an unrelated removal. Remember ambiguity when a rename makes a twin. Identical
  byte histories and outside replacements that look like a surviving unique line cannot
  be distinguished. Ordinary actions do not verify every line underneath. Legacy
  references without a version or an addition still use the earlier lookup.
  Repeated ticks and actions through a different copy of a repeat without its saved tick
  can still address the open occurrence. Whole-block checks for ordinary rows remain deferred.

### 2026-12-27: Delete the completed repeat while its row still shows a check

- **Before** Delete on a just-checked repeat could remove the next occurrence and end the series.
- **Now** For the three seconds the row stays checked, Delete and Not Done use the same saved tick.
  Delete takes only the completed occurrence and its indented lines. Undo restores them and Redo
  removes them again. A queued action waits for the tick. If the tick failed, there is no new
  completion to remove. Follow the actual completed line through recorded changes and
  check its details. Without a connected history the line must have been unique when
  ticked and still be unique, with the same details and no recorded removal in that note.
  A missing or replaced tick, an ambiguous or missing completion, or changed details
  mean a beep and no edit.
- **Why** The next occurrence can reuse the row's line and words, even after a reread. If the
  note still matches the digest saved after the tick, its recorded line identifies the completion
  even beside a twin. Otherwise, check the line and its details inside the edit so that ticking
  another to-do or typing elsewhere can move the first completion without blocking the action.
- **Don't break** An unchecked row with those same words still acts on the open occurrence.
  Keep the menu, accessibility and Mac Delete paths together. Consume the displayed tick
  once. Deleting its parent, undoing the tick in the editor or replacing the block must
  never let it borrow an older matching completion. Undo and Redo use their own saved
  reference. Editing and rescheduling still use ordinary references.

### 2026-12-27: Distinguish identical to-dos on separate lines and handle deletion at EOF

- **Before** Renaming or ticking one checkbox could redirect a later action on an identical
  checkbox. Deleting the final block without a line break could crash after writing the file.
- **Now** Workspace+Todos looks up edits by normalized path, original line and raw checkbox text.
  A successful file write still counts when the old line no longer exists.
- **Why** Rows on different lines can have identical words. The line distinguishes them while
  they stay put, both before and after the list is read again.
- **Don't break** Keep quick changes through an old row, repeat receipts, the blank safeguards
  and exact Undo and Redo of the final blocks covered in TodoListTests.
- **Original limit** The key didn't follow a row when Notebook itself added or removed lines above it.
  A change through the old row and another through the reread row could then disagree about which
  to-do had changed. Of 279,995 generated sequences, 509 regressed at this step. There were 455
  refusals and 54 wrong changes, 39 of them deleting or replacing text. Overall wrong changes went
  from 20,203 to 2,574 and crashes from 21,938 to none. The sequences favour identical to-dos and say nothing about how
  often it happens in use. All 509 pass with the line tracking above. The separate stage 2 proposal
  to compare whole blocks before writing was put off on 2026-12-27.

### 2026-12-27: Keep a failed blank addition from deleting an older to-do

- **Before:** Dismissing a new blank queued a deletion even if its write failed. The nearest identical
  checkbox and its indented text could go without Undo. Cleanup could remove an existing empty note.
- **Now:** TodoEditing keeps the addition through title and date changes. A later write updates its
  record only if it started with the recorded text and edited the recorded line. A mismatch permanently
  disallows dismissal. Workspace+LooseTodos can drop a blank once, only on that line in unchanged text
  with no words or indented content. The same check applies to open editors and loose to-dos. A file
  replaced with identical text is indistinguishable. Only a newly made folder note left empty by a
  successful deletion can go. Its removal refreshes the index once.
- **Why:** Even a single matching blank can belong to someone else. An unrelated text change now leaves
  the blank in place. A refused file deletion asks TodoList to rebuild from its snapshot. For an open
  editor, hide the row only after deletion succeeds because an unsaved row can be absent from that
  snapshot. The late-read filter also rechecks loose rows on expiry.
- **Don't break:** Keep immediate dismissal, retries, existing empty files and editor Undo. FolderTodosTests
  covers `testQueuedDropAfterFailedAdditionKeepsExistingBlankAndItsText`,
  `testTwoEditsToTheOlderTwinCannotTransferTheDrop`, `testDismissTwiceLeavesTheOlderTwin` and
  `testClosedEditorWithSaveOnHoldCannotDropABlankOnDisk`.

### 2026-12-27: Recognize a late reading of a discarded blank to-do

- **Before:** The first read of a new checkbox could put it back after dismissal. Its date differed from the
  one shown before the write. Reapplying a deletion could also hide an identical row on another line.
- **Now:** Workspace+FolderTodos.swift records the inserted line and file date under coordination. TodoList.swift
  filters that exact blank row on a read and rechecks a matching version after ten seconds and any active read.
  The recheck accepts both `/var` and `/private/var`, just as the filter does. An exact key lookup could leave
  the replacement hidden. Both expiry tests check that the initial read actually hid the row.
- **Why:** Guessing from the first read could hide a real replacement. With no known date a ghost can briefly
  show. An identical replacement with the same date must not stay hidden indefinitely.
- **Don't break:** Preserve words, lines underneath, other checkboxes, quick reuse and editor Undo.
  FolderTodosTests covers `testReadingTheAdditionAfterDroppingANewTodoDoesNotShowItAgain`,
  `testExternalReplacementAfterDrop`, `testIdenticalReplacementIsRecheckedWithoutAnotherRead`,
  `testIdenticalReplacementExpiresAcrossPrivatePathAlias`,
  `testDroppingOneBlankKeepsItsTwin`, `testOlderCheckboxCannotConfirmNewAddition`,
  `testQuickReuseKeepsTheNewEdit` and `testEditorUndoRestoresDroppedRow`.

## Saving notes

### 2026-12-26: Wait for the save queued behind the recovery copy

- **Before:** The suspension check could run after the copy callback while the original save was still in flight.
- **Now:** NoteDocumentTests.swift uses one bounded wait for exactly one report and an empty writer set.
- **Why:** The callback reports that the copy is safe. The queued save can finish later.
- **Don't break:** Keep exactly one notification, one copy with the exact text and no outstanding writer in
  `testANoteTriedAgainInFrontIsKeptAsNotebookGoesOutOfSight`.

## Files in iCloud

### 2026-12-27: A download shows how far it is around a square that stops it, as in Files

- **Before:** on iPhone and iPad a row showed a plain spinner. The percentage came from `NSMetadataQuery` alone, which
  often finds nothing for files outside the app's own iCloud container, so the circle meant for it hardly ever showed.
- **Now:** `DownloadProgressRing` in `UI/iOS/FileRows.swift` draws a circle that fills, with a square in it; a tap stops
  the download. `ICloudDownloads` asks a `UIDocument` open on the file for its progress first and the query second.
  Until either knows, a short arc goes round.
- **Why:** David asked for what the Files app shows. `Progress.addSubscriber(forFileURL:)` would be more direct, but
  Apple has it on the Mac only.
- **Don't break:** `DownloadingDocument` never writes and never puts up an alert. A stop drops only a file that hasn't
  come down, and shows the cloud again, not a failure. The ring stays left to right, or it would start at the bottom in
  Hebrew. Tests: `ICloudDownloadTests`. Real iCloud progress and stopping can only be tried on a device.

## Folder scans

### 2026-12-27: Keep a late scan from replacing a newer folder listing

- **Before:** A completed refresh cleared its ID. An older scan could put back deleted entries, including
  children of a folder removed by a parent scan.
- **Now:** SearchIndex.swift retains the newest request per folder while scans overlap, including folders
  visited in a deep scan or recursively removed from the index. A rebuild starts a fresh generation.
  It also tracks completed listings so a stale parent removal preserves a recreated child and its ancestors.
  A request for a missing folder must still allow removal.
- **Why:** Independent walks can return out of order. Only a newer listing of the same folder or its removal
  supersedes a scan. A shallow parent listing does not read a child's files.
- **Don't break:** Keep unrelated edits and both orders of deep and direct scans. SearchIndexTests covers
  `testAnOlderFolderScanCannotBringBackADeletedNote`, `testShallowParentScanLeavesExternalChildEditIntact`,
  `testLateDeepParentScanRespectsNewerChild`, `testLateChildScanRespectsNewerDeepParent`,
  `testLateChildScanCannotRepopulateDeletedParent` and `testLateParentRemovalKeepsRecreatedChild`.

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
- **Pre-existing cases left alone:** folder moves, a second same-named note also missing from the index
  and AsciiDoc `link:link[...]`. Quick Redo of a whole folder move is reproduced on
  `fix/stage5-folder-move-links-20261227` (`b350a2fc`). Never merge that branch as it stands.
  Reusing the single-note approach was rejected because it could send a link to the wrong note.
  A safe fix would remember only the links the last Undo changed and verify that the file is still
  the same one before writing.
