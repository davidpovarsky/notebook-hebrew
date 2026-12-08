// swift-tools-version: 6.2
import Foundation
import PackageDescription

// Optional adapter. The embedding product pins and supplies the original Hanlin
// package; no copied runtime, transport, catalog, or binary is bundled here.
guard let bridge = ProcessInfo.processInfo.environment["NOTEBOOK_HANLIN_BRIDGE_PACKAGE"],
      bridge.hasPrefix("/"),
      FileManager.default.fileExists(atPath: bridge + "/Package.swift") else {
    fatalError("Set NOTEBOOK_HANLIN_BRIDGE_PACKAGE to the pinned original Packages/HanlinMiniAppsBridge directory.")
}
let package = Package(
    name: "NotebookHanlinMiniApps",
    platforms: [.iOS("27.0"), .macOS("27.0")],
    products: [
        .library(name: "NotebookHanlinMiniApps", targets: ["NotebookHanlinMiniApps"]),
        .library(name: "NotebookEditorMiniApps", targets: ["NotebookEditorMiniApps"]),
    ],
    dependencies: [
        .package(path: "../NotebookKit"),
        .package(name: "HanlinMiniAppsBridge", path: bridge),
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
        .testTarget(name: "NotebookHanlinMiniAppsTests", dependencies: [
            "NotebookHanlinMiniApps",
            .product(name: "HanlinMiniAppsBridge", package: "HanlinMiniAppsBridge"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
