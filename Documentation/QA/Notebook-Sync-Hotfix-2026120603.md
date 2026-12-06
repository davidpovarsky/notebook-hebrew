# Notebook Notes Sync hotfix — 1.5.2 (2026120603)

## Source and scope

- Product source: `ffb29647f0a8b20b30724b4af106bfe73ae5af72`; stable merge `6e84900010d18c0155f16b07f9579b73148ec462` has the identical tree `99905c54f355386fbc6c307eae9c30c23c0aed61`.
- Connection UI: five-second deadline, no-response/install/retry, generation-fenced manual retry, late response preserved within transport deadline.
- Shortcut: four Complete request parameters (actions 18, 22, 52, 160) reference the native Receive action output rather than a generic named variable. All 163 actions, triggers and remaining fields unchanged.
- Cherri `v2.3.1-p10r15-trigger-preview.1`, unsigned SHA256 `5c11a6107f87a74477d8ee896612e1e33dcde8697e6cbab8d0598d61d6ca45ac`.
- Signed HubSign artifact: 36,946 bytes, AEA1, SHA256 `287d93e6f0a6ff1dac97b1945c130e42195caeb9af5d1b68879d43b5b02e5a0e`. Native Mac signing required iCloud sign-in and was not used.
- [Signed shortcut](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/6dbf1cb5096892c9805c5fe82ee313457c9ca2ba/Tools/Shortcuts/Releases/1.5.2-webarchive-typed-20261206/Notebook%20Notes%20Sync.shortcut).
- Live manifest minimum build 2026120602, bridge contract 2; Resume unchanged.

## Verification

- macOS focused Swift tests: 12/12, no failures (3 connection, 9 catalog).
- iOS simulator English: imported signed file, tapped Add Shortcut/Replace, enabled exactly one notification automation, opened Sync and observed connectionReady. Passed in 63.503 s.
- iOS simulator Hebrew: opened Hebrew Sync settings with same installed signed shortcut and observed connectionReady. Passed in 35.551 s.
- Unsigned iOS archive succeeded; App Intents metadata verified.
- Signed IPA: all five app/extension bundle identities and entitlements verified. 38,489,489 bytes, SHA256 `87c40d5c50bff5121db80f1326a0a63ba262668baa47eadb1574f7d163db7857`. Embedded shortcut SHA256 matches.
- Apple validation and upload exited 0. App Store Connect observed at 2026-12-06T13:45:10.421331Z: build/upload 5713631d-bbb1-469d-9a2a-4200965555ec, COMPLETE / VALID / IN_BETA_TESTING, member of existing internal group בדיקה.
- Private encrypted archive readback verified: IPA 38,489,489 bytes; signed archive 50,821,847 bytes; native QA evidence 3,175,820 bytes. All local artifacts retained.

## Remaining physical acceptance

Install this TestFlight build once available, replace Notebook Notes Sync without renaming, and enable its notification automation. Observe a bounded initial spinner and the eventual connected/no-response state. Exercise an actual Notes export, full note and attachment fidelity, the existing session/339-note resume path, locked/background continuation and no duplicates. Do not reset the sync ledger or delete Apple Notes. The simulator does not contain actual Apple Notes content; physical iPad acceptance remains NOT_RUN.
