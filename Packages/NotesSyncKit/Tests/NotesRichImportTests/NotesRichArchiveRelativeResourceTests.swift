import Foundation
import XCTest
@testable import NotesRichImport

final class NotesRichArchiveRelativeResourceTests: XCTestCase {
    private let firstImage = Data([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 1])
    private let secondImage = Data([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 2])

    private func archive(_ html: String, resources: [(String, Data)]) throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource": [
                "WebResourceURL": "file:///notes/note.html",
                "WebResourceMIMEType": "text/html",
                "WebResourceData": Data(html.utf8)
            ],
            "WebSubresources": resources.map { url, data in
                ["WebResourceURL": url, "WebResourceMIMEType": "image/png", "WebResourceData": data]
            }
        ], format: .binary, options: 0)
    }

    func testRelativePercentEncodedResourceKeepsItsPositionAndBytes() throws {
        let resources = [("file:///notes/Picture One.png", firstImage)]
        let original = try archive(
            #"<p>Before <img src="Picture%20One.png" alt="picture"> After</p>"#,
            resources: resources)
        let absolute = try archive(
            #"<p>Before <img src="file:///notes/Picture One.png" alt="picture"> After</p>"#,
            resources: resources)

        let result = try NotesRichArchive.convert(original)
        let control = try NotesRichArchive.convert(absolute)

        XCTAssertEqual(result.markdown, control.markdown)
        XCTAssertFalse(result.limitations.contains("missingEmbeddedResource"))
        XCTAssertEqual(result.resources.first { $0.mime == "image/png" }?.data, firstImage)
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
    }

    func testRelativeExactURLWinsOverDecodedAlias() throws {
        let original = try archive(
            #"<p>Before <img src="Picture%20One.png" alt="picture"> After</p>"#,
            resources: [
                ("file:///notes/Picture One.png", firstImage),
                ("file:///notes/Picture%20One.png", secondImage)
            ])

        let result = try NotesRichArchive.convert(original)
        let selected = try XCTUnwrap(result.resources.first {
            $0.mime == "image/png" && $0.data == secondImage
        })

        XCTAssertTrue(result.markdown.contains("Before ![picture](\(selected.path)) After"))
        XCTAssertFalse(result.limitations.contains("missingEmbeddedResource"))
        XCTAssertEqual(result.resources.filter { $0.mime == "image/png" }.count, 2)
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
    }

    func testAmbiguousRelativeDecodedAliasesAreRetainedWithoutGuessing() throws {
        let original = try archive(
            #"<p>Before <img src="Picture One.png" alt="picture"> After</p>"#,
            resources: [
                ("file:///notes/P%69cture%20One.png", firstImage),
                ("file:///notes/Picture%20%4Fne.png", secondImage)
            ])

        let result = try NotesRichArchive.convert(original)

        XCTAssertTrue(result.limitations.contains("missingEmbeddedResource"))
        XCTAssertFalse(result.markdown.contains("Before ![picture]("))
        XCTAssertEqual(result.resources.filter { $0.mime == "image/png" }.count, 2)
        XCTAssertTrue(result.resources.contains { $0.data == firstImage })
        XCTAssertTrue(result.resources.contains { $0.data == secondImage })
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
    }

    func testRelativeResourceDoesNotUseAnotherDirectorysMatchingBasename() throws {
        let original = try archive(
            #"<p>Before <img src="Picture%20One.png" alt="picture"> After</p>"#,
            resources: [("file:///another-note/Picture One.png", firstImage)])

        let result = try NotesRichArchive.convert(original)

        XCTAssertTrue(result.limitations.contains("missingEmbeddedResource"))
        XCTAssertFalse(result.markdown.contains("Before ![picture]("))
        XCTAssertEqual(result.resources.first { $0.mime == "image/png" }?.data, firstImage)
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
    }
}
