#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// The real transaction used by an original NSSavePanel completion, with AppKit rendering and file output.
/// These tests await that transaction; they do not programmatically invoke NSSavePanel.ok(_:).
@MainActor
final class NoteExporterSaveRequestTests: XCTestCase {
    private enum Retirement: String, CaseIterable {
        case sameByteLoad, anotherDocument, delegate, folder
    }

    func testCurrentSaveRequestWritesOriginalPDFAndPNG() async throws {
        let h = EditorHarness("Original saved document\n\nA link to [[Budget]].")
        defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
        h.caret(8)
        let text = h.text
        let selection = h.selection
        let load = h.editor.loadCount
        var sourceWrites = 0
        h.onTextChange = { _ in sourceWrites += 1 }

        for (format, suffix) in [(NoteExporter.Format.pdf, "pdf"), (.png, "png")] {
            let file = h.folder.appendingPathComponent("original-request.\(suffix)")
            let request = NoteExporter.SaveRequest(editor: h.editor, title: "Original chosen title", format: format)
            let written = try await request.write(to: file)
            XCTAssertTrue(written, "the original completion writes a current request: \(suffix)")
            let data = try Data(contentsOf: file)
            if format == .pdf {
                XCTAssertEqual(String(data: data.prefix(5), encoding: .ascii), "%PDF-")
                let provider = try XCTUnwrap(CGDataProvider(data: data as CFData))
                let document = try XCTUnwrap(CGPDFDocument(provider))
                XCTAssertGreaterThan(document.numberOfPages, 0)
            } else {
                XCTAssertEqual(Array(data.prefix(8)), [137, 80, 78, 71, 13, 10, 26, 10])
                let image = try XCTUnwrap(NSBitmapImageRep(data: data))
                XCTAssertGreaterThan(image.pixelsWide, 0)
                XCTAssertGreaterThan(image.pixelsHigh, 200)
            }
            print("SAVE_REQUEST current format=\(suffix) bytes=\(data.count)")
        }

        // A source that originally had no resolver is still a legitimate unresolved export.
        h.editor.delegate = nil
        let unresolved = NoteExporter.SaveRequest(editor: h.editor, title: "Unresolved", format: .png)
        let file = h.folder.appendingPathComponent("unresolved.png")
        let written = try await unresolved.write(to: file)
        XCTAssertTrue(written)
        let image = try XCTUnwrap(NSBitmapImageRep(data: Data(contentsOf: file)))
        XCTAssertGreaterThan(image.pixelsHigh, 200)
        XCTAssertEqual(h.text, text)
        XCTAssertEqual(h.selection, selection)
        XCTAssertEqual(h.editor.loadCount, load)
        XCTAssertEqual(sourceWrites, 0, "export copies do not edit the original source")
    }

    func testRetiredSaveRequestCannotUseItsChosenFilename() async throws {
        for retirement in Retirement.allCases {
            for (format, suffix) in [(NoteExporter.Format.pdf, "pdf"), (.png, "png")] {
                let h = EditorHarness("Original document\n\n[[Budget]]")
                defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
                let load = h.editor.loadCount
                let request = NoteExporter.SaveRequest(editor: h.editor, title: "Original filename", format: format)
                let file = h.folder.appendingPathComponent("chosen.\(suffix)")
                let sentinel = Data("An existing destination must not be replaced.".utf8)
                if format == .pdf { try sentinel.write(to: file) }

                switch retirement {
                case .sameByteLoad:
                    h.editor.load(text: h.text, folder: h.folder, title: h.editor.titleText, meta: "")
                    XCTAssertEqual(h.editor.loadCount, load + 1)
                case .anotherDocument:
                    h.editor.load(text: "Another document", folder: h.folder, title: "Another title", meta: "")
                    XCTAssertEqual(h.editor.loadCount, load + 1)
                case .delegate:
                    h.editor.delegate = nil
                    XCTAssertEqual(h.editor.loadCount, load)
                case .folder:
                    // Changing the origin uses the public load transaction, just like a host opening another folder.
                    h.editor.load(text: h.text,
                                  folder: h.folder.appendingPathComponent("another-origin", isDirectory: true),
                                  title: h.editor.titleText, meta: "")
                    XCTAssertEqual(h.editor.loadCount, load + 1)
                }
                let retiredText = h.text
                let written = try await request.write(to: file)
                XCTAssertFalse(written, "\(retirement.rawValue) / \(suffix)")
                if format == .pdf {
                    XCTAssertEqual(try Data(contentsOf: file), sentinel, "no replacement after retirement")
                } else {
                    XCTAssertFalse(FileManager.default.fileExists(atPath: file.path), "no partial output after retirement")
                }
                XCTAssertEqual(h.text, retiredText)

                if retirement == .delegate || retirement == .folder {
                    h.editor.delegate = h
                    if retirement == .folder {
                        h.editor.load(text: h.text, folder: h.folder, title: h.editor.titleText, meta: "")
                    }
                    let revived = try await request.write(to: file)
                    XCTAssertFalse(revived, "an already refused request cannot revive")
                    if format == .pdf { XCTAssertEqual(try Data(contentsOf: file), sentinel) }
                    else { XCTAssertFalse(FileManager.default.fileExists(atPath: file.path)) }
                }
                print("SAVE_REQUEST refused retirement=\(retirement.rawValue) format=\(suffix) load=\(h.editor.loadCount)")
            }
        }
    }

    func testSaveRequestRefusesReentrantOriginalResolverLoad() async throws {
        for (format, suffix) in [(NoteExporter.Format.pdf, "pdf"), (.png, "png")] {
            let h = EditorHarness("Original document with [[Budget]]")
            defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
            let resolver = ReentrantResolver(url: h.folder.appendingPathComponent("Budget.md"))
            h.editor.delegate = resolver
            let text = h.text
            let title = h.editor.titleText
            let load = h.editor.loadCount
            var retirements = 0
            resolver.onResolve = { original in
                XCTAssertTrue(original === h.editor, "the original delegate receives the source editor")
                retirements += 1
                original.load(text: text, folder: h.folder, title: title, meta: "")
            }
            let request = NoteExporter.SaveRequest(editor: h.editor, title: "Chosen before rendering", format: format)
            let file = h.folder.appendingPathComponent("reentrant.\(suffix)")
            let sentinel = Data("Original destination remains intact.".utf8)
            try sentinel.write(to: file)
            let written = try await request.write(to: file)
            XCTAssertGreaterThan(resolver.calls, 0, "the real original renderer called the host resolver")
            XCTAssertEqual(retirements, 1)
            XCTAssertEqual(h.editor.loadCount, load + 1)
            XCTAssertFalse(written)
            XCTAssertEqual(try Data(contentsOf: file), sentinel)
            XCTAssertEqual(h.text, text)
            print("SAVE_REQUEST reentrant format=\(suffix) callbacks=\(resolver.calls) retirements=\(retirements)")
        }
    }

    @MainActor
    private final class ReentrantResolver: EditorControllerDelegate {
        let url: URL
        var onResolve: ((EditorController) -> Void)?
        private(set) var calls = 0

        init(url: URL) { self.url = url }
        func editorTextDidChange(_ editor: EditorController) {}
        func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
        func editor(_ editor: EditorController, quickLook url: URL) {}
        func editor(_ editor: EditorController, commitTitle title: String) {}
        func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
        func editor(_ editor: EditorController, resolve target: String) -> URL? {
            calls += 1
            let callback = onResolve
            onResolve = nil
            callback?(editor)
            return url
        }
        func editorNoteName(_ editor: EditorController) -> String { "Original" }
    }
}
#endif
