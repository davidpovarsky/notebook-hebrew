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
