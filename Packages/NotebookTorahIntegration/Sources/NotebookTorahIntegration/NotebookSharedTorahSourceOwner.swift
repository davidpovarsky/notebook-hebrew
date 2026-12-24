import Foundation
import NotebookKit
import PinkhaKit
import PinkhaSharedTorah
import TorahInspectorCore
import TorahInspectorUI
#if os(iOS)
import UIKit
#endif

/// Lets everyone through once it is opened.
actor NotebookTorahGate {
    private var isOpen = false
    private var waiting: [CheckedContinuation<Void, Never>] = []

    func open() {
        isOpen = true
        waiting.forEach { $0.resume() }
        waiting = []
    }

    func pass() async {
        guard !isOpen else { return }
        await withCheckedContinuation { waiting.append($0) }
    }
}

/// The same original source composition used by Pinkha, retained by the actual
/// Notebook workspace host. It owns no editor, index, relation store or history.
@MainActor
public final class NotebookSharedTorahSourceOwner {
    public let sources: PinkhaSharedTorahService
    /// Sefaria alone, for what `sources` answers only once it has opened the library: 4 GB to check at each launch.
    private let sefaria: PinkhaSharedTorahService?
    private let sefariaIsRegistered: NotebookTorahGate
    private let isCorpusInstalled: @MainActor () -> Bool
    private var isRetired = false
    private var draining: Task<Void, Never>?

    public convenience init(sources: PinkhaSharedTorahService,
                            isCorpusInstalled: @escaping @MainActor () -> Bool = { true }) {
        self.init(sources: sources, sefaria: nil, sefariaIsRegistered: NotebookTorahGate(),
                  isCorpusInstalled: isCorpusInstalled)
    }

    /// The service registers Sefaria and only then asks for the library, so being asked says that Sefaria is there.
    convenience init(localRuntime: @escaping PinkhaSharedTorahService.LocalRuntimeFactory,
                     transport: any TorahHTTPTransport = URLSessionTorahTransport(),
                     isCorpusInstalled: @escaping @MainActor () -> Bool) throws {
        let registered = NotebookTorahGate()
        self.init(sources: try PinkhaSharedTorahService(localRuntime: {
            await registered.open()
            return try await localRuntime()
        }, transport: transport), sefaria: try PinkhaSharedTorahService(localRuntime: nil, transport: transport),
                  sefariaIsRegistered: registered, isCorpusInstalled: isCorpusInstalled)
    }

    private init(sources: PinkhaSharedTorahService, sefaria: PinkhaSharedTorahService?,
                 sefariaIsRegistered: NotebookTorahGate, isCorpusInstalled: @escaping @MainActor () -> Bool) {
        self.sources = sources
        self.sefaria = sefaria
        self.sefariaIsRegistered = sefariaIsRegistered
        self.isCorpusInstalled = isCorpusInstalled
    }

    /// Not `PinkhaSharedTorahService.appGroup`: that gives up on texts and links too where the search engine has no
    /// binary, which is every Mac.
    public convenience init() throws {
        try self.init(localRuntime: { try await NotebookTorahCorpus.openInstalled() },
                      isCorpusInstalled: { NotebookTorahCorpus.isInstalled })
    }

    /// Returns with Sefaria in the registry, however long the library takes to open and whether or not it does.
    private func prepareSefaria() async {
        let sources = sources, registered = sefariaIsRegistered
        Task {
            _ = try? await sources.prepare()
            await registered.open()
        }
        await registered.pass()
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
                        onLibraryAppMissing: @escaping @MainActor @Sendable () -> Void = {},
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
            let isOnline = provider == "sefaria"
            guard let self, !isOnline || allowOnlineSources else { throw NotebookTorahFailure.unavailable }
            try self.validate()
            let find: @MainActor @Sendable () async throws -> TorahInspectorSelection = {
                let selection = try await NotebookSourceResolver.resolve(query, providerID: provider, workspace: workspace,
                    repository: repository, validate: validateSource)
                try validateSource()
                let resolved = try await sources.registry.read(.init(reference: selection.relationshipRef),
                    providerID: selection.providerID, allowNetwork: isOnline)
                try validateSource()
                return TorahInspectorSelection(providerID: resolved.source.providerID,
                    canonicalRef: resolved.source.canonicalRef,
                    preferredSegmentRef: selection.scope == .segment ? resolved.source.canonicalRef : nil,
                    scope: selection.scope, displayMetadata: selection.displayMetadata,
                    expectedSource: resolved.source)
            }
            if isOnline {
                await self.prepareSefaria()
                try self.validate()
                return try await find()
            }
            _ = try await sources.prepare()
            try self.validate()
            // The original resolver also reads the library outside the registrations, which protect themselves.
            return try await NotebookTorahReading.run(find)
        }
        let corpus = TorahInspectorCorpusCapability(availability: { [weak self] in
            guard let self else { throw NotebookTorahFailure.unavailable }
            return try await self.corpusAvailability()
        }, onOpenLibrary: Self.openMaayanot(orElse: onLibraryAppMissing))
        let local = NotebookTorahSourceOption(id: "otzaria",
            title: String(localized: "Otzaria · On device", bundle: .module),
            isOnline: false, resolve: { try await resolve($0, "otzaria") })
        let online = NotebookTorahSourceOption(id: "sefaria",
            title: String(localized: "Sefaria · Online", bundle: .module),
            isOnline: true, resolve: { try await resolve($0, "sefaria") })
        // The first is chosen when the lookup opens. Its name shows there, and a lookup that fails stays with it.
        let options = !allowOnlineSources ? [local] : isCorpusInstalled() ? [local, online] : [online, local]
        let sefaria = self.sefaria ?? sources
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
                let verified = try await (transfer.providerID == "sefaria" ? sefaria : sources).workspace
                    .verifySourceTransfer(transfer)
                try self.validate()
                return verified
            }, sourceSearchAllowsNetwork: allowOnlineSources,
            searchesDevice: NotebookTorahCorpus.hasSearchEngine, corpus: corpus, library: library)
    }

    #if os(iOS)
    private static func openMaayanot(orElse isMissing: @escaping @MainActor @Sendable () -> Void) -> (@MainActor @Sendable () -> Void)? {
        return {
            Task { @MainActor in
                if await !UIApplication.shared.open(NotebookTorahLibrarySettings.maayanot) { isMissing() }
            }
        }
    }
    #else
    private static func openMaayanot(orElse isMissing: @escaping @MainActor @Sendable () -> Void) -> (@MainActor @Sendable () -> Void)? {
        nil
    }
    #endif

    public func invalidate() {
        guard !isRetired else { return }
        isRetired = true
        let sources = sources
        draining = Task { [sefaria] in
            await sefaria?.retire()
            await sources.retire()
        }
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
