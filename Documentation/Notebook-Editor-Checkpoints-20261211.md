# Original editor draft checkpoints

Source lineage: `cfd8f388230753ca4a1244f2bc161f4bd97146af` (the accepted native7 original presentation handoff).
This addition stays inside NotebookKit's original `NotebookEditorSession` and `EditorController`.
It creates no document format, runtime, database, serializer or recovery queue.

## Supported transition

```swift
// The host retains both sessions and the transition state until this sequence succeeds.
let checkpoint = try outgoing.prepareDraftCheckpoint()
let incoming = NotebookEditorSession(storage: originalTargetStorage)
let receipt = try await incoming.retainDraftCheckpoint(checkpoint, from: outgoing)
try outgoing.completeDraftCheckpointTransfer(
    checkpoint, retainedBy: incoming, receipt: receipt)
// The host may now replace its presented original editor with incoming.
```

Retain the exact checkpoint and any successful target receipt in the host's transition state.
An error must enter the cancellation/recovery policy below before the host disposes either
session. In particular, do not cancel the source and drop a target that already retained a
draft: first resolve that exact target receipt, and keep a stale target for explicit recovery.

Capture freezes native editing without retiring the outgoing session or calling storage.
It retains the original saved document (logical/projection identity, original revision, syntax,
opaque provider bytes, asset reference and capabilities), or the original unsaved reservation.
Current unsaved source/title and UTF-16 selection are carried separately from the saved baseline.
Markdown/AsciiDoc, unknown source blocks, original MiniApp envelopes, table and attachment references
are copied exactly; no rendering preview is substituted.

The empty target independently loads a saved document through its own original storage and refuses
any changed identity/revision/source/title/opaque data/assets/capabilities. This load does not save.
An unsaved reservation may transfer only between sessions using the same original storage object.
It retains the original creation operation and performs no load or create. Only a later explicit
first Save creates it.

The target stays frozen until the source validates its original retention receipt and both live
sessions in the same main-actor turn. Only then is the outgoing editor session retired and the
target activated. This does not close, cancel or drain a native workspace owner. The host remains
responsible for those original lifecycle operations and for replacing its presentation.

## Cancellation and freshness

If loading throws, is cancelled, loses either owner, or returns a different provider context,
the target stays empty and the source/checkpoint remain intact. No possible write is recast as
a no-write result. The source's temporary freeze is explicitly reversible using
`cancelDraftCheckpoint`; the original controller, source, selection and native Undo manager
remain alive.

After a successful retention but before completion, call `discardRetainedDraftCheckpoint` on
the target and `cancelDraftCheckpoint` on the source to abandon the switch. A target whose
receipt has become stale cannot silently discard newer content. Keep its current draft for
explicit recovery instead.

Native reload, source edits, selection change-and-return, host configuration change and owner
retirement invalidate old witnesses. A checkpoint cannot be consumed by a different source
session with identical logical IDs. Only one target can reserve a given checkpoint, including
while its read-only load is suspended. A failed/cancelled target releases only its own reservation.

The target does not inherit the outgoing `mayWriteAssets`, callbacks or owner. Asset access still
uses its own original provider snapshot and host authorization. Original source Undo/Redo remains
available on cancellation. A successfully retained target begins a new editor Undo history;
native UndoManager instances are not serialized or moved across editors.

## Explicit refusal boundaries

Busy/pending or unknown Save/create, post-commit recovery, revoked authority, marked native text,
title editing, drawing, pointer tracking, and an original live embedded-content binding refuse
capture. Capture neither forces an IME commit nor flushes a document/asset mutation.

An external renderer requested through the SDK's supplied-content hook has no typed original
drain receipt in the published contract. A session that has requested one therefore refuses
checkpoint capture conservatively. The host must not treat hiding a view or making it read-only
as proof of runtime completion. This change does not add an alternative runtime/drain protocol.

## Consumer contract and acceptance limits

This is the original Notebook-to-Notebook in-memory checkpoint/retention route. It can be used
for a change of original Notebook editor instance/host. Pinkha's original import/retention receipt,
scope permissions and native owner lifecycle still need their producer's coordinated contract.
Otzaria must retain its unsupported cross-editor switch guard until that target contract and the
actual host acceptance are available. Shared writes and the no-E2EE experiment remain disabled
and isolated. No product merge or release is performed here.

The new native test class uses the real original AppKit controller/session with an explicitly
identified storage boundary fixture. It is not evidence of live AnyNativeManagedWorkspace,
native Hanlin runtime, installed three-app, UIKit, physical iPad or remote convergence acceptance.
Prior native7/native31/native21 receipts retain their own source identities and overlap accounting.


## Actual native acceptance

Code `aaedca7efa0bf908dd0b9de62a10316e9d863ba5` passed the original native24 selection on
11 December 2026: 16 new checkpoint cases and eight affected existing cases, zero failures
and zero skips. All 435 source files and four original dependency pins remained exact.
The complete relevant logs, source binding, closure and verified encrypted archive restore
are in [the native24 evidence](Validation/Editor-Checkpoint-20261211/README.md).
This receipt has the platform and producer boundaries stated above.


The same code also passed a separate original NotebookKit product compilation for
arm64 iOS Simulator, minOS/SDK 27.0, with all 435 source files and four pins unchanged.
See [the UIKit compilation and verified product archive](Validation/Editor-Checkpoint-20261211/UIKit/README.md).
This adds compilation evidence, not UIKit runtime or physical-device acceptance.
