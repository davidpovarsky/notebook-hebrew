# Notebook Torah consumer

This package connects the original `NotebookEditorSession` to the original
TorahInspectorKit sheet. It is additive: no source editor, document engine,
provider engine, database, synchronization loop or AI runtime is copied.

## Original Notebook application

`NotebookApp` now supplies `NotebookWorkspaceTorahHost.shared.workspaceExtension`
to the existing `NotebookScene`. Its root decorator mounts the original Inspector;
the existing Mac document toolbar and iOS More menu invoke the same native
selection action. `NotebookKit` knows only a neutral `NotebookWorkspaceExtension`.
It does not import TorahInspectorKit, PinkhaKit or Hanlin.

The extension captures the actual `Workspace.editor` and `NoteDocument`, their
native load/mutation/selection epoch, original file URL, modification date, saved
text and exact draft selection. A change followed by Undo does not revive the old
scope. Replacement uses the original controller's TextKit `replace` method and
its unchanged Workspace delegate, `NoteDocument.typed`, coordinated save, conflict
and recovery path. No second `NotebookEditorSession` is made for the main app.

The app now installs `NotebookSharedTorahSourceOwner`, using the same
`PinkhaSharedTorahService` product as Pinkha. The existing source action presents
an explicit Otzaria/on-device versus Sefaria/online picker. Only the typed source
query is sent to Sefaria; selected note text is never copied into the field. The
lookup sheet must actually dismiss before the original Inspector opens.

`PinkhaSharedTorah` delegates to the original PinkhaKit Sefaria client and the
original Maktabah `OtzariaSharedZayitRuntime`. It resolves the existing
`group.com.davidpovarsky.itorah` App Group and original production profile,
verifies the real installation and original index opener, and retains one
original runtime. There is no installer, private corpus fallback, SQL/index copy
or new relation store. Without the original native artifact, an entitled
container or a valid installation, local reading remains explicitly unavailable.
It does not silently retry the query online. Sefaria remains independently usable.

The original PinkhaKit manifest pins the reader to Maktabah
`ea148d6551f5068b51070f07a0281affd05fdb92`, including the public original-read
provenance encoder. A native job may set
`OTZARIA_SHARED_CORPUS_ROOT` to that exact original checkout. Enabling the actual
iOS Zayit product additionally requires the owner-verified package-relative
`OTZARIA_ORIGINAL_ZAYIT_XCFRAMEWORK` artifact; absence and macOS do not claim
native search capability. PRO-03 owns the signed entitlement/profile gate.

The shared provider workspace installs its original provenance validator.
Before a native quote insertion it decodes the provider envelope, reopens the
exact edition/profile/generation through the live registry, and verifies source
bytes and attribution. Sefaria exact-edition reads use its original provider and
documented language-family/version selector. This is source validation, never
native write permission or a durable mutation receipt.

The owner can still install `NotebookWorkspaceTorahRuntime` with an actual
common insertion-consent callback and canonical AI factory. Default source
browsing supplies neither. `NotebookSefariaSourceOwner` remains available for
existing source-only integrations; it and the shared owner use the same original
`NotebookSourceResolver`, with provider-returned section metadata.

`NotebookWorkspaceSelection.fileURL` is the original local file's identity. It is
not represented as a Unified Documents logical ID or a durable native receipt.
The original SDK mapping owner must provide that join before a model write tool
can be advertised. `onDraftInsertion` returns the verified source and exact native
range for that existing owner; it does not manufacture a persisted source relation.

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

## Validation and remaining integration gates

The default Kit dependency is the verified published revision
`968893c1eb902b7a78e227cb6df9aa26980f96f2`. A native validation job may set
`TORAH_INSPECTOR_KIT_ROOT` to its exact original checkout. Set
`NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` to the verified original anytype-swift checkout
containing `Modules/PinkhaKit`; this reuses the same environment binding as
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
