import SwiftUI

/// Only the native XCTest application host. No product/provider composition,
/// document authority, editor replacement or source request is installed here.
@main
struct NotebookTorahNativeHost: App {
    var body: some Scene {
        WindowGroup {
            Text("Notebook Torah native tests")
                .frame(width: 320, height: 180)
        }
    }
}
