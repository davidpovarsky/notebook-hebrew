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
                                  revision: "d37d6f28aac0ef2a0bf713f36d47a58ac4661dbf")
}
// The app pins the ORIGINAL shared repository. Explicit native validation
// checkouts keep their existing override and are never silently replaced.
let originalSDKRoot = ProcessInfo.processInfo.environment["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"]
    ?? URL(fileURLWithPath: #filePath).deletingLastPathComponent()
        .appendingPathComponent("../../Vendor/UnifiedDocuments").standardizedFileURL.path
guard originalSDKRoot.hasPrefix("/"),
      FileManager.default.fileExists(atPath: originalSDKRoot + "/Modules/PinkhaKit/Package.swift"),
      FileManager.default.fileExists(atPath: originalSDKRoot + "/Modules/PinkhaSharedTorah/Package.swift") else {
    fatalError("Initialize the pinned Vendor/UnifiedDocuments submodule or set NOTEBOOK_UNIFIED_DOCUMENTS_ROOT to the verified original checkout containing Modules/PinkhaKit and Modules/PinkhaSharedTorah.")
}

// The reader of the installed library and its search engine. The same choice as in PinkhaSharedTorah's manifest, whose
// revision this has to match: SwiftPM refuses two revisions of one package. Tools/Torah/prepare-corpus.py sets the root.
let corpus: Package.Dependency
if let root = ProcessInfo.processInfo.environment["OTZARIA_SHARED_CORPUS_ROOT"] {
    guard root.hasPrefix("/"), FileManager.default.fileExists(atPath: root + "/Package.swift") else {
        fatalError("OTZARIA_SHARED_CORPUS_ROOT must name the verified original Maktabah checkout.")
    }
    corpus = .package(name: "Maktabah", path: root)
} else {
    corpus = .package(url: "https://github.com/davidpovarsky/Maktabah.git",
                      revision: "a2a44d34d312fa2eb229a6b4e003ed88b068faad")
}

let package = Package(
    name: "NotebookTorahIntegration",
    defaultLocalization: "en",
    platforms: [.macOS("27.0"), .iOS("27.0")],
    products: [.library(name: "NotebookTorahIntegration", targets: ["NotebookTorahIntegration"])],
    dependencies: [
        .package(path: "../NotebookKit"),
        inspectorDependency,
        corpus,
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
            .product(name: "OtzariaSharedCorpus", package: "Maktabah"),
            .product(name: "OtzariaSharedZayit", package: "Maktabah"),
        ], resources: [.process("Resources/Localization")]),
        .testTarget(name: "NotebookTorahIntegrationTests", dependencies: [
            "NotebookTorahIntegration",
            .product(name: "NotebookKit", package: "NotebookKit"),
            .product(name: "PinkhaKit", package: "PinkhaKit"),
            .product(name: "PinkhaSharedTorah", package: "PinkhaSharedTorah"),
            .product(name: "TorahInspectorCore", package: "TorahInspectorKit"),
            .product(name: "TorahInspectorUI", package: "TorahInspectorKit"),
        ], linkerSettings: [.linkedLibrary("sqlite3")]),
    ]
)
