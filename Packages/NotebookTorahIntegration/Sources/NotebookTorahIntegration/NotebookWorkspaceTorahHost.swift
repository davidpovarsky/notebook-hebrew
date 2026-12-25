import Foundation
import NotebookKit
import Observation
import SwiftUI
import TorahInspectorCore
import TorahInspectorUI

@MainActor
public struct NotebookTorahSourceOption: Identifiable {
    public let id: String
    public let title: String
    public let isOnline: Bool
    public let resolve: NotebookWorkspaceTorahRuntime.ResolveSource

    public init(id: String, title: String, isOnline: Bool,
                resolve: @escaping NotebookWorkspaceTorahRuntime.ResolveSource) {
        self.id = id; self.title = title; self.isOnline = isOnline; self.resolve = resolve
    }
}

/// Original services supplied by the existing corpus/document/tool owners.
/// This value stores bindings, not another registry, engine or document store.
@MainActor
public struct NotebookWorkspaceTorahRuntime {
    public typealias ResolveSource = @MainActor (String) async throws -> TorahInspectorSelection
    public typealias ValidateHost = @MainActor () throws -> Void
    public typealias AuthorizeInsertion = @MainActor (NotebookWorkspaceSelection, TorahSourceTransfer) async throws -> Bool
    /// Pure capability projection. Original session/factory work begins only in
    /// the mounted AI surface; SwiftUI may read this again when availability changes.
    public typealias MakeAI = @MainActor (NotebookWorkspaceEditBinding) -> TorahInspectorAICapability?
    public typealias OnDraftInsertion = @MainActor (NotebookWorkspaceSelection, TorahSourceTransfer, NSRange) -> Void
    public typealias VerifyTransfer = @MainActor (TorahSourceTransfer) async throws -> TorahSourceTransfer
    public let repository: TorahInspectorRepository
    public let configuration: TorahInspectorConfiguration
    public let onlineSourceName: String?
    public let resolveSource: ResolveSource
    public let validateHost: ValidateHost
    public let authorizeInsertion: AuthorizeInsertion?
    public let makeAI: MakeAI
    public let onDraftInsertion: OnDraftInsertion
    public let sourceOptions: [NotebookTorahSourceOption]
    public let verifyTransfer: VerifyTransfer?
    public let sourceSearchAllowsNetwork: Bool
    /// Whether anything searches the sources on this device. Without it their search says so, and never goes online.
    public let searchesDevice: Bool
    public let corpus: TorahInspectorCorpusCapability?
    /// The notes about a source. Without it the panel offers no note actions.
    public let library: NotebookTorahLibrary?

    /// resolveSource must use the original registered provider. validateHost and
    /// authorizeInsertion come from the same authority as common tool dispatch.
    /// makeAI must use the canonical retained chat and its live mount contract.
    public init(repository: TorahInspectorRepository,
                configuration: TorahInspectorConfiguration = .notebook,
                onlineSourceName: String? = nil,
                resolveSource: @escaping ResolveSource,
                validateHost: @escaping ValidateHost,
                authorizeInsertion: AuthorizeInsertion? = nil,
                makeAI: @escaping MakeAI = { _ in nil },
                onDraftInsertion: @escaping OnDraftInsertion = { _, _, _ in },
                sourceOptions: [NotebookTorahSourceOption] = [],
                verifyTransfer: VerifyTransfer? = nil,
                sourceSearchAllowsNetwork: Bool = false,
                searchesDevice: Bool = true,
                corpus: TorahInspectorCorpusCapability? = nil,
                library: NotebookTorahLibrary? = nil) {
        library?.connect(repository)
        self.library = library
        self.repository = repository
        self.configuration = configuration
        self.onlineSourceName = onlineSourceName
        self.resolveSource = resolveSource
        self.validateHost = validateHost
        self.authorizeInsertion = authorizeInsertion
        self.makeAI = makeAI
        self.onDraftInsertion = onDraftInsertion
        self.sourceOptions = sourceOptions
        self.verifyTransfer = verifyTransfer
        self.sourceSearchAllowsNetwork = sourceSearchAllowsNetwork
        self.searchesDevice = searchesDevice
        self.corpus = corpus
    }

    /// What is typed in the panel's search goes online only from a source that was read online itself.
    func searchAllowsNetwork(from selection: TorahInspectorSelection) -> Bool {
        sourceSearchAllowsNetwork && selection.providerID == "sefaria"
    }

    /// Thin binding to the shared Kit registry. Engines, source identity, lease
    /// validation and network policy stay with the registered original provider.
    public init(registry: TorahProviderRegistry, providerID: String, allowNetwork: Bool = false,
                configuration: TorahInspectorConfiguration = .notebook,
                validateHost: @escaping ValidateHost,
                authorizeInsertion: AuthorizeInsertion? = nil,
                makeAI: @escaping MakeAI = { _ in nil },
                onDraftInsertion: @escaping OnDraftInsertion = { _, _, _ in }) {
        let library = NotebookTorahLibrary()
        let repository = TorahInspectorRepository(
            textFetcher: { reference, requestedProvider in
                try await registry.read(.init(reference: reference), providerID: requestedProvider ?? providerID,
                                        allowNetwork: allowNetwork).document
            }, linksFetcher: { reference, requestedProvider in
                let resolved = try await registry.read(.init(reference: reference),
                    providerID: requestedProvider ?? providerID, allowNetwork: allowNetwork)
                return try await registry.links(for: resolved.source, allowNetwork: allowNetwork)
            }, topicsFetcher: { reference, requestedProvider in
                let resolved = try await registry.read(.init(reference: reference),
                    providerID: requestedProvider ?? providerID, allowNetwork: allowNetwork)
                return try await registry.topics(for: resolved.source, allowNetwork: allowNetwork)
            }, notesFetcher: library.notesFetcher, relatedDocumentsFetcher: library.relatedDocumentsFetcher,
            sourceRegistry: registry, allowNetwork: allowNetwork)
        self.init(repository: repository, configuration: configuration,
                  onlineSourceName: allowNetwork ? providerID : nil, resolveSource: { reference in
            let resolved = try await registry.read(.init(reference: reference), providerID: providerID,
                                                   allowNetwork: allowNetwork)
            return TorahInspectorSelection(providerID: resolved.source.providerID,
                canonicalRef: resolved.source.canonicalRef, scope: .section,
                expectedSource: resolved.source)
        }, validateHost: validateHost, authorizeInsertion: authorizeInsertion, makeAI: makeAI,
           onDraftInsertion: onDraftInsertion, sourceSearchAllowsNetwork: allowNetwork, library: library)
    }
}

/// The completion belongs to one original native lookup presentation. It does
/// not grant source/document authority and cannot retire a replacement binding.
@MainActor
struct NotebookTorahLookupPresentation: Identifiable {
    let id: UUID
    let scope: NotebookWorkspacePresentationScope
    let didDismiss: @MainActor () -> Void
    let cancel: @MainActor () -> Void
    let query: @MainActor () -> String
    let setQuery: @MainActor (String) -> Void
    let sourceID: @MainActor () -> String
    let setSourceID: @MainActor (String) -> Void
    let resolve: @MainActor () -> Void
}

/// Application composition for the existing NotebookScene. One host borrows
/// Workspace's actual controller; no NotebookEditorSession is constructed here.
@MainActor @Observable
public final class NotebookWorkspaceTorahHost {
    public static let shared = NotebookWorkspaceTorahHost()

    public var selection: TorahInspectorSelection?
    public var selectedTool: TorahStudyToolID = .commentaries
    public var selectedDetent: TorahInspectorSheetDetent = .medium
    public var lookupPresented = false
    private(set) var lookupPresentationID: UUID?
    public var lookupQuery = ""
    public var selectedSourceID = ""
    public private(set) var isResolving = false
    public var notice: String? {
        didSet { noticeID = UUID() }
    }
    private var noticeID = UUID()
    private var noticeScope: NotebookWorkspacePresentationScope?
    private var presentationScope: NotebookWorkspacePresentationScope?
    public private(set) var runtime: NotebookWorkspaceTorahRuntime?
    /// Resolve against the same captured native intention while SwiftUI observes
    /// the original factory's availability. Do not snapshot a nil factory forever.
    public var ai: TorahInspectorAICapability? {
        guard selection != nil, let binding, let runtime else { return nil }
        return runtime.makeAI(binding)
    }
    @ObservationIgnored private var binding: NotebookWorkspaceEditBinding?
    @ObservationIgnored private weak var workspace: Workspace?
    @ObservationIgnored private var pending: Task<Void, Never>?
    @ObservationIgnored private var actionID: UUID?
    @ObservationIgnored private var originalSefariaOwner: NotebookSefariaSourceOwner?
    @ObservationIgnored private var originalSharedOwner: NotebookSharedTorahSourceOwner?
    @ObservationIgnored private var resolvedLookupSource: TorahInspectorSelection?
    @ObservationIgnored private var runtimeGeneration: UInt64 = 0

    public init() {}

    /// Called by the existing app/provider composition owner with real services.
    /// Replacing or removing an owner retires the old native intention first.
    public func install(_ runtime: NotebookWorkspaceTorahRuntime?) {
        runtimeGeneration &+= 1
        dismiss()
        originalSefariaOwner?.invalidate()
        originalSefariaOwner = nil
        originalSharedOwner?.invalidate()
        originalSharedOwner = nil
        self.runtime = runtime
    }

    /// The original online source reader is retained once without issuing a
    /// request. Default capabilities are public-source browsing only. The app
    /// supplies its real native insertion authority and canonical AI capability
    /// at first installation; an existing caller-installed owner is preserved.
    public func installSefariaIfNeeded(
        configuration: TorahInspectorConfiguration = .notebook,
        additionalAuthority: NotebookWorkspaceTorahRuntime.ValidateHost? = nil,
        authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil },
        onDraftInsertion: @escaping NotebookWorkspaceTorahRuntime.OnDraftInsertion = { _, _, _ in }
    ) throws {
        guard runtime == nil else { return }
        let owner = try NotebookSefariaSourceOwner()
        install(owner.runtime(configuration: configuration,
                              additionalAuthority: additionalAuthority,
                              authorizeInsertion: authorizeInsertion,
                              makeAI: makeAI, onDraftInsertion: onDraftInsertion))
        originalSefariaOwner = owner
    }

    public func installSharedSourcesIfNeeded(
        makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil }
    ) throws {
        guard runtime == nil else { return }
        let owner = try NotebookSharedTorahSourceOwner()
        install(owner.runtime(makeAI: makeAI))
        originalSharedOwner = owner
    }

    public var workspaceExtension: NotebookWorkspaceExtension {
        NotebookWorkspaceExtension(title: String(localized: "Torah Sources", bundle: .module), systemImage: "books.vertical",
            onScopedInvoke: { [weak self] result, workspace, scope in self?.open(result, workspace: workspace, in: scope) }) { [weak self] root, workspace, scope in
                if let self {
                    root.modifier(NotebookWorkspaceTorahModifier(host: self, workspace: workspace, scope: scope))
                } else { root }
            }
            .openingLinks(scheme: NotebookTorahSourceLink.scheme) { [weak self] address, result, workspace, scope in
                self?.open(result, workspace: workspace, in: scope, at: address)
            }
    }

    public func dismiss() {
        pending?.cancel()
        pending = nil
        isResolving = false
        actionID = nil
        binding?.invalidate()
        binding = nil
        runtime?.library?.detach()
        workspace = nil
        presentationScope = nil
        selection = nil
        lookupPresentationID = nil
        lookupPresented = false
        resolvedLookupSource = nil
    }

    /// A view lifecycle callback owns only the native intention captured when
    /// that view was rendered. A previous presentation in the SAME root cannot
    /// retire a successor, and another root has no dismissal callback at all.
    func dismissal(in scope: NotebookWorkspacePresentationScope) -> @MainActor () -> Void {
        guard presentationScope === scope, let binding else { return {} }
        let generation = runtimeGeneration
        return { [weak self, weak binding] in
            guard let self, let binding, self.presentationScope === scope,
                  self.binding === binding, self.runtimeGeneration == generation else { return }
            self.dismiss()
        }
    }

    func noticeBinding(in scope: NotebookWorkspacePresentationScope) -> Binding<Bool> {
        let id = noticeID
        return Binding(get: { [weak self] in
            guard let self else { return false }
            return self.noticeScope === scope && self.noticeID == id && self.notice != nil
        }, set: { [weak self] value in
            guard !value, let self, self.noticeScope === scope, self.noticeID == id else { return }
            self.notice = nil
        })
    }

    func inspectorSelection(in scope: NotebookWorkspacePresentationScope) -> Binding<TorahInspectorSelection?> {
        guard presentationScope === scope else { return .constant(nil) }
        let captured = inspectorSelection
        return Binding(get: { [weak self] in
            guard self?.presentationScope === scope else { return nil }
            return captured.wrappedValue
        }, set: { [weak self] value in
            guard self?.presentationScope === scope else { return }
            captured.wrappedValue = value
        })
    }

    func actions(in scope: NotebookWorkspacePresentationScope) -> TorahInspectorHostActions {
        guard presentationScope === scope else { return .init() }
        return actions
    }

    /// The tool for related documents isn't among the Kit's usual ones; it comes with what fills it.
    func configuration(of runtime: NotebookWorkspaceTorahRuntime) -> TorahInspectorConfiguration {
        var configuration = runtime.configuration
        if runtime.library != nil, !configuration.availableTools.contains(.relatedDocuments) {
            configuration.availableTools.append(.relatedDocuments)
        }
        return configuration
    }

    func selectedTool(in scope: NotebookWorkspacePresentationScope) -> Binding<TorahStudyToolID> {
        inspectorValue(\.selectedTool, in: scope)
    }

    func selectedDetent(in scope: NotebookWorkspacePresentationScope) -> Binding<TorahInspectorSheetDetent> {
        inspectorValue(\.selectedDetent, in: scope)
    }

    private func inspectorValue<Value>(_ keyPath: ReferenceWritableKeyPath<NotebookWorkspaceTorahHost, Value>,
                                      in scope: NotebookWorkspacePresentationScope) -> Binding<Value> {
        let previous = self[keyPath: keyPath]
        guard presentationScope === scope, let binding, let runtime, let selection else { return .constant(previous) }
        let generation = runtimeGeneration
        let selectionID = selection.id
        let ownsPresentation = { [weak self, weak binding] in
            guard let self, let binding, self.presentationScope === scope else { return false }
            return self.ownsInspector(binding, runtime: runtime, generation: generation, selectionID: selectionID)
        }
        return Binding(get: { [weak self] in
            guard let self, ownsPresentation() else { return previous }
            return self[keyPath: keyPath]
        }, set: { [weak self] value in
            guard let self, ownsPresentation() else { return }
            self[keyPath: keyPath] = value
        })
    }

    /// Native note/url observations can arrive after a successor has already
    /// captured the new editor. Retire only an actually stale original binding.
    func nativeWorkspaceDidChange() {
        guard !Task.isCancelled, let binding else { return }
        do { try binding.validate() }
        catch {
            guard self.binding === binding else { return }
            dismiss()
        }
    }

    /// `address`: a link tapped in the note, whose source opens without being asked for.
    private func open(_ result: Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>,
                      workspace: Workspace, in scope: NotebookWorkspacePresentationScope, at address: String? = nil) {
        // A rejected root has no captured native intention to replace the
        // current owner. Report to that root without retiring another sheet.
        if case .failure(let error) = result {
            noticeScope = scope
            updateNotice(for: error)
            return
        }
        // A link in a note may come from anywhere, so it opens sources on this device alone.
        let link = address.flatMap(NotebookTorahSourceLink.init(address:))
        let linked = runtime?.sourceOptions.first { $0.id == link?.providerID && !$0.isOnline }
        if address != nil, link == nil || (runtime != nil && linked == nil) {
            if case .success(let unused) = result { unused.invalidate() }
            noticeScope = scope
            updateNotice(for: NotebookTorahCorpusError.badLink)
            return
        }
        dismiss()
        notice = nil
        noticeScope = scope
        let id = UUID()
        let generation = runtimeGeneration
        actionID = id
        var capturedBinding: NotebookWorkspaceEditBinding?
        do {
            let binding = try result.get()
            capturedBinding = binding
            guard let runtime else {
                binding.invalidate()
                actionID = nil
                notice = String(localized: "Torah sources are not connected to this document yet.", bundle: .module)
                return
            }
            try binding.validate()
            try runtime.validateHost()
            // The original authority can synchronously replace or dismiss this
            // host. Its replacement owns the new presentation, even when both
            // installations deliberately borrow the same repository.
            guard actionID == id, runtimeGeneration == generation,
                  self.binding == nil, self.runtime?.repository === runtime.repository else {
                binding.invalidate()
                return
            }
            try binding.validate()
            self.binding = binding
            self.workspace = workspace
            runtime.library?.attach(workspace)
            presentationScope = scope
            if let link, let linked {
                actionID = nil
                open(link, from: linked)
                return
            }
            lookupQuery = "" // Selected note text is not sent to any service on mount.
            selectedSourceID = runtime.sourceOptions.first?.id ?? ""
            lookupPresentationID = id
            lookupPresented = true
            actionID = nil
        } catch {
            capturedBinding?.invalidate()
            guard actionID == id, runtimeGeneration == generation else { return }
            report(error)
        }
    }

    private func open(_ link: NotebookTorahSourceLink, from option: NotebookTorahSourceOption) {
        guard let binding, let runtime, pending == nil else { return }
        let generation = runtimeGeneration
        let id = UUID()
        actionID = id
        isResolving = true
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil; self.isResolving = false } }
            do {
                try self.validate(binding, runtime: runtime, generation: generation)
                let source = try await option.resolve(link.reference)
                try self.validate(binding, runtime: runtime, generation: generation)
                guard self.actionID == id else { return }
                // The library numbers its books anew: the same place can be in another book by now.
                if let book = link.bookID, source.expectedSource?.stableBookID != book {
                    throw NotebookTorahCorpusError.anotherBook
                }
                self.selection = source
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, self.binding === binding, !Task.isCancelled else { return }
                self.report(error)
            }
        }
    }

    func resolve() {
        guard let binding, let runtime, pending == nil else { return }
        let generation = runtimeGeneration
        let query = lookupQuery.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !query.isEmpty, query.utf8.count <= 4_096 else {
            noticeScope = presentationScope
            notice = String(localized: "Enter a short source reference.", bundle: .module)
            return
        }
        let id = UUID()
        let sourceID = selectedSourceID
        let resolver = runtime.sourceOptions.first(where: { $0.id == sourceID })?.resolve
        guard runtime.sourceOptions.isEmpty || resolver != nil else {
            report(NotebookTorahFailure.unavailable)
            return
        }
        actionID = id
        isResolving = true
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil; self.isResolving = false } }
            do {
                try self.validate(binding, runtime: runtime, generation: generation)
                let source = try await (resolver ?? runtime.resolveSource)(query)
                try self.validate(binding, runtime: runtime, generation: generation)
                guard self.selectedSourceID == sourceID else { throw NotebookTorahFailure.staleContext }
                self.resolvedLookupSource = source
                self.lookupPresented = false
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, self.binding === binding, !Task.isCancelled else { return }
                self.report(error)
            }
        }
    }

    /// Capture once for the actual native sheet. A later onDismiss or interactive
    /// cancel must carry this presentation's binding, not read the current one.
    func makeLookupPresentation(in scope: NotebookWorkspacePresentationScope) -> NotebookTorahLookupPresentation? {
        guard presentationScope === scope else { return nil }
        return makeLookupPresentation()
    }

    func makeLookupPresentation() -> NotebookTorahLookupPresentation? {
        guard let id = lookupPresentationID, let binding, let scope = presentationScope else { return nil }
        let generation = runtimeGeneration
        let ownsPresentation: @MainActor () -> Bool = { [weak self, weak binding] in
            guard let self, let binding else { return false }
            return self.lookupPresentationID == id && self.binding === binding
                && self.runtimeGeneration == generation
        }
        return NotebookTorahLookupPresentation(id: id, scope: scope, didDismiss: { [weak self, weak binding] in
            guard let self, let binding else { return }
            self.lookupDidDismiss(id: id, binding: binding, generation: generation)
        }, cancel: { [weak self] in
            guard let self, ownsPresentation() else { return }
            self.dismiss()
        }, query: { [weak self] in
            guard let self, ownsPresentation() else { return "" }
            return self.lookupQuery
        }, setQuery: { [weak self] value in
            guard let self, ownsPresentation() else { return }
            self.lookupQuery = value
        }, sourceID: { [weak self] in
            guard let self, ownsPresentation() else { return "" }
            return self.selectedSourceID
        }, setSourceID: { [weak self] value in
            guard let self, ownsPresentation() else { return }
            self.selectedSourceID = value
        }, resolve: { [weak self] in
            guard let self, ownsPresentation() else { return }
            self.resolve()
        })
    }

    /// Open the original Inspector only after this lookup sheet actually closed.
    /// A canceled lookup retires only its original native selection and read.
    private func lookupDidDismiss(id: UUID, binding: NotebookWorkspaceEditBinding, generation: UInt64) {
        guard lookupPresentationID == id, self.binding === binding,
              runtimeGeneration == generation, let runtime else { return }
        guard let source = resolvedLookupSource else {
            dismiss()
            return
        }
        resolvedLookupSource = nil
        do {
            try validate(binding, runtime: runtime, generation: generation)
            guard lookupPresentationID == id else { return }
            lookupPresentationID = nil
            selection = source
        } catch {
            guard lookupPresentationID == id, self.binding === binding,
                  runtimeGeneration == generation else { return }
            report(error)
        }
    }

    /// Keep the original Kit sheet, while its retained setter and callbacks
    /// remain bound to the native intention that actually presented it.
    var inspectorSelection: Binding<TorahInspectorSelection?> {
        guard let binding, let runtime, let selection else { return .constant(nil) }
        let generation = runtimeGeneration
        let selectionID = selection.id
        return Binding(get: { [weak self, weak binding] in
            guard let self, let binding,
                  self.ownsInspector(binding, runtime: runtime, generation: generation,
                                     selectionID: selectionID, allowsDismissedSelection: true) else { return nil }
            return self.selection
        }, set: { [weak self, weak binding] value in
            guard let self, let binding,
                  self.ownsInspector(binding, runtime: runtime, generation: generation,
                                     selectionID: selectionID, allowsDismissedSelection: true) else { return }
            if value == nil {
                // The original Sheet closes through this captured setter.
                // Retire here, before any queued old view observation can see
                // a successor lookup whose outer selection is also nil.
                self.dismiss()
            } else {
                self.selection = value
            }
        })
    }

    var actions: TorahInspectorHostActions {
        guard let binding, let runtime, let selection else { return .init() }
        let generation = runtimeGeneration
        let selectionID = selection.id
        let insertion: ((TorahSourceTransfer) -> Void)? = runtime.authorizeInsertion == nil
            ? nil : { [weak self, weak binding] source in
                guard let self, let binding,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                self.insert(source, binding: binding, runtime: runtime,
                            generation: generation, selectionID: selectionID)
            }
        var actions = TorahInspectorHostActions(onClose: { [weak self, weak binding] in
            guard let self, let binding,
                  self.ownsInspector(binding, runtime: runtime, generation: generation,
                                     selectionID: selectionID, allowsDismissedSelection: true) else { return }
            self.dismiss()
        }, onInsertSegment: insertion, ai: runtime.makeAI(binding), showsCloseButton: true)
        if let library = runtime.library {
            connectNotes(&actions, library: library, binding: binding, runtime: runtime,
                         generation: generation, selectionID: selectionID)
        }
        if let registry = runtime.repository.sourceRegistry {
            // Only UI ownership: these are the existing native binding,
            // repository and source intention, never a new document identity.
            let identity = [String(describing: ObjectIdentifier(binding)),
                            String(describing: ObjectIdentifier(runtime.repository)), selectionID]
            guard let encodedIdentity = try? JSONEncoder().encode(identity) else { return actions }
            let ownerID = encodedIdentity.base64EncodedString()
            let isOnline = selection.providerID == "sefaria"
            guard isOnline || runtime.searchesDevice else {
                actions.search = TorahInspectorSearchCapability { _ in NotebookTorahSearchUnavailable() }
                return actions
            }
            // The Kit waits for the library's state before each search, and the library can be long in opening: from
            // Sefaria the search goes without it.
            actions.search = TorahInspectorSearchCapability(registry: registry, ownerID: ownerID,
                allowNetwork: runtime.searchAllowsNetwork(from: selection), corpus: isOnline ? nil : runtime.corpus,
                theme: runtime.configuration.theme) { [weak self] in
                    guard let self, self.binding === binding,
                          self.runtime?.repository === runtime.repository,
                          self.selection?.id == selectionID else { throw NotebookTorahFailure.staleContext }
                    try self.validate(binding, runtime: runtime, generation: generation)
                    // An injected original authority may synchronously retire
                    // the captured editor/source; do not publish after it does.
                    guard self.binding === binding, self.runtime?.repository === runtime.repository,
                          self.selection?.id == selectionID else { throw NotebookTorahFailure.staleContext }
                    try binding.validate()
                }
        }
        return actions
    }

    /// onOpenInNewTab stays unset: Notebook's windows and tabs each hold a file from the library, and a source is none.
    private func connectNotes(_ actions: inout TorahInspectorHostActions, library: NotebookTorahLibrary,
                              binding: NotebookWorkspaceEditBinding, runtime: NotebookWorkspaceTorahRuntime,
                              generation: UInt64, selectionID: String) {
        let owned: ((NotebookWorkspaceTorahHost, NotebookWorkspaceEditBinding) -> Void) -> Void = { [weak self, weak binding] act in
            guard let self, let binding,
                  self.ownsInspector(binding, runtime: runtime, generation: generation,
                                     selectionID: selectionID) else { return }
            act(self, binding)
        }
        let open: (String, String?) -> Void = { path, words in
            owned { host, binding in
                host.openNote(URL(fileURLWithPath: path), showing: words, binding: binding, runtime: runtime,
                              generation: generation, selectionID: selectionID)
            }
        }
        let unlink: (String, TorahInspectorSelection, @escaping () -> Void) -> Void = { path, source, didChange in
            owned { host, binding in
                host.unlink(source, from: URL(fileURLWithPath: path), library: library, binding: binding,
                            runtime: runtime, generation: generation, selectionID: selectionID, didChange: didChange)
            }
        }
        actions.onAddNote = { source, _ in
            owned { host, binding in
                host.addNote(about: source, library: library, binding: binding, runtime: runtime,
                             generation: generation, selectionID: selectionID)
            }
        }
        actions.onOpenNote = { note, _, _ in open(note.id, nil) }
        // The note is the user's own file: the panel lets go of it, and deleting stays with Notebook's file list.
        actions.noteActionUnlinksSource = true
        actions.onDeleteNote = { note, source, didChange in unlink(note.id, source, didChange) }
        actions.onOpenRelatedDocument = { document in open(document.objectID, document.sourceReference) }
        actions.onUnlinkRelatedDocument = { document, source, didChange in unlink(document.objectID, source, didChange) }
    }

    /// The new note takes the place of the open one, which the panel belongs to, so the panel closes first.
    private func addNote(about source: TorahInspectorSelection, library: NotebookTorahLibrary,
                         binding: NotebookWorkspaceEditBinding, runtime: NotebookWorkspaceTorahRuntime,
                         generation: UInt64, selectionID: String) {
        guard pending == nil else { return }
        let id = UUID()
        actionID = id
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil } }
            do {
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                let draft = await library.draft(about: source)
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                guard let workspace = self.workspace else { throw NotebookTorahFailure.staleContext }
                // Dismissing cancels what is pending, and this isn't done yet.
                if self.actionID == id { self.pending = nil }
                self.dismiss()
                _ = await workspace.newNote(titled: draft.title, beginning: draft.text)
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, !Task.isCancelled,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                self.report(error)
            }
        }
    }

    private func openNote(_ url: URL, showing words: String?, binding: NotebookWorkspaceEditBinding,
                          runtime: NotebookWorkspaceTorahRuntime, generation: UInt64, selectionID: String) {
        guard pending == nil else { return }
        do {
            try validateInspector(binding, runtime: runtime, generation: generation, selectionID: selectionID)
            guard let workspace else { throw NotebookTorahFailure.staleContext }
            guard workspace.hasNote(at: url) else { throw NotebookTorahLibraryError.noteMissing }
            dismiss()
            workspace.openNote(url, showing: words)
        } catch {
            guard ownsInspector(binding, runtime: runtime, generation: generation,
                                selectionID: selectionID) else { return }
            report(error)
        }
    }

    private func unlink(_ source: TorahInspectorSelection, from url: URL, library: NotebookTorahLibrary,
                        binding: NotebookWorkspaceEditBinding, runtime: NotebookWorkspaceTorahRuntime,
                        generation: UInt64, selectionID: String, didChange: @escaping () -> Void) {
        guard pending == nil else { return }
        let id = UUID()
        actionID = id
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil } }
            do {
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                guard let workspace = self.workspace else { throw NotebookTorahFailure.staleContext }
                guard workspace.hasNote(at: url) else { throw NotebookTorahLibraryError.noteMissing }
                let outcome = await workspace.unlink(library.query(for: source), in: url)
                guard self.actionID == id,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                guard outcome != .failed else { throw NotebookTorahLibraryError.unlinkFailed }
                library.forgetResults()
                // Unlinked in the open note itself, its text isn't the one this panel was opened on any more: inserting
                // from here would be refused, so the panel closes.
                if (try? binding.validate()) == nil { self.dismiss() } else { didChange() }
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, !Task.isCancelled,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                self.report(error)
            }
        }
    }

    private func ownsInspector(_ binding: NotebookWorkspaceEditBinding,
                               runtime: NotebookWorkspaceTorahRuntime, generation: UInt64,
                               selectionID: String, allowsDismissedSelection: Bool = false) -> Bool {
        guard self.binding === binding, runtimeGeneration == generation,
              self.runtime?.repository === runtime.repository, lookupPresentationID == nil else { return false }
        return selection?.id == selectionID || (allowsDismissedSelection && selection == nil)
    }

    private func validateInspector(_ binding: NotebookWorkspaceEditBinding,
                                   runtime: NotebookWorkspaceTorahRuntime, generation: UInt64,
                                   selectionID: String) throws {
        guard ownsInspector(binding, runtime: runtime, generation: generation,
                            selectionID: selectionID) else { throw NotebookTorahFailure.staleContext }
        try validate(binding, runtime: runtime, generation: generation)
        guard ownsInspector(binding, runtime: runtime, generation: generation,
                            selectionID: selectionID) else { throw NotebookTorahFailure.staleContext }
    }

    private func insert(_ requested: TorahSourceTransfer, binding: NotebookWorkspaceEditBinding,
                        runtime: NotebookWorkspaceTorahRuntime, generation: UInt64, selectionID: String) {
        guard ownsInspector(binding, runtime: runtime, generation: generation, selectionID: selectionID),
              let authorizeInsertion = runtime.authorizeInsertion, pending == nil else { return }
        let id = UUID()
        actionID = id
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil } }
            do {
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                guard try await authorizeInsertion(binding.selection, requested) else {
                    throw NotebookTorahFailure.denied
                }
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                let requested = try await runtime.verifyTransfer?(requested) ?? requested
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                let verified = try await NotebookTorahQuoteVerifier.verify(requested, repository: runtime.repository)
                try self.validateInspector(binding, runtime: runtime, generation: generation,
                                           selectionID: selectionID)
                let range = try binding.replaceSelection(with: NotebookTorahQuoteVerifier.insertionText(verified))
                // Native delegate has received the draft edit. Only the original
                // file owner can report a later durable save or source relation.
                // Release only this completed task before its receipt callback.
                // A synchronous successor must not cancel the completed task and
                // inherit that cancellation while capturing its own native binding.
                if self.actionID == id { self.pending = nil }
                runtime.onDraftInsertion(binding.selection, verified, range)
                // The real draft receipt may synchronously open another source.
                // The completed insertion does not own that replacement's UI.
                guard self.actionID == id,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                self.dismiss()
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, !Task.isCancelled,
                      self.ownsInspector(binding, runtime: runtime, generation: generation,
                                         selectionID: selectionID) else { return }
                self.report(error)
            }
        }
    }

    private func validate(_ binding: NotebookWorkspaceEditBinding, runtime: NotebookWorkspaceTorahRuntime,
                          generation: UInt64) throws {
        try Task.checkCancellation()
        guard self.binding === binding, runtimeGeneration == generation,
              self.runtime?.repository === runtime.repository else { throw NotebookTorahFailure.staleContext }
        try binding.validate()
        try runtime.validateHost()
        guard self.binding === binding, runtimeGeneration == generation,
              self.runtime?.repository === runtime.repository else { throw NotebookTorahFailure.staleContext }
        try binding.validate()
    }

    /// Asked to open the library's settings, which are Maayanot's. The panel closes, as for any notice: over it the
    /// alert couldn't show.
    func libraryAppIsMissing() {
        guard selection != nil else { return }
        report(NotebookTorahCorpusError.maayanotMissing)
    }

    private func report(_ error: Error) {
        let scope = presentationScope ?? noticeScope
        dismiss()
        noticeScope = scope
        updateNotice(for: error)
    }

    private func updateNotice(for error: Error) {
        switch error {
        case NotebookWorkspaceEditError.accessDenied, NotebookTorahFailure.denied, NotebookTorahFailure.readOnly:
            notice = String(localized: "You do not have permission to perform this action in this document.", bundle: .module)
        case NotebookWorkspaceEditError.noActiveNote, NotebookWorkspaceEditError.unavailableWindow:
            notice = String(localized: "Open a note in the active window and select where to insert the source.", bundle: .module)
        case NotebookWorkspaceEditError.conflict:
            notice = String(localized: "Resolve the note's version conflict first.", bundle: .module)
        case NotebookWorkspaceEditError.staleSelection, NotebookTorahFailure.staleContext:
            notice = String(localized: "The note or selection changed. Select again and reopen the source.", bundle: .module)
        case NotebookTorahFailure.sourceMismatch:
            notice = String(localized: "The quotation does not match the source text.", bundle: .module)
        default:
            notice = NotebookTorahCorpusError.message(for: error)
                ?? String(localized: "The source is currently unavailable. Try again from the active note.", bundle: .module)
        }
    }
}

/// In the search's place where nothing searches the library, as the original says that a page has nothing to show.
private struct NotebookTorahSearchUnavailable: View {
    var body: some View {
        ContentUnavailableView {
            Label { Text("Search Isn’t Available", bundle: .module) } icon: { Image(systemName: "magnifyingglass") }
        } description: {
            Text("This version of Notebook can’t search the library on this device. To search Sefaria online, open a source from Sefaria.", bundle: .module)
        }
    }
}

@MainActor
private struct NotebookWorkspaceTorahModifier: ViewModifier {
    @Bindable var host: NotebookWorkspaceTorahHost
    let workspace: Workspace
    let scope: NotebookWorkspacePresentationScope
    @Environment(\.scenePhase) private var scenePhase
    @State private var presentedLookup: NotebookTorahLookupPresentation?
    @State private var lookupIsPresented = false
    @State private var lookupHasAppeared = false

    @ViewBuilder
    func body(content: Content) -> some View {
        let capturedLookup = presentedLookup
        let dismiss = host.dismissal(in: scope)
        let notice = host.noticeBinding(in: scope)
        inspector(content)
            .sheet(isPresented: lookupBinding(for: capturedLookup),
                   onDismiss: { finishLookupPresentation(capturedLookup) }) {
                if let presentation = presentedLookup {
                    lookup(for: presentation)
                        .disabled(presentation.id != host.lookupPresentationID)
                        .onAppear {
                            guard presentedLookup?.id == presentation.id else { return }
                            lookupHasAppeared = true
                            synchronizeLookupPresentation()
                        }
                }
            }
            .onChange(of: host.lookupPresentationID, initial: true) { _, _ in
                synchronizeLookupPresentation()
            }
            .onChange(of: host.lookupPresented) { _, _ in synchronizeLookupPresentation() }
            .alert(String(localized: "Torah Sources", bundle: .module), isPresented: notice) {
                Button(String(localized: "OK", bundle: .module), role: .cancel) { notice.wrappedValue = false }
            } message: { Text(host.notice ?? "") }
            .onChange(of: workspace.note.map { ObjectIdentifier($0) }) { _, _ in host.nativeWorkspaceDidChange() }
            .onChange(of: workspace.currentURL) { _, _ in host.nativeWorkspaceDidChange() }
            .onChange(of: scenePhase) { _, phase in if phase != .active { dismiss() } }
            .onDisappear { dismiss() }
    }

    private func lookupBinding(for presentation: NotebookTorahLookupPresentation?) -> Binding<Bool> {
        Binding(get: {
            guard let presentation, presentation.scope === scope,
                  presentedLookup?.id == presentation.id else { return false }
            return lookupIsPresented
        }, set: { value in
            guard let presentation, presentation.scope === scope,
                  presentedLookup?.id == presentation.id else { return }
            if !value && host.lookupPresented { presentation.cancel() }
            lookupIsPresented = value
        })
    }

    private func synchronizeLookupPresentation() {
        if let presentedLookup {
            // Retain the actual completion until native onDismiss. If an
            // opening is retired before its first appearance, let it appear
            // and then close so the native completion is not lost entirely.
            if lookupHasAppeared && (!host.lookupPresented || presentedLookup.id != host.lookupPresentationID) {
                lookupIsPresented = false
            }
        } else if host.lookupPresented, let presentation = host.makeLookupPresentation(in: scope) {
            presentedLookup = presentation
            lookupHasAppeared = false
            lookupIsPresented = true
        }
    }

    private func finishLookupPresentation(_ presentation: NotebookTorahLookupPresentation?) {
        guard let presentation, presentation.scope === scope,
              presentedLookup?.id == presentation.id else { return }
        presentedLookup = nil
        lookupHasAppeared = false
        lookupIsPresented = false
        presentation.didDismiss()
        synchronizeLookupPresentation()
    }

    private func lookup(for presentation: NotebookTorahLookupPresentation) -> some View {
        NotebookTorahLookupForm(host: host, presentation: presentation)
    }

    @ViewBuilder
    private func inspector(_ content: Content) -> some View {
        if let runtime = host.runtime {
            content.torahInspectorSheet(selection: host.inspectorSelection(in: scope), repository: runtime.repository,
                selectedTool: host.selectedTool(in: scope), selectedDetent: host.selectedDetent(in: scope),
                configuration: host.configuration(of: runtime), actions: host.actions(in: scope))
        } else { content }
    }
}
