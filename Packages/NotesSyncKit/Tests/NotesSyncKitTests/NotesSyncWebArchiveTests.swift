import XCTest
import Foundation
@testable import NotesSyncKit

final class NotesSyncWebArchiveTests: XCTestCase {
    private let pdf = Data("%PDF-1.7\nsynthetic parser fixture\n%%EOF\n".utf8)

    private func resource(_ url: String = "file:///fixture.pdf", mime: String = "application/pdf",
                          data: Data? = nil) -> [String: Any] {
        ["WebResourceURL": url, "WebResourceMIMEType": mime, "WebResourceData": data ?? pdf]
    }

    private func archive(_ resources: [[String: Any]], format: PropertyListSerialization.PropertyListFormat = .binary,
                         frames: Any? = nil) throws -> Data {
        var root: [String: Any] = [
            "WebMainResource": ["WebResourceMIMEType": "text/html", "WebResourceData": Data("<p>QA</p>".utf8)],
            "WebSubresources": resources
        ]
        if let frames { root["WebSubframeArchives"] = frames }
        return try PropertyListSerialization.data(fromPropertyList: root, format: format, options: 0)
    }

    func testExactCapturedAppleNotesPDFResourceIsByteIdentical() throws {
        let url = try XCTUnwrap(Bundle.module.url(forResource: "Captured-Exact-PDF-Note",
            withExtension: "webarchive", subdirectory: "Fixtures"))
        let data = try Data(contentsOf: url)
        XCTAssertEqual(data.count, 6517)
        XCTAssertEqual(NotesSyncEngine.hash(data), "d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58")
        let resources = try NotesSyncWebArchive.pdfs(in: data)
        XCTAssertEqual(resources.count, 1)
        let actual = try XCTUnwrap(resources.first)
        XCTAssertEqual(actual.sourceURL, "file:///Notebook-PDF-WebArchive-QA-20261201.pdf")
        XCTAssertEqual(actual.filename, "Notebook-PDF-WebArchive-QA-20261201.pdf")
        XCTAssertEqual(actual.data.count, 4502)
        XCTAssertEqual(NotesSyncEngine.hash(actual.data), "c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f")
    }

    func testBinaryAndXMLPreservePDFAndDecodeOnlyItsResourceName() throws {
        for format in [PropertyListSerialization.PropertyListFormat.binary, .xml] {
            let source = "file:///folder/Report%20%5BQA%5D.pdf"
            let values = try NotesSyncWebArchive.pdfs(in: archive([resource(source)], format: format))
            XCTAssertEqual(values.first?.sourceURL, source)
            XCTAssertEqual(values.first?.resourcePath, "/folder/Report [QA].pdf")
            XCTAssertEqual(values.first?.filename, "Report [QA].pdf")
            XCTAssertEqual(values.first?.data, pdf)
        }
    }

    func testNonPDFImagesRemainWithTheExistingShortcutImageBridge() throws {
        let values = try NotesSyncWebArchive.pdfs(in: archive([
            resource("file:///image.png", mime: "image/png", data: Data([0x89, 0x50, 0x4e, 0x47])),
            resource("file:///style.css", mime: "text/css", data: Data("p { color: black }".utf8))
        ]))
        XCTAssertTrue(values.isEmpty)
    }

    func testMIMEAndPDFSignatureMustAgree() throws {
        for value in [
            resource(data: Data("not a PDF".utf8)),
            resource(mime: "image/png"),
            resource("file:///renamed.bin", mime: "application/octet-stream"),
            ["WebResourceURL": "file:///missing.pdf", "WebResourceMIMEType": "application/pdf"]
        ] {
            XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([value]))) {
                XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .invalidPDF)
            }
        }
    }

    func testResourceURLsCannotSelectNetworkOrTraversalTargets() throws {
        for source in [
            "https://example.invalid/document.pdf", "file://remote/document.pdf",
            "file:///../document.pdf", "file:///folder/%2e%2e/document.pdf",
            "file:///folder%2fdocument.pdf", "file:///folder%5cdocument.pdf",
            "file:///folder/%252e%252e/document.pdf", "file:///bad%00.pdf",
            "file:///document.pdf?download=1", "file:///document.pdf#fragment",
            "file:///folder//document.pdf", "file:///folder/", "file:///bad%zz.pdf"
        ] {
            XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([resource(source)])), source) {
                XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .unsafeResourceURL)
            }
        }
    }

    func testDuplicateDecodedResourceIdentityIsRejected() throws {
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([
            resource("file:///a.pdf"), resource("file:///%61.pdf")
        ]))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .duplicateResource)
        }
    }

    func testResourceOrderingIsStableAndSameFilenameInDifferentPathsIsRetained() throws {
        let resources = [resource("file:///second/same.pdf"), resource("file:///first/same.pdf")]
        let first = try NotesSyncWebArchive.pdfs(in: archive(resources))
        let second = try NotesSyncWebArchive.pdfs(in: archive(Array(resources.reversed())))
        XCTAssertEqual(first.map(\.resourcePath), ["/first/same.pdf", "/second/same.pdf"])
        XCTAssertEqual(first.map(\.resourcePath), second.map(\.resourcePath))
        XCTAssertEqual(first.map(\.data), second.map(\.data))
    }

    func testMalformedArchivesAndNestedFramesFailExplicitly() throws {
        for data in [Data(), Data("not a plist".utf8),
                     try PropertyListSerialization.data(fromPropertyList: ["WebSubresources": []],
                                                        format: .binary, options: 0)] {
            XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: data)) {
                XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .invalidArchive)
            }
        }
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([resource()], frames: [["WebMainResource": [:]]]))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .unsupportedSubframes)
        }
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([resource()], frames: "wrong shape"))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .invalidArchive)
        }
    }

    func testArchivePDFAndResourceCountBoundsAreEnforced() throws {
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in:
            Data(repeating: 0, count: NotesSyncWebArchive.maximumArchiveBytes + 1))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .archiveTooLarge)
        }
        let oversized = Data("%PDF-".utf8) + Data(repeating: 0, count: NotesSyncWebArchive.maximumPDFBytes)
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive([resource(data: oversized)]))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .invalidPDF)
        }
        let images = Array(repeating: resource("file:///image.png", mime: "image/png", data: Data()),
                           count: NotesSyncWebArchive.maximumResources + 1)
        XCTAssertThrowsError(try NotesSyncWebArchive.pdfs(in: archive(images))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .tooManyResources)
        }
    }
}
