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

The app installs the original `AnytypeTorahWorkspace.sefaria()` source reader
through `NotebookSefariaSourceOwner`; initialization performs no network request.
The native action shows the online provider before requesting a reference. Only
the user-entered reference is sent. Selected note text is never copied into that
field. The original provider resolves the reference and supplies its section
metadata, text, relationships and attribution. Default source browsing has no
write callback or AI capability, so those actions are absent. It does not supply
an artificial permission handler.

The shared corpus/document composition owner can install its own
`NotebookWorkspaceTorahRuntime` into `NotebookWorkspaceTorahHost.shared`. The
registry initializer uses the actual shared Kit registry's read/links/topics and
provider-returned canonical reference. Its default network policy is denied.
The owner supplies its actual scope validator, shared insertion consent and
canonical AI factory. None is inferred from a source citation or file URL.
If source initialization fails or the runtime is removed, the app action displays a localized explicit
unavailable message. It does not create a fake source provider, no-op chat, or
always-allow authorization. Selected note text is not automatically transmitted.

The existing Sefaria package is `anytype-swift/Modules/PinkhaKit` (product
`PinkhaKit`): `AnytypeTorahWorkspace.sefaria()` and
`TorahInspectorRepositoryFactory.make(workspace:)` are the original reusable
reader, resolver and Inspector factory, without Anytype storage/UI dependencies.
`SefariaTextProvider` already conforms to the shared Core `TextProvider`. The
original application owner can supply these objects or register the same provider
through the shared registry. A second HTTP or corpus implementation is not needed.
Maktabah's `BackendCoordinator` remains original app code; sharing its corpus
still requires its genuine engine/lease composition, never a copied SQLite reader.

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

Nine focused native XCTest cases exercise actual Notebook editor replacement
with a storage boundary double: exact Hebrew quote and identity/opaque-state
preservation, consent denial, changed selection, changed native revision, invented
source rejection, revocation while the source provider awaits, cancellation while
consent awaits, permanent owner retirement, and an exact source/selection round
trip during consent that must not revive the earlier native intention. These tests do not substitute for
real corpus, cross-app native runtime, real model tool, signed iPad or UI acceptance.
Three additional focused `WorkspaceExtensionTests` in the original NotebookKit
target cover source/selection round trips and an unchanged native selection
notification. They test the transient scope fence, not a durable file revision.

Pending with original owners: canonical embedded Hanlin mount contract and shared
conversation pin; local shared-corpus/common authority installation and
Unified Documents file mapping; persisted source relation;
actual App Group entitlements; signed native/device acceptance and PRO-03 release.
No unqualified test or product completion is claimed by adding this package.
