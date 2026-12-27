import Foundation
import SwiftUI
#if os(macOS)
import AppKit
#elseif os(iOS)
import UIKit
#endif

/// Presentation routing for one mounted native root. This is not an edit, AI,
/// provider or document capability; the original captured binding remains the
/// authority. An unmounted root cannot borrow another window's editor.
@MainActor
public final class NotebookWorkspacePresentationScope {
    private weak var nativeWindow: AnyObject?
    private weak var reader: AnyObject?

    public init() {}

    public func containsEditor(in workspace: Workspace) -> Bool {
        guard let nativeWindow, let editorWindow = workspace.editor.textView.window else { return false }
        return nativeWindow === editorWindow
    }

    /// Captures the same original native capability only in this root's actual
    /// window. The routing witness itself supplies no document or tool grant.
    public func captureNativeSelection(in workspace: Workspace) throws -> NotebookWorkspaceEditBinding {
        guard containsEditor(in: workspace) else { throw NotebookWorkspaceEditError.unavailableWindow }
        return try workspace.captureNativeSelection()
    }

    fileprivate func record(window: AnyObject?, from reader: AnyObject) {
        if let window {
            self.reader = reader
            nativeWindow = window
        } else if self.reader === reader {
            self.reader = nil
            nativeWindow = nil
        }
    }
}

/// Use the same mounted-root witness for presentation routing and native-host
/// acceptance. It only observes an actual view's window; it cannot create one.
@MainActor
public extension View {
    func notebookWorkspacePresentationRoot(_ scope: NotebookWorkspacePresentationScope) -> some View {
        background(NotebookWorkspaceWindowReader(scope: scope)
            .frame(width: 0, height: 0)
            .allowsHitTesting(false)
            .accessibilityHidden(true))
    }
}

#if os(macOS)
private struct NotebookWorkspaceWindowReader: NSViewRepresentable {
    let scope: NotebookWorkspacePresentationScope

    func makeNSView(context: Context) -> Reader { Reader(scope: scope) }
    func updateNSView(_ view: Reader, context: Context) { view.update(scope) }
    static func dismantleNSView(_ view: Reader, coordinator: ()) { view.detach() }

    final class Reader: NSView {
        private var scope: NotebookWorkspacePresentationScope
        init(scope: NotebookWorkspacePresentationScope) {
            self.scope = scope
            super.init(frame: .zero)
        }
        required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }
        func update(_ scope: NotebookWorkspacePresentationScope) {
            if self.scope !== scope { self.scope.record(window: nil, from: self) }
            self.scope = scope
            scope.record(window: window, from: self)
        }
        func detach() { scope.record(window: nil, from: self) }
        override func viewDidMoveToWindow() {
            super.viewDidMoveToWindow()
            scope.record(window: window, from: self)
        }
    }
}
#elseif os(iOS)
private struct NotebookWorkspaceWindowReader: UIViewRepresentable {
    let scope: NotebookWorkspacePresentationScope

    func makeUIView(context: Context) -> Reader { Reader(scope: scope) }
    func updateUIView(_ view: Reader, context: Context) { view.update(scope) }
    static func dismantleUIView(_ view: Reader, coordinator: ()) { view.detach() }

    final class Reader: UIView {
        private var scope: NotebookWorkspacePresentationScope
        init(scope: NotebookWorkspacePresentationScope) {
            self.scope = scope
            super.init(frame: .zero)
        }
        required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }
        func update(_ scope: NotebookWorkspacePresentationScope) {
            if self.scope !== scope { self.scope.record(window: nil, from: self) }
            self.scope = scope
            scope.record(window: window, from: self)
        }
        func detach() { scope.record(window: nil, from: self) }
        override func didMoveToWindow() {
            super.didMoveToWindow()
            scope.record(window: window, from: self)
        }
    }
}
#endif

/// A neutral native-editor extension. NotebookKit has no Torah or AI dependency.
/// The host decorates the existing root and receives the same native selection
/// from the existing toolbar/menu; it never replaces the editor or its delegate.
@MainActor
public struct NotebookWorkspaceExtension {
    public let title: String
    public let systemImage: String
    private let invoke: @MainActor (Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>, Workspace, NotebookWorkspacePresentationScope?) -> Void
    private var decorate: @MainActor (AnyView, Workspace, NotebookWorkspacePresentationScope?) -> AnyView
    private let requiresScope: Bool
    private var scope: NotebookWorkspacePresentationScope?
    private var linkScheme: String?
    private var onOpenLink: (@MainActor (String, Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>, Workspace, NotebookWorkspacePresentationScope) -> Void)?

    private var onOpenText: (@MainActor (String?, Workspace, NotebookWorkspacePresentationScope) -> Void)?

    public init<Decorated: View>(title: String, systemImage: String,
        onInvoke: @escaping @MainActor (Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>) -> Void,
        @ViewBuilder decorate: @escaping @MainActor (AnyView, Workspace) -> Decorated) {
        self.title = title
        self.systemImage = systemImage
        invoke = { result, _, _ in onInvoke(result) }
        self.decorate = { content, workspace, _ in AnyView(decorate(content, workspace)) }
        requiresScope = false
    }

    /// The action receives the exact Workspace used for capture and the same
    /// originating root as its sheet. The raw app-level extension cannot invoke
    /// this callback before it is mounted.
    public init<Decorated: View>(title: String, systemImage: String,
        onScopedInvoke: @escaping @MainActor (Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>, Workspace, NotebookWorkspacePresentationScope) -> Void,
        @ViewBuilder decorate: @escaping @MainActor (AnyView, Workspace, NotebookWorkspacePresentationScope) -> Decorated) {
        self.title = title
        self.systemImage = systemImage
        invoke = { result, workspace, scope in
            guard let scope else { return }
            onScopedInvoke(result, workspace, scope)
        }
        self.decorate = { content, workspace, scope in
            guard let scope else { return content }
            return AnyView(decorate(content, workspace, scope))
        }
        requiresScope = true
    }

    /// Bind both existing action and decoration to the caller's mounted root.
    public func scoped(to scope: NotebookWorkspacePresentationScope) -> NotebookWorkspaceExtension {
        var scoped = self
        scoped.scope = scope
        return scoped
    }

    /// Compose an additional native root surface without replacing the original
    /// editor action, existing decoration or Workspace controller.
    public func decoratingRoot<Decorated: View>(
        @ViewBuilder _ additional: @escaping @MainActor (AnyView, Workspace) -> Decorated
    ) -> NotebookWorkspaceExtension {
        let original = decorate
        var composed = self
        composed.decorate = { content, workspace, scope in
            AnyView(additional(original(content, workspace, scope), workspace))
        }
        return composed
    }

    func perform(in workspace: Workspace) {
        guard !requiresScope || scope != nil else { return }
        if let scope, !scope.containsEditor(in: workspace) {
            invoke(.failure(.unavailableWindow), workspace, scope)
            return
        }
        do { invoke(.success(try workspace.captureNativeSelection()), workspace, scope) }
        catch { invoke(.failure(error as? NotebookWorkspaceEditError ?? .noActiveNote), workspace, scope) }
    }

    /// Has the host open the links in notes whose address has this scheme, instead of another app. It gets the address
    /// as written, which may be malformed, with the same capture and originating root as the action.
    public func openingLinks(scheme: String,
        _ open: @escaping @MainActor (String, Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>, Workspace, NotebookWorkspacePresentationScope) -> Void
    ) -> NotebookWorkspaceExtension {
        var opening = self
        opening.linkScheme = scheme
        opening.onOpenLink = open
        return opening
    }

    /// By its beginning alone: a malformed address is the host's to refuse, not another app's to get.
    func opensLink(_ address: String) -> Bool {
        guard let linkScheme else { return false }
        return address.lowercased().hasPrefix(linkScheme.lowercased() + ":")
    }

    /// False outside the window the editor is in.
    func openLink(_ address: String, in workspace: Workspace) -> Bool {
        guard let onOpenLink, let scope, scope.containsEditor(in: workspace) else { return false }
        do { onOpenLink(address, .success(try workspace.captureNativeSelection()), workspace, scope) }
        catch { onOpenLink(address, .failure(error as? NotebookWorkspaceEditError ?? .noActiveNote), workspace, scope) }
        return true
    }

    /// Puts the host in the menu of selected text and in the bar above the keyboard, as Add-Ons. It gets the words
    /// selected, without their Markdown, or nil where nothing is, with the same originating root as the action. The
    /// words are a copy: they are no capability to read or change the note.
    public func openingText(
        _ open: @escaping @MainActor (String?, Workspace, NotebookWorkspacePresentationScope) -> Void
    ) -> NotebookWorkspaceExtension {
        var opening = self
        opening.onOpenText = open
        return opening
    }

    /// Only in the window the editor is in.
    func opensText(in workspace: Workspace) -> Bool {
        guard onOpenText != nil, let scope else { return false }
        return scope.containsEditor(in: workspace)
    }

    func openText(_ text: String?, in workspace: Workspace) {
        guard let onOpenText, let scope, scope.containsEditor(in: workspace) else { return }
        onOpenText(text, workspace, scope)
    }

    func root(_ content: AnyView, workspace: Workspace) -> AnyView {
        decorate(content, workspace, scope)
    }
}

private struct NotebookWorkspaceExtensionsKey: EnvironmentKey {
    static let defaultValue: [NotebookWorkspaceExtension] = []
}

extension EnvironmentValues {
    var notebookWorkspaceExtensions: [NotebookWorkspaceExtension] {
        get { self[NotebookWorkspaceExtensionsKey.self] }
        set { self[NotebookWorkspaceExtensionsKey.self] = newValue }
    }
}

@MainActor
struct NotebookWorkspaceExtensionModifier: ViewModifier {
    let hosts: [NotebookWorkspaceExtension]
    let workspace: Workspace
    @State private var scope = NotebookWorkspacePresentationScope()

    @ViewBuilder
    func body(content: Content) -> some View {
        if hosts.isEmpty {
            content
        } else {
            let scoped = hosts.map { $0.scoped(to: scope) }
            // The toolbar/menu and every sheet decorate the SAME native root.
            // The witness observes its real window; it grants no edit capability.
            scoped.reduce(AnyView(content.environment(\.notebookWorkspaceExtensions, scoped))) { root, host in
                host.root(root, workspace: workspace)
            }
            .notebookWorkspacePresentationRoot(scope)
            .onAppear { workspace.linkOpeners[ObjectIdentifier(scope)] = scoped }
            .onDisappear { workspace.linkOpeners[ObjectIdentifier(scope)] = nil }
        }
    }
}
