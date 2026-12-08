# Notebook original Hanlin factory audit — 9 December 2026

## Scope and source identity

This is a source recovery and API compatibility handoff. It does not activate AI, shared conversation history, an external MCP connection or any account authority.

The eight original `Packages/NotebookHanlinIntegration` files are recovered unchanged from Notebook P2 `022276248f25c4041483f8219d73e379e2ec737a`. A GitHub comparison against the original `7162a75e0c8d5783959aac69b7e049fea2c61165` source reports no change anywhere in this package. The original README describes its donor composition; its statements about app linkage are not evidence that this recovery branch's current app has been wired.

| Original relative path | Exact Git blob |
| --- | --- |
| `Package.swift` | `e1b48da0412cd652270b9205e783ac626a5c002e` |
| `README.md` | `38f331e5a1485852a74c741485cc50b7fb90ccc0` |
| `Sources/NotebookHanlinIntegration/NotebookBridgeRootOwner.swift` | `f68c259fc38002ed61b51bf99a57cbb530c422ca` |
| `Sources/NotebookHanlinIntegration/NotebookHanlinRendererHost.swift` | `41f2a04e3797d36a7e891af352b8896035628938` |
| `Sources/NotebookHanlinIntegration/NotebookHanlinWorkspace.swift` | `28569cc5804565d24e646f35cbe31e319b0c9165` |
| `Sources/NotebookHanlinIntegration/Resources/Localization/en.lproj/Localizable.strings` | `b3b8450efc20f7ad69e271db95dc0897f2d439c3` |
| `Sources/NotebookHanlinIntegration/Resources/Localization/he.lproj/Localizable.strings` | `f3b6e4d3906227811c5f03151412d562c536a29e` |
| `Tests/NotebookHanlinIntegrationTests/NotebookBridgeRootReplacementTests.swift` | `7080766b993c98c8ed809cce41aca7fa52b63bc9` |

Current Hanlin API inspection is pinned to the public repository `davidpovarsky/hanlin-ai` at `e3a9e1f656647fb6c3f9608617e90df87569188a`. The original [8 December component acceptance](https://app.asana.com/0/0/1221287649096771) records shared/private JavaScript 87 cases each, five native cases and one real solar-transcript UI case. Those source-bound results qualify their stated rendering/streaming work. They do not establish a complete HanlinApplication producer cohort, an authenticated Notebook factory or cross-app shared writer acceptance. Private Lab app sources are not part of this intake.

## Existing callable Notebook boundary

The original iOS renderer host exposes:

```swift
typealias InstallationFactory =
    @MainActor (NotebookHanlinSourceScope) async throws -> NotebookHanlinInstallation
```

`NotebookHanlinInstallation` requires an existing original `HanlinApplicationContext`, a genuinely present original `ChatRecords` conversation UUID, a source validator, synchronous original revocation and an asynchronous throwing original drain. Its initializer rejects a context without `configuration.hostServices` and calls `context.conversation(conversationID)`. No UUID is derived from a note/source identifier, and no conversation is created by the consumer.

The source scope contains the original `NotebookWorkspaceEditBinding` and `TorahInspectorAIContext`. Both are validated before and after factory suspensions. A rejected late installation is revoked and drained through its original owner. A claimed duplicate cannot revoke a different installation. Replacement waits for predecessor barriers; retained drain failures keep successors unavailable.

The original consumer currently returns no AI capability until a real owner installs the factory. Its full renderer depends on `HanlinApplication` only for iOS and is guarded by `canImport(AI_Hanlin)`; the recovered source does not establish a macOS full-chat capability.

Source: [NotebookHanlinRendererHost.swift](https://github.com/davidpovarsky/notebook-hebrew/blob/022276248f25c4041483f8219d73e379e2ec737a/Packages/NotebookHanlinIntegration/Sources/NotebookHanlinIntegration/NotebookHanlinRendererHost.swift).

## Exact current Hanlin gap

The inspected original APIs still separate shared history storage from the executable native chat owner:

| Original source at e3a | Observed contract | Consequence for Notebook |
| --- | --- | --- |
| [HanlinApplicationContext.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/AI_HLY/Downstream/SDK/HanlinApplicationContext.swift) | `conversation()` fetches exactly one original SwiftData `ChatRecords` row. | A shared SQLite UUID cannot be passed as if an original local row exists. |
| [HanlinConversationView.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/AI_HLY/Downstream/SDK/HanlinConversationView.swift) | The native view resolves `@Query<ChatRecords>` and renders the original ChatView. | The full native UI remains original, but this route is not a shared-SQLite renderer by itself. |
| [HanlinSharedHistoryInstallation.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/AI_HLY/Downstream/SharedConversations/HanlinSharedHistoryInstallation.swift) | Installation requires the same store/access lease and an injected `conversationView` callback. `transcriptPage` supplies bounded, inert display projections. | History listing/reading supplies no executable renderer/session or new grant. |
| [HanlinAppAgentSessionOwner.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/AI_HLY/Downstream/ChatCore/HanlinAppAgentSessionOwner.swift) | The original owner selects concrete `HanlinAppConversationStore` before invoking `configuration.hostServices`; its `revoke()` and `invalidateAndDrain()` are internal. | Composing host tools through the public callback cannot change that persistence authority or fabricate its checked lifetime. |
| [HanlinSharedExecutionConversationStore.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/Packages/HanlinAgentSDK/Sources/HanlinPersistenceAdapters/HanlinSharedExecutionConversationStore.swift) | A real shared-store adapter exists and requires a freshly verified context and explicit continuation of the canonical UUID. | The original owner must inject it into the actual existing session; downstream history projection does not perform this selection. |
| [AI_HLY.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/AI_HLY/AI_HLY.swift) | The original main still creates the explicit `.hanlin` context and `HanlinApplicationScene(context:)`. | The inspected entry point does not activate the shared-history factory. |

The missing production handoff is therefore concrete: an original owner-issued factory must return the real existing context/record and checked lifetime, or supply the agreed original same-UUID shared-store renderer/session API. It must bind the true principal/account/workspace and entitled conversation directory, with all original writers stopped, drained, fenced and read back where cutover is required.

Creating a local `Chat.store`, copying a foreign UUID into a new `ChatRecords` row, choosing guessed account defaults, or supplying empty revocation/drain closures would not satisfy this contract. `HanlinConversationController.stop()` is a cancellation request, not a throwing persistence drain receipt.

## Original external MCP boundary

`NotebookHanlinWorkspace.workspaceExtension(torahHost:bridgeConfiguration:)` already composes the original P3 chrome without replacing the Notebook editor or original Inspector. The retained root key is the actual Workspace object plus explicit configuration generation. Account/factory replacement joins the predecessor's original `retire().value`; failure blocks later owners. Source changes synchronously suspend/revoke, and delayed completions use the current visibility witness.

The required original `HanlinBridgeHostInstallation` includes the genuine `HanlinExternalBridgeClient`, its fresh `SessionProvider`, native validation, revocation and throwing native drain. The actual `SessionProvider` returns `HanlinExternalActivation`, not a serialized grant. A missing native drain is an explicit retirement failure. Setup is lazy and occurs through the original Connect action.

The original OAuth configuration requires deployment-validated HTTPS endpoints, exact resource and expected subject, bounded scopes, and the original trusted identity verifier. A Settings/provider credential record is not proof of shared account identity. Neither an endpoint nor credentials nor a connection is created by this recovery.

Sources: [HanlinBridgeHostScene.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/Packages/HanlinExternalBridge/Sources/HanlinExternalBridgeUI/HanlinBridgeHostScene.swift), [HanlinExternalBridgeClient.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/Packages/HanlinExternalBridge/Sources/HanlinExternalBridge/HanlinExternalBridgeClient.swift), [HanlinBridgeOAuthConfiguration.swift](https://github.com/davidpovarsky/hanlin-ai/blob/e3a9e1f656647fb6c3f9608617e90df87569188a/Packages/HanlinExternalBridge/Sources/HanlinExternalBridge/HanlinBridgeOAuthConfiguration.swift).

## Owner question and next integration step

After reading the existing handoff's latest 48 comments, A posted one focused question on [original handoff 1221080523101007](https://app.asana.com/0/0/1221080523101007), story `1221303548130475`, created 8 December 2026 at 22:38:28 UTC (9 December locally). It requests the coherent accepted original SDK SHA, concrete factory/API source, current owner ACK, identity/container binding and genuine revocation/drain handback. No reply is inferred from the absence of one.

The coordinator owns app/manifest wiring and provider resolution. The optional package's unchanged manifest requires one coherent original Hanlin root, NotebookTorahIntegration, original TorahInspectorKit and the associated original document provider. Four SDK subpackages alone do not replace the complete `HanlinApplication` product. Once the real factory is supplied, inject it through the existing consumer and retain original callbacks; do not implement another conversation renderer, model engine, transport or store.

## Verification and remaining gates

This intake verifies all eight donor Git blobs and staged whitespace. It preserves the original four `NotebookBridgeRootReplacementTests` methods unchanged. Their donor preparation status is NOT RUN; no new native job was launched by A.

A native owner must resolve the accepted coherent graph and exercise the original factory, UUID continuity, stale source rejection, failed throwing drain, suspension/resume and actual model/document/MCP effects. Same-UUID cross-app history, physical devices, signed App Groups and TestFlight are separate open acceptance gates. Source recovery alone does not complete them.
