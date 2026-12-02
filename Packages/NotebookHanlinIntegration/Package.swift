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
let inspector: Package.Dependency
if let root = ProcessInfo.processInfo.environment["TORAH_INSPECTOR_KIT_ROOT"] {
    guard root.hasPrefix("/"), FileManager.default.fileExists(atPath: root + "/Package.swift") else {
        fatalError("TORAH_INSPECTOR_KIT_ROOT must name the verified original package checkout.")
    }
    inspector = .package(name: "TorahInspectorKit", path: root)
} else {
    inspector = .package(url: "https://github.com/davidpovarsky/TorahInspectorKit.git",
        revision: "968893c1eb902b7a78e227cb6df9aa26980f96f2")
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
        inspector,
    ],
    targets: [.target(name: "NotebookHanlinIntegration", dependencies: [
        .product(name: "NotebookKit", package: "NotebookKit"),
        .product(name: "NotebookTorahIntegration", package: "NotebookTorahIntegration"),
        .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
        .product(name: "TorahInspectorUI", package: "TorahInspectorKit"),
        .product(name: "HanlinExternalBridge", package: "HanlinSDK"),
        .product(name: "HanlinExternalBridgeUI", package: "HanlinSDK"),
        .product(name: "HanlinApplication", package: "HanlinSDK", condition: .when(platforms: [.iOS])),
    ], resources: [.process("Resources/Localization")],
       swiftSettings: [.interoperabilityMode(.Cxx, .when(platforms: [.iOS]))]),
        .testTarget(name: "NotebookHanlinIntegrationTests", dependencies: [
            "NotebookHanlinIntegration",
            .product(name: "HanlinAgentCore", package: "HanlinSDK"),
            .product(name: "HanlinHostContracts", package: "HanlinSDK"),
            .product(name: "HanlinPlatformContracts", package: "HanlinSDK"),
            .product(name: "HanlinExternalBridge", package: "HanlinSDK"),
            .product(name: "HanlinExternalBridgeUI", package: "HanlinSDK"),
        ], swiftSettings: [.interoperabilityMode(.Cxx, .when(platforms: [.iOS]))]),
    ],
    swiftLanguageModes: [.v6],
    cxxLanguageStandard: .gnucxx20
)
