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
