import CryptoKit
import Foundation
import ImageIO
import XCTest
@testable import NotebookKit

final class ManagedNotebookAssetTests: XCTestCase {
    func testManagedAssetReferenceRequiresBoundRootAndVerifiedBytes() throws {
        let png = try XCTUnwrap(Data(base64Encoded: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgKD/zHwAEAQJDQpWkbwAAAABJRU5ErkJggg=="))
        let image = try XCTUnwrap(CGImageSourceCreateWithData(png as CFData, nil))
        let decoded = try XCTUnwrap(CGImageSourceCreateImageAtIndex(image, 0, nil))
        XCTAssertEqual(decoded.width, 1)
        XCTAssertEqual(decoded.height, 1)
        let digest = SHA256.hash(data: png).map { String(format: "%02x", $0) }.joined()
        let asset = ManagedNotebookAssetReference(fileID: String(repeating: "a", count: 64),
            objectID: "root", name: "תמונה.png", mime: "image/png", size: Int64(png.count), sha256: digest)
        XCTAssertNoThrow(try asset.validate(bytes: png, objectID: "root"))
        XCTAssertThrowsError(try asset.validate(bytes: png, objectID: "another-root"))
        XCTAssertThrowsError(try asset.validate(bytes: Data(repeating: 0, count: png.count), objectID: "root"))
        XCTAssertThrowsError(try asset.validate(bytes: png.dropLast(), objectID: "root"))
        XCTAssertThrowsError(try ManagedNotebookAssetPage(assets: [asset, asset], nextCursor: nil)
            .validate(objectID: "root", after: nil))
        XCTAssertThrowsError(try ManagedNotebookAssetPage(assets: [asset], nextCursor: asset.fileID)
            .validate(objectID: "root", after: nil))
        XCTAssertNoThrow(try ManagedNotebookAssetPage(assets: [asset], nextCursor: nil)
            .validate(objectID: "root", after: nil))
    }
}
