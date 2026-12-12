import SwiftUI

/// Only the native XCTest application host. No product/provider composition,
/// document authority, editor replacement or source request is installed here.
@main
struct NotebookEditorSDKNativeHost: App {
    var body: some Scene {
        WindowGroup {
            Text("Notebook editor SDK native tests")
                .frame(width: 320, height: 180)
                #if DEBUG && os(iOS)
                .task { await EditorSDKUIKitReloadScenario.startIfRequested() }
                #endif
        }
    }
}
