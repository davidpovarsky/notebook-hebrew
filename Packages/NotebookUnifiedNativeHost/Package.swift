// swift-tools-version: 6.2
import Foundation
import PackageDescription

// Keep the original native/Cxx graph out of the headless document adapter.
// This optional host uses the same verified original source root as that adapter.
let sourceRoot = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"]
    ?? URL(fileURLWithPath: #filePath).deletingLastPathComponent()
        .appendingPathComponent("../../Vendor/UnifiedDocuments").standardizedFileURL.path
guard sourceRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: sourceRoot + "/Modules/PinkhaAnyNative/Package.swift"),
      FileManager.default.fileExists(atPath: sourceRoot + "/Modules/UnifiedDocumentsSDK/Package.swift") else {
    fatalError("Initialize the pinned original UnifiedDocuments checkout or set NOTEBOOK_UNIFIED_DOCUMENTS_ROOT to its verified absolute path.")
}

let package = Package(
    name: "NotebookUnifiedNativeHost",
    defaultLocalization: "en",
    platforms: [.iOS("27.0")],
    products: [.library(name: "NotebookUnifiedNativeHost", targets: ["NotebookUnifiedNativeHost"])],
    dependencies: [
        .package(path: "../NotebookKit"),
        .package(path: "../NotebookUnifiedDocuments"),
        .package(path: sourceRoot + "/Modules/UnifiedDocumentsSDK"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyNative"),
        // Actual native hosted acceptance uses the same original public owners.
        .package(path: sourceRoot + "/Modules/PinkhaAnyEngine"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyHost"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyIntegration"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyRuntime"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyUI"),
    ],
    targets: [
        .target(name: "NotebookUnifiedNativeHost", dependencies: [
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "NotebookUnifiedDocuments", package: "NotebookUnifiedDocuments"),
            .product(name: "UnifiedDocumentsSDK", package: "UnifiedDocumentsSDK"),
            .product(name: "PinkhaAnyNative", package: "PinkhaAnyNative"),
            .product(name: "PinkhaAnyHost", package: "PinkhaAnyHost"),
            .product(name: "PinkhaAnyEngine", package: "PinkhaAnyEngine"),
        ], resources: [.process("Resources")],
           swiftSettings: [.interoperabilityMode(.Cxx)]),
        .testTarget(name: "NotebookUnifiedNativeHostTests", dependencies: [
            "NotebookUnifiedNativeHost",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "NotebookUnifiedDocuments", package: "NotebookUnifiedDocuments"),
            .product(name: "UnifiedDocumentsSDK", package: "UnifiedDocumentsSDK"),
            .product(name: "PinkhaAnyNative", package: "PinkhaAnyNative"),
            .product(name: "PinkhaAnyEngine", package: "PinkhaAnyEngine"),
            .product(name: "PinkhaAnyHost", package: "PinkhaAnyHost"),
            .product(name: "PinkhaAnyIntegration", package: "PinkhaAnyIntegration"),
            .product(name: "PinkhaAnyRuntime", package: "PinkhaAnyRuntime"),
            .product(name: "PinkhaAnyUI", package: "PinkhaAnyUI"),
        ], swiftSettings: [.interoperabilityMode(.Cxx)]),
    ],
    swiftLanguageModes: [.v6],
    cxxLanguageStandard: .gnucxx20
)
