# Original NotebookKit UIKit compilation

The original NotebookKit product at code commit
`aaedca7efa0bf908dd0b9de62a10316e9d863ba5` compiled successfully for **arm64 iOS
Simulator, minimum OS 27.0, SDK 27.0** on 11 December 2026. This is a separate
compilation check following the actual [native24 AppKit acceptance](../README.md).
It executed no new native tests and booted no simulator.

## Actual result

The original `swift build --product NotebookKit` command used the original package,
Swift 6.4 and Xcode 27.0 (27A266a), two jobs, the explicit simulator triple and SDK,
`--disable-automatic-resolution` and `--skip-update`. It exited zero in 175.279 seconds.
The complete command, toolchain, allocation and exact logs are retained here.

All three changed production files were compiled: `NotebookEditorCheckpoint.swift`,
`NotebookEditorSession.swift` and `NotebookEditorView.swift`. The resulting original
dynamic library is 56,525,280 bytes. `vtool` reports IOSSIMULATOR with minOS/SDK 27.0,
and `lipo` reports arm64. Its SHA-256 is:

`67477a0704bf11e34e79f528a2f1dd6fd2b3358e4da4c352eae05dbab84d7313`

All 435 source files in [the shared source manifest](../SOURCE.json) and all four exact
original dependency pins remained unchanged. The source directory contains no extra
files after the run. The build log contains warnings in unchanged original UIKit/UI
files under the package's unchanged Swift 5 language mode; it contains no compiler
errors or source-location diagnostics in the three changed checkpoint files.
`DIAGNOSTIC-SCOPE.json` identifies those files without hiding the complete log.

## Isolation and closure

The dedicated UIKit derived cache used an APFS copy of only the four exact source
checkouts, repositories and workspace state from the closed owned macOS cache. No
macOS binary was reused as an iOS result. The closed Inspector workspace and the
historical original55 cache were not modified. The admission required 5 GiB free disk
and 6.5 GiB available-RAM estimate, preserving the UI and other-owner forecasts and
OS margin. The initial source-copy host free-space delta was 1,916,928 bytes in
0.732 seconds; it includes concurrent host activity and is not an exclusive physical
allocation measurement.

The compile ended at 01:48:16 UTC. `CLOSURE.json` records all six observed owned PIDs
and four process groups absent in two observations, four locks free, GUI not running
with exit zero, and the unchanged source manifest at 01:49:09 UTC. The heavy compile
reservation was released then. The archive-helper tail closed at 01:55:36 UTC with
zero future disk/RAM reservation. Retained bytes are not reported as reclaimed space.
`ROOT-READBACK.json` adds the root agent's independent exact result/log readback and two
further owned-process absence observations at 01:56:37/38 UTC; this later record does
not change the original 17-member archive.

## Immutable recovery

- Raw result SHA-256:
  `eb4a7f63613d463aa7f2e5ef0957a8364e05750e3097501146eea8202c32b735`.
- Original complete build log SHA-256:
  `13a370bde56f7113ea9580acb781920af2ba70f406400ff82546fc3d0e0a7ef0`.
- Compile closure SHA-256:
  `900c6c3f4ac49b9ee2d833eb945e96114ce5d6cb11f3a39ab3e87c95cf35f6fa`.

The raw records and original dylib are preserved as a closed 17-member packet:

`dev_archive_crypt:evidence/notebook/editor-checkpoint-aaedca7-uikit-20261211/UIKIT01-RAW-AND-PRODUCT.tar.gz`

It is 16,085,123 bytes, SHA-256
`a0baf460d19fa7be916748c4a9ae7ec87631daebbb20affdc6e0ec8c0f31338c`.
The complete packet and every member were independently read back on GCP, including
the streamed original dylib hash. The first archive put failed with the provider's
HTTP 403 per-minute quota; its receipt remains intact. One bounded later retry
reported `VERIFIED_OFFLOAD_OK` at 01:53:48 UTC. A separate restore to a new path
reported `VERIFIED_RESTORE_OK` at 01:54:42 UTC and matched the archive, raw result,
log and dylib hashes. No credentials or archive configuration were changed, and no
original file was deleted.

This closes the additional UIKit compilation risk for the checkpoint source.
It does not add UIKit runtime, physical-device, live shared-provider, external-renderer
drain, installed three-app transition or release acceptance. The native24 source and
its exact original acceptance records remain unchanged.
