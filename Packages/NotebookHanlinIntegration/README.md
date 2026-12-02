# Original Notebook Hanlin surfaces

This optional application product hosts the original Hanlin renderer and P3
bridge chrome. It imports the same original root HanlinSDK as the existing app
composition. It creates no model engine, transport, dispatcher, document editor,
conversation context or conversation store.

The actual `NotebookApp` links this product and decorates the existing
`NotebookWorkspaceExtension`. That neutral decorator preserves its original
source action, existing Inspector and original Workspace controller. The P3
status strip and persistent settings button use `.topInset`, so the original
settings remain reachable on the welcome screen and when a native toolbar is
hidden. The same original settings sheet owns every action. Connection setup
is lazy and runs only from explicit Connect.

## Coherent original SDK

Set `NOTEBOOK_HANLIN_SDK_ROOT` to the verified combined original HanlinSDK root.
When omitted, the package uses the original anytype checkout's
`Dependencies/Hanlin` under `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT`. The latter remains
required by NotebookTorahIntegration's original document/provider package.
`TORAH_INSPECTOR_KIT_ROOT` and `OTZARIA_SHARED_CORPUS_ROOT` retain their existing
exact-checkout overrides; no nested copy of HanlinAgentSDK is added.

The coherent root must export original `HanlinApplication`,
`HanlinExternalBridge` and `HanlinExternalBridgeUI`, including the P3 checked
retirement and `.topInset` APIs. The separate original source checkpoints are
P1 `390234db11e1be15b8e0bd65649bd40b7e798c07` and P2 bridge
`b9469fb008e61a813a340feebdc8613f3da37c12`; PRO-03 owns their final combined pin.
The earlier f74 Torah-tools-only root is insufficient for this application
product. The original full renderer is iOS-conditional, matching its current
owner-qualified package boundary; macOS does not advertise this AI factory.
The actual iOS application target enables the original C++ interoperability
requirement without changing the unrelated extension targets.

## Existing original conversation injection

`NotebookHanlinRendererHost.shared.install(factory)` accepts only the existing
canonical owner's factory. It receives `NotebookHanlinSourceScope` with the
original native selection binding and current Kit source. It must provide a
`NotebookHanlinInstallation` containing:

- The existing `HanlinApplicationContext` and a genuinely present original
  `ChatRecords` conversation UUID. The adapter verifies the original record.
- The original application's `hostServices`, already bound to the same native
  document/selection and the common tool authority. The original host must
  validate the supplied source scope around asynchronous operations.
- Synchronous original authority revocation and the real throwing native,
  execution and persistence drain. An empty callback is not a valid production
  handoff barrier.

The view renders the actual `HanlinConversationView` inside the existing Kit
Sheet. It does not open another chat sheet, create a new conversation, derive a
conversation ID from a source ID, or project a foreign SQLite UUID into SwiftData.
This is the original existing-record renderer, not evidence of cross-app shared
history. The entitled directory, common principal and shared renderer/session
factory remain the original SDK-02 owner's separate integration responsibility.

The app has no fabricated default factory. Until the original identity/session
owner installs one, the source reader works and its AI capability is absent.
Factory availability is observed through the existing Inspector actions, so
installing or revoking the actual owner updates the AI capability without an
unrelated redraw. This is a pure capability projection; SwiftUI never starts a
second engine or session during body evaluation. A supplied factory that loses
its source produces an unavailable state. The
captured native binding and Kit context are checked before and after every
factory suspension. A rejected late result is revoked and drained through its
original owner. A duplicate installation cannot revoke another owner.
Successors wait for a snapshot of predecessor barriers; failed barriers remain
retained, while a preparation never awaits its own retirement task.

## Original external bridge authority

`NotebookHanlinWorkspace.workspaceExtension(torahHost:makeBridgeInstallation:)`
accepts the existing external authority factory and supplies the same original
Workspace. Its result is the original `HanlinBridgeHostInstallation`, including
the real client, fresh SessionProvider, native validation, revocation and checked
drain. The default is honestly unconfigured and creates no endpoint, principal,
session or grant. The factory must register its real original account/window
lifetime and join the previous exact external registration before every fresh
activation. Source changes revoke synchronously and notify the original client;
visibility uses the original reversible suspension.

The current native roots have a stable Workspace identity. Both macOS
`NotebookScene.swift` and iOS `TouchScene.swift` own a private `@State` initialized
from `Workspace.shared`, which is a `public static let`. Those are the only
callsites of the internal `NotebookWorkspaceExtensionModifier`; neither root
accepts or assigns a replacement Workspace. Opening another note, changing
folders or switching between the iPhone and iPad layouts keeps that same owner.
The bridge factory therefore captures the same Workspace for the root's lifetime.

The unexpected-identity guard deliberately retires the previous scene and does
not admit a successor. It is a fail-closed boundary, not an implemented Workspace
replacement flow. If a future native root supports owner replacement, it must
first await the previous scene's throwing `retire().value`, retain any failure,
then create a fresh scene and factory bound to the exact new Workspace. Rebuilding
the SwiftUI value or observing disappearance is not proof that this drain passed.

Configured account replacement or an exclusive local/external handoff must join
the original native and bridge cleanup barriers and refuse successor issuance
on failure. Ordinary view disappearance and a Void cancellation completion are
not those receipts. No downstream live connection, shared-history, model run,
write or signed-device acceptance is claimed by these source callsites.

The parent native runner owns compilation and focused validation. Existing
Notebook source/epoch tests and original P3 host tests are reused; no copied
engine test suite or implementation-mirroring fixture is added here.
