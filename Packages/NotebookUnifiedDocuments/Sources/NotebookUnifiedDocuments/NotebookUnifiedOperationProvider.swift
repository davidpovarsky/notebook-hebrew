import Foundation
import UnifiedDocumentsSDK

/// A host-owned bridge to the ORIGINAL managed workspace operation API.
///
/// Implement this by retaining the original AnyNativeManagedWorkspace only.
/// Inside each performEditorOperation(service, journal) callback construct the
/// original ManagedDocumentsAdapter and ManagedDocumentsOfflineQueue over that
/// same service/journal, await the supplied operation, then return only its value.
/// Never retain or return those borrowed facades, create another journal/runtime,
/// start escaping work, or translate a thrown owner error into a no-write result.
///
/// The original workspace owns cancellation and native drain. Before mounting,
/// the host registers storage.revoke() with that workspace's synchronous revoke
/// callback and revokes the original editor UI at the same time. The registered
/// consumer drain must not await those same native operations. See
/// SCOPED-OPERATIONS.md for the exact b849 producer composition and limits.
@MainActor
public protocol NotebookUnifiedOperationProvider: AnyObject {
    var isCurrent: Bool { get }

    func withOperation<Value: Sendable>(
        _ operation: @escaping @Sendable (
            ManagedDocumentsAdapter, ManagedDocumentsOfflineQueue
        ) async throws -> Value
    ) async throws -> Value
}
