# Persistent MiniApps in Notebook — shared Hanlin SDK decision

Research completed: **2026-12-01 UTC**
Asana research task: [1220996333778069](https://app.asana.com/0/1220940805360104/1220996333778069)

## Recommendation and boundary

**Go** for an instance-scoped document adapter over the existing Hanlin contracts, with a declarative, capability-limited first release. It should support several independent widgets between paragraphs and the same instance in a full-note view. **No-go** for copying Pinto's entire runtime into Notebook, creating another editor or storage engine, or releasing arbitrary downloadable native-code/bridge functionality based only on this research.

The research deliverable is complete: actual source pins, existing/gap analysis, proposed portable contract, ownership/API design, risk decisions, and executed synthetic evidence are included. Production embedding, native rendering, cloud convergence, device accessibility/performance, and distribution approval remain explicit implementation gates.

Use these exact baselines:

| Source | Revision | Evidence role |
|---|---|---|
| Pinto | 46590fa571998a843f4f2f400fec06b9a29fe57b | Working full-note/inline MiniApp architecture to compare |
| Hanlin | a74db6bea4de55e8da9393acde86d8897df6a345 | Canonical SDK, data store, permissions and authoring source |
| Notebook | 01d1aa7508ce61e111c3c7ff436ee9d3e94f9f77 | Existing editor/document/history seam |

File hashes and immutable source links are in [source-manifest.json](Evidence-20261201/source-manifest.json). The source baseline is frozen even if the root completion branch advances. This lane changed no app, package, dependency, entitlement, renderer or runtime code.

## 1. What already exists

### Pinto: real inline apps, with note-level identity

Pinto stores a web project in page_ct: legacy single HTML or an amberApp project containing source files and compiled modules. app_project.ts sets 200 source files, 512 KiB per source file and 3 MiB serialized project limits including compiled output. React imports map to Preact compatibility; the source stack pins Preact 10.24.3 and esbuild 0.24.0, with bundled UI/chart/date/validation libraries. The device receives compiled output; compilation belongs to the server/build path. These are observed source values, not Notebook recommendations. [P-Project] [P-Stack]

NotePageSandbox uses a nonpersistent WKWebView store, a restrictive CSP, custom resource schemes, blocked external navigation/windows and typed message handlers. NotePageNetwork separately brokers declared HTTPS hosts and key needs, per-note approval, redirects and request/response bounds. An application therefore can have approved brokered network access even when direct web networking is blocked. A blanket statement that “Pinto apps can never access the network” would be wrong. [P-View] [P-Network]

NotePageView provides the full app view. NoteAppWidget renders an app-note linked on its own line inside another note: a cached snapshot, tap-to-activate view, and Open action. Export/other apps retain a link. Repeating the same linked note repeats access to the same noteID and NotePageDataStore, rather than creating independent data. The useful pattern to adopt is snapshot-first activation; the identity model must be extended for independent Notebook instances. [P-View]

NotePageData keeps a JSON values/collections document per note, up to 4 MiB; operations include set, patch, collection add/update/remove and batches. Its three-way merge combines different keys/records/fields, but when both sides modify the same field the local writer wins. This is not a guarantee that every conflicting value remains recoverable. Notebook should preserve the losing candidate explicitly. [P-Data]

The bridge needs an independent permission audit before reuse. FileScheme checks note-owned file access through its owner closure, whereas the file.read branch of NotePageActions.data resolves an attachment through the model context. This source observation is a reason to require an explicit instance grant at every new host operation; it is not a verified exploit or proof of end-to-end authorization failure. Device bridge operations such as openURL/share/pickers also need a separate distribution decision.

### Hanlin: three different layers, not interchangeable names

| Existing layer | Actual source responsibility | Reuse for Notebook |
|---|---|---|
| HanlinMiniAppsBridge | Catalog item, typed text/URL/file/JSON content, invocation context and callback/result contracts | First-party launch/transfer boundary; not a portable persistent widget store |
| HanlinPlatform contracts + HanlinMiniAppCore | Canonical IDs/descriptors, permissions, registry environment, data areas, storage and host capabilities | Identity, quotas, path rules and authorization ownership |
| HanlinPresentationSDK | Independent rich content, A2UI, OpenUI, chat and MiniApps UI products | Existing renderers/catalog UI; add a document binding without importing the entire chat/AI application |
| Hanlin application MiniApp host/provider | Catalog discovery, original runtime registry, enabled/validated launch, capability broker, native/NativeScript/Expo/JSC engine routing | Keep the original runtime owner; expose only the approved document subset |
| miniapp-authoring.mjs + delivery | SDK discovery/read, project parse/build/inspect, source retention, package/hash validation and installation delivery | Existing agent authoring pipeline; no Notebook-specific second compiler/installer |

Sources: [H-Bridge], [H-Package], [H-Store], [H-Host], [H-Provider], [H-Authoring], [H-Delivery], [H-Ownership].

HanlinMiniAppDataStore is an actor using canonical appID under a host-owned root. It has Data/Documents/State/Cache areas, optional file/persistent/cache quotas, atomic file writes and relative-path/symlink checks. Its default limits are nil; a document host must supply finite limits. Existing installed-generation paths are deliberately not identity. This is a solid canonical service, but appID alone cannot isolate two counters using the same app template in one note. [H-Store]

HanlinA2UIIngress bounds frames to 65,536 bytes and 64 components and permits specified catalogs; official upstream SDK validation still owns schema/component validation. Its pinned upstream revision is 3ed9601862ecc78027e20ac80ad8b1b98a5d9079. OpenUIBlock uses an existing interpreter shared by React and SwiftUI projections. Even the SwiftUI projection retains a hidden WebKit interpreter; it is not an entirely WebKit-free native implementation. Renderer assets/native mappings are trusted application code, not model output. [H-A2UI] [H-OpenUI] [H-Configuration]

The inspected Hanlin component package declares Swift tools 6.2, iOS 27 and macOS 26; NotebookKit declares tools 6.0, iOS/macOS 27. These are package declarations, not tested ABI/deployment compatibility. Native build routing must verify the chosen graph and avoid pulling unrelated runtime/model packages into a document viewer.

### Notebook: use the source-preserving block seam

EditorController is explicitly TextKit 1. EditorObject already draws images, drawings, file cards, note embeds, tables, Mermaid and math while preserving the literal Markdown in storage. NoteDocument owns coordinated disk writes, unsaved recovery and conflicts; NoteHistory owns revisions. A widget should be another document presentation bound to those authorities. Replacing the editor with Pinto's TextKit 2 implementation would discard valuable existing behavior. No Hanlin import/integration was found in the bounded NotebookKit Swift-source inspection. [N-Editor] [N-Object] [N-Document]

## 2. Product behavior and identity

A note can contain ordinary text, widget A, more text, widget B, and additional text. Each widget has a visible title, fallback summary, activation status and actions for Open, Duplicate, Export and Remove. A first activation may need permission; ordinary scrolling should not execute every widget. Opening full-screen presents the same instance, not a fresh state store.

Use three distinct identities:

| Identity | Meaning | Example rule |
|---|---|---|
| appID + appVersion/artifact hash | Template/application definition | Reused across documents and hosts |
| documentID | Portable owning document | Survives rename/move; copying a document may deliberately create a new ID |
| instanceID | One independent stateful occurrence | Stable across reload; Duplicate creates a new instanceID and copies an explicit snapshot |

An ordinary copied link to an existing instance means “same instance.” A Duplicate command means independent state. Export/import must preserve IDs or perform an explicit import-as-copy remap; it must not silently attach imported state to an unrelated installed app. Do not create fake new appIDs per occurrence merely to work around app-scoped storage. Add a trusted instance scope to the canonical SDK interface while preserving installed-app storage compatibility.

For Notebook, use a small portable relative link/marker at a paragraph boundary and a sidecar bundle with a readable snapshot. Unsupported viewers keep a valid link and summary. Markdown and AsciiDoc should each have an ordinary link fallback; production parsing syntax remains to be finalized. The fixture proves ordinary Markdown links and Hebrew/English paragraph preservation, not AsciiDoc parsing or actual editor insertion.

## 3. Proposed portable contract

This is a **design proposal**, not an already implemented Hanlin API or a production format promise.

| Manifest field | Purpose |
|---|---|
| formatVersion, minimumHostVersion | Negotiation; unknown major versions open as fallback without executing |
| appID, appVersion, artifactDigest | Stable app identity and exact immutable definition |
| documentID, instanceID | Ownership and occurrence identity |
| runtime, entrypoint, catalogVersions | Select an already supported renderer/catalog; never auto-install an unknown engine |
| files[path] = digest, byteLength, mediaType | Complete code/declarative payload/assets inventory |
| stateSchemaVersion, stateRevision, parentRevision | Compatibility, compare-and-swap and history ancestry |
| requiredCapabilities, optionalCapabilities | Requested authority; possession of a manifest grants none |
| localizedTitle, accessibilitySummary, fallback | Human-readable experience on unsupported hosts and exports |
| provenance, extensions | Origin/build evidence and preserved unknown extension data |

Keep immutable application assets separate from mutable state and cache. The note references an immutable revision or a stable instance whose current pointer is managed by the host. Local relative paths are artifact paths, never raw system paths. Exclude secrets, tokens, credential values, absolute host paths and private API-key stores from exports. Hashes prove byte integrity, not authorship or safety; distribution trust/signatures are a separate policy.

A portable bundle includes the note, manifest, definition/assets, state snapshot and fallback. Merely syncing the note's link does not sync the app. A valid Markdown/AsciiDoc file remains readable if the sidecar has not arrived. The host should show “Waiting for app files” or a saved snapshot and preserve the reference, not delete it or replace the note.

### Canonical ownership

~~~mermaid
flowchart TD
    Note["Notebook document and editor"]
    Adapter["Document instance adapter"]
    Store["Existing document persistence"]
    SDK["Canonical Hanlin SDK"]
    Renderer["Approved renderer"]
    Broker["Capability broker"]
    Note --> Adapter
    Adapter --> Store
    Adapter --> SDK
    SDK --> Renderer
    SDK --> Broker
~~~

The adapter projects host identity, state and user actions into existing Hanlin services. It does not own a second sync engine. NoteDocument/Workspace remains the authority for note/body transactions; the canonical Hanlin persistence service supplies the scoped instance representation, with one documented ownership boundary. Until that cross-file transaction is defined, state export/import is a proposal and production release is no-go.

### Proposed host operations

| Operation | Inputs / result | Required invariant |
|---|---|---|
| inspectArtifact | Bytes + manifest → compatibility and bounded diagnostics | No execution, secret access or installation |
| createInstance | Artifact + documentID + chosen snapshot → instanceID | New identity; explicit copy/link semantics |
| openInstance | Identity + presentation mode + grants → session | Inline/full-note use the same instance |
| readState | Instance + allowed keys → revision + JSON | Host decides readable scope |
| compareAndSwapState | Instance + expected revision + patch + operationID → committed revision or conflict | Stale writes preserve both candidates; retries are idempotent |
| proposeNoteEdit | Grant + expected document revision + narrow edit → reviewable patch | Routes through NoteDocument; no whole-vault authority |
| exportInstance | Instance revision + policy → complete portable artifact | No credential export; deterministic inventory/hash verification |
| closeSession | Session identity → disposed | Cancel pending actions; remove handlers; release views |

Rendering code cannot choose an arbitrary filesystem path, invoke a shell, access the host keychain, select another document, or borrow all privileges of the first-party Hanlin app. Capability grants bind caller, artifact identity, document/instance, allowed action, and expiry/revocation. The existing permission broker is the owner; a second permissive bridge is no-go.

## 4. Runtime choice and Apple distribution

| Option | Fit | Tradeoff / decision |
|---|---|---|
| A2UI with approved native catalog | Forms, checklists, counters, study widgets and structured dashboards | **Preferred first path**: bounded model output and existing schema owner; still requires host permission and persistence adapters |
| Existing OpenUI projection | Rich declarative components using the shipped interpreter/catalog | **Reuse selectively**; account for hidden WebKit even for SwiftUI projection and preserve current origin/action controls |
| Restricted HTML/JS web app | Rich custom interaction, charts and complex layout | **Later controlled track**; existing Hanlin owner should expose the bounded host, informed by Pinto. Requires native containment, dependency integrity and distribution gates |
| Downloaded native binaries / unrestricted NativeScript/JSC platform bridge | Broad functionality | **No-go for this initial Notebook distribution design**; existing Hanlin runtime availability does not establish approval for a new host/use case |

**Apple source check, 2026-12-01:** Apple permits specified HTML5/JavaScript mini apps under guideline 4.7 and makes the host responsible. Related rules require privacy/content/payment controls, consent for each software's access to data or permissions, an index with metadata/universal links, and age restrictions. Native-platform API exposure requires Apple's prior permission. General rule 2.5.2 restricts downloaded code that changes app functionality; 2.5.19 requires disclosed functionality. These are review constraints, not an approval for this design. [Apple-Guidelines]

**Engineering inference:** start with a declared, finite catalog and a minimal data bridge. A technically sandboxed webview does not settle the distribution classification. Present the exact runtime, permissions, catalog and user-generated behavior in the release review materials before enabling the web-code track. Do not assume a first-party embedding contract authorizes arbitrary third-party software. The optional Mini Apps Partner Program is a separate commercial program, not a prerequisite established here for every local widget. [Apple-Partner]

No native API permission, App Review decision or TestFlight acceptance for this feature was obtained during this research. This report does not evaluate Pinto's compliance.

## 5. Persistence, conflict and lifecycle design

Use immutable revision records and publish a current pointer only after validated bytes are durable locally. A mutation includes an expected base revision. A stale update becomes a retained candidate with a conflict summary; it must not silently clobber the current state. Where independent fields can merge, the merge policy must be versioned and tested; same-field disagreement remains reviewable. Pinto's local-wins state merge is not sufficient for Notebook's preservation goal.

Offline edits should work on committed local assets and state. Sync transports immutable blobs and revision metadata; missing assets produce a fallback. A deterministic instance/operation ID prevents replay from duplicating an item. NotesSyncKit's Apple Notes protocol is not automatically an artifact sync transport. iCloud/WebDAV ordering and cross-file coordination need their own evidence before success is reported.

A schema migration runs on a snapshot, validates the result, preserves unknown extension fields, and commits a new revision with the original recoverable. An unknown or failed migration leaves the old snapshot available. App upgrades must not eagerly rewrite every user's state on launch. Rollback changes the current revision by creating a new history entry; old definition and state remain available until the existing retention policy safely collects them.

Removing a widget removes a reference through normal undo, then schedules unreferenced state for recoverable retention. Do not delete shared assets when another instance references them. Disk cleanup must distinguish cache/snapshots from authoritative state and source. A rendering crash should close only the session and display the fallback.

For responsiveness, initially activate one visible widget at a time and cap retained live sessions; the precise cap is a product experiment, not a measured value in this report. Pause offscreen sessions, use cached summaries, and provide a full-screen route for interaction-heavy apps. Set runtime budgets for messages/components/state/assets at the SDK boundary. Measure scrolling, keyboard focus, Dynamic Type, RTL and VoiceOver on physical iPad before claiming a polished embedded experience.

## 6. Agent create → preview → test → repair → persist

The existing Hanlin authoring service reads its SDK contract and validates projects. Extend that path with a document artifact target; do not introduce a second compiler, package registry, prompt-defined API or model selector. [H-Authoring] [H-Delivery]

1. The user chooses the note position, intent and allowed data. The agent receives the approved catalog/schema and synthetic/example data first.
2. Generate a staged artifact with exact app/runtime/catalog versions, locked dependencies, capability needs and readable fallback.
3. Validate paths, sizes, imports, schema, asset hashes, identity and capabilities before preview.
4. Preview in an isolated temporary instance; its storage cannot overwrite the destination note. Display errors as bounded diagnostics.
5. Exercise the actual behavior with synthetic actions. Record source/artifact hash, runtime version, checks and screenshots where available. Repair only the staged candidate.
6. Compare against the current note revision, show any new permissions, commit through the existing writer and attach provenance. Keep the old state/definition recoverable.
7. Reopen the committed instance and export/import it in the second host before calling portability complete.

Pinto's see_app/try_app is a useful pattern because it previews/acts on a copy; its pure source checks are not a substitute for a preview renderer. Hanlin's delivery checks hashes and actual registry installation rather than equating a generated archive with successful installation. Reuse that truthful completion principle.

No model calls, paid service, compilation service or user-data preview occurred in the present experiment.

## 7. Synthetic proof and remaining uncertainty

The shared [Pinto receipt](Evidence-20261201/pinto-source-probe.json) records **22 PASS / 0 FAIL**, using the actual upstream app_project.ts SHA-256:

396ce522954e111525ecb0ab99aef66613a84a5cf3dd77ea326d349d12366c16

The [portable contract receipt](Evidence-20261201/miniapp-artifact-contract.json) records **14 PASS / 0 FAIL**. It demonstrates two state instances for one template, isolated updates, stale-candidate retention, rollback preserving newer history, in-process interruption before publication, unknown fields, Hebrew/English text/link round trip, digest rejection, traversal/symlink rejection, quota failure and staged schema transformation.

The [2,692-byte exported fixture](Evidence-20261201/portable-example.json) is intentionally labeled contract-fixture-only. It is a data-format experiment, not a working A2UI program, runnable web app, production SDK or second canonical store. The scripts use only synthetic counters; no dependencies were installed. The source lint probe also demonstrates that computed network access is not detected by static lint, reinforcing the need for a real runtime boundary.

These results reduce design uncertainty about identity and preservation under the modeled operations. They do **not** prove multi-process locking, power-loss recovery, remote sync ordering, production quota enforcement, real Hanlin API behavior, browser containment, native rendering, device performance or authorship authenticity. See [rerun instructions and execution limits](../../Tools/Research/README.md).

## 8. Phased implementation and go/no-go gates

| Phase | Deliverable | Gate | Ownership |
|---|---|---|---|
| 0 — completed research | Pins, source map, portable contract, actual-source and synthetic receipts | Research requirements covered; no production claims | This research lane |
| 1 — canonical contract | Versioned instance identity and host persistence API inside existing Hanlin SDK | Two instances isolated; installed app identity unchanged; unknown versions preserved | Hanlin SDK owner |
| 2 — Notebook adapter | Source-preserving block/link + fallback + full-note route | Existing edit/undo/history/RTL behavior retained; no second writer | Notebook editor/document owner |
| 3 — shared portability | Notebook → Hanlin → Notebook artifact transfer | Exact payload/state retained, explicit copy/link semantics, offline/migration/conflict receipts | SDK contract owner and host adapters |
| 4 — native acceptance | Real iPad/Mac evidence, accessibility and lifecycle | Reopen/persist/recovery, permission revocation, action fencing and runtime bounds proven | One native test owner |
| 5 — optional web track | Restricted web renderer with declared distribution model | Actual WKWebView security review, resource budgets and distribution decision | Existing runtime owner |
| Later host rollout | Pinkha, GSD and Lorvex adapters | Each host maps canonical IDs/storage/grants and imports same SDK; no copied runtime | Per-host adapter owners |

The five-product goal is one versioned contract and SDK, not five identical host data models. Hanlin can host its canonical MiniApps catalog; Notebook hosts durable note instances; Pinkha/GSD/Lorvex would project their own document/task identities and consent. Those three repositories were not audited in this lane, and portability to them is not claimed.

Licensing remains part of each integration's acceptance: Pinto and Hanlin root MIT code can be reused subject to their notices; bundled libraries require their own notices. Notebook/NotesSyncKit retain GPLv3 and their specific existing additional permission. A proposed generic contract can be implemented in the existing appropriately licensed SDK without relabeling copied Notebook implementation. Do not characterize moving source between repositories as a license change.

**Final go/no-go:** research complete; proceed to a narrow canonical instance-contract implementation and Notebook adapter. Keep production MiniApps disabled/unimplemented until the corresponding native and distribution gates are actually met. The executed proofs provide a concrete baseline for that decision, not permission to report the feature shipped.

## Source references

[P-Project]: https://github.com/pinto-notes/pinto-notes/blob/46590fa571998a843f4f2f400fec06b9a29fe57b/supabase/functions/mcp/app_project.ts
[P-Stack]: https://github.com/pinto-notes/pinto-notes/blob/46590fa571998a843f4f2f400fec06b9a29fe57b/app-stack/package.json
[P-View]: https://github.com/pinto-notes/pinto-notes/blob/46590fa571998a843f4f2f400fec06b9a29fe57b/Pane/Views/NotePageView.swift
[P-Network]: https://github.com/pinto-notes/pinto-notes/blob/46590fa571998a843f4f2f400fec06b9a29fe57b/Pane/Views/NotePageNetwork.swift
[P-Data]: https://github.com/pinto-notes/pinto-notes/blob/46590fa571998a843f4f2f400fec06b9a29fe57b/Pane/Model/NotePageData.swift
[H-Bridge]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinMiniAppsBridge/Package.swift
[H-Package]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinPresentationSDK/Package.swift
[H-Store]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinPlatform/Sources/HanlinMiniAppCore/HanlinMiniAppDataStore.swift
[H-Host]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/AI_HLY/Downstream/MiniApps/HanlinMiniAppHost.swift
[H-Provider]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/AI_HLY/Downstream/ProductSplitIntegration/HanlinMiniAppsProvider.swift
[H-Authoring]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/AI_HLY/Downstream/RuntimeCore/Node/Host/miniapp-authoring.mjs
[H-Delivery]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/AI_HLY/Downstream/ProductSplitIntegration/MiniAppAuthoringDelivery.swift
[H-Ownership]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Docs/SDK/HanlinMiniAppsSourceOwnership.md
[H-A2UI]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinPresentationSDK/Sources/HanlinA2UI/A2UI/HanlinA2UIIngress.swift
[H-OpenUI]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinPresentationSDK/Sources/HanlinRichUI/OpenUIBlock.swift
[H-Configuration]: https://github.com/davidpovarsky/hanlin-ai/blob/a74db6bea4de55e8da9393acde86d8897df6a345/Packages/HanlinPresentationSDK/Sources/HanlinRichUI/OpenUIRendererConfiguration.swift
[N-Editor]: ../../Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController.swift
[N-Object]: ../../Packages/NotebookKit/Sources/NotebookKit/Editor/EditorObject.swift
[N-Document]: ../../Packages/NotebookKit/Sources/NotebookKit/Files/NoteDocument.swift
[Apple-Guidelines]: https://developer.apple.com/app-store/review/guidelines/
[Apple-Partner]: https://developer.apple.com/programs/mini-apps-partner/
