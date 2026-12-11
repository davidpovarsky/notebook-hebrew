# Notebook Document Editor SDK

> Recovery note — 10 December 2026: Restored from original Notebook `7162a75e0c8d5783959aac69b7e049fea2c61165`. Historical source/acceptance statements below retain their original revisions. Current contracts and source-bound results are recorded in [authority retirement](Notebook-Editor-Authority-Retirement-20261210.md) (native31) and [presentation retirement](QA/Notebook-Editor-Presentation-Retirement-20261210.md) (native7). Actual managed-host and three-app acceptance remain open.

The public editor SDK is part of the existing **NotebookKit** Swift package/product. It instantiates
Notebook's original EditorController and its original AppKit/ UIKit SwiftUI hosts. There is no
second renderer, document serializer, database or sync loop.

## Embedding in Otzaria, Pinkha or another host

Import NotebookKit and retain one NotebookEditorSession per simultaneously visible editor. Inject
a NotebookEditorStorage implementation over the host's existing storage authority:

    @State private var session: NotebookEditorSession

    init(store: any NotebookEditorStorage) {
        _session = State(initialValue: NotebookEditorSession(storage: store))
    }

    var body: some View {
        NotebookEditorView(session: session)
            .task { try? await session.open(documentID: logicalDocumentID) }
    }

In production, surface errors from open/save/create to the user; the abbreviated example only
illustrates ownership. Place the view in the app's normal window, split pane or navigation screen.
Use separate sessions for simultaneous panes; do not mount one native controller twice.

The SDK keys its original native host by the session object's identity. Replacing a session at the
same SwiftUI position replaces that native controller even when both sessions refer to the same
logical document and projection. A retained session can return with its draft, selection and native
history intact; removing its view is not an instruction to discard or save the session.

On macOS each SDK session owns a Foundation UndoManager, used by the original text and title
field editors. This keeps simultaneous panes and their retained histories independent of the window's
unrelated file actions. Loading a different document clears only that session's native history.
The ordinary Notebook EditorController retains its original window/file undo behavior. UIKit continues
to use the original editor's own undo stack. No undo records are serialized or transferred to a new
session: a checkpoint target starts fresh, while the retained source keeps its original history.

NotebookEditorView uses the original toolbar command names, symbols and native editor, including
Markdown/AsciiDoc styling, tables, images, file cards, math, drawings and paragraph-level Hebrew/English
direction. The host's system appearance and SwiftUI environment apply as usual. The SDK does not
change the app-wide language preference.

Configuration exposes supportedCommands, toolbarCommands, isReadOnly and showsWritingBar. Set
showsToolbar: false to use a host toolbar and call session.perform(command). Restricted command
sets suppress the app-level iOS writing bar. Command configuration is a UI capability, not source
validation: a user can still type Markdown manually. Storage must enforce write permissions.

## Storage contract

NotebookEditorStorage is a main-actor protocol whose asynchronous methods may forward to an
existing storage actor. It has load(documentID:), create(request:) and save(changes:basedOn:).

NotebookEditorDocument contains stable documentID, projectionID, opaque revision, title, source,
syntax, optional authorized assetBaseURL, opaqueState and capabilities. It is an in-memory projection,
not a persisted format. Revision is never parsed. For a block store, use its native block ID as
projectionID. Store raw host blocks/unknown fields in opaqueState or associate the snapshot with an
existing native record; the editor never decodes, rewrites, serializes or emits that data in events.

A save receives only supported changed fields plus the original baseline. Nil means unchanged;
an empty source means an intentional deletion of the projected text. The provider must atomically
compare the baseline revision and apply a narrow edit to its projection. Preserve all unrelated
blocks, metadata, attachments and unknown fields. Never flatten a multi-block object and replace it
with the editor's Markdown. For an object that cannot be safely projected, return readOnly
capabilities while retaining a readable fallback.

A successful save returns the exact acknowledged source/title, same logical and projection IDs,
same syntax, and a changed nonempty revision. Source/title, document/projection identities and revision
are compared as exact UTF-8 bytes, including canonically equivalent Unicode. A normalized reply is
not an acknowledgement of different source bytes. An invalid acknowledgement retains the unresolved operation.
Capabilities may be narrowed by a returned snapshot. The host owns migration, rollback and storage
selection; legacy Notebook files and shared storage remain separate provider choices.

The provider must make operationID idempotent. The session retains the exact operation and baseline
after an unknown error, cancellation or lost acknowledgement. Calling save again retries that
operation. It refuses to discard or switch documents while its outcome is unknown. The explicit
NotebookEditorStorageError cases mean **no write committed** and release the operation so a conflict
can be shown or a new authoritative snapshot loaded. Do not translate an ambiguous transport error
into one of these definitive cases.

A create request also carries an operationID. Retain/reuse the same request if creation's
acknowledgement is lost. The provider owns durable receipts; the session is not a sync engine.

## Draft and lifecycle events

open preserves the current document/draft on failure or cancellation and refuses to replace unsaved
content unless the caller explicitly passes discardingUnsavedChanges: true. cancelEditing restores
the last acknowledged snapshot only when there is no active or unresolved write.

While save is awaiting storage, typing may continue. The returned revision becomes the new baseline,
but later text/selection stays in the native editor and remains unsaved. One save captures one edit;
a second save can commit subsequent typing. No competing open/create/save lifecycle calls run in
one session.

onEvent reports documentChanged, edited, saved (including hasFurtherEdits), cancelled, selectionChanged,
editingChanged, openLink, quickLook, reminder actions and embeddedContentRequested. It does not emit
private source or opaqueState. The host can read source explicitly and store drafts through its existing
recovery mechanism. The host must retain or recover drafts before disposing of a session. The SDK does
not silently persist drafts in another storage location.

Selection uses UTF-16 source NSRange, as TextKit does, even while Markdown punctuation is visually
folded. select rejects out-of-bounds/overflow ranges. replaceSelection uses the original editor's
undo, parser and editing delegate path.

## Explicit resolution after an authored commit

A shared provider can prove that the original operation committed while a later writer has
already changed the current document. This is distinct from a failed/no-write save. Preserve
the original receipt and present the actual current state and local draft to the user.

After that host decision, call resolveCommittedSave(operationID:currentDocument:draftPolicy:).
The operation must match pendingSaveOperationID; document/projection identity uses exact bytes,
syntax must match, revision must be a real nonempty current token, and no lifecycle write may
be active. The host/provider owns authoritative commit proof; matching text alone is not proof.

keepLocalDraft is the default. The local source/title/selection stay intact against the supplied
current baseline, and differing content remains dirty. A later explicit save creates a new UUID
against that baseline. adoptCurrent explicitly discards the draft. Neither choice writes,
automatically rebases, retries the old mutation or labels it a no-write conflict.
committedSaveResolved is a distinct event containing identity and the resulting dirty state.

Resolve the provider's matching in-memory operation in the same main-actor action as the
editor. The optional NotebookUnifiedDocuments adapter supplies resolveCommittedSave(in:draftPolicy:)
to validate the original native receipt/current read and resolve both atomically; it rolls back its
own state if the editor rejects a mismatched operation, scope or lifecycle. Original durable
journal receipts remain intact.

## Attachments

The original editor resolves relative pictures/files from assetBaseURL. New asset writes require
importAttachments + editSource capabilities, an exact base-folder match and an explicit mayWriteAssets
callback. File URLs alone do not grant permission. The provider/host owns security-scoped access,
asset transaction/ingestion and portable references. Unsupported asset content remains in source.

## Original Hanlin / interactive components

NotebookEditorEmbeddedContentReference carries documentID, projectionID and instanceID plus a
fallback label/summary. NotebookEditorEmbeddedContentHost accepts a host-supplied View builder for
the existing Hanlin renderer/runtime. It shows a fallback until explicit activation, checks the
current document/projection, then mounts that view with the same instance ID. Activation emits an
event; it grants no runtime or network permission. Reference equality/hashing and document/projection
activation checks preserve exact identity bytes; equivalent-looking instance IDs do not share activation.

This is a native mounting/activation hook. It does not implement a MiniApps runtime, compiler,
portable manifest, inline source parser or independent widget store. The integration owner must
connect the original Hanlin SDK and validate inline positions, runtime grants, attachments/state
convergence and full-screen continuity before claiming complete MiniApps integration. Unsupported
markers and opaque data remain unchanged.

## Validation

Focused native tests cover exact Markdown/AsciiDoc and unknown-data preservation; original native
SwiftUI mounting; typing during asynchronous saves; lost-ACK idempotent retry; busy/dirty/cancel
guards; explicit conflict handling; selection coordinates; read-only/capability controls; and
embedded instance ownership. Two follow-up cases prove NFC/NFD source/title edits and exact ACKs,
newer equivalent typing during save, normalized load/save identity refusal, distinct opaque revision
tokens and embedded instance identity. The prior 17 distinct cases retain their original source pins: initial 13,
asset-revocation 1, Unicode 2 and committed-resolution 1. Six additional unsaved-draft and
retired-owner lifecycle cases bring the qualified total to 23. At combined 396677d,
the new 6 plus affected baseline 3 produced 6 passes and 3 title failures. The minimal original
AppKit detached-title correction 8de1b11 was integrated into 6a900a5; only those failed 3
reran and all passed. The other 6 passing checks remain attributed to 396. No failure was
hidden or assertion weakened, and the full 17-case baseline was not rerun.

The new cases cover formatting before first Save, exact reserved creation, later text/title
retention, captured-request recovery across sessions, prior-unknown refusal fences, historical
creation with actual current content, and proven commit without current ownership followed by
explicit durable host handoff. The original controller remains in use throughout.
See the draft lifecycle guide and source-bound validation receipt for actual commands,
test names, retained failed run, raw logs and SHA-256.

Native-owner UIKit build-for-testing receipts remain pinned to 718d21f and e1377cc. They compile
the original editor, import facade and prior committed-save resolution, not the later draft
follow-up. The final 6a900a5 UIKit gate is assigned to the native owner. Earlier
cancellation UI acceptance remains unpassed; these SDK checks make no Simulator UI claim.

The first 14 checks have a verified encrypted archive. The Unicode2 container is retained with identical
SHA-256 on Mac and Google; its single encrypted upload attempt failed with the shared Drive client
Queries/minute quota (403). No encrypted verification is claimed for that follow-up and no local copy
was deleted. The resolution1 evidence is also retained with identical SHA-256 on both hosts;
no new encrypted upload was attempted while that shared quota was failing.

The draft follow-up, including the failed 396 attempt and passed 6a retry/consumer, is retained
with verified matching SHA-256 on Mac and Google. No new encrypted upload was attempted
while the shared quota gate remained active.

This SDK work does not repeat the accepted 10,000-note NotesSyncKit writer/readback and does not
upload TestFlight builds. Physical iPad/background/locked and complete three-app acceptance remain
owned by the integration/release lane.


## Unsaved selected-text entry and retired-owner recovery

The original SDK now supports beginDraft with host-reserved identity, a first explicit Save,
immutable unknown-creation capture/restore, and separate current-owned creation resolution.
A proven commit without current ownership has an explicit durable host recovery handoff;
it never fabricates a saved revision or permits redispatch. See
[the lifecycle guide](Notebook-Editor-Draft-Lifecycle-20261201.md) for exact public types,
provider obligations, refusal/cancellation behavior and the bounded follow-up qualification.
