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
// Composed hosts use the same original unified SDK as NotebookHanlinIntegration.
// Standalone consumers retain the original nested package contract unless they
// explicitly select that SDK. Mixing roots would give shared modules two owners.
let hanlinDependencies: [Package.Dependency]
let bridgeProductPackage: String
let presentationProductPackage: String
if let suppliedRoot = ProcessInfo.processInfo.environment["NOTEBOOK_HANLIN_SDK_ROOT"] {
    let root = URL(fileURLWithPath: suppliedRoot).standardizedFileURL.resolvingSymlinksInPath()
    guard suppliedRoot.hasPrefix("/"),
          FileManager.default.fileExists(atPath: root.appendingPathComponent("Package.swift").path) else {
        fatalError("NOTEBOOK_HANLIN_SDK_ROOT must name the verified original unified HanlinSDK checkout.")
    }
    for (variable, name) in [
        ("NOTEBOOK_HANLIN_BRIDGE_PACKAGE", "HanlinMiniAppsBridge"),
        ("NOTEBOOK_HANLIN_PRESENTATION_PACKAGE", "HanlinPresentationSDK"),
    ] {
        if let supplied = ProcessInfo.processInfo.environment[variable] {
            let nested = root.appendingPathComponent("Packages/" + name).resolvingSymlinksInPath()
            guard supplied.hasPrefix("/"),
                  URL(fileURLWithPath: supplied).standardizedFileURL.resolvingSymlinksInPath() == nested else {
                fatalError(variable + " must refer to the same NOTEBOOK_HANLIN_SDK_ROOT when the unified SDK is selected.")
            }
        }
    }
    hanlinDependencies = [.package(name: "HanlinSDK", path: root.path)]
    bridgeProductPackage = "HanlinSDK"
    presentationProductPackage = "HanlinSDK"
} else {
    let bridge = originalPackage("HanlinMiniAppsBridge", environment: "NOTEBOOK_HANLIN_BRIDGE_PACKAGE")
    let presentation = originalPackage("HanlinPresentationSDK", environment: "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")
    hanlinDependencies = [
        .package(name: "HanlinMiniAppsBridge", path: bridge),
        .package(name: "HanlinPresentationSDK", path: presentation),
    ]
    bridgeProductPackage = "HanlinMiniAppsBridge"
    presentationProductPackage = "HanlinPresentationSDK"
}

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
    dependencies: [.package(path: "../NotebookKit")] + hanlinDependencies,
    targets: [
        .target(name: "NotebookHanlinMiniApps", dependencies: [
            .product(name: "HanlinMiniAppsBridge", package: bridgeProductPackage),
        ]),
        .target(name: "NotebookEditorMiniApps", dependencies: [
            "NotebookHanlinMiniApps",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinMiniAppsPicker", package: bridgeProductPackage),
        ]),
        .target(name: "NotebookInlineMiniApps", dependencies: [
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: presentationProductPackage),
            .product(name: "HanlinRichUI", package: presentationProductPackage),
            .product(name: "HanlinChatUI", package: presentationProductPackage),
        ]),
        .target(name: "NotebookMiniAppsHost", dependencies: [
            "NotebookInlineMiniApps",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: presentationProductPackage),
            .product(name: "HanlinRichUI", package: presentationProductPackage),
            .product(name: "HanlinChatUI", package: presentationProductPackage),
        ], resources: [.process("Resources")]),
        .testTarget(name: "NotebookHanlinMiniAppsTests", dependencies: [
            "NotebookHanlinMiniApps",
            .product(name: "HanlinMiniAppsBridge", package: bridgeProductPackage),
        ]),
        .testTarget(name: "NotebookInlineMiniAppsTests", dependencies: [
            "NotebookInlineMiniApps",
            "NotebookMiniAppsHost",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: presentationProductPackage),
            .product(name: "HanlinRichUI", package: presentationProductPackage),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
