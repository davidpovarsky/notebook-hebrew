# Fork decisions

Major product and architecture choices, and what was ruled out. Append only: add an entry, never rewrite one.

## 2026-12-23: Paste is plain, as in the original

- **Decision:** Paste puts in the text alone. Paste with Formatting, a command of its own after the original's entries,
  keeps a page's fonts and colours.
- **Why:** Paste kept them by itself, so text copied from the web brought foreign fonts and colours into the note, and
  `<span data-nb-style>` into its Markdown.
- **Ruled out:** formatting on every paste (as it was); no formatted paste at all.

## 2026-12-23: Three additions that change the original's behaviour stay

- **Decision:** the preview of a note on a long press, the iCloud download button in file rows, and the chip for a file
  linked within a line stay. They are deliberate: don't take them out as deviations from the original.
- **Why:** approved by the owner after the comparison with the original. No further reason recorded.

## 2026-12-24: A note is tied to a Torah source by a link in its text

- **Decision:** the only tie is an ordinary Markdown link: `[name](https://www.sefaria.org/Genesis.1.1)` for a source from
  Sefaria, `torah-source://provider/reference?book=…` for one with no page of its own. A note whose text starts with that
  link, alone on its line, is a note about the source; a note with the link anywhere cites it, as does the `(name)` that
  Insert writes. Notes are found through search's index each time. The panel unlinks and never deletes.
- **Why:** the link goes with the note through sync, moves, copies and the original app, and Sefaria's opens in any of
  them.
- **Ruled out:** a database or a file beside the notes (a second store, which parts from them when they move or sync);
  front matter (Notebook has no properties, and it shows as code at the top of the note); a tag (it can't hold a
  reference, and nothing opens from it); the plain `(name)` alone (names differ between providers, and there is nothing
  to unlink); opening a source in a new tab (Notebook's tabs and windows each hold a file, and a source is none).

## 2026-12-24: The Torah panel reads the library Maayanot installed

- **Decision:** Notebook reads the one copy in the App Group `group.com.davidpovarsky.itorah`, through the original
  reader, manifest checks and leases. The library is the one Maayanot ships, `v44-20261218123905`, with its Zayit index.
  It comes first among the sources when installed; Sefaria is a source you choose, and a local failure is shown.
- **Why:** the owner asked for the new database, its links and its indexes in Notebook. The library takes over 8 GB on
  the device, so it can't be there twice.
- **Ruled out:**
  - The library in the app or a second copy in its container: size.
  - A download in Notebook: Maktabah's downloader and installer are inside its app and in no package product, and a copy
    of them would be a second writer of the same files.
  - Going on to Sefaria when the library fails: it would send what you look up online without your asking.
  - `PinkhaSharedTorahService.appGroup`: without the search engine's binary, as on every Mac, it gives no texts either.
  - Asking for the App Group on the Mac: there is no shared library in it, and macOS would ask about other apps' data.
  - The signed "Catalog14" editions: their own README calls them internal, and no app has an installer for them.
  - Raising one package's pin alone: SwiftPM refuses two revisions of one package. Until Maktabah, anytype-swift and the
    Hanlin SDK agree, `Tools/Torah/prepare-corpus.py` builds from checkouts.

## 2026-12-24: The library's search engine is a framework in the iOS app

- **Decision:** `Tools/Torah/prepare-corpus.py` packages Maktabah's own static engine as a dynamic framework, which Xcode
  puts in the app. The engine's code and its functions are unchanged.
- **Why:** linked into the app itself it stopped the link: "Too many personality routines for compact unwind to encode".
  One binary holds three, and Swift, Objective-C and the Hanlin SDK's C++ take them before the engine's Rust.
- **Ruled out:** `-no_compact_unwind` (it leaves out what exceptions and crash reports of the whole app read); the app
  without the search (the owner asked for the indexes too).

## 2026-12-24: Hebrew dates come from Foundation

- **Decision:** every shown date goes through `NotebookDates`, with Foundation's Hebrew calendar and the `hebr` numerals
  of the locale. Hebrew is the default in Hebrew; Settings has Hebrew, Gregorian or both. Dates in files stay Gregorian.
- **Why:** the owner asked for Hebrew dates with a choice in Settings.
- **Ruled out:** a package for Hebrew dates (Foundation already has the calendar and the numerals); a day that begins at
  sunset (it depends on a place, and the device's own calendar begins it at midnight).

## 2026-12-24: names in one place

- **Decision:** the assistant (Navon), the library and the app that downloads it are named in `Names.strings`, one per
  language, and read through `NotebookNames`. Sentences take them by `%@`. The assistant's own screens get the same name
  by the component's `HanlinHostNames`, set once in `NotebookHanlinApplication`.
- **Why:** the owner calls the assistant Navon and wants the next rename to be one edit. Module names, storage keys, the
  licence and the credits keep Hanlin; renaming them would lose saved data or the attribution.
- **Ruled out:** taking the component's newest branch, which already has `HanlinHostNames`: it differs from the revision
  Notebook uses by hundreds of commits. Its two commits were picked onto that revision instead.

## 2026-12-24: a note's chat asks the file system for its document identifier

- **Decision:** before a note is tied to its chat, `NotebookHanlinNativeSource` sets `UF_TRACKED` on the file, so the
  file system gives it a document identifier. Nothing else in the file changes, its dates included.
- **Why:** plain files have no identifier until asked for, on iOS and on the Mac, so the chat was refused in every
  ordinary note. The identifier was measured to stay through atomic, coordinated and `replaceItemAt` saves and a move.
- **Ruled out:** the path as the identity (a new note at an old path would get the old note's chat); an identifier
  written into the note (it would change what the owner wrote).

## 2026-12-25: moving to the assistant's current line

- **Decision:** Notebook moves from the older revision with picked commits to the assistant's current line. Its name
  still comes from `NotebookNames`, now by `HanlinAssistantName.host`. `Tools/Hanlin` takes the installer pair of that
  line, already public in hanlin-ai at 93352c3d. The lock changes last, to the commit that holds a native catalog
  published for its own inputs.
- **Why:** the owner wants the assistant's new screens. The picked commits fell further behind with every change there.
- **Ruled out:** pinning a commit whose native catalog was made from other inputs, or relaxing the installer's check:
  the app would link libraries that do not match the source beside them.

## 2026-12-25: the assistant comes from its private repository

- **Decision:** the lock names `davidpovarsky/hanlin-ai-private` beside the revision, and the source and its native
  archives both come from there. The installer pair in `Tools/Hanlin` is byte for byte that revision's. The full app is
  built only on the owner's own Macs, where a GitHub login that may read the repository already exists.
- **Why:** the assistant's current line is developed in the private repository, and its native catalog is published
  there for its own inputs. The code here stays public; whoever has no access to that repository can't build the app
  with the assistant.
- **Consequence:** a GitHub-hosted job can't prepare the assistant, so the TestFlight and full app build workflows
  stop at that step. They were left as they are.
- **Ruled out:** publishing the current line in the public repository; keeping an access token to the private one in
  this public repository's workflows; committing the assistant's source or archives here; an explicit SDK folder that
  skips the lock.

## 2026-12-25: The opening: the pencil writes on the icon's page

- **What:** On a full launch on iPhone and iPad the page lands, four rings lock onto it, and the pencil writes three
  lines from right to left. One second. The Mac has none. A tap skips it. With Reduce Motion the finished picture only
  fades in.
- **Why:** Owner request: an opening that suits each app, as in Nook (2026-12-25).
- **Not played:** on return from the background; in a second window; when a link, a widget, a notification or a shortcut
  opened the app (then only the launch colour stays until it is ready); when tests launch the app with arguments, unless
  `-AppOpening` is one of them.
- **Why this way:** a window of its own leaves the app's screens untouched, and Core Animation keeps moving while the
  app's own preparation holds the main thread, where a SwiftUI animation would stand still. The movement starts at
  `willEnterForeground`, because some apps begin that work before `didActivate`.
- **Launch screen:** it is written in `Config/Info.plist` and no longer generated, because a generated one cannot have a
  colour.
- **If undone:** also return the launch screen to the system background, or it keeps the opening's colour.
- **Where:** `AppOpening.swift` (the same file in every iTorah app), `AppOpeningArt+Notebook.swift`, two places in
  `NotebookApp`.

## 2026-12-27: Verify automatic removal at its recoverable destination

- **Choice** Require a single-link regular file and a locally current iCloud version without conflicts.
  Check the text or generated blank paper, then move the original path directly to system Trash. Hold
  the file open and verify the returned entry against its identity, time and bytes. Restore a mismatch
  exclusively. An occupied name leaves the other file recoverable in Trash. Recheck the name before
  updating Recent and on the history queue. Redo repeats the checks.
- **iOS** Where Recently Deleted is unavailable, use one exclusive same-volume move to the durable
  branch of the Undo store, preserving the basename. Keep automatic removals across launches because
  an open descriptor can still receive writes. This trades space for safety. Only explicit deletion
  uses the temporary store cleared at launch. Keep the note if a safe move fails.
- **Rejected** Staging beside the note exposes a transient filename to sync and folder watchers.
  Interruption or the Mac quit deadline could strand a replacement there under an unfamiliar name.
  A second read alone cannot exclude a replacement. Coordinating around the iOS Trash call can deadlock
  with the system's own coordinator. Permanent deletion would lose late writes.

## 2026-12-27: Limit automatic Undo to unsupported Trash and recover it at launch

- **Supersedes** indefinite retention in the preceding iOS decision. A final unsupported-feature
  error permits an exclusive move into automatic Undo. Other failures leave the original alone.
  A current iCloud download may go to Recently Deleted if its conflict value is unavailable.
  A positive conflict flag or unconfirmed download still keeps it.
- **Choice** Before moving, save the path and an optional digest of the generated blank PDF in
  the private UUID folder. Process only earlier folders, once locations are available. Recheck
  text and paper before erasing blanks. Return content exclusively under its own name or a free
  numbered name. Use the new-note folder for missing origins and retry failed returns next launch.
  Keep unknown PDFs as content. Remove empty entries, including after failed moves.
- **Rejected** Keeping all entries forever can hide late writes and consume storage. Clearing
  them wholesale can lose text. A general journal and public staging are unnecessary. The accepted
  interruption window after a system Trash move leaves the original name in Recently Deleted.

## 2026-12-27: Keep automatic recovery separate from temporary Undo and shared defaults

- **Supersedes** the new-note destination in the preceding decision. Return content to the
  original folder first. Retry collisions there with numbered names. For a missing folder or
  failed move, only the app's own Documents folder listed as a location is eligible. Defer when
  the original location is temporarily unreachable or no eligible fallback can receive the note.
- **Why** the default folder, the first location and its Inbox can be shared or cloud-backed.
  A display name cannot establish local ownership. An existing directory can reject a move.
- **Launch** keep the original temporary Undo purge at startup. Waiting for automatic recovery
  risks clearing deletions made during this launch. After the location survey, recover off the
  main thread and refresh the receiving folders on the main actor. Relying on watcher timing
  alone can leave both the file list and search stale.
