// swift-tools-version: 6.0
import PackageDescription

let package = Package(name: "NotesSyncKit", platforms: [.macOS(.v13), .iOS(.v16)], products: [.library(name: "NotesSyncKit", targets: ["NotesSyncKit"])], targets: [.target(name: "NotesSyncKit", swiftSettings: [.swiftLanguageMode(.v5)]), .testTarget(name: "NotesSyncKitTests", dependencies: ["NotesSyncKit"], resources: [.copy("Fixtures")], swiftSettings: [.swiftLanguageMode(.v5)])])
