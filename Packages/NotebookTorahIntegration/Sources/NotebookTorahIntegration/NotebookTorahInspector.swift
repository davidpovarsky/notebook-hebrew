import SwiftUI
import TorahInspectorUI

/// Uses the existing Inspector sheet and the actual Notebook editor session.
/// The caller supplies its original Hanlin factory; a missing factory hides AI.
@MainActor
public extension View {
    func notebookTorahInspector(session: NotebookTorahSession,
                                configuration: TorahInspectorConfiguration = .init(),
                                ai: TorahInspectorAICapability? = nil) -> some View {
        modifier(NotebookTorahInspectorModifier(session: session, configuration: configuration, ai: ai))
    }
}

@MainActor
private struct NotebookTorahInspectorModifier: ViewModifier {
    @Bindable var session: NotebookTorahSession
    let configuration: TorahInspectorConfiguration
    let ai: TorahInspectorAICapability?

    func body(content: Content) -> some View {
        content.torahInspectorSheet(selection: $session.selection, repository: session.repository,
            selectedTool: $session.selectedTool, selectedDetent: $session.selectedDetent,
            configuration: configuration, actions: session.hostActions(ai: ai))
            .onChange(of: session.selection) { _, selection in
                if selection == nil { session.dismiss() }
            }
            .onDisappear { session.dismiss() }
    }
}
