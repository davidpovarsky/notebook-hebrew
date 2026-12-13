import Foundation
import NotebookKit
import PinkhaKit
import PinkhaSharedTorah
import TorahInspectorCore
import TorahInspectorUI

/// The same original source composition used by Pinkha, retained by the actual
/// Notebook workspace host. It owns no editor, index, relation store or history.
@MainActor
public final class NotebookSharedTorahSourceOwner {
    public let sources: PinkhaSharedTorahService
    private var isRetired = false
    private var draining: Task<Void, Never>?

    public init(sources: PinkhaSharedTorahService) { self.sources = sources }

    public convenience init() throws {
        self.init(sources: try .appGroup(attribution: [.init(title: "אוצריא")]))
    }

    public func runtime(configuration: TorahInspectorConfiguration = .init(),
                        additionalAuthority: NotebookWorkspaceTorahRuntime.ValidateHost? = nil,
                        authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
                        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil },
                        onDraftInsertion: @escaping NotebookWorkspaceTorahRuntime.OnDraftInsertion = { _, _, _ in },
                        allowOnlineSources: Bool = true) -> NotebookWorkspaceTorahRuntime {
        let workspace = sources.workspace
        let sources = self.sources
        let repository = TorahInspectorRepositoryFactory.make(workspace: workspace,
            sourceRegistry: sources.registry, allowNetwork: allowOnlineSources)
        let validateSource: @MainActor @Sendable () throws -> Void = { [weak self] in
            guard let self else { throw NotebookTorahFailure.unavailable }
            try self.validate()
        }
        let resolve: @MainActor (String, String) async throws -> TorahInspectorSelection = { [weak self] query, provider in
            guard let self, provider != "sefaria" || allowOnlineSources else { throw NotebookTorahFailure.unavailable }
            try self.validate()
            _ = try await sources.prepare()
            try self.validate()
            let selection = try await NotebookSourceResolver.resolve(query, providerID: provider, workspace: workspace,
                repository: repository, validate: validateSource)
            try self.validate()
            let resolved = try await sources.registry.read(.init(reference: selection.relationshipRef),
                providerID: selection.providerID, allowNetwork: allowOnlineSources)
            try self.validate()
            return TorahInspectorSelection(providerID: resolved.source.providerID,
                canonicalRef: resolved.source.canonicalRef,
                preferredSegmentRef: selection.scope == .segment ? resolved.source.canonicalRef : nil,
                scope: selection.scope, displayMetadata: selection.displayMetadata,
                expectedSource: resolved.source)
        }
        let corpus = TorahInspectorCorpusCapability(availability: {
            try validateSource()
            let value = try await sources.corpusAvailability()
            try validateSource()
            return value
        })
        return NotebookWorkspaceTorahRuntime(repository: repository, configuration: configuration,
            resolveSource: { try await resolve($0, "otzaria") },
            validateHost: { [weak self] in
                guard let self else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                try additionalAuthority?()
                try self.validate()
            }, authorizeInsertion: authorizeInsertion, makeAI: makeAI, onDraftInsertion: onDraftInsertion,
            sourceOptions: [
                .init(id: "otzaria", title: String(localized: "Otzaria · On device", bundle: .module),
                    isOnline: false, resolve: { try await resolve($0, "otzaria") }),
            ] + (allowOnlineSources ? [
                .init(id: "sefaria", title: String(localized: "Sefaria · Online", bundle: .module),
                    isOnline: true, resolve: { try await resolve($0, "sefaria") })
            ] : []), verifyTransfer: { [weak self] transfer in
                guard let self else { throw NotebookTorahFailure.unavailable }
                guard transfer.providerID != "sefaria" || allowOnlineSources else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                let verified = try await workspace.verifySourceTransfer(transfer)
                try self.validate()
                return verified
            }, sourceSearchAllowsNetwork: allowOnlineSources, corpus: corpus)
    }

    public func invalidate() {
        guard !isRetired else { return }
        isRetired = true
        let sources = sources
        draining = Task { await sources.retire() }
    }

    public func invalidateAndDrain() async {
        invalidate()
        await draining?.value
    }

    private func validate() throws {
        try Task.checkCancellation()
        guard !isRetired else { throw NotebookTorahFailure.unavailable }
    }
}
