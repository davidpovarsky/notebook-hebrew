// swift-tools-version: 6.2
import Foundation
import PackageDescription

// Use the application’s pinned original SDK unless the host supplies an override.
let vendoredHanlin = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    .appendingPathComponent("../../Vendor/Hanlin").standardizedFileURL.path
let environment = ProcessInfo.processInfo.environment
let hanlinRoot = environment["NOTEBOOK_HANLIN_SDK_ROOT"]
    ?? environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"].map { $0 + "/Dependencies/Hanlin" }
    ?? vendoredHanlin
guard hanlinRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: hanlinRoot + "/Package.swift") else {
    fatalError("Initialize the pinned Vendor/Hanlin submodule or set NOTEBOOK_HANLIN_SDK_ROOT to the verified original HanlinSDK checkout.")
}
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
