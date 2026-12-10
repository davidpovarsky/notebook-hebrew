# Original editor: unsaved drafts and retired-owner recovery

> Recovery note — 10 December 2026: Restored from original Notebook `7162a75e0c8d5783959aac69b7e049fea2c61165`. Historical source/acceptance statements below retain their original revisions. For current terminal authority behavior and the accepted native31, read [authority retirement](Notebook-Editor-Authority-Retirement-20261210.md). The subsequent [presentation retirement follow-up](QA/Notebook-Editor-Presentation-Retirement-20261210.md) is source-only, NOT_RUN; actual managed-host and three-app acceptance remain open.

This is an additive API in the existing NotebookKit editor. It uses the original controller,
toolbar, title field, source parser, undo and native SwiftUI host. It creates no document
revision, empty annotation, serializer, journal or native runtime merely to display an editor.

## Selected text before the first Save

The host reserves a stable logical identity and a creation operation using its existing
authority. It can then open selected text without storage I/O:

~~~swift
let draft = NotebookEditorDraft(
    documentID: reservedLogicalID,
    projectionID: "draft",
    operationID: creationOperationID,
    title: initialTitle,
    source: selectedText,
    syntax: .markdown,
    opaqueContext: existingHostCreationContext
)
try session.beginDraft(draft)
// Mount NotebookEditorView(session: session) in the host's existing screen or pane.
// Only the user's explicit Save calls:
let created = try await session.save()
~~~

Before Save, session.document is nil and session.draft contains the reservation. The original
editor is formatting-capable; no saved revision exists. draftStarted and edited carry the
reserved presentation identity. selectionChanged carries a UTF-16 range for the active session.
draftStarted is distinct from documentChanged and carries no revision.
The host can configure the original toolbar and supported commands as for a saved document.

Unsaved capabilities are text/title only. Relative asset materialization, saved native blocks
and MiniApps runtime activation require their existing authorized saved context. The draft
does not grant file access or pretend that its presentation projection is a native block.

NotebookEditorCreateRequest adds optional reservedDocumentID. A provider must honor it or
refuse definitively BEFORE dispatch. The operation ID and logical document ID may differ
when the original host supports that distinction, as in an atomic AnnotationStore transaction.
The current Unified native creation contract uses operationID as its logical UUID: its adapter
accepts a reservation only if it is that exact canonical lowercase UUID, and refuses other
reservations before dispatch.

## Captured first creation and later typing

The first Save captures source, title, syntax, opaque context, reserved identity and operation
once. storage.create receives that exact request. An unknown outcome keeps it immutable.
A later Save retries the original request before any later local edits; replacement, discard
and a competing creation remain blocked.

Typing and title changes while creation awaits remain in the original controller. A valid
creation acknowledgement installs only the real baseline, preserving later text and selection.
Those later edits remain dirty. Only a subsequent explicit Save submits a new edit operation
against the returned real revision. The first creation may assign a different native projection
ID from the draft's presentation ID.

Acknowledged source/title/identity must match exact UTF-8 bytes. A normalized body, wrong
reserved ID, empty revision or wrong syntax remains unresolved. A cancelled caller does not
erase an actual successful durable creation.

Definitive no-write creation refusals retain the exact captured request for retry, but allow
explicit cancelEditing or replacement with a fresh host reservation. The SDK never changes
the original captured body under its operation UUID. Unknown outcomes cannot use that discard
escape. A later preflight refusal cannot erase an earlier possible commit, including after
reopening a retained creation. The same rule protects a retained ordinary save. The provider's NotebookEditorStorageError values mean NO mutation committed;
a commit followed by loss of read authority must use a distinct committed/unknown outcome.

Immediate create(request:) is still available. Supplying reservedDocumentID first installs the
true local draft and captures the request before emitting draftStarted or dispatching storage. Synchronous
host callbacks cannot replace it with another draft. Legacy immediate creation without a
reservation retains unknown requests but has no safe reserved editor identity for retired-owner
handoff; use the new reservation path for that flow.

## Cross-view or app-loss recovery of unknown creation

The host owns durable recovery in its existing ledger/draft storage. These public value APIs
separate the frozen submitted request from subsequent local typing:

~~~swift
let recovery = try session.capturePendingCreationRecovery()
// Persist recovery.request, recovery.latestDraft and recovery.selection through the
// host's existing recovery authority. Retain later captures before disposing of the view.

// With an appropriately authorized original provider in a new session:
try reopenedSession.restorePendingCreation(recovery)
let originalCreation = try await reopenedSession.save()
~~~

Capture is read-only and may occur while creation awaits. Restore performs no storage I/O,
validates exact reserved identity/operation/syntax/opaque context and a bounded UTF-16 selection
before replacing the current view, then marks the operation conservatively unknown. The next
Save sends recovery.request unchanged. It does not rebuild a request from recovery.latestDraft.
A host must persist/read these values through its original storage; the SDK supplies no disk
format, background checkpoint or duplicate journal.

## Historical creation with authorized current content

A proven original creation may already have newer content from another writer. It must not be
accepted as an exact acknowledgement of the old seed or mistaken for owner retirement:

~~~swift
try session.resolveCommittedCreation(
    operationID: originalOperationID,
    currentDocument: actualOwnedCurrentProjection,
    draftPolicy: .keepLocalDraft
)
~~~

The host supplies the original authored proof separately. The method checks reserved logical
identity, syntax and real current revision; the native projection may differ from the draft.
Keeping the draft is the default. adoptCurrent explicitly discards it. Neither choice writes
or retries creation. committedCreationResolved is distinct from a normal saved event.
A later explicit edit uses the current revision and a fresh save UUID.

## Proven commit without current ownership

If an original account/source owner retires after committing, the provider may prove the
transaction while correctly refusing to deliver current content. Do not manufacture a
NotebookEditorDocument from cached text or call resolveCommittedSave with a fabricated revision.

After the in-flight storage call ends, the host passes the actual original receipt:

~~~swift
try session.markCommittedWithoutOwnership(
    operationID: originalOperationID,
    documentID: pendingEditorDocumentID,
    projectionID: pendingEditorProjectionID,
    receipt: originalOpaqueCommitReceipt
)
~~~

The operation and complete pending editor identity must match exactly. For a creation,
projectionID is its reserved presentation identity; the opaque original receipt retains any
native assigned identity. Receipt bytes must be nonempty and are never parsed by the editor.
This method relies on the host's original proof, not on matching text.

The session now has no current document. It preserves the original operation and latest local
draft, revokes its asset base, freezes source/title/formatting, suppresses stale provider lookups
and file/runtime actions, and blocks save/create/open/cancel. Repeating the same proof is
idempotent; replacing it with a different proof is refused. The operation is proven committed,
so no redispatch is permitted.

The host can explicitly transfer recovery through NotebookEditorRecoveryPersistence:

~~~swift
let acknowledgement = try await session.handoffCommittedRecovery(to: existingHostRecovery)
if session.isClosedForRecovery {
    // The host may now dismiss this terminal session.
}
~~~

persistEditorRecovery receives an immutable NotebookEditorRecoveryHandoff containing the
original submitted operation/baseline, authored receipt, latest local source/title, syntax and
selection. A saved baseline in this payload is historical input, not current owned content.
The host must durably capture it using its existing authority and return a
NotebookEditorRecoveryAcknowledgement bound to handoffID and operationID, with its opaque
durable persistence receipt. It must never dispatch the original mutation from this callback.

A failure or mismatched acknowledgement preserves the same handoff UUID and exact payload.
The native view is frozen during transfer. Before closing, the SDK also compares actual
source/title/native selection and proof, so programmatic controller changes cannot be dropped
behind a disabled view. Such changes remain visible and require explicit host recovery;
the old immutable handoff is not silently rewritten under the same UUID. No-op callbacks
alone do not invalidate a byte-identical handoff.

Only a valid durable acknowledgement makes the session terminally closedForRecovery.
recoveryHandedOff is distinct from saved. No baseline is advanced, no current snapshot is
delivered, and no mutation is sent. The original draft and receipt remain available in the
handoff value and the host's durable storage. Reopening requires a fresh authorized provider
and session: read/reconcile the original identity, present the retained local draft, then let
the user choose a new edit against actual current content. Never reuse the proven operation
as a fresh create/save.

## Focused qualification

Six new lifecycle cases cover original unsaved formatting, first explicit creation, later typing,
exact unknown-create capture/restore, refusal/ACK boundaries, historical current creation,
retired-owner durable handoff, synchronous callback admission and programmatic drift.
The original create, read-only/formatting and selection/cancel cases are the three affected
baseline checks. The optional Unified consumer adds one reserved-identity admission case.

The nine-case SDK cohort ran at combined source 396677d: six passed and three failed four
title assertions. The failure exposed an original AppKit bug: two absent responders were
treated as an active title editor, so a detached controller ignored a committed title update.
Component 8de1b11 corrects that predicate and adds detached-state/captured-title assertions;
no late-typing assertion was weakened.

Only the three failed methods reran at combined source 6a900a5 and all passed. The other six
passes remain attributed to 396677d. The single reserved-identity consumer case then passed
sequentially against an owned immutable copy of original provider c526fd1, contract 0.1.2.
All 413 Notebook files and 483 provider files matched their exact manifests before and after.
The bounded SwiftPM commands used two jobs and accepted resolved versions.

This adds six distinct SDK cases to the earlier 17, for 23 qualified cases across their stated
sources; three affected old cases were also rechecked. The consumer now has 14 distinct cases:
the prior 13 still belong to original provider 7a678a1/0.1.1 and the new case to c526fd1/0.1.2.
There was no full-suite rerun, native engine rebuild or Simulator UI run. Exact commands,
test names, raw result/log SHA-256, the preserved failed attempt and archive status are in
[the draft validation receipt](Notebook-Editor-Draft-Validation-20261201.json).

Production hosts must still provide their original durable recovery persistence and adopt
the selected-text/first-save flow. These failure fixtures exercise the original editor and
public provider contract; they do not prove an app's real ledger, physical device behavior or
three-app convergence. The final UIKit compile remains with the dedicated native owner.
