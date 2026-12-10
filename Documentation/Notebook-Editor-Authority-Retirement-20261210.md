# Notebook editor authority retirement — 10 December 2026

## Source and purpose

This change extends the original `NotebookKit.NotebookEditorSession`; it creates no replacement editor, document store, lifecycle owner or runtime.

Recovery base: `f206f7a9747022e76d00fe34d374fc3ef12efb11`.
Owner: PRO-01 editor/Unified Documents worker in `conv-010da43911c748439d4d1c5e92a92114`.
Branch: `fix/notebook-editor-authority-retirement-20261210-010da439`.

The scoped Unified Documents adapter already fences native operations. Its original host recipe also requires synchronous retirement of the editor UI, but the original editor session had no corresponding terminal API. A read or durable write completing after the host retired could otherwise update the old editor or emit callbacks. Setting a configurable read-only preference alone was reversible and did not fence callbacks or a suspended operation's return.

## Original host composition

Register the existing storage and editor session together with the same original native owner before mounting:

```swift
let token = try workspace.register(
    revoke: {
        storage.revoke()
        session.revokeEditingAuthority()
        // Retire the existing presentation using the host's original lifecycle.
    },
    drain: {
        // The original workspace drains its already registered native operations.
        // Do not await those same operations here or close the owner from its own callback.
    }
)
```

The caller must still cancel and join its original caller tasks as required by its host lifecycle, outside the workspace's registered native drain. This API neither cancels nor drains them and does not establish that a native write was rolled back. Do not unregister on a transient SwiftUI disappearance. The existing host remains the authority for unmounting and retaining unsaved recovery.

A revoked session is terminal. Reopening a document requires a fresh session backed by a current authorized owner. Toggling `configuration.isReadOnly` cannot reactivate a retired session.

## State and recovery

`revokeEditingAuthority()` freezes original editing/title/formatting entry points, selection commands, MiniApp activation, asset authorization and host callbacks. It removes the controller's active asset base while preserving the existing text, title, selection, undo history, document snapshot, pending original operation and provider evidence. These retained values are historical recovery data, not a grant to access the retired owner.

A late load cannot replace the retained draft. A valid mutation response returned after retirement is retained in `acknowledgedAfterRevocation`, with the original pending request kept. It is not installed as a current editor baseline, and no saved event is emitted. The host must use the original provider's actual receipt/journal to reconcile the exact operation. The snapshot is not a new proof format, native receipt or authorization.

Explicit in-memory `capturePendingCreationRecovery()` remains available after revocation. The existing `markCommittedWithoutOwnership` and `handoffCommittedRecovery` APIs remain available for independently verified commit proof and durable capture through the host's existing persistence. Their returned acknowledgement is usable by the host; retired UI callbacks remain fenced.

If an original callback synchronously revokes during reserved creation, the editor checks the fence before entering storage and before a following saved event. The fence does not clear an uncertain input merely because a later error is typed as a pre-dispatch refusal.

## Focused acceptance

The new `EditorSDKAuthorityRetirementTests` class contains eight controls using the original EditorController/session and explicit injected storage/recovery boundaries:

1. Terminal editor retirement, retained draft and denied host/asset/action entry points.
2. Late load cannot replace the original document or unsaved draft.
3. Late durable save preserves operation/response and existing durable recovery.
4. Late reserved creation retains newer local input and recovery capture.
5. Late legacy creation retains the original request without installing content.
6. A refusal returned after revocation does not discard pending input.
7. Synchronous draft-start callback revocation prevents provider dispatch.
8. Synchronous document-change callback revocation suppresses a following saved event.

Run those eight plus the 17 original `EditorSDKTests` and six original `EditorSDKDraftLifecycleTests`, which cover the changed session branches. Expected selected count: 31. This is original macOS editor component acceptance; it does not qualify an actual AnyNativeManagedWorkspace mount/drain, UIKit or installed three-app flow.

Native execution is pending; no PASS is claimed in this source delivery.

## Reused evidence and remaining host gate

The original Unified Documents consumer gate remains preserved at Notebook `74a7d49cec5f31a6f19c5738fa394a790b7f28b6` with original provider `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`: 14 original regressions plus seven scoped-operation controls. See `Packages/NotebookUnifiedDocuments/NativeGate-20261209.md`. The generic provider, consumer routing and native21 receipt are unchanged; they are not rerun or relabelled as current native-host acceptance.

Actual original managed-host acceptance requires a coherent producer source/runtime graph and the existing native owner. At b849, PinkhaAnyNative has an iOS/C++/Hanlin runtime graph and a TorahInspectorKit revision distinct from the headless consumer graph. Its native modules are not present in the current sparse headless Vendor checkout. Reconciliation belongs with the original producer; this editor change does not alter its manifest, package pins, native artifact selection or capability flags. Shared production writes remain disabled.

PRO-02 retains NotesSyncKit, Apple Notes, Nextcloud, Shortcuts, global quality and release. No final product merge or TestFlight upload is part of this worker.
