// swift-tools-version: 6.2
import Foundation
import PackageDescription

// This integration product is inert unless the explicit experiment profile is
// selected. A pinned Pinkha product checkout supplies the single native owner.
let experiment = ProcessInfo.processInfo.environment["NOTEBOOK_MANAGED_EXPERIMENT"] == "1"
var dependencies: [Package.Dependency] = [.package(path: "../NotebookKit")]
var targets: [Target.Dependency] = [.product(name: "NotebookKit", package: "NotebookKit")]
if experiment {
    guard ProcessInfo.processInfo.environment["PINKHA_ANY_NATIVE_ARTIFACT"] == "verified-unified-managed-v1" else {
        fatalError("Notebook managed integration requires the qualified single-runtime verified-unified-managed-v1 profile.")
    }
    guard let root = ProcessInfo.processInfo.environment["NOTEBOOK_MANAGED_PINKHA_ROOT"],
          root.hasPrefix("/"),
          FileManager.default.fileExists(atPath: root + "/Modules/PinkhaEngineHost/Package.swift") else {
        fatalError("NOTEBOOK_MANAGED_PINKHA_ROOT must identify the verified Pinkha product checkout.")
    }
    dependencies.append(.package(path: root + "/Modules/PinkhaEngineHost"))
    targets.append(.product(name: "PinkhaEngineHost", package: "PinkhaEngineHost"))
}

let package = Package(
    name: "NotebookManagedWorkspace",
    platforms: [.iOS("27.0"), .macOS("27.0")],
    products: [.library(name: "NotebookManagedWorkspace", targets: ["NotebookManagedWorkspace"])],
    dependencies: dependencies,
    targets: [
        .target(name: "NotebookManagedWorkspace", dependencies: targets,
                swiftSettings: experiment ? [.define("NOTEBOOK_MANAGED_EXPERIMENT")] : [])
    ]
)
