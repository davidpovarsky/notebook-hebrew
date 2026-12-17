import SwiftUI

/// A neutral native-editor extension. NotebookKit has no Torah or AI dependency.
/// The host decorates the existing root and receives the same native selection
/// from the existing toolbar/menu; it never replaces the editor or its delegate.
@MainActor
public struct NotebookWorkspaceExtension {
    public let title: String
    public let systemImage: String
    private let invoke: @MainActor (Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>) -> Void
    private let decorate: @MainActor (AnyView, Workspace) -> AnyView

    public init<Decorated: View>(title: String, systemImage: String,
        onInvoke: @escaping @MainActor (Result<NotebookWorkspaceEditBinding, NotebookWorkspaceEditError>) -> Void,
        @ViewBuilder decorate: @escaping @MainActor (AnyView, Workspace) -> Decorated) {
        self.title = title
        self.systemImage = systemImage
        invoke = onInvoke
        self.decorate = { AnyView(decorate($0, $1)) }
    }

    /// Compose an additional native root surface without replacing the original
    /// editor action, existing decoration or Workspace controller.
    public func decoratingRoot<Decorated: View>(
        @ViewBuilder _ additional: @escaping @MainActor (AnyView, Workspace) -> Decorated
    ) -> NotebookWorkspaceExtension {
        NotebookWorkspaceExtension(title: title, systemImage: systemImage, onInvoke: invoke) { content, workspace in
            additional(self.root(content, workspace: workspace), workspace)
        }
    }

    func perform(in workspace: Workspace) {
        do { invoke(.success(try workspace.captureNativeSelection())) }
        catch { invoke(.failure(error as? NotebookWorkspaceEditError ?? .noActiveNote)) }
    }

    func root(_ content: AnyView, workspace: Workspace) -> AnyView {
        decorate(content, workspace)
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

    @ViewBuilder
    func body(content: Content) -> some View {
        if hosts.isEmpty {
            content
        } else {
            // Keep each original surface in the caller's order around the SAME
            // native root. Mounting a surface never captures an edit capability.
            hosts.reduce(AnyView(content.environment(\.notebookWorkspaceExtensions, hosts))) { root, host in
                host.root(root, workspace: workspace)
            }
        }
    }
}
