# Scoped original managed-workspace operations

## Source and acceptance status

This is the Notebook consumer recovery for **original Anytype source b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599 / Unified Documents contract 0.1.6**. It adds no engine, runtime, document store, journal, scheduler or production route. Original native mutation qualification/activation flags remain unchanged.

The eight original consumer files were restored byte-for-byte from Notebook `7162a75e0c8d5783959aac69b7e049fea2c61165` at recovery commit `b1f04d9c068c287d9dabc948a6d8fc87a1467bfc`; those package bytes also equal P2 `022276248f25c4041483f8219d73e379e2ec737a`. The original NotesSync source-ID fix is outside this package and must remain in the assembled product; this recovery does not overwrite it.

**All seven new component methods and all 14 affected original regressions passed in native21 at assembled Notebook 74a7d49.** The initial dd3c308 source-only handoff was NOT_RUN; it is historical, not the current component result. See [the exact native gate](NativeGate-20261209.md). Actual original-workspace mounting, native drain, simulator/installed-app and shared production activation remain separate open gates.

## Why the public scoped initializer is required

A raw `ManagedDocumentsAdapter` retains its original managed service; a `ManagedDocumentsOfflineQueue` retains the protected journal. The old convenience initializer is valid only when the host directly owns their entire lifetime. Capturing either from a completed `performEditorOperation` callback violates the original cooperative borrow.

`NotebookUnifiedOperationProvider` keeps the headless consumer independent of Pinkha's native UIKit/Cxx/full-runtime graph. Its single generic callback uses the actual original SDK types. The host retains its original workspace and re-enters `performEditorOperation` for each callback. The consumer retains the provider, its value snapshots and pending original operation, without keeping a callback's adapter/queue.

Every capabilities/read/create/project/prepare/apply/reconcile/retained-entry/recovery operation goes through that provider. The logical-reference resolver and creation registration callback also complete inside an original operation slot; they cannot keep running outside the parent's drain. Projection and prepare are now async because even those original SDK operations re-enter the owner.

The consumer checks current owner and cancellation before and after each borrowed call. Storage keeps its busy state across async preparation, fences publication after revocation, and retains pending operation IDs, original input and any already validated acknowledgement. Cancellation after dispatch is not reclassified as no-write. A later exact retry still uses the original queue's status/reconciliation path, never a new operation ID or an unconditional mutation replay.

## Exact original producer APIs

| Original file at b849 | Git blob |
|---|---|
| Modules/PinkhaAnyNative/Sources/PinkhaAnyNative/AnyNativeManagedWorkspace.swift |6f0360045e367f79b5a1840b7c6dd62d7565f29d |
| Modules/PinkhaAnyUI/Sources/PinkhaAnyUI/AnyUIPresentationLifetime.swift |45cc719e6aebc1559620589710fa6acf78f7656c |
| Modules/UnifiedDocumentsSDK/Sources/UnifiedDocumentsSDK/ManagedDocumentsAdapter.swift |b1140b94158ef8bab85317a99c6f13c91b71241a |
| Modules/UnifiedDocumentsSDK/Sources/UnifiedDocumentsSDK/ManagedDocumentsOfflineQueue.swift |be93e4a3d956d5bade7e572255620d198a7ebb71 |
| Modules/UnifiedDocumentsSDK/Package.swift |37eb9574e4c44454094c2583055376116313b669 |
| Modules/PinkhaAnyNative/Package.swift |e31df4905a1f1e571a608fe1a1289a88aa39161f |

[Original borrower](https://github.com/davidpovarsky/anytype-swift/blob/b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599/Modules/PinkhaAnyNative/Sources/PinkhaAnyNative/AnyNativeManagedWorkspace.swift) · [original lifecycle](https://github.com/davidpovarsky/anytype-swift/blob/b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599/Modules/PinkhaAnyUI/Sources/PinkhaAnyUI/AnyUIPresentationLifetime.swift) · [producer integration contract](https://github.com/davidpovarsky/anytype-swift/blob/b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599/Modules/PinkhaAnyNative/EMBEDDABLE-MANAGED-EDITOR.md).

The original workspace requires all service/journal work to finish inside its awaited callback and checks its original lifetime after return. Its register(revoke:drain:) callback revokes consumers synchronously before draining. The producer expressly says a consumer drain must not await the same native operations. Closing the owner from within its own operation is prohibited.

## Concrete host composition

The following code belongs to the host that already owns the authenticated original workspace. It is an exact API composition recipe, **not a claim this host has been compiled or mounted**. Importing PinkhaAnyNative into the headless package would introduce its iOS27/Cxx/Hanlin/runtime graph and historical Torah96c94 pin; this patch deliberately keeps that assembly with the existing host owner.

```swift
import Foundation
import NotebookKit
import NotebookUnifiedDocuments
import UnifiedDocumentsSDK
import PinkhaAnyNative

@MainActor
final class OriginalWorkspaceOperations: NotebookUnifiedOperationProvider {
    private let workspace: AnyNativeManagedWorkspace
    private let workspaceID: String

    init(workspace: AnyNativeManagedWorkspace, workspaceID: String) {
        self.workspace = workspace
        self.workspaceID = workspaceID // Existing host logical mapping.
    }

    var isCurrent: Bool { workspace.isCurrent }

    func withOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            ManagedDocumentsAdapter, ManagedDocumentsOfflineQueue
        ) async throws -> Value
    ) async throws -> Value {
        let workspaceID = self.workspaceID
        return try await workspace.performEditorOperation { service, journal in
            let adapter = try ManagedDocumentsAdapter(
                service: service, workspaceID: workspaceID)
            let queue = try ManagedDocumentsOfflineQueue(
                scope: adapter.scope, journal: journal)
            return try await operation(adapter, queue)
        }
    }
}

@MainActor
func makeNotebookStorage(
    workspace: AnyNativeManagedWorkspace,
    scope: UnifiedDocumentScope,
    resolve: @escaping NotebookUnifiedEditorStorage.ReferenceResolver,
    register: @escaping NotebookUnifiedEditorStorage.ReferenceRegistration,
    revokeOriginalPresentation: @escaping @MainActor () -> Void
) throws -> (storage: NotebookUnifiedEditorStorage, registration: UUID) {
    let operations = OriginalWorkspaceOperations(
        workspace: workspace, workspaceID: scope.workspaceID)
    let storage = NotebookUnifiedEditorStorage(
        scope: scope, operations: operations,
        queueDrainPolicy: .hostManaged,
        resolveReference: resolve, registerReference: register)
    let token = try workspace.register(
        revoke: {
            storage.revoke()
            revokeOriginalPresentation()
        },
        drain: {
            // SDK AND registry awaits already belong to original workspace slots.
            // Do not await those same native operations or close the workspace here.
        })
    return (storage, token)
}
```

The queue facade uses the already borrowed original journal. It does not open a journal, retain it between callbacks or establish another durable source. The default hostManaged drain policy preserves the original host scheduler. The old drainOwnedQueue policy still means explicitly authorized whole-queue dispatch; it must not be selected merely to make one document save. No second synchronization loop was added.

The host must register revocation before mounting/starting its editor, retain its existing draft/uncertain-save state, and synchronously revoke the original UI when the owner retires. The original session now exposes `revokeEditingAuthority()` for that UI fence; call it alongside `storage.revoke()` in the same original owner callback. This does not replace owner cancellation/drain or permit shared-write activation; see [the session lifecycle contract](../../Documentation/Notebook-Editor-Authority-Retirement-20261210.md). `storage.revoke()` is an irreversible admission/publication fence, not a drain, rollback or save. It intentionally retains pending input and known receipts.

For ordinary child unmount, the host uses its existing dirty/pending navigation policy, cancels and joins its actual caller tasks outside the workspace's registered drain, then unregisters the token. Do not unregister merely on a transient SwiftUI onDisappear. Do not call owner close/suspend from a resolver or registry callback; those callbacks now run inside its own awaited operation slot.

## Manifest and dependency ownership

At the accepted native21 source74a7d49, Package.swift required the explicit absolute `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` and the original local Modules/UnifiedDocumentsSDK, PinkhaAnyEngine and PinkhaAnyHost. The current manifest gained a default pinned `Vendor/UnifiedDocuments` checkout path at0aec7c4e9656e2a9393de6df77b0bdc9903b493a; the explicit original-root override remains supported. NotebookKit remains the original sibling package, with the same Swift tools6.0 and macOS/iOS27 floor. This later source-routing change does not retag native21 as current full native-host graph acceptance. File existence is not a producer permission or lifetime grant. The three consumer production files and four test/fixture files remain byte-identical to native21; see the [source and acceptance reconciliation](../../Documentation/Validation/Editor-Acceptance-20261211/README.md).

Recovery b1f04d9 restored the following historical Package.resolved. It was subsequently superseded by generated lock 8946369 after the original resolver reconciled b849 with current NotebookKit. The current seven pins, exact command and preserved resolve attempts are in [the native gate report](NativeGate-20261209.md).

Historical restored pins:

| Package | Original revision |
|---|---|
| beautiful-mermaid-swift1.0.4 |6a23a29e91af8f5b3e9fc09945332ca193bd69ec |
| elk-swift1.0.2 |32f8042e3509a4819f00ff9cd46e829ec2b26da0 |
| swift-asn1 1.7.6 |811e7af3a1829600a9bc34e03ff70d2e849c28c7 |
| swift-crypto3.12.3 |e8d6eba1fef23ae5b359c46b03f7d94be2f41fed |
| SwiftMath1.7.3 |fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7 |
| TorahInspectorKit |6da2de8fdc8eb8961f7b331d5ffbb3cf2737b5de |

The native gate used an immutable 572-file b849 snapshot and current Notebook 74a7d49. Original producer manifests and locks stayed byte-identical. The consumer lock adds the existing NotesSyncKit SwiftSoup2.14.4 dependency and uses the fc4 Torah revision required by original PinkhaKit. A path existing or contract string matching alone still does not establish native-host compatibility.

## Authored focused controls

All seven methods in NotebookUnifiedScopedOperationTests passed in the native21 gate at 74a7d49, together with all 14 affected original regressions. Their initial dd3c308 source-only delivery was NOT_RUN. They cover:

- Every SDK and async host-registry entry re-enters the provider; a revoked provider denies further admission.
- A cancelled caller does not enter a new borrow.
- Async preparation keeps busy ownership; cancellation cannot dispatch the edit.
- A late read cannot publish a capture after owner revocation.
- In-flight cancellation keeps ownership until return; unknown write retries reconcile the same ID and exact original input.
- A returned valid write receipt survives revocation without reporting a completed save or clearing pending.
- A late creation-registry callback preserves the original creation and receipt.

The routing probe deliberately refuses before receiving SDK facades; it proves routing, not execution of an invented SDK. Other tests use original public SDK value fixtures with explicit transport/registry boundaries and controlled suspension. They do not qualify original native journal durability, actual borrower cancellation/drain, ACL, current native binary, UI, three-app behavior or encrypted production enrollment.

The assembled consumer now compiles and all 21 affected controls pass; raw failures and source hashes remain preserved. Future acceptance must validate the actual original host composition and teardown while work is admitted. The returned-receipt fixture covers a receipt delivered to the consumer; a native owner that refuses a late scoped return retains its receipt in the original journal, not necessarily in local lastAcknowledgement. No production route should be enabled from this component gate alone.
