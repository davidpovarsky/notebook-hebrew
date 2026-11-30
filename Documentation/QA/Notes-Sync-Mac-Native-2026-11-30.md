# macOS native Notes synchronization QA — 2026-11-30

## Product change

The existing shared AppleNotesSyncSettings form is now reachable in the macOS Settings tab, using grouped native settings styling. The iOS-only notification-automation instructions and continuation path are gated to iOS. The Mac uses manual continuation. The shared SDK and App Intent implementation were not replaced.

## Observed native macOS evidence

- macOS 27.0 (26A428), Xcode 27.0 (27A266a), Scaleway Mac.
- macOS QA build from a3d5219a9d4a8abae0a9b34376b3913a07dbe886 plus the two-file scoped patch (canonical branch base 0d8d8a24062318feb566ea2f75668fa7c734773d; product source unchanged between these bases). Xcode build exit 0, deep strict local code-signature verification passed. Installed version 1.5.0 build 2026112904. Native UI exposed Apple Notes Sync, selected a separate local QA destination, and showed Import only. Local batch size configured as 3. No existing Apple Notes were edited or deleted.
- Accessibility permission worked: AX reads, button presses, folder selection, and import confirmation were exercised. Screen capture preflight was true from the agent, but actual display capture failed; GUI control relied on AX.
- Existing signed shipping candidate: SHA-256 3fea72bdc6f2712fb35bc504e84b5f10742e53fa48c2be46064a3cad418670af, 114 actions. Mac QA variant with unique name/staging path and no trigger: c507058389b11bd7b7372121c6b26fc6ac5815fb254c9e14047e3a34d1ec4e50. Native macOS Shortcuts run exit 1: selected location doesn't exist. Logs confirmed missing Shortcuts iCloud container.
- Local-folder picker QA variant, signed SHA-256 44ea6414c248372b72b5c127599ce3e1979e377a229f78e7157eecfee1aa3d4d (115 actions), imported and executed in native Shortcuts. Real staging folder was created. Run exit 1 at com.davidpovarsky.NotebookHebrew.AppleNotesSyncIntent: WFMissingAction / WFActionErrorDomain code 14. linkd explicitly reports unable to obtain teamId from the locally ad-hoc-signed Mac app. Installed app has no TeamIdentifier. Existing signing-helper check in the available agent context reported zero valid codesigning identities.
- Separate read-only native Notes export QA, signed SHA-256 3159159816d67b3f3205d0492f802d82b474e409c337bce1dd05fa93e3f7eaa5, ran to exit 0 and reported Notes found: 0. No Markdown file was created because there were no notes to export. The actual Notes window also displayed No Notes. Navigating from Apple Account to iCloud displayed a Sign in screen. Authentication must be completed by the account owner; no credentials were accessed.
- Evidence directory on Mac: ~/builds/notebook-hebrew-release-20261127/validation/mac-native-notes-20261130/. No personal note content is included in this report.

## Acceptance gates

Mac settings exposure: built and exercised. Native full sync of actual notes, image attachments, batch continuation and outbound QA remain **not passed**. Requires iCloud Notes availability and a correctly team-signed macOS host registered with Shortcuts; macOS cannot substitute for iPad-specific notification automations and Live Activity acceptance. No new TestFlight build was uploaded. Keep S09/S11 open.
