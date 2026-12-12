// swift-tools-version: 6.2
import Foundation
import PackageDescription

// The original SDK is shared with the existing document/app composition. This
// optional consumer product never vendors a renderer, host or transport copy.
let suppliedRoot = ProcessInfo.processInfo.environment["NOTEBOOK_HANLIN_SDK_ROOT"]
    ?? ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"].map { $0 + "/Dependencies/Hanlin" }
guard let hanlinRoot = suppliedRoot, hanlinRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: hanlinRoot + "/Package.swift") else {
    fatalError("Set NOTEBOOK_HANLIN_SDK_ROOT to the verified coherent original HanlinSDK checkout.")
}
// The original installer can expose a product subset. SwiftPM validates every
// declared product before filtering its platform condition, so an absent optional
// iOS renderer must not prevent the installed bridge profile from loading.
let installationPath = hanlinRoot + "/.hanlin-sdk/installation.json"
let includesApplication: Bool
if FileManager.default.fileExists(atPath: installationPath) {
    guard let data = FileManager.default.contents(atPath: installationPath),
          let receipt = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
          receipt["state"] as? String == "installed",
          let products = receipt["products"] as? [String] else {
        fatalError("The original Hanlin SDK installation receipt is invalid; run its original installer.")
    }
    includesApplication = products.contains("HanlinApplication")
    if includesApplication && !products.contains("HanlinTorahTools") {
        fatalError("Install the original HanlinTorahTools product alongside HanlinApplication; the displayed Torah host requires both.")
    }
    if includesApplication && (!products.contains("HanlinMiniAppCore") || !products.contains("HanlinMiniAppsUI")) {
        fatalError("Install the original HanlinMiniAppCore and HanlinMiniAppsUI products alongside HanlinApplication; native MiniApps use that same configured SDK.")
    }
} else {
    // Preserve the existing full-source SDK contract when no installer receipt exists.
    includesApplication = true
}
let applicationDependencies: [Target.Dependency] = includesApplication
    ? [.product(name: "HanlinApplication", package: "HanlinSDK", condition: .when(platforms: [.iOS])),
       .product(name: "HanlinTorahTools", package: "HanlinSDK", condition: .when(platforms: [.iOS])),
       .product(name: "HanlinMiniAppCore", package: "HanlinSDK", condition: .when(platforms: [.iOS])),
       .product(name: "HanlinMiniAppsUI", package: "HanlinSDK", condition: .when(platforms: [.iOS]))]
    : []

let inspector: Package.Dependency
if let root = ProcessInfo.processInfo.environment["TORAH_INSPECTOR_KIT_ROOT"] {
    guard root.hasPrefix("/"), FileManager.default.fileExists(atPath: root + "/Package.swift") else {
        fatalError("TORAH_INSPECTOR_KIT_ROOT must name the verified original package checkout.")
    }
    inspector = .package(name: "TorahInspectorKit", path: root)
} else {
    inspector = .package(url: "https://github.com/davidpovarsky/TorahInspectorKit.git",
        revision: "fc4b0aca347e6ad9f9172231b3f06d0fba184fea")
}

// Direct test use of the ORIGINAL transport protocol uses the same existing
// PinkhaKit package/root already selected by NotebookTorahIntegration.
let originalDocumentsRoot = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"]
    ?? URL(fileURLWithPath: #filePath).deletingLastPathComponent()
        .appendingPathComponent("../../Vendor/UnifiedDocuments").standardizedFileURL.path
guard originalDocumentsRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: originalDocumentsRoot + "/Modules/PinkhaKit/Package.swift") else {
    fatalError("Use the same verified original UnifiedDocuments checkout as NotebookTorahIntegration.")
}

let package = Package(
    name: "NotebookHanlinIntegration",
    defaultLocalization: "en",
    platforms: [.iOS("27.0"), .macOS("27.0")],
    products: [.library(name: "NotebookHanlinIntegration", targets: ["NotebookHanlinIntegration"])],
    dependencies: [
        .package(path: "../NotebookKit"),
        .package(path: "../NotebookTorahIntegration"),
        .package(name: "HanlinSDK", path: hanlinRoot),
        .package(name: "PinkhaKit", path: originalDocumentsRoot + "/Modules/PinkhaKit"),
        inspector,
    ],
    targets: [.target(name: "NotebookHanlinIntegration", dependencies: [
        .product(name: "NotebookKit", package: "NotebookKit"),
        .product(name: "NotebookTorahIntegration", package: "NotebookTorahIntegration"),
        .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
        .product(name: "TorahInspectorUI", package: "TorahInspectorKit"),
        .product(name: "HanlinHostContracts", package: "HanlinSDK"),
        .product(name: "HanlinExternalBridge", package: "HanlinSDK"),
        .product(name: "HanlinExternalBridgeUI", package: "HanlinSDK"),
    ] + applicationDependencies, resources: [.process("Resources/Localization")],
       swiftSettings: [.interoperabilityMode(.Cxx, .when(platforms: [.iOS]))]),
        .testTarget(name: "NotebookHanlinIntegrationTests", dependencies: [
            "NotebookHanlinIntegration",
            .product(name: "PinkhaKit", package: "PinkhaKit", condition: .when(platforms: [.iOS])),
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
            .product(name: "TorahInspectorUI", package: "TorahInspectorKit"),
            .product(name: "HanlinAgentCore", package: "HanlinSDK"),
            .product(name: "HanlinHostContracts", package: "HanlinSDK"),
            .product(name: "HanlinPlatformContracts", package: "HanlinSDK"),
            .product(name: "HanlinExternalBridge", package: "HanlinSDK"),
            .product(name: "HanlinExternalBridgeUI", package: "HanlinSDK"),
        ] + applicationDependencies, swiftSettings: [.interoperabilityMode(.Cxx, .when(platforms: [.iOS]))]),
    ],
    swiftLanguageModes: [.v6],
    cxxLanguageStandard: .gnucxx20
)
