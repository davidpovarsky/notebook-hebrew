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
