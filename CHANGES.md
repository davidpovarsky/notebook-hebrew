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

## Editor performance

### 2026-12-26: Measure long-note typing and scrolling in Hebrew and English

- **Before:** EditorSmoothnessTests checked a typing budget in the middle of a note. There was no comparable
  distribution for three positions, scrolling, note sizes and languages.
- **Now:** LongNotePerformanceTests.swift drives the editor on macOS and in the native iOS test target
  (NotebookEditorSDKNativeHost.xcodeproj). Set NOTEBOOK_BENCH_EDITOR to 1, en or he. NOTEBOOK_BENCH_LINES selects
  one fixture and NOTEBOOK_BENCH_PASSES defaults to three. PERF records separate letters, spaces, scroll jumps
  and the main-thread CPU cost of the outline callback body. Space p95 requires at least 20 pooled samples.
  Before each run, clear fixture undo, anchor the viewport and wait for 200 ms of stable focus, geometry and
  insets while queued layout settles. Cancel pending outline work before timing.
- **Why:** Fixed sleeps could miss focus changes and a single mixed burst hid variation between keys and passes.
- **Don't break:** Keep testTypingAndScrolling opt-in, with matching fixtures, real text input, viewport layout and
  no timing threshold. Check the entire caret (including at EOF) and scroll extent outside timing. Stop reporting
  on any failed check. Rotate positions, restore the source and pool only matching samples. Keep the existing
  smoothness checks independent.
