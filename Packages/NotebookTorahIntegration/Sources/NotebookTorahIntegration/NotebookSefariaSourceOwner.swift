import Foundation
import NotebookKit
import PinkhaKit
import TorahInspectorCore
import TorahInspectorUI

/// Retains the original PinkhaKit public-source workspace for the app. This is
/// application composition, not another HTTP client, engine or document store.
@MainActor
public final class NotebookSefariaSourceOwner {
    private let workspace: AnytypeTorahWorkspace
    private var isRetired = false

    public init(transport: any TorahHTTPTransport = URLSessionTorahTransport()) throws {
        workspace = try AnytypeTorahWorkspace.sefaria(transport: transport)
    }

    /// Public source browsing is the default. No write or AI capability is
    /// advertised without the original host's separately supplied authority.
    public func runtime(configuration: TorahInspectorConfiguration = .init(),
                        additionalAuthority: NotebookWorkspaceTorahRuntime.ValidateHost? = nil,
                        authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
                        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil },
                        onDraftInsertion: @escaping NotebookWorkspaceTorahRuntime.OnDraftInsertion = { _, _, _ in }) -> NotebookWorkspaceTorahRuntime {
        let workspace = workspace
        let repository = TorahInspectorRepositoryFactory.make(workspace: workspace)
        return NotebookWorkspaceTorahRuntime(repository: repository, configuration: configuration,
            onlineSourceName: String(localized: "Sefaria", bundle: .module),
            resolveSource: { [weak self] query in
                try await NotebookSourceResolver.resolve(query, providerID: "sefaria", workspace: workspace,
                    repository: repository, validate: { try NotebookSefariaSourceOwner.requireCurrent(self) })
            }, validateHost: { [weak self] in
                guard let self else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                try additionalAuthority?()
                try self.validate()
            }, authorizeInsertion: authorizeInsertion, makeAI: makeAI, onDraftInsertion: onDraftInsertion)
    }

    public func invalidate() { isRetired = true }

    private static func requireCurrent(_ owner: NotebookSefariaSourceOwner?) throws {
        guard let owner else { throw NotebookTorahFailure.unavailable }
        try owner.validate()
    }

    private func validate() throws {
        try Task.checkCancellation()
        guard !isRetired else { throw NotebookTorahFailure.unavailable }
    }
}
