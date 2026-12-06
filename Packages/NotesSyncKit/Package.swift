// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "NotesSyncKit",
    platforms: [.macOS(.v13), .iOS(.v16)],
    products: [
        .library(name: "NotesSyncKit", targets: ["NotesSyncKit"]),
        .library(name: "NotesRichImport", targets: ["NotesRichImport"])
    ],
    dependencies: [.package(url: "https://github.com/scinfu/SwiftSoup.git", exact: "2.14.4")],
    targets: [
        .target(name: "NotesSyncKit", swiftSettings: [.swiftLanguageMode(.v5)]),
        .target(name: "NotesRichImport", dependencies: [.product(name: "SwiftSoup", package: "SwiftSoup")], swiftSettings: [.swiftLanguageMode(.v5)]),
        .testTarget(name: "NotesSyncKitTests", dependencies: ["NotesSyncKit"], resources: [.copy("Fixtures")], swiftSettings: [.swiftLanguageMode(.v5)]),
        .testTarget(name: "NotesRichImportTests", dependencies: ["NotesRichImport"], swiftSettings: [.swiftLanguageMode(.v5)])
    ]
)
