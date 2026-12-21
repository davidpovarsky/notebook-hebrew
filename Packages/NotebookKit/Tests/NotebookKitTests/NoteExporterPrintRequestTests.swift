#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

/// Real NSPrintOperation completion with private PDF output. The user-facing print panel is not automated.
@MainActor
final class NoteExporterPrintRequestTests: XCTestCase {
    private enum Retirement: String, CaseIterable {
        case sameByteLoad, anotherDocument, delegate, folder
    }

    func testPrintRequestRefusesRetiredAndReentrantOriginalSources() async throws {
        for retirement in Retirement.allCases {
            let h = EditorHarness("Original queued print\n\n[[Budget]]")
            defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
            let request = NoteExporter.PrintRequest(editor: h.editor, title: "Original queued title")
            let load = h.editor.loadCount
            switch retirement {
            case .sameByteLoad:
                h.editor.load(text: h.text, folder: h.folder, title: h.editor.titleText, meta: "")
                XCTAssertEqual(h.editor.loadCount, load + 1)
            case .anotherDocument:
                h.editor.load(text: "A later document", folder: h.folder, title: "Later title", meta: "")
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
            // This is the same request that public print captures before its Task can run.
            let prepared = await request.prepare()
            XCTAssertNil(prepared, retirement.rawValue)
            if retirement == .delegate || retirement == .folder {
                h.editor.delegate = h
                if retirement == .folder {
                    h.editor.load(text: h.text, folder: h.folder, title: h.editor.titleText, meta: "")
                }
                let revived = await request.prepare()
                XCTAssertNil(revived, "a refused print request cannot revive")
            }
            print("PRINT_REQUEST refused retirement=\(retirement.rawValue) load=\(h.editor.loadCount)")
        }

        let h = EditorHarness("Original with [[Budget]]")
        defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
        let resolver = ReentrantResolver(url: h.folder.appendingPathComponent("Budget.md"))
        h.editor.delegate = resolver
        let text = h.text
        let title = h.editor.titleText
        let load = h.editor.loadCount
        var retirements = 0
        resolver.onResolve = { original in
            XCTAssertTrue(original === h.editor)
            retirements += 1
            original.load(text: text, folder: h.folder, title: title, meta: "")
        }
        let request = NoteExporter.PrintRequest(editor: h.editor, title: "Before rendering")
        let prepared = await request.prepare()
        XCTAssertGreaterThan(resolver.calls, 0, "the original renderer must call the real source delegate")
        XCTAssertEqual(retirements, 1)
        XCTAssertEqual(h.editor.loadCount, load + 1)
        XCTAssertNil(prepared, "retirement during original layout must not publish a print operation")
        XCTAssertEqual(h.text, text)
        print("PRINT_REQUEST reentrant callbacks=\(resolver.calls) retirements=\(retirements)")
    }

    func testPrintSynchronousCompletionReleasesItsOriginalCopy() async throws {
        let h = EditorHarness("Original synchronous print\n\nעברית and English.")
        defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
        h.caret(8)
        let text = h.text
        let selection = h.selection
        let load = h.editor.loadCount
        var sourceWrites = 0
        h.onTextChange = { _ in sourceWrites += 1 }
        let request = NoteExporter.PrintRequest(editor: h.editor, title: "Original print title")
        let prepared = await request.prepare()
        let session = try XCTUnwrap(prepared)
        XCTAssertEqual(session.operation.jobTitle, "Original print title")
        XCTAssertEqual(session.copy?.editor.text, text)
        weak var copy: NoteExporter.Copy? = session.copy
        XCTAssertNotNil(copy)
        let file = h.folder.appendingPathComponent("synchronous.pdf")
        configurePrivatePDF(session.operation, at: file)

        XCTAssertTrue(session.run(from: nil), "enter the original blocking NSPrintOperation.run()")
        XCTAssertTrue(session.finished)
        XCTAssertEqual(session.nativeSuccess, true)
        XCTAssertNil(copy, "the completed operation must not retain the copy for600 seconds")
        XCTAssertNil(session.copy)
        XCTAssertFalse(session.run(from: nil), "one request must not print twice")
        let bytes = try verifyPDF(file)
        XCTAssertEqual(h.text, text)
        XCTAssertEqual(h.selection, selection)
        XCTAssertEqual(h.editor.loadCount, load)
        XCTAssertEqual(sourceWrites, 0)
        print("PRINT_REQUEST synchronous nativeSuccess=true bytes=\(bytes) copyReleased=true")

        // Preparation does not grant a later load the original print request.
        let laterRequest = NoteExporter.PrintRequest(editor: h.editor, title: "Before a later load")
        let laterPrepared = await laterRequest.prepare()
        let later = try XCTUnwrap(laterPrepared)
        let untouched = h.folder.appendingPathComponent("retired-before-run.pdf")
        let sentinel = Data("Existing destination must not be replaced.".utf8)
        try sentinel.write(to: untouched)
        configurePrivatePDF(later.operation, at: untouched)
        h.editor.load(text: text, folder: h.folder, title: h.editor.titleText, meta: "")
        XCTAssertFalse(later.run(from: nil))
        XCTAssertTrue(later.finished)
        XCTAssertNil(later.nativeSuccess, "refusal is not a native print result")
        XCTAssertNil(later.copy)
        XCTAssertEqual(try Data(contentsOf: untouched), sentinel)
    }

    func testPrintModalCompletionReleasesItsOriginalCopy() async throws {
        let h = EditorHarness("Original modal print\n\nעברית and English.")
        defer { h.window.close(); try? FileManager.default.removeItem(at: h.folder) }
        let text = h.text
        let load = h.editor.loadCount
        let request = NoteExporter.PrintRequest(editor: h.editor, title: "Original modal title")
        let prepared = await request.prepare()
        let session = try XCTUnwrap(prepared)
        let file = h.folder.appendingPathComponent("modal.pdf")
        configurePrivatePDF(session.operation, at: file)
        weak var copy: NoteExporter.Copy? = session.copy

        XCTAssertTrue(session.run(from: h.window), "use the real AppKit didRun callback")
        XCTAssertNotNil(copy, "the original copy remains owned before the main-actor completion is delivered")
        XCTAssertFalse(session.run(from: h.window), "a pending operation cannot be submitted twice")
        await until { session.finished }
        XCTAssertTrue(session.finished, "the original NSPrintOperation must deliver its completion")
        XCTAssertEqual(session.nativeSuccess, true)
        XCTAssertNil(copy, "release follows native completion, not a600-second timer")
        let bytes = try verifyPDF(file)

        // The registry must own the pending copy even after the caller drops its session.
        let detachedRequest = NoteExporter.PrintRequest(editor: h.editor, title: "Detached pending owner")
        var detached = await detachedRequest.prepare()
        XCTAssertNotNil(detached)
        weak var detachedCopy: NoteExporter.Copy? = detached?.copy
        let detachedFile = h.folder.appendingPathComponent("detached-modal.pdf")
        if let detached {
            configurePrivatePDF(detached.operation, at: detachedFile)
            XCTAssertTrue(detached.run(from: h.window))
        }
        detached = nil
        XCTAssertNotNil(detachedCopy, "the original operation is registered before runModal returns")
        await until { detachedCopy == nil }
        XCTAssertNil(detachedCopy, "the real didRun callback releases a caller-detached copy")
        let detachedBytes = try verifyPDF(detachedFile)
        XCTAssertEqual(h.text, text)
        XCTAssertEqual(h.editor.loadCount, load)
        print("PRINT_REQUEST modal nativeSuccess=true bytes=\(bytes) detachedBytes=\(detachedBytes) copiesReleased=true")
    }

    private func configurePrivatePDF(_ operation: NSPrintOperation, at file: URL) {
        // Mutate the actual operation's original copied printInfo, not a replacement renderer.
        operation.printInfo.jobDisposition = .save
        operation.printInfo.dictionary()[NSPrintInfo.AttributeKey.jobSavingURL] = file
        operation.showsPrintPanel = false
        operation.showsProgressPanel = false
    }

    private func verifyPDF(_ file: URL) throws -> Int {
        let data = try Data(contentsOf: file)
        XCTAssertEqual(String(data: data.prefix(5), encoding: .ascii), "%PDF-")
        let provider = try XCTUnwrap(CGDataProvider(data: data as CFData))
        let document = try XCTUnwrap(CGPDFDocument(provider))
        XCTAssertGreaterThan(document.numberOfPages, 0)
        return data.count
    }

    private func until(_ condition: () -> Bool) async {
        let deadline = Date().addingTimeInterval(8)
        while !condition(), Date() < deadline {
            try? await Task.sleep(for: .milliseconds(20))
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
