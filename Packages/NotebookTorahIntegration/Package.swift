// swift-tools-version: 6.0
import Foundation
import PackageDescription

// A native validation job can use the exact original checkout. Normal resolution
// uses the same immutable reviewed pin as the original provider package.
let inspectorDependency: Package.Dependency
if let inspectorRoot = ProcessInfo.processInfo.environment["TORAH_INSPECTOR_KIT_ROOT"] {
    guard inspectorRoot.hasPrefix("/"), FileManager.default.fileExists(atPath: inspectorRoot + "/Package.swift") else {
        fatalError("TORAH_INSPECTOR_KIT_ROOT must name the verified original package checkout.")
    }
    inspectorDependency = .package(name: "TorahInspectorKit", path: inspectorRoot)
} else {
    inspectorDependency = .package(url: "https://github.com/davidpovarsky/TorahInspectorKit.git",
                                  revision: "fc4b0aca347e6ad9f9172231b3f06d0fba184fea")
}
guard let originalSDKRoot = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"],
      originalSDKRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: originalSDKRoot + "/Modules/PinkhaKit/Package.swift"),
      FileManager.default.fileExists(atPath: originalSDKRoot + "/Modules/PinkhaSharedTorah/Package.swift") else {
    fatalError("Set NOTEBOOK_UNIFIED_DOCUMENTS_ROOT to the verified original anytype-swift checkout containing Modules/PinkhaKit and Modules/PinkhaSharedTorah.")
}

let package = Package(
    name: "NotebookTorahIntegration",
    defaultLocalization: "en",
    platforms: [.macOS("27.0"), .iOS("27.0")],
    products: [.library(name: "NotebookTorahIntegration", targets: ["NotebookTorahIntegration"])],
    dependencies: [
        .package(path: "../NotebookKit"),
        inspectorDependency,
        .package(name: "PinkhaKit", path: originalSDKRoot + "/Modules/PinkhaKit"),
        .package(name: "PinkhaSharedTorah", path: originalSDKRoot + "/Modules/PinkhaSharedTorah"),
    ],
    targets: [
        .target(name: "NotebookTorahIntegration", dependencies: [
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
            .product(name: "TorahInspectorUI", package: "TorahInspectorKit"),
            .product(name: "PinkhaKit", package: "PinkhaKit"),
            .product(name: "PinkhaSharedTorah", package: "PinkhaSharedTorah"),
        ], resources: [.process("Resources/Localization")]),
        .testTarget(name: "NotebookTorahIntegrationTests", dependencies: [
            "NotebookTorahIntegration",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
        ]),
    ]
)
