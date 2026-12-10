# Notebook original Hanlin and Torah composition — 10 December 2026

This supplement records the original producer interfaces and owner handoffs refreshed after Notebook's [final Torah source delivery0e9d256](https://github.com/davidpovarsky/notebook-hebrew/commit/0e9d25695cf784a193430e249d9b6714ce7d616c). It does not change a product pin, activate shared writing or establish native acceptance. The companion JSON records exact paths, blobs, task timestamps and owner requests.

## Available original APIs and remaining composition

The [canonical eighteen-file audit4dcc0d4](https://github.com/davidpovarsky/notebook-hebrew/blob/4dcc0d4f8f2adb7043f53047dd92816346ccd259/Documentation/Recovery/Notebook-Hanlin-Canonical-Contracts-20261210.md) already proves that the named original contracts at Hanlin d0054042e3dd063f619fc0c261db4f7991eea1fe match26c and4c. Public Session storage injection, throwing asynchronous Session drain, canonical SQLite access binding and durable legacy cutover exist. They must not be reported as absent primitives.

The freshly read [factory task](https://app.asana.com/0/0/1221080523101007) retains the original owner's unfinished-composition ACK, story1221308427920991, and the new exact d005 source verification, story1221380668790265 at10December15:25UTC. The [shared SDK parent](https://app.asana.com/0/0/1221089653672602) retains bounded original writer/projection deliveries and leaves the complete shared renderer/caller cutover open. The [original Bridge/composition parent](https://app.asana.com/0/0/1221075810967698) supplies no newer completed receiving-scene factory in the refreshed handoffs.

| Boundary | Original callable API | Required owner input |
| --- | --- | --- |
| Application runtime | HanlinApplicationContext.prepareApplication() and handleScenePhase | The actual original context/modelContainer and existing runtime ownership. Preparation does not establish a verified shared principal. |
| Shared conversation | HanlinSharedHistoryInstallationFactory and HanlinApplicationScene(context:sharedConversations:) | Same-UUID canonical-store original renderer and fresh receiving-scene Host/Session, bound to verified principal, entitled directory and trusted registry. |
| Retirement | Public HanlinAgentSession.invalidateAndDrain() async throws; internal app owner revoke and throwing drain | The actual UI producer/Session/Host/persistence owner exposed through the supported factory. Controller.stop() and installation.invalidate() do not replace this barrier. |
| Legacy migration | Original persistent SQLite prepare/import/finish/rollback and opt-in writer authority | All actual writers must participate in stop/drain/save/fence/import/readback/switch and crash recovery/rollback. |
| External Hanlin/ChatGPT | HanlinApplicationBridgeInstallationFactory and HanlinBridgeHostInstallation | Original client, fresh SessionProvider, approved gateway/authentication, host validation, explicit connection/selection/write consent and original throwing native drain. |
| Shared corpus | NotebookSharedTorahSourceOwner and PinkhaSharedTorahService.appGroup | Original native artifact, matched installed DB/index, approved profile and actual entitled container/lease/provenance validation. |

The original HanlinConversationView still resolves a UUID through SwiftData ChatRecords. Host-services injection occurs after the app owner selects its concrete store. Passing a canonical SQLite UUID to that renderer does not connect shared history. The existing owners must supply the actual renderer/store/Session composition; a writable ChatRecords duplicate would add another persistence authority.

## Preparation and external handshake

The original [application lifecycle](https://github.com/davidpovarsky/hanlin-ai/blob/d0054042e3dd063f619fc0c261db4f7991eea1fe/AI_HLY/Downstream/SDK/HanlinApplicationLifecycle.swift), blob64f0a800069ad664376f48968aa794f8466ba0e1, retains one preparation Task, loads original stores, configures HanlinScriptingPlatform.shared with the existing modelContainer and starts the original runtime lifecycle. It does not choose authenticated identity or the shared conversation directory.

The original [Bridge configuration](https://github.com/davidpovarsky/hanlin-ai/blob/d0054042e3dd063f619fc0c261db4f7991eea1fe/AI_HLY/Downstream/SDK/HanlinApplicationBridge.swift), blob904246404c6361670884602a798a0da7d6eff2ef, accepts the receiving-window installation factory and a replacement generation. Configuration alone does not connect or obtain credentials.

The original [HostScene](https://github.com/davidpovarsky/hanlin-ai/blob/d0054042e3dd063f619fc0c261db4f7991eea1fe/Packages/HanlinExternalBridge/Sources/HanlinExternalBridgeUI/HanlinBridgeHostScene.swift), blob8ded6c70658e48d3999e84764340bf1a6b8c7eeb, invokes the factory on explicit Connect, retains current authority across awaits, revokes synchronously and requires the original native drain during terminal retirement. Missing or failed drain retains failure and blocks replacement. No alternate server, transport, credential flow or authority was added.

Notebook already exposes NotebookHanlinRendererHost.install(_:) and NotebookHanlinWorkspace.makeAI(for:) plus workspaceExtension(torahHost:bridgeConfiguration:). Their unavailable default accurately represents the missing original composition. Wiring a nil factory would not fulfill shared AI or external connection.

## Exact original corpus group and production paths

The original provider is anytype-swift b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599 with TorahInspectorKit fc4b0aca347e6ad9f9172231b3f06d0fba184fea. PinkhaSharedTorahService SHA256a94973839668d092147d51d4a8ebf7962a90f71ef918abaa7568a1ace43d2b21 checks OtzariaSharedZayitRuntime.isNativeArtifactAvailable, calls TorahCorpusPaths.resolveAppGroup, and retains the original engine's registration, availability and retirement.

The exact original [TorahCorpusPaths](https://github.com/davidpovarsky/TorahInspectorKit/blob/fc4b0aca347e6ad9f9172231b3f06d0fba184fea/Sources/TorahInspectorCore/TorahCorpusAccess.swift), blob1227d03fd415d124ca60cc18564e8743cb702b8c, declares **group.com.davidpovarsky.itorah**. It uses FileManager.containerURL for that identifier and throws appGroupUnavailable if access is unavailable; there is no private fallback.

For the original production/version1 profile, paths relative to that genuine group container are:

| Original object | Relative path |
| --- | --- |
| Database | Otzaria/seforim.db |
| Database manifest | Otzaria/seforim-installation.json |
| Native search index | Otzaria/Zayit/zayit-search-index |
| Index installation manifest | Otzaria/Zayit/zayit-installation.json |
| Index metadata | Otzaria/Zayit/zayit-search-index/zayit-index-metadata.json |
| Lexical resource | Otzaria/SearchResources/lexical.db |
| Original leases | Otzaria/.locks |
| Grouped publication fence | Otzaria/corpus-generation-pending.json |

The [original Torah owner handoff](https://app.asana.com/0/0/1221075583825090), story1221151487064491, closes its source/distribution scope and keeps the actual matched pair, container permissions/provenance and native three-app acceptance with the existing installer/native owners. Later Notebook status additions do not change that producer result. A group string alone does not prove corpus readiness, a paired generation or model authorization.

Notebook's inspected Config/Shared.xcconfig declares NOTEBOOK_APP_GROUP as empty by default and group.com.davidpovarsky.NotebookHebrew for AppStore and simulator. Main entitlement files include that variable. These source settings do not establish the approved signed shared-corpus profile. PRO02 received the exact original corpus group alongside root's canonical Bridge group.com.itorah.shared for its already coordinated **main-target-only** profile map. Existing Notebook group access is preserved; extension scope is not widened by this request.

## Product, qualification and ownership

Product8cd13b0615b518b6c94afe83f7ff478a07c76187 creates the original NotebookScene without these recovered extensions in NotebookApp.swift. Qualification0e9d256 composes MiniApps and Torah and installs the original Sefaria owner with the native-selection consent callback. It supplies no makeAI or Bridge factory. No product merge is implied.

Root has the frozen600-input source packet, unchanged seven-pin graph, exact Session15/Workspace11 names and reviewed native runner. All Torah native results remain pending at this handoff. Mounted Sheet, live sources, real paired corpus, shared AI and physical product acceptance remain separate.

Existing coordinator request msg-b299fbccb56340d4ad48341d00ab7dd1 asks for an immutable newer original factory/profile handoff if one exists, or the exact unfinished source-owner slice. Targeted signing handoff msg-d4e852ed0dd04dc5a6a94139c20d9c52 supplies the exact corpus contract to PRO02. Neither request creates a new owner, producer, installer, engine, native run or task. No activation patch is justified by the currently supplied producer handoffs.
