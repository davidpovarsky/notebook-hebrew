> Active successor: see ADAPTATION-REUSE.md. The original fresh-build route below is preserved as history; this candidate requalifies retained Products and runs tests only.

# Original FolderAccess UIKit lifetime acceptance — two cases

This cohort binds the unchanged original UIKit unit driver to the two existing
FolderAccessTests from source e75ea5f3. The source child registers that original
file directly in NotebookEditorSDKNativeTests. It does not copy the test body or
create a replacement target.

The frozen source is 4f4f78264a4e5a831940639667d08613e3c0cb5f (449 original inputs). Its direct parent is
e75ea5f3fa7925ea4698ef3cb8a60a34d1853cbe. All15 existing host methods, the table,
FileOpener, rich-direction, and reload fixtures remain byte-identical. Only the two
FolderAccess selectors in EXPECTED-UIKIT-FOLDER2.json are selected.

A fresh build-for-testing is required because this source includes the new
FolderAccess implementation and its real test-target membership. No prior
Products archive is admitted. The original four pins, host, unit scheme,
resource copying, four signatures, generated descriptor, process birth/exit
checks, and 360-second native deadline remain unchanged.

The reviewed independent diagnostic is byte-identical to b4b19213: one bounded
sample of an exactly identified own native process may run after180 seconds with
no output. It neither blocks the native wait nor changes acceptance. Cleanup
checks the original run/device ownership; there is no delete/erase/TCC action.

Strict acceptance requires two raw starts and passes exactly once, the same two
xcresult identities, zero failures/skips/unexpected tests, and independently
qualified physical closure. A build or observer result is not native acceptance.
The existing caret3 and selection3 runs are separate frozen cohorts. Already
accepted suites are not selected again.

Coverage is per-picker weak-delegate retention and terminal completion lifetime.
Physical Files presentation and permission/bookmark flows are outside these two
unit assertions. Native and CI status are NOT_RUN before the single reviewed
trigger. All failures and artifacts are retained without rewriting old receipts.
