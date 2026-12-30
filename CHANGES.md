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

## The iPhone's first screen

### 2026-12-27: A blank new note never shows on the screen you go back to

- **Before:** going back from a new note left empty waited half a second and only then took it off the first screen, so
  that you saw it go. Its "Untitled" card came in with the screen, pushed the folders down and went again. A blank
  handwritten note stayed on the lists until its file was gone.
- **Now:** a note made a moment ago leaves the lists before the screen comes. The open new note has no card on the iPhone
  until something is written in it, so a swipe back held partway doesn't show it either.
- **Original files touched:** `Workspace.swift` only, at the lines marked "Fork": `throwAwayLeftEmpty` (one line, which
  keeps the half second for older notes), `leaveNewHandwrittenNote` (four lines, the same calls `throwAwayLeftEmpty`
  makes; they are private to that file) and `recentCardURLs` (one line). The rule itself is in our own
  `Workspace+FirstScreen.swift`.
- **After an upstream merge:** check that these lines are still there, and run `NewNoteGoingBackTests` on an iPhone
  simulator.
- **Why:** David asked for it after the simulator round of 2026-12-27 (3 of 10 tries showed the card). The half second
  comes from upstream (`3a31f507`) and stays for an older note you emptied, whose card was there before.
- **Don't break:** what is written stays, and a note that can't go, or was written in meanwhile, comes back to the
  lists. Tests: `NewNoteGoingBackTests` (iOS), `EmptyNoteTests`.

### 2026-12-27: The Inbox is shown in Hebrew

- **Before:** the folder Notebook makes for new notes was "Inbox" in the Hebrew app: in the list, under a note's card
  and as the folder's title. Settings called it "תיבת דואר נכנס", a mailbox, until the folder was made.
- **Now:** that one folder is shown in the app's language, "פתקים חדשים" in Hebrew. Where the folder is Notes
  (`inboxFolder`) it is "פתקים". Move To, Settings and the share sheet say the same.
- **Original files touched:** `Workspace.swift`: `folderName` (one line added), `moveTargets` and `defaultFolderChoices` (the
  name in one line each). `Workspace+Sharing.swift`: the folder's name in one line. The name itself is in our own
  `Workspace+FirstScreen.swift`, and the words are in the Hebrew strings.
- **After an upstream merge:** a new place that shows a folder by `lastPathComponent` would say "Inbox" again.
- **Why:** David asked for natural Hebrew on the first screen.
- **Don't break:** only what is shown changes. On disk, in links and between devices the folder stays "Inbox". A folder
  called Inbox anywhere else keeps its name. Test: `NewNoteTests.testOnlyTheAppsOwnInboxIsShownInTheAppsLanguage`.

## PDF pictures

### 2026-12-27: Keep the page that opened the picker and report unreadable pictures

- **Before** delayed selections could reach a later page or drawing session, including one restarted
  while saving. Photos and scans accumulated full-size originals. File reads blocked the picker callback
  and failures disappeared.
- **Now** the original `PagePictures.swift` binds each system controller at presentation and supplies
  one input at a time to `PagePictureImport.swift`. The original `PDFDrawing.swift` changes a generation
  at drawing start, exposes the displayed document and alert callback, and accepts a target page.
  These connections belong at the picker, session and canvas. Read files, fetch scan images and convert
  off the main thread. Keep the reduced pictures in order for the original single Undo operation.
- **After an upstream merge** keep the page through scrolling. Check the generation, document and
  page around each load. Stop silently on closure or restart and count unreadable selections once.
  See `PagePictureImportTests` and `NotebookQARegressionTests.testHebrewFolderAndPictureErrors`.

## Locations in the sidebar

### 2026-12-27: Hebrew folder errors and the Mac Inbox label

- **Before** the compact folder error bypassed the package strings and the Mac sidebar used the raw name.
- **Now** the original `PhoneBrowser.swift` reads all three labels from NotebookKit. The original
  `SidebarController.swift` uses `shownFolderName` at cell configuration and after cancelled or failed
  renames. Editing starts with the real name so accepting it unchanged cannot rename the folder.
  The English and Hebrew NotebookKit tables and `Tools/Localization/notebook-qa-he.json` include
  the new folder and picture messages.
- **After an upstream merge** keep these display connections and the folder substitution. Preserve
  other folders called Inbox, stored names, links and sync keys. See the sidebar and translation
  cases in `NotebookQARegressionTests` and the Inbox checks in `NewNoteTests`.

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

## Handwriting tests

### 2026-12-27: Check Vision on printed words before reading handwriting

- **Before:** A Vision error on the Mac runner looked like four missing words in the handwritten PDF.
- **Now:** `HandwrittenNoteTests.testSearchReadsTheHandwriting` first asks Vision directly to read black print
  on white. If Vision throws, the test reports the error as a failure and continues with the PDF checks.
- **Why:** On the affected runner Vision also threw on ordinary printed pages, independently of the app's languages.
- **Don't break:** Empty probe results must fail. Keep the PDF's lack of native text and all four word checks.

## Code block tests

### 2026-12-27: Aim both simulated menu clicks at the code

- **Before:** The second click reused a window point that was now above the text view on the Mac runner.
- **Now:** `CodeBlockTests.testContextMenuOfACodeBlockCopiesTheCode` converts the position of `print` for each event.
- **Why:** An offscreen editor's coordinates can change while the first menu is shown and closed.
- **Don't break:** Keep the glass menu, both first-item checks, the exact clipboard text and the outside click.

## Typing tests

### 2026-12-28: Put the caret in the table before the test selects a row

- **Before** testTypingAMarkerOverAWholeLineWrapsItsWords selected a table row right after the editor
  opened. When the Mac stalled, the editor didn't know yet that the caret was in the table, the
  selection grew to the whole table, and the typed character replaced it all.
- **Now** The test puts the caret in the row first, as the next test does. The app is unchanged.
- **Why** The editor treats a table without the caret as one object. The original app does the same:
  its own version (705a1d3e) failed this test 7 times in 200, and ours before this 1 to 5 in 100.
- **Not covered** A row selected before the editor knows the caret is in the table, with any character.
  Clicking and extending the selection with the keyboard on a Mac was right 120 times in 120, and one
  Undo restored the table. Selecting by touch on iPhone and iPad is still to be checked on a device.
- **Original file touched** EditorBehaviorTests.swift: one line and its comment inside that test, which
  can't be set from a file of ours. After an upstream merge, check that the caret line is still there.

### 2026-12-27: Check the immediate bold weight with either motion setting

- **Before:** `TypingRulesTests.testBoldThickensAndAlwaysGetsThere` expected weight 400 even with Reduce Motion on.
- **Now:** Expect 590 immediately with Reduce Motion and 400 otherwise. Always check the Markdown edit and final weight 590.
- **Why:** Reduce Motion was enabled on the traced runner. Waiting for the final style alone would miss unwanted animation.
- **Don't break:** With motion allowed, the first weight must still be 400. Keep the offscreen completion check.

## Spotlight tests

### 2026-12-27: Observe the failed batch before Spotlight recovers

- **Before:** A successful retry could replace the failure and change the store before the test inspected either.
- **Now:** In these two SpotlightTests the stand-in becomes unavailable once it consumes the injected error.
  For a lost answer, wait until the update count advances, the store consumes the timeout and the index is idle.
  Check the result before restoring availability and hiding the folder or editing Doctor.
- **Why:** An idle index can already have finished more than one update.
- **Don't break:** `testABatchTakenWithoutAnAnswerLeavesNothingBehind` must see Boxes accepted and both hidden notes removed.
  `testABatchThatFailedIsGivenAgain` must see refusal, an empty store and then all three titles.
  `testARefusedBatchIsRetriedWithoutAnotherChange` checks redelivery without a test-issued edit or refresh.
  It does not identify which callback triggered the update.
  Keep the separate launch retry in `testSpotlightIsAskedAgainWhenItCantBeAtLaunch`.

### 2026-12-27: Finish pending Spotlight updates before moving the note

- **Before:** `SpotlightTests.testANotePickedInSpotlightOpens` sometimes left Doctor open after a pick for Kyoto.
- **Now:** Wait for Spotlight to finish the rejected picks' updates before changing the delay and moving Kyoto.
  Check that the destination still has no donation at pick time.
- **Why:** An update already scheduled with zero delay could see the move. The resolver excludes notes with
  their own donation. Holding that update back until after the move reproduced the failure in the forced run.
- **Don't break:** The old identifier must open the exact moved path. Keep the protection against opening another note.

## Test settings

### 2026-12-27: Run desktop-dependent NotebookKit tests in a Mac login session

- **Before** an SSH session without a desktop could not create scoped bookmarks, write a private
  pasteboard, scroll a view or present a sheet, even in a standalone AppKit program.
- **Now** the manual `.github/workflows/notebook-mac-session.yml` job selects the Mac runner used
  for the wider suite, checks desktop services and runs the original Location, KeptFiles,
  SidebarLayout and VersionHistory suites. Missing suites, test failures and skips fail the job.
- **Don't break** the scoped bookmark, drag, wheel and sheet assertions. Keep the app's access
  options intact. A headless run cannot establish the result of a desktop interaction.

### 2026-12-27: Keep the test library out of the run's preferences file

- **Before:** FileChangeTests stopped in setup on an immediate library mismatch. The saved Mac output cuts
  off before the actual path. It doesn't identify a writer or prove that an earlier value returned.
- **Now:** The run's standard defaults put the fixture path in the volatile argument domain unless a real
  `-NotebookLibrary` launch argument is present. That argument keeps precedence. Retained stores keep the same suite.
  Removal and nil also clear the run's persistent key before lifting the override, so a stale path cannot reappear.
  FileChangeTests checks again just before start and verifies the location the workspace actually selected.
- **Why:** A test path is local to the process. A late persistent value can't displace the active override.
  TestRunTests forces that order, a later explicit write, removal and a stale first read.
- **Don't break:** Keep Foundation's reads and the first exact mismatch fatal. Never rewrite on a failed
  check, retry startup or replace the defaults object between tests.
- **Not proven:** The cause of the 13 FileChangeTests failures remains unknown. Five Mac runs without this change
  did not reproduce them. In a separate TodoListTests investigation, 39 Linux probes with a forced stale path
  matched the 36 failing test names and 70 assertion messages in order. The Mac round had 88 tests.

### 2026-12-27: Restore and recheck the library in the Apple Notes destination test

- **Before:** A failed readback could leave a deleted fixture selected. A change during batch preparation or
  commit could start the workspace in the wrong folder while still showing the saved destination.
- **Now:** Register restoration before the throwing write, recheck before showing the destination and verify
  that the first workspace location is the original library.
- **Don't break:** Restore even a missing prior value and keep the separate destination and import checks.

### 2026-12-27: Catch a stale test library before starting the workspace

- **Before:** FolderTodosTests waited 30 seconds for notes in a new folder while the run's settings still
  pointed to the previous test's deleted folder. The first recorded read was 26 ms after the write.
- **Now:** `TestRun.setLibrary` reads the path back and throws on a mismatch. FolderTodosTests and LooseTodosTests
  check again after preparing the loose file, immediately before `start()`.
- **Why:** The cause is unknown. Replacing the suite could split a test between a retained store such as
  `AppReview.shared` and the new standard settings.
- **Don't break:** Only a settings mismatch should fail setup. Never retry startup or hide an app failure.
  TestRunTests covers `testRefusedLibraryWriteFailsAtOnce` and `testLibraryCheckCatchesALaterMismatchWithoutRewriting`.

## Building

### 2026-12-27: Say which `beep()` is meant

- **Before:** A partial Mac build could stop at CalendarPanel.swift with "ambiguous use of 'beep()'". The SDK's
  curses.h has a `beep()` too, and it is only in sight when certain files are compiled together.
- **Now:** Calls that don't return the result say `NotebookKit.beep()`. The sound and when it plays are the same.
- **Why:** Ours returns nothing and the C one a number, so both fit a call on its own. `return beep()` in a function
  that returns nothing fits only ours and is left as it was.
- **Don't break:** Write `NotebookKit.beep()` in new calls. No test: only the compiler can meet this.

## Folder to-dos

### 2026-12-27: Delete the completed repeat while its row still shows a check

- **Before** Delete on a just-checked repeat could remove the next occurrence and end the series.
- **Now** For the three seconds the row stays checked, Delete and Not Done use the same saved tick.
  Delete takes only the completed occurrence and its indented lines. Undo restores them and Redo
  removes them again. A queued action waits for the tick. If the tick failed, there is no new
  completion to remove. If the note has changed, the completed line must appear exactly once
  and the lines under it must still match. A missing or replaced tick, an ambiguous or missing
  completion, or changed details mean a beep and no edit.
- **Why** The next occurrence can reuse the row's line and words, even after a reread. If the
  note still matches the digest saved after the tick, its recorded line identifies the completion
  even beside a twin. Otherwise, check the line and its details inside the edit so that ticking
  another to-do or typing elsewhere can move the first completion without blocking the action.
- **Don't break** An unchecked row with those same words still acts on the open occurrence.
  Keep the menu, accessibility and Mac Delete paths together. This covers neither other rows
  shifted by the tick nor actions such as editing and rescheduling that use ordinary references.

### 2026-12-27: Distinguish identical to-dos on separate lines and handle deletion at EOF

- **Before** Renaming or ticking one checkbox could redirect a later action on an identical
  checkbox. Deleting the final block without a line break could crash after writing the file.
- **Now** Workspace+Todos looks up edits by normalized path, original line and raw checkbox text.
  A successful file write still counts when the old line no longer exists.
- **Why** Rows on different lines can have identical words. The line distinguishes them while
  they stay put, both before and after the list is read again.
- **Don't break** Keep quick changes through an old row, repeat receipts, the blank safeguards
  and exact Undo and Redo of the final blocks covered in TodoListTests.
- **Known limit, worse than before in one case:** The key doesn't follow a row when Notebook itself adds or removes
  lines above it. Three actions show it: one that moves lines, then two on the same to-do, one through a row from
  before the list was read again and one through a row from after. The last one can then do nothing, or change, tick or
  delete the wrong one of identical to-dos. In 509 of 279,995 generated sequences the earlier code was right and this
  isn't: 455 refuse and 54 change the wrong to-do, 39 of those a deleted or replaced text. Overall wrong changes went
  from 20,203 to 2,574 and crashes from 21,938 to none. The sequences favour identical to-dos and say nothing about how
  often it happens in use. Those 509 are the input for stage 2, which has to give each to-do an identity.
  Those figures describe stage 1 alone. Ordinary references still don't check the text under a to-do or
  handle outside changes. After a deletion or a repeating tick moves lines, deleting or renaming a
  different row before the list catches up can still hit the wrong to-do. The checked repeat itself
  now has the separate Delete and Not Done check above. A proposal that follows
  each to-do and compares its whole block before writing exists (stage 2); it was put off on 2026-12-27, not built.
- **Still wrong, as before this change:** A review on 2026-12-27 found these on the earlier code too. With an older
  completion of the same repeat in the note: tick, Undo in the note's editor, then Delete removes the older one;
  Remove Date on the row still showing its check can change the older one; tick, Undo, Redo can leave an extra open
  to-do. Dragging a row while the list catches up can date its twin. A new blank to-do added right after ticking a
  repeat above an older blank can give the older one its title. On the Mac, the selection can pass to a twin that
  moves onto the row's line. A to-do ticked in To-dos and then reopened with Undo in the note's editor, or inside
  its parent's lines, can refuse another tick until the app is opened again. fix/stage5-todo-twins-20261227 holds unfinished work on following rows as lines move.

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

### 2026-12-27: Keep recovered notes private and refresh their folders

- **Before** a late purge of temporary Undo could erase a new explicit deletion. Automatic
  recovery could put private text in a shared default folder, retry a read-only destination
  forever or leave a returned note out of the listing and search.
- **Now** the original `Workspace.swift` clears temporary Undo at its original startup point.
  Its one fork call after the location survey supplies access and availability for recovery.
  `AutomaticNoteStore.swift` tries the original folder with exclusive, numbered names. A missing
  folder or a failed return uses only Notebook's own on-device Documents folder when listed.
  An unavailable original location, an unlisted fallback or a failed local return leaves the
  item for another launch. Report successful destinations to `readAgain` on the main actor.
- **After an upstream merge** keep the two stores independent. Never select a fallback by label,
  location order, Inbox or the new-note setting. Keep a current explicit Undo intact and refresh
  all successful destinations together. See the automatic recovery, unavailable location,
  read-only folder and search tests in `NotebookQARegressionTests`.

### 2026-12-27: Return content from automatic Undo at the next iOS launch

- **Before** any Trash error could hide a note in private storage indefinitely, including text
  written after a move. Even failed moves could leave empty directories. A current iCloud blank
  stayed when the provider omitted its conflict flag.
- **Now** the original `FileOperations.swift` exposes the final Trash error after its retry.
  `EmptyNoteRemoval.swift` allows automatic fallback only for unsupported Trash. Keep a current
  iCloud item if it reports conflicts. A missing conflict flag alone no longer blocks cleanup.
- **Recovery** `AutomaticNoteStore.swift` records the path and, for generated paper, a digest before
  the exclusive move. The original `Workspace.swift` starts recovery after the location survey so
  access and availability are known. Handle earlier entries off the main thread, separately from
  temporary Undo. Recheck blanks, restore content without overwriting anyone and try again
  next launch on failure. An older PDF without a digest is content.
- **After an upstream merge** keep the error boundary, the startup order, the current session's
  Undo and explicit deletion behavior. Never erase a changed file or overwrite a reused name.
  `NotebookQARegressionTests` covers failures, late writes, collisions, PDF identity, unavailable
  conflict metadata, missing folders, old entries and retries.

### 2026-12-27: Verify the note taken for automatic cleanup

- **Before** a write or replacement could slip between the empty read and Trash, including on Mac quit
  or Redo. A later arrival could lose its Recent entry and history. An open writer could still add text
  to an item due to be erased on the next iOS launch.
- **Now** `EmptyNoteRemoval.swift` requires a single regular file, safe local cloud metadata and empty
  text or the generated blank PDF. Keep the descriptor open through the direct move to system Trash.
  Verify identity, time and bytes at the returned URL. Restore a mismatch exclusively, leaving it in
  Trash if the original name is taken. Nothing is renamed within the watched folder.
- **Original connections** `Workspace.swift` handles leaving and quitting, remembers the generated
  paper and refreshes a name that came back. `FileOperations.swift` supplies that paper at creation,
  checks folder to-do cleanup and selects the temporary Undo location only for explicit deletion.
  Without Recently Deleted on iOS, automatic cleanup uses an exclusive move into the durable Undo
  branch under Application Support. Launch rechecks these files as described above.
  `Workspace+Undo.swift` marks automatic changes for rechecking on Redo. `NoteHistory.swift`
  checks the path again on its own queue before moving versions.
- **After an upstream merge** keep save and open-document guards, immediate hiding on Back, Recent and
  history for replacements, explicit deletion behavior and the one-second quit limit. Never permanently
  delete a presumed blank. See `NotebookQARegressionTests`, `EmptyNoteTests`, `NewNoteGoingBackTests`
  and the new-note cleanup cases in `FolderTodosTests`.

### 2026-12-27: Keep a conflict answer with its original note

- **Before:** During Use the Other Version, a host callback could load a second note. The first
  note could then save the second note’s text, and the answer could flush the second note.
- **Now:** Check the document and editor load after reload and again after refreshing the mini apps.
  A binding may be absent or newly created, but must belong to this note if present. Stop quietly
  on a switch. Never attach a retired block to the replacement editor.
- **Why:** Reload can call the editor delegate and refresh can call the renderer factory. The
  original document has already queued the chosen version for its own checked save.
- **Don't break:** Keep checking the chosen bytes against disk. Leave the new editor and file
  alone, even when the original still needs a write. See `testKB2OtherFactoryLoadsAnotherNote`.
- **Known limits:** Automatic reloads or merges can leave an old receipt until layout. Reusing a
  block UUID for an unsupported app ID can leave the old renderer and receipt even after layout.
  History writes are best effort. A failed history copy does not block Use the Other Version.

### 2026-12-27: Avoid a false save warning after Use the Other Version

- **Before:** A mini app edit could leave “The note is still open.” on screen after the chosen
  version was saved. A close before the next layout could fail too.
- **Now:** Refresh the editor’s embedded blocks immediately after loading the other version.
- **Why:** The answer flushes before queued layout can remove a discarded block’s save receipt
  or replace it with the chosen block’s receipt. Checking the old receipt then fails.
- **Don't break:** Drain input into history first. Keep checking every current receipt and any newer
  disk bytes. Keep This Version and Keep Both retain the local edit. A repeat read of the same
  file must leave the question settled.
- **Limits:** The gated KB2 BeforeLayout tests cover removed and changed blocks and both Keep
  answers with a fixture renderer. Linux replay uses stand-ins. Native layout, file coordination
  and alert presentation still need Xcode 27 on a Mac.

### 2026-12-27: Rename or move a plain note while typing

- **Before:** Typing during a save could cancel a rename or move and leave a new note named Untitled.
- **Now:** For notes without mini apps, typing during the save no longer cancels a rename or move.
  Later edits save normally. If an unsaved edit still has a failed write or conflicts with another
  version when the move is about to start, Notebook refuses the move and keeps the draft at the old path.
  An unwritten conflict answer also stops the move, even when Use Other restores the saved text.
  After a move, a failed save follows the usual retry and recovery process at the new path.
- **Why:** The save can succeed while the editor already has the next keystroke. Check for a later
  failure or conflict after the last wait, before moving the file or its folder.
- **Don't break:** Keep the snapshot or newer local write check for dirty notes. A clean external
  update, Undo to saved text and a fully saved paste still work. Never retire pending mini app input.
- **Limits:** Other actions can still refuse while typing. As before, opening and editing another
  note during a move, then sending the app to the background, can leave that edit waiting for
  autosave. If the app is terminated first, the edit can be lost even when the moving note was clean.
  After a failed save that Undo took back, typing just as a folder with that note moves can refuse the move once.
  The text is kept and trying again works.

### 2026-12-27: Keep the whole draft when a conflict is answered

- **Before:** A repeat read could merge the other device’s text into the draft even after an answer.
  Keep Both could leave the other device’s words in both files. A stale alert could answer a newer
  question, and input arriving while another renderer drained could escape history.
- **Now:** Check the displayed document and exact bytes again when answering and writing. For a
  separate iCloud version, also recognize the unchanged base. Keep Both protects the other version
  first. Before asking about a new change, verify earlier versions beside the note or in Unsaved
  Notes. If neither accepts a safety copy, keep the question open and the original intact.
- A failed write to the original keeps the answer through ordinary retries and later edits. Plain
  close keeps a nonempty unwritten draft in Unsaved Notes. If that fails too, Notebook offers
  Copy Text and Try Again. Refresh temporary recovery on resign or suspension and verify matching
  bytes elsewhere before cleanup. Recheck plain close snapshots against disk.
- Embedded navigation, close and quit wait for a successful flush. Recheck all renderers before
  Use Other. After three unsettled drains or a stale answer, show the pending question again.
- Each publication gets its own `conflictRevision`, so a lookup for the previous revision cannot return
  a different version (`testKB2EveryVersionIsAQuestionOfItsOwn`).
- When a new version came 5 to 33 ms after the old question cleared, SwiftUI drew the new one but never
  started the task that `task(id:)` should start for it: 26 of 100 rounds on an iPad had no question. Now one
  task follows the questions with `Observations`, and a single presenter shows the current one. It waits for a
  clear screen, and once a second while a question is open, looks whether an alert is up, showing it again if not.
  Don't go back to `task(id:)`. An answer underway isn't asked again. Tests:
  `testKB2ScreenAsksAfterBrieflyClearingConflict` and `testKB2ScreenWaitsForAnAnswerUnderway`.
  The first goes through the same moment, but the fault is a race inside SwiftUI, so it doesn't fail on every run
  without the fix. Only many rounds on an iPad show it.
- **Known limits of the question:** A file that never stops changing puts the question off, and with it the copy
  kept for a failed save; what you typed stays in the open note. Another sheet or alert on the screen makes the
  question wait until it is closed.
- If an old button fires while a new question is being prepared, the worker may already have read
  an empty or short file mid-write. Recheck before publishing. Keep the draft and displaced bytes,
  reject the old answer and ask once about the completed file (`testKB2TapDuringDeliveryOfPartialRecheck`).
- A notice after that reread must also trigger another check before publication. With no notice, the
  next overlapping edit must still meet the changed file at save, including after Keep This or Use Other
  (`testKB2NoticeBetweenRecheckAndPublication` and `testKB2NextSaveAfter…`). An uncoordinated writer
  can change the file between comparison and replacement. A later read cannot recover displaced bytes.
- **Why:** A read or another edit can arrive between an answer and its write. A write failure alone
  supplies no new version to choose between.
- **Don't break:** Preserve the three existing answers and alert text, automatic merges outside a choice,
  fresh rewrites after settlement, clean closes and embedded save receipts. A refused primary write
  must never reopen the same question. Keep comparing each later save against the approved bytes.
  ConflictScreenTests answers on a real iPad screen, `testKB2Screen` in Mac windows. The `testKB2` cases in
  NotebookEmbeddedContentLifecycleTests compare complete files and their multiplicity.

### 2026-12-26: Wait for the save queued behind the recovery copy

- **Before:** The suspension check could run after the copy callback while the original save was still in flight.
- **Now:** NoteDocumentTests.swift uses one bounded wait for exactly one report and an empty writer set.
- **Why:** The callback reports that the copy is safe. The queued save can finish later.
- **Don't break:** Keep exactly one notification, one copy with the exact text and no outstanding writer in
  `testANoteTriedAgainInFrontIsKeptAsNotebookGoesOutOfSight`.

## Files in iCloud

### 2026-12-30: A file that has come down loses its cloud and its circle at once, and a file's menu has Download

- **Before:** on iPhone and iPad the cloud stayed on a row after its file had come down, until the sidebar was closed
  and opened again, and the circle sometimes went on turning. The row watched its file from the cloud at its end: when
  the file was down that view went away, the watching stopped with it, `ICloudDownloads` forgot the file, and the row
  fell back on the folder's listing, which still said "in iCloud". A file also only counted as down when iCloud's own
  status said so.
- **Now:** the whole row watches (`ICloudDownloadWatch` in `UI/iOS/FileRows.swift`). `ICloudDownloadStatus.kept` keeps
  that a file came down after its row stops watching. `ICloudDownloadReading.isLocal` also takes a regular file that
  isn't an empty placeholder (`SF_DATALESS`) as down. `FileActions.entries` starts with Download for a file still in
  iCloud (`ICloudDownloads.canDownload`).
- **Why:** David saw both on his iPad in build 2026123001 and asked for the menu item. The cause of the circle that
  goes on turning is not proven: the two changes above are the two ways found for it to happen.
- **Don't break:** don't hang the watching on a view that goes away when the file is down. A package or folder is down
  only when iCloud says so. Tests: `testAFileThatCameDownStaysKnownAfterItsRowStopsWatching` and
  `testAFileWithItsContentsOnDiskIsLocalWhateverICloudStillSays` in `ICloudDownloadTests`. Not tried on a device.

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

## Text recognition

### 2026-12-27: A failed reading isn't a file without text

- **Before:** An error from Vision was saved as a reading without text, and a scan with a page that failed as
  finished, so search didn't find the words and the file wasn't read again until it changed. A PDF that lost pages
  while it waited to be read could crash the app.
- **Now:** `TextRecognizer.swift` keeps earlier words as a fallback when a changed file fails. A restored version
  with no eligible try drops an unrelated result. Recognition can retry on a later indexing pass, at most two
  starts per path, date and size per launch. A failure or interruption after starting requires a new request at
  least a minute later. Locked PDFs and detected version mismatches are skipped without spending a try.
  `SearchIndex.swift` checks PDF size as well as date.
- **Why:** One bad moment hid words until the file changed. Repeating successful pages wastes battery.
- **Don't break:** Keep one worker, the power and heat waits, and the version checks after waiting and before
  accepting results. Keep page numbers and replace successful slots even when blank. Drawings fall back to their
  pictures. Tiny or undecodable pictures are finished. See `SearchTests.testPictureReplacedDuringRecognitionDoesNotSpendATry`,
  `testStoppingTwoStartedScansExhaustsTheVersion` and `testRestoringAnExhaustedVersionDoesNotShowItsReplacement`.
  Keep the worker at utility priority, whoever starts it: as a plain task it took the main thread's when the
  setting was turned on, and competed with typing. Test: `SearchTests.testReadingStaysOffTheMainThreadAtLowPriority`.
- **Known limits:** Old empty readings remain cached until the file changes. Searchable partial scans use size −1
  in the same four fields. Within a launch, retries skip successful pages including blanks. After relaunch, a
  matching date reuses nonempty slots even if the size changed. Vision's supported languages did not include
  Hebrew on macOS 27.0.1, macOS 27.3.1 or the iOS 27.2 Simulator.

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
