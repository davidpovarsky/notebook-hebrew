# Native macOS Torah ownership fixture

This application exists only to host the six existing
`NotebookWorkspaceTorahOwnershipTests` methods in a real macOS AppKit event
loop. It compiles that same test source directly and consumes the original
NotebookTorahIntegration, NotebookKit and TorahInspectorCore package products.
The application has no provider installation, AI factory, storage owner or
replacement editor. It never contacts a source service itself.

Open `NotebookTorahNativeHost.xcodeproj` and use its shared
`NotebookTorahNativeHost` scheme on the Mac destination. The original
`NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` must identify verified anytype-swift b849
provider sources before package resolution. Retain the seven accepted pin
identities in the seed lock and verify the actual Xcode resolved graph before
building. Use a coordinated, isolated native cache profile and the existing
GUI-session launcher. Do not reuse command-line foreground retries as proof.

The app and test bundle use normal local macOS code signing. Verify their
actual signatures and the unmodified xctestrun descriptor before executing.
The XCTest bundle is loaded through the original Xcode TEST_HOST/BUNDLE_LOADER
relationship, with the app's macOS Contents/MacOS executable path. No source or
production permission guard is changed to make the host active.

The test fixture requires NSApplication.isRunning and regular policy, a visible
active native window, a loaded original NoteDocument/editor and a real native
selection. The six scenario bodies and provider fixtures remain the same.
The successful original nine session cases remain separately reusable because
their source, implementation and accepted dependencies have not changed.

Actual app-host qualification at847d31a: build-for-testing and strict signatures
PASS; six scenarios FAIL before substantive assertions because isActive=false,
while isRunning=true, regular policy and a visible window were verified.
xcresult records0passed/6failed/0skipped. The original logs, signed artifacts and
descriptor are retained. The additional iOS companion does not close this gate.
All previous failures remain in RECOVERY-20261209.md and its JSON counterpart.
