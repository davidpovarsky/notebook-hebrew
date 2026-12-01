# Managed-document editor component — isolated experiment

Branch: experiment/managed-documents-ui-20261201
Base: 20c827b4d25b7b0013394123b52cd708dc47c8f5
Scope: a consumer of the existing ManagedNotebookDocumentClient, not a new document store or application runtime.

## Implemented

ManagedNotebookDocumentController is a MainActor observable state machine with explicit loading, ready, editing, saving, conflict and unavailable phases. It uses the existing account/Space/runtime-generation-bound client for all reads and writes. Only an existing top-level paragraph of at most 65,536 UTF-8 bytes can be changed. Unknown/rich/nested blocks and attachments are read-only. No create, insert, delete, complete-Markdown replacement or file mirror was added.

ManagedNotebookDocumentEditor is an injectable native SwiftUI view. It provides a read-only document display, eligible paragraph selection, local draft editor, verified save, explicit reload/retained-draft choices and clear uncertain-write/session status. Hebrew/English strings follow the host locale, alignment is semantic leading, and no token, URL or login field exists. The text is displayed verbatim and mixed writing directions are not reordered.

No app entry point, menu, storage preference, entitlement, transport factory or runtime dependency was modified. Merely compiling these files does not activate managed storage in Notebook.

## Safety and lifecycle

- Each asynchronous operation captures a request-generation UUID and document identity. A response cannot replace a newer document selection or reactivate an invalidated session.
- A pending save blocks another save and document navigation. There is no automatic write retry.
- Stale/uncertain writes preserve the submitted draft and disable save. A reload can explicitly discard the draft or retain it for comparison.
- Keeping a draft after reloading enters a review state. A separate “Use my draft after reviewing” choice adopts the current paragraph as its new base without writing. Only a later Save invokes the client.
- An oversized draft is kept intact and cannot be saved; input is never silently truncated.
- Missing/changed paragraph type retains the draft but cannot overwrite another block.
- Discarding a draft does not turn a failed read into a valid snapshot or enable an unavailable document.
- The runtime owner must call invalidateSession() before replacing account, Space, engine generation or lease. The client independently checks the lease before and after every transport operation.
- Construct a new controller for a newly bound client. Remove the old view before showing another account; retained drafts belong to the old controller/session.
- The host must intercept ordinary navigation/dismissal away from this view when a draft or write is pending. Keep the controller alive until the user chooses to discard or the owner deliberately retains it for recovery. openDocument() fences navigation through the controller; an external SwiftUI dismissal can otherwise deallocate the in-memory draft.
- Session revocation is different: immediately invalidate and remove the old-account view, even if a draft exists. Any owner-retained recovery must remain scoped to that account and must not appear in a new account session.
- Draft retention is in-memory only. App termination, crash persistence and cross-session draft recovery are not implemented or claimed.

## Legitimate host composition

The owning app must already possess an authenticated client supplied by its native runtime/session owner. The component does not acquire credentials, construct an HTTP session or select a server.

~~~swift
// Inside the legitimate host owner, after its runtime/session binding exists:
let controller = ManagedNotebookDocumentController(
    client: authenticatedManagedClient,
    objectID: existingManagedObjectID
)
let editor = ManagedNotebookDocumentEditor(controller: controller)

// On owner-observed account/Space/runtime/lease invalidation, on MainActor:
controller.invalidateSession()
// Remove the old view. A replacement session gets a fresh bound client/controller.
~~~

Notebook currently lacks the required runtime/package composition for this experiment. The native/client owner is responsible for the authenticated route binding; this component is deliberately not attached to the ordinary NoteDocument editor. A fixture transport is used only by the explicit acceptance executable.

## Focused acceptance

ManagedNotebookEditorProbe.swift compiles alongside the unchanged client and new controller. It has 13 bounded behavioral scenarios:

1. Unicode load and eligibility limited to existing top-level paragraphs.
2. Draft clearing only after verified Unicode readback.
3. Stale conflict retaining draft, latest-content review and explicit later write.
4. Uncertain ACK without automatic/duplicate write, including a matching reread.
5. Delayed response discarded after switching documents.
6. Delayed read discarded after session invalidation.
7. In-flight write completion unable to clear draft/reactivate invalidated session.
8. Repeated save/navigation blocked during a pending write.
9. Failed reload retaining draft, with discard unable to revive stale availability.
10. UTF-8 limit enforcement without truncating input.
11. Removed/changed block type retaining draft without overwriting rich content.
12. Dirty document navigation requiring explicit discard.
13. Client lease revocation disabling the controller before dispatching a write.

The sole native_preflight owner runs the bounded compile/probe and SwiftUI typecheck. Google has no Swift compiler installed; no duplicate compiler/environment was installed for this task.

Suggested source-only commands for that owner, from this exact experiment source root:

~~~bash
swiftc -swift-version 6 \
  Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentClient.swift \
  Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentController.swift \
  Experiments/ManagedDocuments/ManagedNotebookEditorProbe.swift \
  -o /tmp/managed-notebook-editor-probe

/tmp/managed-notebook-editor-probe

swiftc -swift-version 6 -typecheck \
  Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentClient.swift \
  Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentController.swift \
  Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentEditor.swift
~~~

Exact toolchain, source SHA, command status and receipt are recorded by that owner. At initial source handoff, these checks are pending; test source is not a PASS claim.

## Remaining host acceptance gate

A real Notebook runtime owner must supply the authenticated, account/Space/engine-bound client, deliver synchronous invalidation, present this editor for an already managed object and demonstrate a real native read → paragraph edit → conditional write → verified reread. Test an actual account/Space switch, transport interruption and externally changed paragraph with both apps, while preserving ordinary encrypted objects and unrelated blocks.

Until that gate is met, this is an implemented and testable isolated UI/controller component. It is not full Notebook/Pinkha application E2E, production managed-document support, offline merge, existing-user migration or a release/TestFlight change. Keep it on the experimental branch.
