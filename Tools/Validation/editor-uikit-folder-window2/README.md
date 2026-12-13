# Original FolderAccess window ownership — two new native cases

Frozen source: 049abbceec00b53026e6985d71d741616ed495a7.
Parent: c08b91f33454feba21dae8d7dafaec9e6b264a6a.

The original native unit host directly references FolderAccessTests.swift.
Only its two new window presentation methods are selected: presentation remains
in the originating visible window even when another UIWindow is key, and an
explicit hidden origin refuses presentation without switching windows.
The original two delegate/completion lifetime methods are byte-preserved and
are not selected again. All 15 editor host methods remain unchanged.

This current source needs a fresh build-for-testing. The original 449 input
paths, four pins, UIKit host, unit scheme, resource handling, signatures and
generated descriptor are preserved. No prior Products are used.
The accepted original process driver and independently bounded diagnostic remain
byte-identical. The original build/native deadlines remain 900/360 seconds.

Acceptance requires exactly the two selected raw XCTest starts and passes,
matching xcresult identities, zero failures/skips/unexpected cases, and independent
physical return of owned groups, GUI job, simulator and local lock. New source and
test assertions are never inferred to pass from a prior cohort.

These checks use two real UIWindows in one foreground scene of the original
host. They do not claim physical-device multi-scene, permission/bookmark or release
acceptance. Caret and selection diagnostic cohorts remain separately frozen.
Native and CI status are NOT_RUN before the single reviewed trigger.
