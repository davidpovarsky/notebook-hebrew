# Native acceptance for imported table layout

The production source tested is `dd0e6c27c9029834fac9d3b132c5409fabefddf8`, including the table layout change `2863e612ee6a2c25a398aa0ad79f8e636a0ff44e` and the original scene/settings composition. The 426 NotebookKit/NotesSyncKit inputs and original four dependency revisions are recorded in the source manifest and result.

The original Swift package built successfully with Xcode 27.0 / Swift 6.4 on Mac1 in the authenticated Aqua session (UID 501). Build and discovery succeeded. All four `RichTableLayoutTests` started and passed exactly once, with no failures, skipped or unexpected selected tests. They cover asymmetric padding, constrained text width, Hebrew caret/hit testing with vertical alignment, and vertical arrow navigation using the same drawn text frame.

Actual run: 2026-12-13 13:24:20–13:28:32 UTC. The raw XCTest log uses the host's own timezone; it has not been rewritten. The existing original 141-case acceptance was not rerun or reattributed to this source. `Linux01` records the five affected import/parser cases separately.

The worker recorded natural child exits and empty owned process groups. A separate subsequent read confirmed the worker absent, its launch job not running/exit 0, and all owned groups empty twice; the completed owned launch job was then unloaded. No other process or cache was modified. The retained source, package caches and build products remain available on Mac1 at `/Users/m1/builds/notebook-pro01-v3-3ebed39c/rich-table-native01`.

This is component build and focused native acceptance. It is not a full Notebook app build, UIKit reload acceptance, MiniApps acceptance, physical-device acceptance or TestFlight upload. The new optional UnifiedDocuments native host is outside this build's target graph and remains separately qualified.

Raw files are preserved byte for byte, including any compiler warnings and whitespace. `EVIDENCE-SHA256.json` authenticates the copied raw files.
