# Notebook managed workspace experiment

## Durable draft follow-on

The follow-on branch adds bounded protected local recovery and a local-only lifetime drain. See [DURABLE-DRAFT-RECOVERY.md](DURABLE-DRAFT-RECOVERY.md) for its exact storage, authentication, uncertainty and validation contract. The original 13-case probe is unchanged and will be run once together with the new six durability scenarios against the same final source pin; the previous frozen source was not separately tested. The historical composition description below records the initial product boundary; its in-memory-only and empty-consumer-drain statements are superseded by that follow-on document. Native mounted-app acceptance remains separate.

## Source boundary

This product lane starts at ordinary Notebook source `3bde4f34cddddad17a2214472e23ce026259c463`. The existing file-based Notebook scene, FileWorkspace and NoteDocument remain their existing owners. The app route installs only when its explicit experimental integration profile supplies the real parent runtime.

The exact document client/controller/editor from published `3bfa7482adc7ca0c5ee4ead2aaca72254bf08dc2` were imported unchanged in `66eb0584fdb198d51063bf8269773a09e8fee01f`. See `PROVENANCE.json`. Their Apple Swift 6.4 compile, 13 fixture scenarios and SwiftUI typecheck passed already; that evidence is reused, not rerun.

## Product composition source

NotebookKit owns a workspace projection and main-actor controller, a native SwiftUI list/create/editor view, and an installable route used by the existing iOS welcome and settings surfaces. `Notebook/NotebookApp.swift` now installs the new `Packages/NotebookManagedWorkspace` integration product. Its real owner-backed root is compiled only under the explicit experimental package profile; ordinary builds install no route and load no additional native owner. The Xcode app target links this integration product only for iOS. Source wiring is complete; native app compilation and reachable runtime execution have not yet been accepted.

The consumer accepts a bound document client, current-lifetime check, scoped pages, native creation/reconciliation functions, and metadata from the same protected creation journal. It constructs no query protocol, credential store, endpoint picker or document mirror.

Opening a creation draft allocates one local intent UUID. Sending it requires an explicit acknowledgement that the server can read the document. A restored unsent creation asks for that acknowledgement again in the fresh authenticated scope. After dispatch, an uncertain result retains that UUID and the entered title/paragraph and offers reconciliation only. It cannot silently retry or allocate a replacement. A failure before the creator is called keeps the same editable intent. A verified result opens the actual native object and its first paragraph. The intent UUID is not a common document UUID.

A parent lifetime revoke must synchronously capture permitted local recovery and call `invalidateSession()`; this hides old-account content and fences late completions. Normal close/document changes require a local-draft decision. Forced revocation never waits for a prompt. Parent native/session owners drain their own operations; this UI has no independent persistence or transport work to drain.

Recovery values contain local input only and stay in the single app coordinator's memory. They may be offered only after authentication to the same account and Space within the same fixed runtime-store/network owner. A retained paragraph must be read against current native content and explicitly restored as a local draft before Save is possible. Other accounts never receive that retained text.

Restart-visible creation entries contain metadata only. The UI neither reconstructs title/body from a fingerprint nor promises recovery of a wholly lost native object ID. Known object IDs can be read. Pending unresolved workflows currently fence new creation in this narrow experiment.

## New bounded native probe

`ManagedNotebookWorkspaceProbe.swift` covers 13 new workspace scenarios:

1. Later list completion wins over an older request.
2. Revocation fences a delayed list.
3. An uncertain creation retains its intent and only reconciles.
4. Foreign-scope or wrong-intent creation receipts are rejected.
5. Verified creation opens the actual first paragraph.
6. Dirty document navigation requires an explicit decision.
7. Cancelled leave dialogs settle; forced revocation preserves the draft.
8. Late creation cannot reopen a revoked account.
9. Duplicate rows, cursor cycles and malformed pending metadata are rejected.
10. Same-account recovery requires a current read and explicit local restore.
11. A refusal before dispatch preserves the same editable creation intent.
12. Revocation during delayed validation keeps an undispatched creation editable/discardable on recovery.
13. Restart metadata does not invent content or dispatch a retry.

The sole Apple owner now uses `validate-draft-recovery.sh` from the final follow-on source to compile/run these unchanged 13 cases and the six new durability cases once, with the required recovery value source included. See the follow-on document for the exact invocation. No native test was run on Google.

The app/SwiftUI composition must additionally compile through the real experimental package/profile. A fixture probe is not product-runtime or two-app end-to-end acceptance.

## Current limits

The adapter is pinned to Pinkha API source `bff971074bc8fed119d44dfe15d2c1098fdf2108`, tree `d11aeffed4d0c5f03daf2755c13ee87a38103ecd`; facade file `Modules/PinkhaEngineHost/Sources/PinkhaEngineHost/PinkhaEmbeddedManagedWorkspace.swift` SHA-256 `e2919f8bda96606a2e0afe703cc5b7483315d1ae91f3dd36980891ab947613ba`. Its source contract is `Tools/ManagedDocuments/Product/FACADE_CONTRACT.md`. The final qualified combined-native manifest/binary is still owned by the Pinkha runtime lane; no current checkpoint claims those product gates have run.

The existing Mac General settings has a conditional entry hook, hidden until a real owner view is installed. Mounted macOS support still requires source work: Pinkha's `Modules/PinkhaEngineHost/Package.swift` declares iOS 27 only, and `Modules/PinkhaAnyNative/Sources/PinkhaAnyNative/AnyNativeRootView.swift` imports UIKit and owns iOS background-task lifetime handling. The iOS integration must not be presented as a working Mac product. This is an owner/facade implementation gate, not a missing compiler environment.

The P1 scope remains open: durable unsent-draft recovery, offline queues, full lost-acknowledgement creation recovery, common document UUID mapping, richer blocks/attachments, migration and two-app acceptance still require their real owners. The current identity owner also retains its existing recovery acknowledgement; this work does not satisfy or bypass the no-mnemonic managed-login requirement. No production merge, version bump, signing or TestFlight delivery is part of this experiment.

The 59 new Hebrew/English UI keys are canonical in `Tools/Localization/managed-workspace-he.json`. The established generator emits the same 14 catalogs; the first checkpoint added 51 keys and the concrete composition adds 8. Every pre-existing catalog line and the other 12 generated outputs were preserved. Generator `--check` passes. This is localization/source verification, not Swift compilation.

## Independent review corrections

The controller records whether creation actually reached its owner immediately before calling the create closure, with no intervening suspension. A waiting lease check is not a dispatched write. Forced revocation preserves an undispatched intent as editable input in the next matching authenticated scope, while dispatched attempts remain uncertain.

The route installation requires a synchronous invalidate callback and an awaited drain callback from the real runtime coordinator. Both explicit dismissal and disappearance of the presented content reach this path. A presentation UUID fences late teardown, and the singleton remains busy until the owner's drain finishes.

## Exact opt-in app boundary

The integration manifest requires all of:

- `NOTEBOOK_MANAGED_EXPERIMENT=1`
- `PINKHA_ANY_NATIVE_ARTIFACT=verified-unified-managed-v1`
- `NOTEBOOK_MANAGED_PINKHA_ROOT` pointing at the frozen local Pinkha product checkout containing `Modules/PinkhaEngineHost`.

The old `verified-unified-v1` and standalone `verified-managed-v1` selectors are rejected by the Notebook integration manifest. The new profile must remain one combined Lib through the native owner's existing package graph.

`NotebookManagedWorkspaceIntegration.swift` uses `PinkhaEmbeddedAnyLaunchConfiguration.current()` unchanged, then the existing application initializer and `PinkhaEmbeddedAnyPresentation(application:managedWorkspace: true)`. It mounts `PinkhaEmbeddedAnyRootView(session:workspaceContent:)`; that root owns the actual account, backup acknowledgement, Space selection and native lifecycle. A fresh current facade supplies Notebook's list/create/editor slot. The facade forwards every network/journal call and owns its cancellation/drain. Notebook's registered drain is empty, avoiding a sequential-lifetime drain cycle.

The coordinator retains one application/presentation and only local recovery values keyed by account and Space inside that fixed app-private runtime owner. It does not persist titles, paragraph drafts, account credentials or native object content in another store. Ordinary Change Space and Close first await the consumer's leave decision. Forced presenter removal captures permitted recovery, synchronously invalidates the UI, then joins `suspendAndWait()`. The route cannot reopen until that join finishes.

## Focused native product gates still to run

After the sole native owner qualifies the matching combined profile and compiles this exact source, retain observations for the actual app path:

1. Launch the experimental app with the existing paired `--native-ui-tests --native-ui-test-scope <UUID>` arguments and a fresh synthetic scope. Reach `managed.workspace.open` from the ordinary welcome/settings surface.
2. Confirm this enters the existing account/backup/Space owner. Use only synthetic acceptance identity/content; preserve its real recovery acknowledgement and omit recovery phrases/tokens from logs.
3. Select a Space and observe the real managed list. Create a synthetic document after the explicit server-readable acknowledgement; verify that its real first paragraph opens and native readback matches the typed content.
4. Edit/save that paragraph and retain the native object/version evidence. Existing unsupported blocks remain untouched.
5. With an unsaved paragraph, choose another document or Change Space. Keep editing must retain the text; explicit discard must navigate. No native write is inferred to be undone by a discard.
6. Close/reopen repeatedly and remove the presenter during a controlled in-flight operation. Confirm synchronous old-account hiding, terminal owner drain, successful later reopening and no late result restoring the old screen.
7. Reauthenticate the same account/Space after forced teardown and inspect retained in-memory input. Restoration requires a fresh read and explicit choice. A different account/Space must not show that input.
8. Keep simulated/fixture evidence separate from the actual mounted-app observations. No result here closes durable offline/crash recovery, wholly lost native IDs, Mac product ownership, managed identity or full two-app P1 acceptance.
