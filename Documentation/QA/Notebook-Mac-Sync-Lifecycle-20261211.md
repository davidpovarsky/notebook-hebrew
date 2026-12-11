# Mac Apple Notes destination lifecycle — source correction

Date: 2026-12-11
Branch: fix/notebook-macos-sync-lifecycle-20261211-3ffe18bd
Status: **SOURCE IMPLEMENTED; NATIVE ACCEPTANCE NOT RUN**

## Confirmed defect and minimal change

Frozen f0b1de974750e5430bdfc747a3568e60aaba4f57, root
df50828c6a586b80ab59eefed363e1d45263fe8d, and current PRO01 composition
723b2400ea1587c1ebc54e973010d9d310ad60ba mount AppleNotesSyncLifecycle only
in iOS TouchRootView. The Mac NotebookScene main root has no corresponding
subscription. The unchanged service posts appleNotesSyncDidChange after ordinary
apply and batch commit; its only subscriber is the lifecycle modifier. This
leaves the intended post-import destination registration and Workspace refresh
path unconnected on Mac. An already registered folder may still update through
its normal file watcher, and Settings retains **Show imported notes**.

One production line mounts the existing modifier once on the Mac main RootView,
after its original onAppear block. Existing Workspace extension composition,
startup hooks, window ownership and save implementation remain intact. No
modifier is added to Settings or individual file windows.

The source file in this isolated branch has Git blob
a8981158790139a7c6e52b082fa244ef99d2a266 before the change, identical to the
root product file. PRO01's current file has blob
637685165e145c045e6f3cebc59e15aac75e31c4; the patch also applies there without
replacing its extension composition. Integrate this leaf correction, not the
older branch's complete source tree.

## Existing behavior retained

AppleNotesSyncService.swift is unchanged, SHA-256
501d4667d2c0b23e58d67ad808ea350edb0f9761f52c19cbc6f79c2820ac68f6.

- showDestination(in:) requires an existing valid destination, starts the
  Workspace idempotently and adds the location only when no containing location
  exists. It does not create a new destination, reset a ledger or open a note.
  Existing bookmark renewal and normal location persistence remain in effect.
- Destination registration and post-commit refresh are independent of the
  automatically preference. synchronizeOnActivation() still requires sync
  enabled, automatic mode, a source bookmark, no active operation and its
  original throttle. Existing automatically=false stays false.
- Activation uses the original workspace.saveAll() and refresh. Current PRO01
  composition retains its existing embedded-input drain and multiwindow save
  path; this correction adds no competing persistence mechanism.
- AppIntent routing, source IDs, configuration, direction, batch size, ACK,
  outbox, notification continuation restrictions and iOS HostIntegration are
  unchanged. This hook does not dispatch a Shortcut.

## Source verification performed

The production delta is exactly one added line and zero deleted lines.
git diff --check passed. The exact production patch was applied to temporary
single-file copies of both product versions below with git apply --check.
Removing the single added modifier from each result restores its original bytes.
These are patch-application checks, not app or interface acceptance.

- Base df50828c6a586b80ab59eefed363e1d45263fe8d: before SHA-256 d83b5252d722be3d03974e556f81641d3bc23cdcbb90a01d49c85bd4187b2afb; after SHA-256 94c3debbdf89c46cced0ef2e44a66e1bbd746ac6c52677016f830d1d939931fb; exact inverse PASS.
- Base 723b2400ea1587c1ebc54e973010d9d310ad60ba: before SHA-256 78698c1b2992612ece9d658316829615d8a5cb497bdc2839f30aad5fd5cc3a2a; after SHA-256 503fd7ce9de362fe9f12f9106ebbd8d9241952ef1e113b0fe96ce7dcdf14157d; exact inverse PASS.


## Native gate remains open

Use the next coordinated current-source Mac app build rather than duplicate an
unrelated build. Verify normal launch exposes an existing managed destination
without pressing Show imported notes; one genuinely new durable import refreshes
its sidebar while automatic mode remains off; repeated activation creates no
duplicate location or sync run; and an unrelated dirty draft plus other note
windows preserve their identity/content through registration and refresh.
Use new synthetic content and retain the current sync ledger and uncertain
operations. Do not replay an already committed import to manufacture the check.

No Mac, simulator, app, Shortcut, build or test execution was performed for this
source correction. QA1001 and released TestFlight 1.5.2/2026121101 contain the
older source and are **not** claimed to include or accept this fix. Apple's
ongoing frozen-source baseline UI inspection continues to use the explicit
Settings route.

Relevant source: NotebookScene.swift; AppleNotesSyncService.swift
(showDestination, synchronizeOnActivation, commitBatchSync, AppleNotesSyncLifecycle);
Workspace.swift (start, addLocation, refresh, saveAll); and the current
Workspace+EmbeddedContent.swift save boundary.
