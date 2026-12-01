# Explicit original-creation recovery — isolated v2 follow-on

## Source and acceptance boundary

This follow-on starts at published Notebook `9ee9e3274ca9785a65a4ad5bea52889a9a69a58d`, tree `19e20ed099c9f831b5c1edae0256ef6652217bda` (local equivalent `5d8c650060247be7e49f0828235a29d64664b155`). It is isolated on `experiment/managed-logical-recovery-ui-20261201`. The original managed-draft checkout, frozen native candidates and normal release are unchanged.

Required Pinkha source is published `a1076ca71809806d6f7982ae4ac8cc35ca221416`, tree `d4288da201daa71da1c7952c734b7a8b3940ba63`, with `PINKHA_ANY_NATIVE_ARTIFACT=verified-unified-managed-v1`. That source binds native `8c5a92182101e265f0eac37c8737a4f0d92d3538` and full manifest `d17898cb6e5c5e88b82d96982a806c9958f643898221d34f5bb13204e25bb852`. The older profile selector has the same ABI name but a different exact runtime identity; the old 371/4e candidate must not substitute for this source.

At this source handoff, the seven new consumer scenarios, affected SwiftUI typecheck, actual iOS adapter/app build and mounted runtime checks are **pending**. Localization generation and exact source checks passed on Google. Native v2 signed-storage, lost-ACK, restart, concurrency, authority and explicit-resume HTTP evidence belong to the separate native source receipt; they do not establish this UI's acceptance.

The original workspace 13 and durable-draft 6 fixtures, local store/persistence/recovery implementation, paragraph client/controller/editor and prior validation script remain byte-identical to 9ee. Their accepted evidence is retained with that original pin. It is not relabeled as a new run of this source. Only the seven new boundaries and affected UI are requested below.

## User-visible behavior

An unconfirmed creation has a separate **Check earlier creation** action and, where permitted, **Resume original creation**. Checking uses the bound owner's metadata-only status API. It never reserves a root, invokes creation, reconstructs missing input or automatically resumes an incomplete request.

A journal-only row can now recover its exact native ID even when its title and paragraph are unavailable locally. It exposes the verified state and a current-document read where appropriate. Without retained original input it cannot resume. A failed status read is visible and keeps the saved row.

For a retained creation, explicit resume requires the same UUID, original local title/paragraph, an authenticated matching partial state and renewed server-readable-storage acknowledgement. The bound facade rechecks its protected contract/fingerprint and the native state immediately before the dedicated existing-intent resume route. It cannot allocate a root when the native receipt is absent. The consumer never falls back to `create` and never allocates a replacement UUID.

| State | Display and action |
| --- | --- |
| Partial root/bootstrap/paragraph preparation | Explain incomplete original creation. Separate resume is enabled only with matching retained input, consent and available local persistence. |
| Complete | Fresh current-document read before consuming retained recovery and opening its first paragraph. |
| Complete, later modified | Explain historical acknowledgment. Read current title/body into a separate controller; do not reapply original title/text or begin editing an old draft. |
| Absent on this device | Keep the outcome uncertain; no retry or replacement identity. |
| Deleted original paragraph or document | Explain the terminal result; no recreation. Retained original text remains selectable/copyable. |
| Obsolete preparation | Explain the incompatible history and keep original input; no resume. |
| Legacy v1 | Preserve old read-only child-receipt reconciliation when original input exists. Never adopt it as v2 or send a fresh request. |

A native partial state is a display projection, not write authority. The facade remains responsible for the protected fingerprint, exact native account/run and final writer guard. Identity recovery is scoped to the authenticated account/Space and one retained native SDK database; no cross-device global uniqueness is claimed.

## Durable input and lifecycle

The unchanged `ManagedNotebookDraftPersistence.prepareCreation` is awaited before explicit resume dispatch. It verifies the provider's exact original input and durably preserves conservative submitted state. Failure prevents the native call. Resume is continuing an already-submitted original request: cancellation or revocation before its dispatch never converts that original request into an editable, proven-unsent creation.

The controller keeps independent generation checks for current input and journal-only inspection, plus the original account/Space/runtime owner checks. New results are not adopted after revocation or cancellation. An uncertain or terminal attempt retains its exact input and original UUID. After resume failure, stale partial status and consent are cleared so another explicit status read is required.

A complete/modified status is read into a separate document controller before adoption. The current UI generation, retained intent and dirty-draft guards are checked again after the awaited native read. A failed read or another modified paragraph preserves local creation input and the existing editor. A modified document opens on its freshly read current body with a historical-result notice. No original creation text is copied into that editor.

The existing OS-protected draft namespace, per-scope claims, monotonic revisions, tombstones, local error UI and file-I/O-only drain are unchanged. Forced invalidation still captures permitted same-account/Space recovery before hiding old-account content. No consumer drain waits for a native facade operation. Native owner close and `presentation.suspendAndWait()` retain their existing responsibilities.

## Public integration boundary

`ManagedNotebookWorkspaceOperations` adds runtime-independent `CreationRecoveryState` and `CreationRecovery` values, a receipt state and pending metadata contract. Two optional closures preserve source compatibility with older fixtures:

```swift
creationRecovery: (@Sendable (UUID) async throws -> CreationRecovery)?
resumeOriginalCreation: (@Sendable (Creation) async throws -> Receipt)?
```

The actual `NotebookManagedWorkspaceIntegration.swift` adapter maps these directly to a107's `PinkhaEmbeddedManagedWorkspace.creationRecovery(creationID:)` and `resumeOriginalCreation(creationID:title:initialParagraph:)`. Unknown states/contracts are refused. The generic paragraph transport, launch configuration, credential namespace and existing one-runtime composition are unchanged. The adapter must compile against the real a107 owner; a standalone controller probe does not typecheck that iOS integration.

## Focused native-owner command

The sole Apple owner runs this once from the exact committed clean Notebook source, in a new evidence directory, after resource admission:

```bash
bash Experiments/ManagedWorkspace/validate-creation-recovery-v2.sh \
  <full-final-source-sha> <new-absolute-evidence-directory>
```

The script checks SHA and clean status, requires Darwin, records the actual compiler and target, compiles/runs the new seven-scenario probe in Swift 6, then typechecks actual affected SwiftUI/Theme/durable files in NotebookKit's Swift 5 mode at the established macOS 27 target. Only SwiftPM's `Bundle.module` accessor type is substituted; resource lookup is not tested.

| New scenario | Concrete boundary |
| --- | --- |
| Metadata-only status | Lost native ID can be inspected without fabricating title/body, a new intent or a write. |
| Explicit original resume | Renewed consent, identical UUID/input and local durability precede the sole resume; no fresh create or paragraph PATCH. |
| Terminal, legacy and invalid input | Absent/deleted/obsolete/v1 cannot resume; legacy check stays read-only; NUL or oversized native input remains recoverable but unsent. |
| Modified result | Current title/body are reread; original input is not reapplied. Failed read and an unrelated dirty draft retain recovery. |
| Foreign or late status | Wrong account/UUID and responses after revocation cannot enable resume or expose old-account content. |
| Interrupted resume | Local-save failure, cancellation or revocation before dispatch preserve already-submitted uncertainty; late native ACK cannot reopen the old account. |
| Receipt disappears before resume | Owner refusal is retained; a fresh read shows absence without any fresh-create fallback. |

These are controlled consumer state-machine cases. They do not reproduce native storage faults; the native8c signed-storage and HTTP tests provide that distinct evidence. Actual iOS composition, real authenticated runtime exercise, two-app UI behavior and physical iPad protection remain separate gates.

## Localization, documentation and remaining scope

Fourteen new English/Hebrew strings are canonical in `Tools/Localization/managed-creation-recovery-v2-he.json`. Generation preserved every prior catalog line and the other twelve generated outputs, and `--check` verified 5,967 keys/format arguments. New controls have accessibility identifiers and use system navigation, form, text-selection and RTL/LTR behavior.

The README and Unreleased changelog identify this as an opt-in experiment. Existing release screenshots and demo notes are not presented as a rendering of the new workspace. No new screenshot has been produced; screenshot capture depends on the separately admitted actual Apple app run. Release version, shipping artifact, normal Notes synchronization and upstream repository metadata are unchanged.

Terminal/unknown native journal rows are preserved rather than silently dismissed. This increment does not add automatic retries, global identity, a new native journal terminal-acknowledgement policy, or a second local document database. Managed sign-in/recovery without a user phrase, rich/AsciiDoc/attachments, metadata parity, macOS runtime ownership, offline document synchronization, migration and actual two-app acceptance remain in the broader P1 scope.
