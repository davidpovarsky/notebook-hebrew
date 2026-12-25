import Foundation
import NotebookKit
import PinkhaKit
import PinkhaSharedTorah
import TorahInspectorCore
import TorahInspectorUI

/// Retains the original public-source composition for the app. This owns no
/// local corpus engine, document store or additional HTTP implementation.
@MainActor
public final class NotebookSefariaSourceOwner {
    private let sources: PinkhaSharedTorahService
    private var isRetired = false
    private var draining: Task<Void, Never>?

    public init(transport: any TorahHTTPTransport = URLSessionTorahTransport()) throws {
        sources = try PinkhaSharedTorahService(localRuntime: nil, transport: transport)
    }

    /// Public source browsing is the default. No write or AI capability is
    /// advertised without the original host's separately supplied authority.
    public func runtime(configuration: TorahInspectorConfiguration = .notebook,
                        additionalAuthority: NotebookWorkspaceTorahRuntime.ValidateHost? = nil,
                        authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
                        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil },
                        onDraftInsertion: @escaping NotebookWorkspaceTorahRuntime.OnDraftInsertion = { _, _, _ in }) -> NotebookWorkspaceTorahRuntime {
        let sources = sources
        let workspace = sources.workspace
        let library = NotebookTorahLibrary()
        let repository = TorahInspectorRepositoryFactory.make(workspace: workspace,
            notesFetcher: library.notesFetcher, relatedDocumentsFetcher: library.relatedDocumentsFetcher,
            sourceRegistry: sources.registry, allowNetwork: true)
        return NotebookWorkspaceTorahRuntime(repository: repository, configuration: configuration,
            onlineSourceName: String(localized: "Sefaria", bundle: .module),
            resolveSource: { [weak self] query in
                try NotebookSefariaSourceOwner.requireCurrent(self)
                // Only the existing explicit lookup reaches preparation/read.
                // nil localRuntime registers the original Sefaria provider only.
                _ = try await sources.prepare()
                try NotebookSefariaSourceOwner.requireCurrent(self)
                let selection = try await NotebookSourceResolver.resolve(query, providerID: "sefaria",
                    workspace: workspace, repository: repository,
                    validate: { try NotebookSefariaSourceOwner.requireCurrent(self) })
                let resolved = try await sources.registry.read(.init(reference: selection.relationshipRef),
                    providerID: "sefaria", allowNetwork: true)
                try NotebookSefariaSourceOwner.requireCurrent(self)
                return TorahInspectorSelection(providerID: resolved.source.providerID,
                    canonicalRef: resolved.source.canonicalRef,
                    preferredSegmentRef: selection.scope == .segment ? resolved.source.canonicalRef : nil,
                    scope: selection.scope, displayMetadata: selection.displayMetadata,
                    expectedSource: resolved.source)
            }, validateHost: { [weak self] in
                guard let self else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                try additionalAuthority?()
                try self.validate()
            }, authorizeInsertion: authorizeInsertion, makeAI: makeAI, onDraftInsertion: onDraftInsertion,
            verifyTransfer: { [weak self] transfer in
                try NotebookSefariaSourceOwner.requireCurrent(self)
                guard transfer.providerID.utf8.elementsEqual("sefaria".utf8) else {
                    throw NotebookTorahFailure.sourceMismatch
                }
                let verified = try await workspace.verifySourceTransfer(transfer)
                try NotebookSefariaSourceOwner.requireCurrent(self)
                return verified
            }, sourceSearchAllowsNetwork: true, library: library)
    }

    public func invalidate() {
        guard !isRetired else { return }
        isRetired = true
        let sources = sources
        draining = Task { await sources.retire() }
    }

    /// Joins the original preparation and registration retirement only.
    /// Source/HTTP calls remain owned by the existing lookup or Sheet task;
    /// this is not a receipt that an in-flight network request has drained.
    public func invalidateAndDrainRegistration() async {
        invalidate()
        await draining?.value
    }

    private static func requireCurrent(_ owner: NotebookSefariaSourceOwner?) throws {
        guard let owner else { throw NotebookTorahFailure.unavailable }
        try owner.validate()
    }

    private func validate() throws {
        try Task.checkCancellation()
        guard !isRetired else { throw NotebookTorahFailure.unavailable }
    }
}
