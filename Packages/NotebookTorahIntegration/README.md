# Notebook Torah consumer

This package connects the original `NotebookEditorSession` to the original
TorahInspectorKit sheet. It is additive: no source editor, document engine,
provider engine, database, synchronization loop or AI runtime is copied.

## Current Notebook application composition

The recovery application now composes the retained original MiniApps and Torah
hosts through the same NotebookScene and Workspace. The original Mac toolbar
and iOS More menu expose each original action separately. Each invocation
captures its own native selection; no binding is shared between consumers.

The app installs the original Sefaria source owner without issuing a request.
The owner uses the pinned original PinkhaSharedTorahService with no local runtime.
An explicit typed reference lookup prepares only its original Sefaria registration,
and the existing Inspector then receives that same registry for explicit search.
Only those user actions reach the original PinkhaKit transport. Original source
identity and live transfer verification remain attached to the selected edition;
this does not enable an Otzaria corpus, Zayit binary, shared writes or an AI grant.
The original Inspector Insert gesture is authorized against a fresh capture of
the same current note, saved modification, selection range and exact selected
text. The host independently revalidates its retained original binding before
and after every asynchronous boundary, verifies the real quotation and applies
the original native draft replacement. That is not a durable-save receipt.

This application composition is an unqualified integration candidate. The actual
new graph, online source, native Inspector visuals and two-action routing still
require acceptance. See [the exact source and gates](../../Documentation/QA/Notebook-Torah-App-Composition-20261209.md).

The recovered shared corpus owner remains available for its original qualified
host. It is not installed by this source-only online composition: the original
native Zayit artifact, entitled shared container, actual corpus and original
source-relation owner remain separate gates. No local corpus failure is silently
retried online, and no new database, corpus copy or synchronization engine is made.

Missing canonical Hanlin conversation authority leaves AI unavailable. A local
file URL is not a Unified Documents identity or an external write token. The
original SDK mapping owner must provide that binding and the real shared
conversation factory before common AI document tools can be advertised.

## Host integration

Create one `NotebookTorahSession` for the existing editor session and its actual
registered provider repository. Supply `validateHost` from the original
account/workspace/scene/generation authority and `authorizeInsertion` from the
host's common consent boundary. Never use an always-successful closure in a
production host. The same host validator and consent must be used by the common
Hanlin tool registry; this package is not a second external execution path.
When supplying the shared corpus workspace, pass its `verifySourceTransfer`
method through `verifyTransfer` so managed editor insertions also perform the
original live provenance/edition check before their final native authorization.

The native source action resolves a real source first, then calls
`present(resolvedSource:)`. `currentContext()` is an explicit, bounded selection
read; it never constructs a canonical Torah reference from arbitrary note text.
Mount the existing host view with `.notebookTorahInspector(session:configuration:ai:)`.
Pass the original Notebook typography/theme and a canonical Hanlin
`TorahInspectorAICapability`. Its content factory receives the Kit's live context;
retain the original model/session/conversation owner and verify both that context
and the original host authority before tools run. Missing AI is hidden. A second
chat engine or nested sheet is never created here.

On account/scene/editor owner retirement, call `invalidate()` before releasing
the original owner. Ordinary sheet dismissal cancels the adapter's outstanding
insertion task. Canonical chat cancellation/drain remains the chat owner's duty,
using the capability's `onContextRetired` callback.

## Source insertion

The adapter captures the real document/projection/revision, UTF-16 selection and
exact UTF-8 draft. After consent and after the original provider read, it
revalidates the same owner and capture. Only exact provider segment text and
edition are accepted; an AI-provided fabricated quotation is rejected. Native
`replaceSelection` keeps the original undo/parser/delegate path. References,
edition, license and raw provider data are returned intact in `NotebookTorahInsertion`.

An insertion is a **draft edit**, not a storage or remote acknowledgement. Use
the original `NotebookEditorSession.save()` for its original CAS, operation UUID,
durable queue and uncertain-write recovery. If its storage is
`NotebookUnifiedEditorStorage`, the operation reaches the same shared logical
document and native runtime. This package does not invent a source-relation
ledger: persist the returned transfer only through the existing host's source
association/Unified Documents authority once that owner supplies the binding.

## Notes about a source

`NotebookTorahLibrary` fills the panel's Notes and In Documents from the user's own notes, and holds none itself. Pass its
`notesFetcher` and `relatedDocumentsFetcher` to the repository's initializer, and the same library to
`NotebookWorkspaceTorahRuntime(library:)`; without it the panel offers no note actions. It reads only while a panel is
open, through `Workspace.notes(with:)`. The link that ties a note to a source is described in
[FORK_DECISIONS](../../docs/FORK_DECISIONS.md) and made by `NotebookTorahSourceLink`. `NotebookTorahSession` borrows an
editor without a library, so it has none of this.

## Validation and remaining integration gates

The default Kit dependency is the verified original revision
`fc4b0aca347e6ad9f9172231b3f06d0fba184fea`. A native validation job may set
`TORAH_INSPECTOR_KIT_ROOT` to its exact original checkout. The application uses the original pinned `Vendor/UnifiedDocuments` submodule.
An SDK/native validation host may explicitly set `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT`
to the verified original anytype-swift checkout containing both `Modules/PinkhaKit`
and `Modules/PinkhaSharedTorah`; this shares the existing override with
`NotebookUnifiedDocuments`. Its PinkhaKit manifest must have the same Kit pin or
local override. Stage the original adjacent NotebookKit and NotesSyncKit as well.

At the earlier immutable consumer checkpoint `ce690426a983665c0231729b9ccc79cf311164f0`,
nine focused native XCTest cases passed for actual Notebook editor replacement
with a storage boundary double: exact Hebrew quote and identity/opaque-state
preservation, consent denial, changed selection, changed native revision, invented
source rejection, revocation while the source provider awaits, cancellation while
consent awaits, permanent owner retirement, and an exact source/selection round
trip during consent that must not revive the earlier native intention. These tests do not substitute for
real corpus, cross-app native runtime, real model tool, signed iPad or UI acceptance.
Three additional focused `WorkspaceExtensionTests` passed at the same checkpoint and in the original NotebookKit
target cover source/selection round trips and an unchanged native selection
notification. They test the transient scope fence, not a durable file revision.

The shared-provider/picker change has not yet received its native validation
receipt. Pending with original owners: canonical Notebook embedded Hanlin
host/factory and shared conversation identity; Unified Documents file mapping;
persisted source relation; the signed App Group/profile and native artifact
admission; native/device acceptance and PRO-03 release.
No unqualified test or product completion is claimed by adding this package.

## Sefaria registration correction (2026-12-12)

The original online-only owner previously omitted `sourceRegistry` when creating
its Inspector repository. The existing Sheet therefore could not project its
original search capability. The correction supplies the original Sefaria
registration through the already-pinned shared-source composition, keeps its
local-runtime factory absent, and retires/drains that same original registration.
No provider, transport implementation, database or native engine is copied.

Two focused `NotebookSefariaSourceOwnerTests` cases use the actual original
provider/registry and stop delivery at the original HTTP transport boundary.
They cover lazy registration, an explicit original search dispatch through its
HTTP POST boundary, default write denial, original registration retirement and
refusal of reads from a retired owner. The registration join is not an in-flight
HTTP-drain receipt: those calls remain owned by the unchanged lookup/Sheet tasks. They are source-only and
**NOT_RUN**. The existing 15 Session and 14 Workspace fixture bodies remain
unchanged; their historical native receipts do not qualify this changed owner or
the full current application graph. Online source/UI, installed corpus and full
Hanlin integration acceptance remain separate.
