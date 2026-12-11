# Sidebar UI Automation: manual authentication
Observed 11 December 2026 at 07:38:36 UTC (09:38:36 Israel), on Mac1, signed in as `m1`.

The existing macOS secure dialog says:
> XCTest is trying to Enable UI Automation.

It asks for the password of the signed-in user, `m1`. Complete authentication directly in that secure dialog on Mac1. Do not send the password to chat. Then report completion. If the dialog has disappeared, report that and wait for the next coordinated native attempt.

The actual Sidebar09 XCTest process has already closed. No test is currently waiting or holding desktop resources. Authentication completion must be verified before one fresh original 330-second attempt; Sidebar acceptance is still outstanding.

No credential field value was read. No password search, input, authorization-database edit, TCC edit, or persistent no-authentication mode was performed. The installed Apple tool documents only its persistent CI setting, which is not being invoked.

The installed system is macOS 27.0 build 26A428. Apple’s [Xcode 13 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-13-release-notes.md) describe normal authenticated automation with an eight-hour authorization cache; that historical duration has not been independently verified on this installed OS. Apple’s [macOS 27.3 release notes](https://developer.apple.com/documentation/macos-release-notes/macos-27_3-release-notes.md) describe a newer change to the separate persistent command, not a reason to bypass this prompt.

The sanitized machine-readable handoff and fresh-restore proof are alongside this page. The private immutable failed result, physical closure, and all 24 restored raw files are retained at `/mnt/development/projects/evidence/notebook-sidebar-recovery-5d1c1ec6/mac1-observation-09/restored`; raw diagnostic logs are not published to GitHub.
