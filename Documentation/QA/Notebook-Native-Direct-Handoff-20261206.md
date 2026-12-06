# Native Notes direct handoff — 2026-12-06

## Evidence
- Both Mac GUI sessions independently verified; signed isolated macOS 0606 app built from 997af1f0590eb7270d240acdee2674bf586817f5, copied to Mac2 and codesign --verify --deep --strict passed.
- Mac1 native Shortcuts editor explicitly reported: “This action is trying to share 18 Notes items, which is not allowed.” The large-sharing setting was originally off. Enabling it temporarily led to a prompt for all 18 notes, including ten outside the fixture folder. That prompt was declined; the setting was restored and confirmed off. No non-fixture contents were transferred.
- Mac2 initially had zero Notes in its local account. Two synthetic notes were created there. Native QA shortcut with the original prepare/reserve/export/commit/continue operations, using the isolated app identifier and no intermediate staging, imported both notes, two source WebArchives and one exact 116-byte PNG. Bold, italic and list markers were preserved. The PNG hash equals the source fixture hash. The test used scoped, visible native permission prompts.
- Receipt: [native file evidence](Notebook-Native-Direct-Handoff-20261206-Receipt.json). Replay was initiated; file hashes stayed unchanged, but replay completion is not verified. Do not count that as a passing replay.
- Native QA artifact: 0e6692a9e61aa0d9cff62411ff3a946504d642d0, SHA256 ca3dc8b14ce66c58054d1efde789b323315bb9467bcf3c455a50538ceea4cd2d.
- New shipping-shaped candidate: 826df6a9d38c6ab8725ba38c561aa4575b648346, signed artifact SHA256 6ce8f1936eeff3522cc53d076efa0db30e4d2beb163f843e91f953b6855444eb. 173 actions, removes only six staging/marker actions and connects the named archive to the batch file list. UUID/control-flow references validated; exact commit contract checked. Native data-path proof is from the isolated QA variant, not execution of this entire shipping-shaped workflow.
- Settings explanation added in HE/EN, Swift syntax parser and both strings plists passed. Full updated app build and TestFlight upload not done. Existing stable app and catalog not changed.
- Twelve Python regression tests passed. Prior engine tests (87) reused as separate evidence, not re-run or claimed for changed UI.

## Remaining gates
Full shipping workflow, repeat and recovery, physical iPad library and notifications/background operation. The Mac privacy failure is proven; equivalence to the user's iPad WebArchive entity error is not established. Do not replace the stable catalog solely on the basis of this receipt.
