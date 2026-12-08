// swift-tools-version: 6.0
import Foundation
import PackageDescription

// The host/integrator supplies a verified checkout of the ORIGINAL shared modules.
// An explicit path prevents silently building a different engine or a copied SDK.
guard let sourceRoot = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"],
      sourceRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: sourceRoot + "/Modules/UnifiedDocumentsSDK/Package.swift") else {
    fatalError("Set NOTEBOOK_UNIFIED_DOCUMENTS_ROOT to the verified original anytype-swift checkout containing Modules/UnifiedDocumentsSDK.")
}

let package = Package(
    name: "NotebookUnifiedDocuments",
    platforms: [.macOS("27.0"), .iOS("27.0")],
    products: [.library(name: "NotebookUnifiedDocuments", targets: ["NotebookUnifiedDocuments"])],
    dependencies: [
        .package(path: "../NotebookKit"),
        .package(path: sourceRoot + "/Modules/UnifiedDocumentsSDK"),
        // Tests construct the ORIGINAL public native snapshot value types.
        .package(path: sourceRoot + "/Modules/PinkhaAnyEngine"),
        .package(path: sourceRoot + "/Modules/PinkhaAnyHost"),
    ],
    targets: [
        .target(name: "NotebookUnifiedDocuments", dependencies: [
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "UnifiedDocumentsSDK", package: "UnifiedDocumentsSDK"),
        ]),
        .testTarget(name: "NotebookUnifiedDocumentsTests", dependencies: [
            "NotebookUnifiedDocuments",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "UnifiedDocumentsSDK", package: "UnifiedDocumentsSDK"),
            .product(name: "PinkhaAnyEngine", package: "PinkhaAnyEngine"),
            .product(name: "PinkhaAnyHost", package: "PinkhaAnyHost"),
        ]),
    ]
)
