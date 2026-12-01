import CryptoKit
import Foundation
import XCTest
@testable import NotebookKit

final class ManagedNotebookAssetTests: XCTestCase {
    func testManagedAssetReferenceRequiresBoundRootAndVerifiedBytes() throws {
        let png = try XCTUnwrap(Data(base64Encoded: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jREMtAAAAAElFTkSuQmCC"))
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
