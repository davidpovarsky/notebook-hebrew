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
let platformProductPackage: String
let textStudioProductPackage: String
let notebookRoot = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    .appendingPathComponent("../..").standardizedFileURL
let installedSDK = notebookRoot.appendingPathComponent("Vendor/HanlinSDK")
let explicitSDK = ProcessInfo.processInfo.environment["NOTEBOOK_HANLIN_SDK_ROOT"]
let documentsSDK = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"]
    .map { $0 + "/Dependencies/Hanlin" }
let defaultSDK = FileManager.default.fileExists(atPath: installedSDK.appendingPathComponent("Package.swift").path)
    ? installedSDK.path : nil
let selectedSDK = explicitSDK ?? documentsSDK ?? defaultSDK
if let suppliedRoot = selectedSDK {
    if explicitSDK == nil && documentsSDK == nil {
        let lockURL = notebookRoot.appendingPathComponent("Tools/Hanlin/HanlinSDK.lock.json")
        let receiptURL = installedSDK.appendingPathComponent(".hanlin-sdk/installation.json")
        guard let lockData = try? Data(contentsOf: lockURL),
              let lock = try? JSONSerialization.jsonObject(with: lockData) as? [String: Any],
              let receiptData = try? Data(contentsOf: receiptURL),
              let receipt = try? JSONSerialization.jsonObject(with: receiptData) as? [String: Any],
              receipt["state"] as? String == "installed",
              let revision = lock["revision"] as? String,
              receipt["revision"] as? String == revision,
              let requested = lock["products"] as? [String],
              let installed = receipt["products"] as? [String],
              Set(requested) == Set(installed) else {
            fatalError("Run python3 Tools/Hanlin/prepare.py for Notebook's committed original SDK profile.")
        }
    }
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
    platformProductPackage = "HanlinSDK"
    textStudioProductPackage = "HanlinSDK"
} else {
    let bridge = originalPackage("HanlinMiniAppsBridge", environment: "NOTEBOOK_HANLIN_BRIDGE_PACKAGE")
    let presentation = originalPackage("HanlinPresentationSDK", environment: "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")
    // Both existing nested packages already depend on sibling original modules.
    // Use that SAME physical package root for Core and Text Studio.
    let bridgeRoot = URL(fileURLWithPath: bridge).standardizedFileURL
        .resolvingSymlinksInPath().deletingLastPathComponent()
    let presentationRoot = URL(fileURLWithPath: presentation).standardizedFileURL
        .resolvingSymlinksInPath().deletingLastPathComponent()
    guard bridgeRoot == presentationRoot else {
        fatalError("The original nested Hanlin packages must share one verified package root.")
    }
    let platform = presentationRoot.appendingPathComponent("HanlinPlatform")
    let textStudio = presentationRoot.appendingPathComponent("HanlinTextStudioMiniApp")
    for original in [platform, textStudio] {
        guard FileManager.default.fileExists(atPath: original.appendingPathComponent("Package.swift").path) else {
            fatalError("The original HanlinMiniAppCore and HanlinTextStudioMiniApp products are required.")
        }
    }
    hanlinDependencies = [
        .package(name: "HanlinPlatform", path: platform.path),
        .package(name: "HanlinTextStudioMiniApp", path: textStudio.path),
        .package(name: "HanlinMiniAppsBridge", path: bridge),
        .package(name: "HanlinPresentationSDK", path: presentation),
    ]
    bridgeProductPackage = "HanlinMiniAppsBridge"
    presentationProductPackage = "HanlinPresentationSDK"
    platformProductPackage = "HanlinPlatform"
    textStudioProductPackage = "HanlinTextStudioMiniApp"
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
            .product(name: "HanlinMiniAppCore", package: platformProductPackage),
            .product(name: "HanlinPlatformContracts", package: platformProductPackage),
            .product(name: "HanlinTextStudioMiniApp", package: textStudioProductPackage),
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: presentationProductPackage),
            .product(name: "HanlinRichUI", package: presentationProductPackage),
            .product(name: "HanlinChatUI", package: presentationProductPackage),
        ]),
        .target(name: "NotebookMiniAppsHost", dependencies: [
            "NotebookInlineMiniApps",
            .product(name: "HanlinMiniAppCore", package: platformProductPackage),
            .product(name: "HanlinMiniAppsUI", package: presentationProductPackage),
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
            .product(name: "HanlinMiniAppCore", package: platformProductPackage),
            .product(name: "HanlinPlatformContracts", package: platformProductPackage),
            .product(name: "HanlinTextStudioMiniApp", package: textStudioProductPackage),
            "NotebookInlineMiniApps",
            "NotebookMiniAppsHost",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "HanlinPresentationKit", package: presentationProductPackage),
            .product(name: "HanlinRichUI", package: presentationProductPackage),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
