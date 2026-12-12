# Same-note MiniApp instance UI acceptance

This successor adds one real UI case to the three published gallery cases in Notebook `e27b1e47062e46c158a906f6b9f35abaa8d4414f`. All four gallery cases remain **NOT_RUN**; this work has not been compiled or executed on an Apple device or CI. The original four prompt cases and the complete published three-case source are unchanged.

## Minimal public control improvement

The existing generic native Open button now exposes the reference title as its accessibility value and `notebook-miniapp-open-<lowercase instance UUID>` as its accessibility identifier. This mirrors the existing Close button. Its original action, conditional guards, state, layout and styling are unchanged. It does not expose a new writer, session, authorization or persistence capability.

Removing these two modifiers restores the original production file with SHA256 `e530c1936227cbdda6126dcefa27991834ce1e6e7f76763c25d4d716736144a0` exactly.

## Additional real case

`testTwoNativeGalleryInstancesInOneNoteKeepIndependentIdentityAndText` creates two TextStudio blocks in the same original Weekend note through the existing More → Add Mini App → original Library controls. It uses different custom titles and real native input for each block, captures the public instance UUIDs and requires them to differ. Each Close action follows the existing native input/save path.

The test then terminates the owned app and relaunches the same existing library without demo reseeding. Both exact UUID/title controls must remain present. It opens the first block, verifies and changes its saved text, closes it, opens the second and verifies its independently expected text, and finally reopens the first to verify its update. Original note text must remain present and the test does not enter the AI route.

The test selects the unique public Open control by exact title, reads and validates its actual UUID, and subsequently requires the exact saved UUID. It does not use indexed controls, guessed positions, hidden callbacks, internal state access, mocks, synthetic providers or a second runtime.

## Source preservation and execution limits

Removing the one additional method and its two helper definitions restores the entire published test source with SHA256 `6ee8a7da871599c25beed7ca1c09d15caf6cb6057eb8a5e00882428b261e249a` byte for byte. That source already preserves the complete original four-case prompt source. The existing target, setup, strict exact-one control checks, finite waits, keyboard route, failure attachments and target-app teardown remain unchanged.

The new case covers two instances within one native note, actual close/reopen and independent content changes. The previously published third case separately covers two notes. Neither is a two-window or full-platform visual acceptance claim. Actual accessibility exposure, scrolling/hit-testing, original Library navigation, keyboard input and persistence still require the genuine existing XCTest UI route and its coherent Application/SDK dependencies.

Use the existing `NotebookUITests` target and original coordinated build/test route. No new fixture host, build controller, simulator, compiler probe or resource admission is added here. Source review is separate from execution acceptance.
