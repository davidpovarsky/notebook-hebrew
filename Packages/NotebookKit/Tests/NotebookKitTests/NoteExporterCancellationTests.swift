#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

@MainActor
final class NoteExporterCancellationTests: XCTestCase {
    func testFirstPageCancellationDiscardsOutputAndRestartPublishesOnce() async throws {
        let files = FileManager.default
        let root = files.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        let output = root.appendingPathComponent("exports", isDirectory: true)
        try files.createDirectory(at: output, withIntermediateDirectories: true)
        defer { try? files.removeItem(at: root) }
        let attachment = root.appendingPathComponent("sample.png")
        let bytes = try XCTUnwrap(UIGraphicsImageRenderer(size: CGSize(width: 8, height: 8)).image {
            $0.fill(CGRect(x: 0, y: 0, width: 8, height: 8))
        }.pngData())
        try bytes.write(to: attachment)
        let source = "![sample](sample.png)\n\n" + (1...180).map { "Line \($0) \u{05D0}" }.joined(separator: "\n\n")
        let editor = EditorController()
        editor.load(text: source, folder: root, title: "Pages", meta: "")
        let interrupted = Task { @MainActor in
            var pages = [Int]()
            let result = await NoteExporter.pdfFile(for: editor, title: "Pages", in: output) { page in
                pages.append(page)
                if page == 1 { withUnsafeCurrentTask { $0?.cancel() } }
            }
            XCTAssertNil(result)
            XCTAssertEqual(pages, [1])
        }
        await interrupted.value
        XCTAssertTrue(try files.contentsOfDirectory(atPath: output.path).isEmpty)
        XCTAssertEqual(Data(editor.text.utf8), Data(source.utf8))
        XCTAssertEqual(try Data(contentsOf: attachment), bytes)

        // A fresh export starts from page one. No cursor survives cancellation.
        var pages = [Int]()
        let result = await NoteExporter.pdfFile(for: editor, title: "Pages", in: output) { pages.append($0) }
        let file = try XCTUnwrap(result)
        let pdf = try XCTUnwrap(CGPDFDocument(file as CFURL))
        XCTAssertGreaterThan(pdf.numberOfPages, 1)
        XCTAssertEqual(pages, Array(1...max(1, pdf.numberOfPages)))
        XCTAssertEqual(try files.contentsOfDirectory(atPath: output.path), [file.deletingLastPathComponent().lastPathComponent])
        XCTAssertEqual(try files.contentsOfDirectory(atPath: file.deletingLastPathComponent().path), ["Pages.pdf"])
        XCTAssertEqual(Data(editor.text.utf8), Data(source.utf8))
        XCTAssertEqual(try Data(contentsOf: attachment), bytes)
    }
}
#endif
