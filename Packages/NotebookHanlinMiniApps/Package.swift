// swift-tools-version: 6.2
import Foundation
import PackageDescription

// The product pins the ORIGINAL shared Hanlin repository as a Git submodule.
// Existing SDK consumers may still supply an explicit, pinned original package.
let originals = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    .appendingPathComponent("../../Vendor/Hanlin/Packages").standardizedFileURL
func originalPackage(_ name: String, environment: String) -> String {
    let path = ProcessInfo.processInfo.environment[environment]
        ?? originals.appendingPathComponent(name).path
    guard path.hasPrefix("/"), FileManager.default.fileExists(atPath: path + "/Package.swift") else {
        fatalError("Initialize the pinned Vendor/Hanlin submodule or supply " + environment + ".")
    }
    return path
}
let bridge = originalPackage("HanlinMiniAppsBridge", environment: "NOTEBOOK_HANLIN_BRIDGE_PACKAGE")
let presentation = originalPackage("HanlinPresentationSDK", environment: "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")

let package = Package(
    name: "NotebookHanlinMiniApps",
    defaultLocalization: "en",
    platforms: [.iOS("27.0"), .macOS("27.0")],
    products: [
        .library(name: "NotebookHanlinMiniApps", targets: ["NotebookHanlinMiniApps"]),
        .library(name: "NotebookEditorMiniApps", targets: ["NotebookEditorMiniApps"]),
        .library(name: "NotebookInlineMiniApps", targets: ["NotebookInlineMiniApps"]),
        .library(name: "NotebookMiniAppsHost", targets: ["NotebookMiniAppsHost"]),
    ],
    dependencies: [
        .package(path: "../NotebookKit"),
        .package(name: "HanlinMiniAppsBridge", path: bridge),
        .package(name: "HanlinPresentationSDK", path: presentation),
    ],
    targets: [
        .target(name: "NotebookHanlinMiniApps", dependencies: [
            .product(name: "HanlinMiniAppsBridge", package: "HanlinMiniAppsBridge"),
        ]),
        .target(name: "NotebookEditorMiniApps", dependencies: [
            "NotebookHanlinMiniApps",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinMiniAppsPicker", package: "HanlinMiniAppsBridge"),
        ]),
        .target(name: "NotebookInlineMiniApps", dependencies: [
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: "HanlinPresentationSDK"),
            .product(name: "HanlinRichUI", package: "HanlinPresentationSDK"),
            .product(name: "HanlinChatUI", package: "HanlinPresentationSDK"),
        ]),
        .target(name: "NotebookMiniAppsHost", dependencies: [
            "NotebookInlineMiniApps",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: "HanlinPresentationSDK"),
            .product(name: "HanlinRichUI", package: "HanlinPresentationSDK"),
            .product(name: "HanlinChatUI", package: "HanlinPresentationSDK"),
        ], resources: [.process("Resources")]),
        .testTarget(name: "NotebookHanlinMiniAppsTests", dependencies: [
            "NotebookHanlinMiniApps",
            .product(name: "HanlinMiniAppsBridge", package: "HanlinMiniAppsBridge"),
        ]),
        .testTarget(name: "NotebookInlineMiniAppsTests", dependencies: [
            "NotebookInlineMiniApps",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: "HanlinPresentationSDK"),
            .product(name: "HanlinRichUI", package: "HanlinPresentationSDK"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
