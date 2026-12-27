#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation
import HanlinHostContracts
import HanlinTorahTools
import NotebookKit
import NotebookTorahIntegration
import TorahInspectorCore

/// Adapts the original Torah contribution to the SAME Application Host. The
/// Inspector's actual repository owns the registry and provider preparation.
/// Note actions enter the same native dispatcher as App Intents, after the SDK validates the displayed scope.
@MainActor
final class NotebookHanlinTorahContribution: HanlinApplicationToolContributor {
    /// Select the original source-scoped contribution before the SDK freezes
    /// its request/catalog. These declarations grant no tool or write access.
    static func applicationToolPreparation() throws -> HanlinApplicationToolPreparation {
        var declarations = try [HanlinTorahOperation.read, .search, .cite].map {
            try HanlinTorahToolSchema.declaration(for: $0)
        }
        #if os(iOS)
        declarations += try NotebookAction.declarations()
        #endif
        // Original TorahStudyNativeTools register these two aliases without an
        // app owner; NativeToolCanonicalShadowAdapter identifies native.system.
        // Other native tools and the contributor's duplicate checks stay intact.
        return try .init(declarations: declarations, replacingNativeToolIDs: [
            .init(providerInstanceID: .init(validating: "native.system"),
                  localToolID: .init(validating: HanlinTorahOperation.read.rawValue)),
            .init(providerInstanceID: .init(validating: "native.system"),
                  localToolID: .init(validating: HanlinTorahOperation.search.rawValue)),
        ])
    }

    private typealias SourceAccess = @MainActor @Sendable (HanlinHostContext) throws -> HanlinTorahAccess

    private let session: HanlinHostSession
    #if os(iOS)
    private let noteURL: URL
    #endif
    private let registry: TorahProviderRegistry
    private let sourceAccess: SourceAccess
    private let catalog: HanlinTorahToolContributor

    init(source: NotebookHanlinSourceScope, torahHost: NotebookWorkspaceTorahHost,
         session: HanlinHostSession,
         validateRegistration: @escaping @MainActor @Sendable () throws -> Void) throws {
        try validateRegistration()
        try source.validate()
        guard let runtime = torahHost.runtime,
              runtime.repository === source.inspector.repository,
              let registry = source.inspector.repository.sourceRegistry,
              runtime.repository.sourceRegistry === registry else {
            throw HanlinHostError.unsupportedProviderCapability
        }
        let repository = runtime.repository
        let allowNetwork = runtime.sourceSearchAllowsNetwork
        // The actual displayed source limits this contribution. Merely being
        // registered elsewhere never grants another corpus or provider here.
        let providerID = source.inspector.focus.selection.providerID
        let access: SourceAccess = { [weak torahHost] context in
            try Task.checkCancellation()
            guard context == session.context, let torahHost,
                  let current = torahHost.runtime,
                  current.repository === repository,
                  current.repository.sourceRegistry === registry,
                  current.sourceSearchAllowsNetwork == allowNetwork else {
                throw HanlinHostError.staleContext
            }
            try validateRegistration()
            try source.validate()
            try runtime.validateHost()
            try current.validateHost()
            // Original validators may synchronously retire or replace the
            // source. Recheck the actual owner, not just a captured Boolean.
            guard let after = torahHost.runtime,
                  after.repository === repository,
                  after.repository.sourceRegistry === registry,
                  after.sourceSearchAllowsNetwork == allowNetwork else {
                throw HanlinHostError.staleContext
            }
            try validateRegistration()
            try source.validate()
            return HanlinTorahAccess(context: context, providerIDs: [providerID],
                operations: [.read, .search, .cite], allowNetwork: allowNetwork)
        }
        _ = try access(session.context)
        self.session = session
        #if os(iOS)
        noteURL = source.binding.selection.fileURL
        #endif
        self.registry = registry
        sourceAccess = access
        catalog = try HanlinTorahToolContributor(registry: registry,
            authority: .init(catalogAccess: { context in try await access(context) },
                invocationAccess: { _, _ in throw HanlinHostError.denied }))
    }

    func tools(for context: HanlinHostContext,
               alongside original: [HanlinHostTool]) async throws -> [HanlinHostTool] {
        // The original contribution refuses duplicate aliases/identities.
        // Do not rename or suppress a legacy route to make installation pass.
        var offered = try await catalog.tools(for: context, alongside: original)
        #if os(iOS)
        let notes = try NotebookAction.declarations()
        let existing = original + offered
        for tool in notes where existing.contains(where: {
            $0.route.alias == tool.route.alias || $0.route.logicalToolID == tool.route.logicalToolID
        }) { throw HanlinHostError.duplicateAlias }
        offered += notes
        #endif
        return offered
    }

    func recognizes(_ invocation: HanlinHostInvocation) -> Bool {
        #if os(iOS)
        if NotebookAction.matching(invocation) != nil { return true }
        #endif
        return catalog.recognizes(invocation)
    }

    func execute(_ invocation: HanlinHostInvocation,
                 progress: @escaping HanlinHostProgressHandler,
                 validateCurrent: @escaping @MainActor @Sendable () async throws -> Void)
        async throws -> HanlinHostExecutionResult {
        let access = sourceAccess
        let session = self.session
        #if os(iOS)
        if let action = NotebookAction.matching(invocation) {
            guard invocation.session == session, let bytes = invocation.originalArgumentsJSON,
                  let json = String(bytes: bytes, encoding: .utf8) else { throw HanlinHostError.staleContext }
            try await validateCurrent()
            let original = try access(session.context)
            let expectedNote = noteURL
            let completed = try await NotebookActionHost.shared.dispatch(action, json: json) {
                guard Workspace.shared.note?.url == expectedNote else { return false }
                guard invocation.request.deadline.map({ $0 > .now }) ?? true else { return false }
                return (try? access(session.context)) == original
            }
            if action == .read { try await validateCurrent() }
            return .init(result: .init(invocationID: invocation.request.id,
                logicalToolID: invocation.request.logicalToolID, outcome: completed.result.outcome,
                completedAt: .now), effectState: completed.effectState, context: session.context,
                reconciliationReference: completed.reconciliationReference)
        }
        #endif
        let contribution = try HanlinTorahToolContributor(registry: registry,
            authority: .init(
                // The issued execution validator recomputes this catalog.
                // Calling it here would recursively reenter catalog building.
                catalogAccess: { context in try await access(context) },
                invocationAccess: { invocation, operation in
                    guard invocation.session == session else { throw HanlinHostError.staleContext }
                    try await validateCurrent()
                    let before = try await access(invocation.session.context)
                    guard before.operations.contains(operation) else { throw HanlinHostError.denied }
                    try await validateCurrent()
                    let after = try await access(invocation.session.context)
                    guard after == before else { throw HanlinHostError.staleContext }
                    return after
                }),
            // Draft insertion is not an atomic durable save/receipt. The
            // original quote writer stays unavailable until that owner exists.
            nativeQuoteInsertion: nil)
        return await contribution.execute(invocation)
    }
}
#endif
