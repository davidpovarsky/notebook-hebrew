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
hidden. The strip is mounted only once a bridge is configured: the original
Notebook has no bar above its screens, and without a bridge the strip offers
nothing. The same original settings sheet owns every action. Connection setup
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

- The producer-supplied `HanlinConversationLifetime` for the existing canonical
  `HanlinApplicationContext`, genuinely present original `ChatRecords` row and
  actual execution scene. The adapter derives the context and conversation ID
  from that same handle; it does not construct or retarget a lifetime.
- The original application's `hostServices`, already bound to the same native
  document/selection and the common tool authority. The original host must
  validate the supplied source scope around asynchronous operations.
- Synchronous original authority revocation and the real throwing native,
  execution and persistence drain. An empty callback is not a valid production
  handoff barrier.

The view renders `HanlinConversationView(lifetime:)` with that exact handle
inside the existing Kit Sheet. It does not open another chat sheet, create a new conversation, derive a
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

## Displayed lifetime and terminal write authority

The installation initializer now requires `lifetime:` instead of separate
`context:` and `conversationID:` arguments. Existing factory owners must pass
the lifetime they created for that real source and scene, together with their
existing `validateOriginalScope`, `revokeOriginalScope` and
`drainOriginalScope` callbacks. The weak identity claim fence prevents two
installation wrappers from consuming the same handle before its ChatView
mounts; it neither owns a session nor grants access.

Active admission must retain the full native selection and Kit validation.
The producer's explicit `validateFinalWriteAuthority` parameter is a separate
captured-writer check: a genuine factory supplies its existing canonical
account/record/native authority for already-admitted writes. It is not an empty
closure, an exception for stale documents, or a replacement for the original
mutation-scope/CAS checks. The producer's default remains its original strict
source validator. The supplied service revoker must close new operation
admission synchronously. A normal displayed-surface close may retain only the
genuine authority of already-captured writes until the lifetime drain finishes;
the subsequent service drain may release that scope. If account or native write
authority is actually revoked, the original flush must refuse and retain its
failure. This adapter never restores those rights.

This distinction is required by the existing Kit contract. At pin
`fc4b0aca347e6ad9f9172231b3f06d0fba184fea`, the Kit marks its context inactive
before invoking `onContextRetired`. Reusing that inactive Kit guard as the only
final-write guard will refuse the final flush; omitting it from active admission
would admit stale operations. The adapter supplies neither authority on the
factory's behalf.

The consumer child no longer treats its own `onDisappear` as terminal.
A transient cover may preserve the same original ChatView owner. The Kit's
explicit `onContextRetired` callback, source invalidation and factory replacement
remain terminal boundaries. The current Kit AISurface itself retires on its
own `onDisappear`; this change does not alter that separate policy or claim
whole-Kit fullscreen acceptance.

Terminal retirement caches one checked join before either original revoker
can reenter. It invalidates the same displayed lifetime and synchronously
revokes the host-services scope, then awaits both original drains, preserving
the first failure while still joining the other barrier. A subsequent factory
cannot be published until those actual barriers complete.

The seven `NotebookHanlinDisplayedLifetimeTests` are separate from the existing
bridge tests and the staged MiniApps cohort. They require the original iOS
Application native host with its registered context and real host-services
configuration. They do not create a second context or silently skip missing
host configuration. The dependency must expose the reviewed displayed-lifetime
API, and the original runner must list and reconcile all seven methods.
Source review alone does not qualify compilation, native execution, model/tool
services, a production factory, or shared-history access.

## Original external bridge authority

`NotebookHanlinWorkspace.workspaceExtension(torahHost:makeBridgeInstallation:)`
keeps its existing exact callable signature as a convenience for an authority
factory fixed for one Workspace's lifetime. It supplies that exact original
Workspace. Its result is the original `HanlinBridgeHostInstallation`, including
the real client, fresh SessionProvider, native validation, revocation and checked
drain. The default is honestly unconfigured and creates no endpoint, principal,
session or grant. The factory must register its real original account/window
lifetime and join the previous exact external registration before every fresh
activation. Source changes revoke synchronously and notify the original client;
visibility uses the original reversible suspension.

For account, factory or authority callback replacement, supply
`NotebookHanlinBridgeConfiguration(generation:makeInstallation:)` through the
`workspaceExtension(torahHost:bridgeConfiguration:)` overload. The real owner
keeps that generation stable while the configuration is unchanged and supplies
a new generation when replacing it. The generation is a UI lifetime identity,
not a session, conversation or permission. No random generation is minted during
SwiftUI body evaluation.

The retained root owner keys replacement by the actual Workspace object and the
explicit configuration generation. Its source task also includes this key, so
two welcome screens with identical `(note: nil, url: nil)` still trigger the
correct owner transition. It revokes the old original P3 scene synchronously,
retains and awaits the original throwing `retire().value`, then publishes a
fresh scene whose lazy factory captures the exact replacement Workspace. A
failed drain stays retained and blocks every later generation. A cancelled or
obsolete waiter cannot overwrite a newer scene, and stale disappearance cannot
retire its successor. The editor subtree is never reset with `.id` to escape
cleanup. These sequencing rules follow the original MAIN boundary in
`AI_HLY/Downstream/SDK/HanlinApplicationBridge.swift` at
`ca789617791f81b5918ce524a5cb08284aef2aa7`.

The original chrome continues to own phase changes. Synchronous root observations
record the actual active/background witness together with the mount key; a stale
old-key callback is rejected. An inactive observation synchronously suspends the
same original scene, invalidating an already-entered visible transition before
its await can finish. After a source operation awaits, availability is
restored from that current witness, never from its previously captured phase.
Phase-only updates do not cancel or reissue the source-context operation.

The current macOS `NotebookScene.swift` and iOS `TouchScene.swift` still initialize
their private `@State` from `Workspace.shared`. That existing callsite invariant
does not weaken the supported replacement boundary. Normal note changes within
the same Workspace keep the original reversible source suspension. Disappearance
requests retirement; it is not a successful drain receipt. A later mount must
join the same retained checked task before exposing another factory.

Configured account replacement or an exclusive local/external handoff must join
the original native and bridge cleanup barriers and refuse successor issuance
on failure. Ordinary view disappearance and a Void cancellation completion are
not those receipts. No downstream live connection, shared-history, model run,
write or signed-device acceptance is claimed by these source callsites.

The parent native runner owns compilation and focused validation. The existing
12 Notebook editor/source/epoch cases are unchanged and are not rerun by this
change. Four new `NotebookBridgeRootReplacementTests` methods exercise the real
Notebook owner around the original P3 scene, dispatcher, client and checked drain:

- `emptySourceWorkspaceReplacementWaitsForOriginalDrain`
- `failedDrainRemainsAcrossConfigurationGenerations`
- `obsoleteCompletionAndDisappearanceCannotReplaceLatestWorkspace`
- `delayedSourceCompletionUsesCurrentBackgroundWitness`

The fixtures reject authorization before a network token or native session can
be issued. They assert actual cleanup ordering and retained failure, not a live
external connection or real document/model acceptance. Their preparation status
is **NOT RUN**. The sole Native runner can select
`NotebookBridgeRootReplacementTests` in this package with the same verified
original SDK and provider/document checkout overrides above.
