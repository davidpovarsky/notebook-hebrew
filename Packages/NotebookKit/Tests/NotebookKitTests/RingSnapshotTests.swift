import XCTest
import SwiftUI
import UIKit
@testable import NotebookKit

@MainActor final class RingSnapshotTests: XCTestCase {
    private struct Sheet: View {
        var body: some View {
            List {
                ForEach([-1, 0, 0.1, 0.35, 0.7, 1.0], id: \.self) { value in
                    HStack {
                        Label("מסמך \(value < 0 ? "ממתין" : "\(Int(value * 100))").pdf", systemImage: "doc.richtext")
                        Spacer()
                        DownloadProgressRing(fraction: value < 0 ? nil : value)
                    }
                }
                HStack { Label("בענן.pdf", systemImage: "doc.richtext"); Spacer(); Image(systemName: "icloud.and.arrow.down").foregroundStyle(.tint) }
            }
        }
    }

    func testRender() async throws {
        let out = URL(fileURLWithPath: ProcessInfo.processInfo.environment["RING_OUT"] ?? NSTemporaryDirectory())
        for (name, style, direction) in [("light-rtl", UIUserInterfaceStyle.light, LayoutDirection.rightToLeft), ("dark-ltr", .dark, .leftToRight)] {
            let host = UIHostingController(rootView: Sheet().environment(\.layoutDirection, direction))
            let window = UIWindow(frame: CGRect(x: 0, y: 0, width: 390, height: 460))
            window.overrideUserInterfaceStyle = style
            window.rootViewController = host
            window.makeKeyAndVisible()
            try await Task.sleep(for: .seconds(2))
            let image = UIGraphicsImageRenderer(bounds: window.bounds, format: { let f = UIGraphicsImageRendererFormat(); f.scale = 3; return f }())
                .image { _ in window.drawHierarchy(in: window.bounds, afterScreenUpdates: true) }
            try XCTUnwrap(image.pngData()).write(to: out.appendingPathComponent("\(name).png"))
            let attachment = XCTAttachment(image: image); attachment.name = name; attachment.lifetime = .keepAlways; add(attachment)
        }
    }

    /// A local file that iCloud refuses must end quietly, and stop() on it must do nothing.
    func testDownloadOfALocalFileSettles() async throws {
        let file = FileManager.default.temporaryDirectory.appendingPathComponent("a.txt")
        try Data("x".utf8).write(to: file)
        let downloads = ICloudDownloads()
        downloads.observe(file); downloads.download(file)
        try await Task.sleep(for: .seconds(3))
        XCTAssertEqual(downloads.status(for: file), .local)
        downloads.stop(file)
        try await Task.sleep(for: .seconds(1))
        XCTAssertEqual(try Data(contentsOf: file), Data("x".utf8))
    }
}
