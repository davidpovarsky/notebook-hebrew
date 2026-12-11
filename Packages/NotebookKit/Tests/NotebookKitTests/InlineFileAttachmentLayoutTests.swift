#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Imported PDFs can share a paragraph. Their labels need native text layout without changing the source or file actions.
@MainActor
final class InlineFileAttachmentLayoutTests: XCTestCase {
    private let importedReference = "![fixture.pdf](.assets/apple-notes/6c8295e2c6b3d9b7-0001-fixture.pdf)"

    func testFourAdjacentImportedPDFLabelsHaveSeparateNativeLayout() throws {
        let prefix = "Before\n"
        let text = prefix + String(repeating: importedReference, count: 4) + "\nAfter"
        for dark in [false, true] {
            let h = EditorHarness(text, dark: dark)
            h.caret(0)
            let ranges = (0..<4).map {
                NSRange(location: (prefix as NSString).length + $0 * (importedReference as NSString).length + 2,
                        length: ("fixture.pdf" as NSString).length)
            }
            try assertReadableSeparateLabels(ranges, expected: Array(repeating: "fixture.pdf", count: 4), in: h)
            XCTAssertEqual(h.text, text)
            let expected = h.folder.appendingPathComponent(".assets/apple-notes/6c8295e2c6b3d9b7-0001-fixture.pdf").standardizedFileURL
            for label in ranges {
                XCTAssertEqual(h.editor.hitTest(h.point(of: label.location + 1)), .link(.file(expected)))
            }
            h.snapshot(dark ? "inline-pdf-four-dark" : "inline-pdf-four-light")
        }
    }

    func testHebrewFileLabelsWrapWithoutOverprintingAtNarrowWidth() throws {
        let names = ["מסמך ראשון.pdf", "מסמך שני.pdf", "מסמך שלישי.pdf", "מסמך רביעי.pdf"]
        let references = names.enumerated().map { "![\($0.element)](.assets/file\($0.offset).pdf)" }
        let prefix = "שלום "
        let text = "Before\n" + prefix + references.joined() + "\nAfter"
        let h = EditorHarness(text, width: 460, dark: true)
        h.caret(0)
        var offset = (("Before\n" + prefix) as NSString).length
        var ranges: [NSRange] = []
        for (name, reference) in zip(names, references) {
            ranges.append(NSRange(location: offset + 2, length: (name as NSString).length))
            offset += (reference as NSString).length
        }
        let rectangles = try assertReadableSeparateLabels(ranges, expected: names, in: h)
        let nativeRows = Set(rectangles.flatMap { $0 }.map { Int($0.minY.rounded()) })
        XCTAssertGreaterThan(nativeRows.count, 1, "The narrow Hebrew fixture must actually wrap")
        XCTAssertEqual(h.text, text)
        h.snapshot("inline-pdf-hebrew-narrow-dark")
    }

    func testFileCopyEmptyAltReadingAndOriginalImagesRemainAvailable() throws {
        let file = "![fixture.pdf](.assets/fixture.pdf)"
        let empty = "![](.assets/empty.pdf)"
        let image = "![Torii](.assets/torii.png)"
        let block = "![standalone.pdf](.assets/standalone.pdf)"
        let text = "Before\n\(file) \(empty) \(image)\n\n\(block)\nAfter"
        let h = EditorHarness(text)
        h.caret(0)
        let range = h.range(of: file)
        let expected = h.folder.appendingPathComponent(".assets/fixture.pdf").standardizedFileURL
        let clipping = h.editor.clipping(of: range)
        XCTAssertEqual(clipping.markdown, file)
        XCTAssertEqual(clipping.file, expected)
        let item = h.editor.pasteboardItem(for: clipping)
        XCTAssertEqual(item.string(forType: .fileURL), expected.absoluteString)
        XCTAssertEqual(item.string(forType: .string), file)
        XCTAssertNotNil(item.data(forType: EditorController.fragmentType))

        let emptyURL = h.folder.appendingPathComponent(".assets/empty.pdf").standardizedFileURL
        let reading = h.editor.readingItems()
        let emptyItem = try XCTUnwrap(reading.first { $0.hit == .link(.file(emptyURL)) })
        XCTAssertEqual(emptyItem.kind, .file)
        XCTAssertEqual(emptyItem.label, "empty")

        XCTAssertEqual(h.editor.clipping(of: h.range(of: image)).file,
                       h.folder.appendingPathComponent(".assets/torii.png").standardizedFileURL)
        XCTAssertTrue(reading.contains { $0.kind == .picture && $0.label == "Torii" })
        let blockRect = try XCTUnwrap(h.editor.layoutManager.blockObjectRect(at: h.range(of: block).location,
                                                                           origin: h.textView.textContainerOrigin))
        XCTAssertGreaterThan(blockRect.height, 50, "A PDF on its own line keeps the original file card")
        XCTAssertEqual(h.text, text)
    }

    func testInlineFileLinkRefreshesForFolderAndPreviewPermissions() {
        let text = "Before\n" + importedReference + " after"
        let h = EditorHarness(text)
        let index = h.editor.document.lineIndex(containing: h.range(of: importedReference).location)
        let line = h.editor.document.lines[index]
        var environment = StyleEnvironment(folder: h.folder)
        XCTAssertFalse(MarkdownStyler.linksChanged(in: h.editor.storage, line: line, env: environment, changed: []))
        environment.folder = h.folder.appendingPathComponent("moved")
        XCTAssertTrue(MarkdownStyler.linksChanged(in: h.editor.storage, line: line, env: environment, changed: []))
        environment.folder = h.folder
        environment.restrictPreviewAssets = true
        XCTAssertTrue(MarkdownStyler.linksChanged(in: h.editor.storage, line: line, env: environment, changed: []))
        MarkdownStyler.style(h.editor.storage, document: h.editor.document, lines: [index], environment: environment)
        XCTAssertNil(h.editor.storage.attribute(.notebookLink, at: h.range(of: importedReference).location, effectiveRange: nil),
                     "The original preview policy must continue to reject the PDF file target")
        XCTAssertEqual(h.text, text)
    }

    @discardableResult
    private func assertReadableSeparateLabels(_ ranges: [NSRange], expected: [String], in h: EditorHarness,
                                              file: StaticString = #filePath, line: UInt = #line) throws -> [[NSRect]] {
        let layout = h.editor.layoutManager
        var groups: [[NSRect]] = []
        for (range, text) in zip(ranges, expected) {
            XCTAssertEqual(h.visibleText(in: range), text, file: file, line: line)
            let glyphs = layout.glyphRange(forCharacterRange: range, actualCharacterRange: nil)
            var rects: [NSRect] = []
            layout.enumerateEnclosingRects(forGlyphRange: glyphs,
                                           withinSelectedGlyphRange: NSRange(location: NSNotFound, length: 0),
                                           in: h.editor.container) { rect, _ in
                if rect.width > 0 && rect.height > 0 { rects.append(rect) }
            }
            XCTAssertFalse(rects.isEmpty, "Every filename has real laid-out text", file: file, line: line)
            groups.append(rects)
        }
        for first in groups.indices {
            for second in groups.indices where second > first {
                for left in groups[first] {
                    for right in groups[second] {
                        let overlap = left.intersection(right)
                        XCTAssertTrue(overlap.isNull || overlap.width <= 0.5 || overlap.height <= 0.5,
                                      "Distinct attachment labels overprint: \(left), \(right)", file: file, line: line)
                    }
                }
            }
        }
        return groups
    }
}
#endif
