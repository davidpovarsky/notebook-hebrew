// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "NotebookMiniAppsUnicodeGate", platforms: [.macOS("27.0")],
    dependencies: [.package(path: "/Users/m1/builds/notebook-hanlin-miniapps-e853541-20261201/hanlin-source/Packages/HanlinMiniAppsBridge")],
    targets: [
        .target(name: "NotebookHanlinMiniApps", dependencies: [.product(name: "HanlinMiniAppsBridge", package: "HanlinMiniAppsBridge")]),
        .testTarget(name: "NotebookHanlinMiniAppsTests", dependencies: ["NotebookHanlinMiniApps", .product(name: "HanlinMiniAppsBridge", package: "HanlinMiniAppsBridge")])
    ])
