import Foundation
import SwiftUI
#if canImport(AI_Hanlin)
import AI_Hanlin

private struct NotebookHanlinExecutionSceneIDKey: EnvironmentKey {
    static let defaultValue: UUID? = nil
}

extension EnvironmentValues {
    var notebookHanlinExecutionSceneID: UUID? {
        get { self[NotebookHanlinExecutionSceneIDKey.self] }
        set { self[NotebookHanlinExecutionSceneIDKey.self] = newValue }
    }
}

@MainActor
public extension View {
    /// Bind a real host window to the ORIGINAL Hanlin execution scene.
    /// Retain one identity for that window's lifetime and a distinct identity
    /// for every window. The same value reaches the supplier and ChatView;
    /// it grants no principal, conversation, host-service or write authority.
    func notebookHanlinExecutionScene(_ sceneID: UUID) -> some View {
        environment(\.notebookHanlinExecutionSceneID, sceneID)
            .hanlinAIExecutionScene(sceneID)
    }
}
#endif

/// Mounted once by the existing Notebook workspace-root composition, never by
/// a selection capture or an AI sheet. SwiftUI retains this state per window.
@MainActor
struct NotebookHanlinExecutionSceneRoot: ViewModifier {
    #if canImport(AI_Hanlin)
    @State private var executionSceneID = UUID()
    #endif

    func body(content: Content) -> some View {
        #if canImport(AI_Hanlin)
        content.notebookHanlinExecutionScene(executionSceneID)
        #else
        content
        #endif
    }
}
