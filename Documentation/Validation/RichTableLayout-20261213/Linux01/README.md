# Imported table geometry: five original Linux component tests passed

Source: 0bb347c802d13cb1ec7ad3545f31a1dd6f75db5c. Its NotesSyncKit subtree 68d97256ca55fbf585cc2d4a5539745d16f2bb09 is identical in the joined candidate 2863e612ee6a2c25a398aa0ad79f8e636a0ff44e.

The original NotesSyncKit package and SwiftBuild NotesRichImportTests-test-runner target compiled successfully. Build output reports 50.97 seconds. The original XCTest product then ran exactly five selected methods once each on 2026-12-13 at 13:18:46 UTC, with zero failures and zero skipped methods:

- RichTableLayoutImportTests/testCellGeometryRoundTripsAndRejectsInvalidValues
- RichTableLayoutImportTests/testMatchedShorthandLonghandAndValignBecomeOneCellMarker
- RichTableLayoutImportTests/testUnsupportedGeometryRemainsExplicitAndKeepsTheOriginalArchive
- NotesRichArchiveTableTests/testTableLayoutDiagnosticsUseMatchedLonghandsAndKeepEveryCell
- NotesRichArchiveTests/testLayoutLossReportUsesFixedCodesAndRetainsOriginalArchiveAndResource

The three added cases cover additive marker round trips and invalid-value rejection, CSS shorthand/longhand and legacy cell alignment, unsupported geometry diagnostics and byte-for-byte original WebArchive retention. The two original regression cases retain their existing content assertions; their limitation expectations now account for implemented cell padding and top/middle/bottom alignment. Minimum height, borders, border collapse, unsupported padding and other vertical alignment values remain explicitly unrepresented.

## Runtime and custody

The original Swift 6.3.3 runtime was read without modification. Its executable hashes match the prior integrated rich-import receipt b543eea8d3981f173c17850e57f69d99d7067d8c. SwiftSoup remains clean at 8397a860c6955924b584c50c5265c6aac0970015 (2.14.4). Its five-megabyte original Git cache was copied and verified into a new isolated scope; remote protocols were disabled for this run. The original cache content was checked unchanged after execution. No replacement harness, package-manifest edit or new dependency acquisition was used.

The run kept original package source (36 files), cache, build and all raw logs under /mnt/development/projects/evidence/notebook-rich-layout-ilan-3ebed39c-linux01. Its recorded allocated footprint was 121,090,048 bytes. The owned systemd unit used a 2 GiB memory ceiling, 256-task ceiling, two build jobs and a fixed 540-second limit. The unit exited naturally with status 0. Independent checks found no exact-unit members twice; only that empty owned unit was stopped, and it became inactive/not-found at 13:19:27 UTC. Retained source, caches and outputs were not deleted.

PLAN.json records all exact source hashes, commands and selectors. RESULT.json records real test events and artifact hashes. CLOSURE.json joins the integrated source subtree and physical return. The raw .log files are preserved exactly, including SwiftBuild progress-line whitespace.

## Scope

This is Linux NotesRichImport component acceptance. It does not accept Apple text layout, caret hit testing, native table navigation, UIKit reload, the full application or distribution. Gilad owns the separate four native RichTableLayoutTests on the joined source. Existing UIKit3 and NotebookKit141 cohorts were not repeated.
