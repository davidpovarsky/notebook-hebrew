import Foundation
import NotebookKit
import PinkhaKit
import PinkhaSharedTorah
import TorahInspectorCore
import TorahInspectorUI
#if os(iOS)
import UIKit
#endif

/// The same original source composition used by Pinkha, retained by the actual
/// Notebook workspace host. It owns no editor, index, relation store or history.
@MainActor
public final class NotebookSharedTorahSourceOwner {
    public let sources: PinkhaSharedTorahService
    private let isCorpusInstalled: @MainActor () -> Bool
    private var isRetired = false
    private var draining: Task<Void, Never>?

    public init(sources: PinkhaSharedTorahService,
                isCorpusInstalled: @escaping @MainActor () -> Bool = { true }) {
        self.sources = sources
        self.isCorpusInstalled = isCorpusInstalled
    }

    /// Not `PinkhaSharedTorahService.appGroup`: that gives up on texts and links too where the search engine has no
    /// binary, which is every Mac.
    public convenience init() throws {
        self.init(sources: try PinkhaSharedTorahService(localRuntime: { try await NotebookTorahCorpus.openInstalled() }),
                  isCorpusInstalled: { NotebookTorahCorpus.isInstalled })
    }

    func corpusAvailability() async throws -> TorahCorpusAvailability {
        try validate()
        let value = try await sources.corpusAvailability()
        try validate()
        return value
    }

    public func runtime(configuration: TorahInspectorConfiguration = .notebook,
                        additionalAuthority: NotebookWorkspaceTorahRuntime.ValidateHost? = nil,
                        authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
                        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil },
                        onDraftInsertion: @escaping NotebookWorkspaceTorahRuntime.OnDraftInsertion = { _, _, _ in },
                        allowOnlineSources: Bool = true) -> NotebookWorkspaceTorahRuntime {
        let workspace = sources.workspace
        let sources = self.sources
        let library = NotebookTorahLibrary()
        let repository = TorahInspectorRepositoryFactory.make(workspace: workspace,
            notesFetcher: library.notesFetcher, relatedDocumentsFetcher: library.relatedDocumentsFetcher,
            sourceRegistry: sources.registry, allowNetwork: allowOnlineSources)
        let validateSource: @MainActor @Sendable () throws -> Void = { [weak self] in
            guard let self else { throw NotebookTorahFailure.unavailable }
            try self.validate()
        }
        let resolve: @MainActor (String, String) async throws -> TorahInspectorSelection = { [weak self] query, provider in
            guard let self, provider != "sefaria" || allowOnlineSources else { throw NotebookTorahFailure.unavailable }
            try self.validate()
            #if os(iOS)
            // The original resolver also reads the library outside the registrations, which protect themselves.
            let time = provider == "otzaria" ? NotebookTorahReading.BackgroundTime() : nil
            defer { time?.end() }
            #endif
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
        let corpus = TorahInspectorCorpusCapability(availability: { [weak self] in
            guard let self else { throw NotebookTorahFailure.unavailable }
            return try await self.corpusAvailability()
        }, onOpenLibrary: Self.openMaayanot)
        let local = NotebookTorahSourceOption(id: "otzaria",
            title: String(localized: "Otzaria · On device", bundle: .module),
            isOnline: false, resolve: { try await resolve($0, "otzaria") })
        let online = NotebookTorahSourceOption(id: "sefaria",
            title: String(localized: "Sefaria · Online", bundle: .module),
            isOnline: true, resolve: { try await resolve($0, "sefaria") })
        // The first is chosen when the lookup opens. Its name shows there, and a lookup that fails stays with it.
        let options = !allowOnlineSources ? [local] : isCorpusInstalled() ? [local, online] : [online, local]
        return NotebookWorkspaceTorahRuntime(repository: repository, configuration: configuration,
            resolveSource: options[0].resolve,
            validateHost: { [weak self] in
                guard let self else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                try additionalAuthority?()
                try self.validate()
            }, authorizeInsertion: authorizeInsertion, makeAI: makeAI, onDraftInsertion: onDraftInsertion,
            sourceOptions: options, verifyTransfer: { [weak self] transfer in
                guard let self else { throw NotebookTorahFailure.unavailable }
                guard transfer.providerID != "sefaria" || allowOnlineSources else { throw NotebookTorahFailure.unavailable }
                try self.validate()
                let verified = try await workspace.verifySourceTransfer(transfer)
                try self.validate()
                return verified
            }, sourceSearchAllowsNetwork: allowOnlineSources, corpus: corpus, library: library)
    }

    #if os(iOS)
    private static let openMaayanot: (@MainActor @Sendable () -> Void)? = {
        UIApplication.shared.open(NotebookTorahLibrarySettings.maayanot)
    }
    #else
    private static let openMaayanot: (@MainActor @Sendable () -> Void)? = nil
    #endif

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
