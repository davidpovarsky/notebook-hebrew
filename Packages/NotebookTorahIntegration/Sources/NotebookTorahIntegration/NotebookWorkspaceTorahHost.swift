import Foundation
import NotebookKit
import Observation
import SwiftUI
import TorahInspectorCore
import TorahInspectorUI

/// Original services supplied by the existing corpus/document/tool owners.
/// This value stores bindings, not another registry, engine or document store.
@MainActor
public struct NotebookWorkspaceTorahRuntime {
    public typealias ResolveSource = @MainActor (String) async throws -> TorahInspectorSelection
    public typealias ValidateHost = @MainActor () throws -> Void
    public typealias AuthorizeInsertion = @MainActor (NotebookWorkspaceSelection, TorahSourceTransfer) async throws -> Bool
    public typealias MakeAI = @MainActor (NotebookWorkspaceEditBinding) -> TorahInspectorAICapability?
    public typealias OnDraftInsertion = @MainActor (NotebookWorkspaceSelection, TorahSourceTransfer, NSRange) -> Void
    public let repository: TorahInspectorRepository
    public let configuration: TorahInspectorConfiguration
    public let onlineSourceName: String?
    public let resolveSource: ResolveSource
    public let validateHost: ValidateHost
    public let authorizeInsertion: AuthorizeInsertion?
    public let makeAI: MakeAI
    public let onDraftInsertion: OnDraftInsertion

    /// resolveSource must use the original registered provider. validateHost and
    /// authorizeInsertion come from the same authority as common tool dispatch.
    /// makeAI must use the canonical retained chat and its live mount contract.
    public init(repository: TorahInspectorRepository,
                configuration: TorahInspectorConfiguration = .init(),
                onlineSourceName: String? = nil,
                resolveSource: @escaping ResolveSource,
                validateHost: @escaping ValidateHost,
                authorizeInsertion: AuthorizeInsertion? = nil,
                makeAI: @escaping MakeAI = { _ in nil },
                onDraftInsertion: @escaping OnDraftInsertion = { _, _, _ in }) {
        self.repository = repository
        self.configuration = configuration
        self.onlineSourceName = onlineSourceName
        self.resolveSource = resolveSource
        self.validateHost = validateHost
        self.authorizeInsertion = authorizeInsertion
        self.makeAI = makeAI
        self.onDraftInsertion = onDraftInsertion
    }

    /// Thin binding to the shared Kit registry. Engines, source identity, lease
    /// validation and network policy stay with the registered original provider.
    public init(registry: TorahProviderRegistry, providerID: String, allowNetwork: Bool = false,
                configuration: TorahInspectorConfiguration = .init(),
                validateHost: @escaping ValidateHost,
                authorizeInsertion: AuthorizeInsertion? = nil,
                makeAI: @escaping MakeAI = { _ in nil },
                onDraftInsertion: @escaping OnDraftInsertion = { _, _, _ in }) {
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
            })
        self.init(repository: repository, configuration: configuration,
                  onlineSourceName: allowNetwork ? providerID : nil, resolveSource: { reference in
            let resolved = try await registry.read(.init(reference: reference), providerID: providerID,
                                                   allowNetwork: allowNetwork)
            return TorahInspectorSelection(providerID: resolved.document.providerID,
                canonicalRef: resolved.document.canonicalRef,
                preferredSegmentRef: resolved.document.segments.first?.canonicalRef, scope: .section)
        }, validateHost: validateHost, authorizeInsertion: authorizeInsertion, makeAI: makeAI,
           onDraftInsertion: onDraftInsertion)
    }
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
    public var lookupQuery = ""
    public var notice: String?
    public private(set) var runtime: NotebookWorkspaceTorahRuntime?
    public private(set) var ai: TorahInspectorAICapability?
    @ObservationIgnored private var binding: NotebookWorkspaceEditBinding?
    @ObservationIgnored private var pending: Task<Void, Never>?
    @ObservationIgnored private var actionID: UUID?
    @ObservationIgnored private var originalSefariaOwner: NotebookSefariaSourceOwner?

    public init() {}

    /// Called by the existing app/provider composition owner with real services.
    /// Replacing or removing an owner retires the old native intention first.
    public func install(_ runtime: NotebookWorkspaceTorahRuntime?) {
        dismiss()
        originalSefariaOwner?.invalidate()
        originalSefariaOwner = nil
        self.runtime = runtime
    }

    /// Default app composition: the original online source reader, instantiated
    /// once without issuing a request. A caller-installed shared owner is kept.
    public func installSefariaIfNeeded() throws {
        guard runtime == nil else { return }
        let owner = try NotebookSefariaSourceOwner()
        install(owner.runtime())
        originalSefariaOwner = owner
    }

    public var workspaceExtension: NotebookWorkspaceExtension {
        NotebookWorkspaceExtension(title: String(localized: "Torah Sources", bundle: .module), systemImage: "books.vertical",
            onInvoke: { [weak self] in self?.open($0) }) { [weak self] root, workspace in
                if let self {
                    root.modifier(NotebookWorkspaceTorahModifier(host: self, workspace: workspace))
                } else { root }
            }
    }

    public func dismiss() {
        pending?.cancel()
        pending = nil
        actionID = nil
        binding?.invalidate()
        binding = nil
        selection = nil
        ai = nil
        lookupPresented = false
    }

    private func open(_ result: Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>) {
        dismiss()
        notice = nil
        do {
            let binding = try result.get()
            guard let runtime else {
                binding.invalidate()
                notice = String(localized: "Torah sources are not connected to this document yet.", bundle: .module)
                return
            }
            try binding.validate()
            try runtime.validateHost()
            self.binding = binding
            lookupQuery = "" // Selected note text is not sent to any service on mount.
            lookupPresented = true
        } catch { report(error) }
    }

    fileprivate func resolve() {
        guard let binding, let runtime, pending == nil else { return }
        let query = lookupQuery.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !query.isEmpty, query.utf8.count <= 4_096 else {
            notice = String(localized: "Enter a short source reference.", bundle: .module)
            return
        }
        let id = UUID()
        actionID = id
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil } }
            do {
                try self.validate(binding, runtime: runtime)
                let source = try await runtime.resolveSource(query)
                try self.validate(binding, runtime: runtime)
                self.ai = runtime.makeAI(binding)
                self.selection = source
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, self.binding === binding, !Task.isCancelled else { return }
                self.report(error)
            }
        }
    }

    fileprivate var actions: TorahInspectorHostActions {
        let insertion: ((TorahSourceTransfer) -> Void)? = runtime?.authorizeInsertion == nil
            ? nil : { [weak self] source in self?.insert(source) }
        return TorahInspectorHostActions(onClose: { [weak self] in self?.dismiss() },
            onInsertSegment: insertion, ai: ai, showsCloseButton: true)
    }

    private func insert(_ requested: TorahSourceTransfer) {
        guard let binding, let runtime, let authorizeInsertion = runtime.authorizeInsertion,
              pending == nil else { return }
        let id = UUID()
        actionID = id
        pending = Task { @MainActor [weak self] in
            guard let self else { return }
            defer { if self.actionID == id { self.pending = nil; self.actionID = nil } }
            do {
                try self.validate(binding, runtime: runtime)
                guard try await authorizeInsertion(binding.selection, requested) else {
                    throw NotebookTorahFailure.denied
                }
                try self.validate(binding, runtime: runtime)
                let verified = try await NotebookTorahQuoteVerifier.verify(requested, repository: runtime.repository)
                try self.validate(binding, runtime: runtime)
                let range = try binding.replaceSelection(with: NotebookTorahQuoteVerifier.insertionText(verified))
                // Native delegate has received the draft edit. Only the original
                // file owner can report a later durable save or source relation.
                runtime.onDraftInsertion(binding.selection, verified, range)
                self.dismiss()
            } catch is CancellationError {
            } catch {
                guard self.actionID == id, self.binding === binding, !Task.isCancelled else { return }
                self.report(error)
            }
        }
    }

    private func validate(_ binding: NotebookWorkspaceEditBinding, runtime: NotebookWorkspaceTorahRuntime) throws {
        try Task.checkCancellation()
        guard self.binding === binding else { throw NotebookTorahFailure.staleContext }
        try binding.validate()
        try runtime.validateHost()
    }

    private func report(_ error: Error) {
        dismiss()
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
            notice = String(localized: "The source is currently unavailable. Try again from the active note.", bundle: .module)
        }
    }
}

@MainActor
private struct NotebookWorkspaceTorahModifier: ViewModifier {
    @Bindable var host: NotebookWorkspaceTorahHost
    let workspace: Workspace
    @Environment(\.scenePhase) private var scenePhase

    @ViewBuilder
    func body(content: Content) -> some View {
        inspector(content)
            .alert(String(localized: "Torah Source", bundle: .module), isPresented: $host.lookupPresented) {
                TextField(String(localized: "Reference", bundle: .module), text: $host.lookupQuery)
                Button(String(localized: "Open", bundle: .module)) { host.resolve() }
                Button(String(localized: "Cancel", bundle: .module), role: .cancel) { host.dismiss() }
            } message: {
                if let provider = host.runtime?.onlineSourceName {
                    Text(String(localized: "This reference will be requested from \(provider) online.", bundle: .module))
                } else {
                    Text(String(localized: "Open the reference from your connected source providers.", bundle: .module))
                }
            }
            .alert(String(localized: "Torah Sources", bundle: .module), isPresented: Binding(get: { host.notice != nil },
                set: { if !$0 { host.notice = nil } })) {
                    Button(String(localized: "OK", bundle: .module), role: .cancel) { host.notice = nil }
                } message: { Text(host.notice ?? "") }
            .onChange(of: workspace.note.map { ObjectIdentifier($0) }) { _, _ in host.dismiss() }
            .onChange(of: workspace.currentURL) { _, _ in host.dismiss() }
            .onChange(of: scenePhase) { _, phase in if phase != .active { host.dismiss() } }
            .onChange(of: host.selection) { old, current in
                if old != nil, current == nil { host.dismiss() }
            }
            .onDisappear { host.dismiss() }
    }

    @ViewBuilder
    private func inspector(_ content: Content) -> some View {
        if let runtime = host.runtime {
            content.torahInspectorSheet(selection: $host.selection, repository: runtime.repository,
                selectedTool: $host.selectedTool, selectedDetent: $host.selectedDetent,
                configuration: runtime.configuration, actions: host.actions)
        } else { content }
    }
}
