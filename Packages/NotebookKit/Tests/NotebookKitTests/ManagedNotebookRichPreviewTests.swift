#if os(macOS)
import AppKit
import XCTest
@testable import NotebookKit

@MainActor
final class ManagedNotebookRichPreviewTests: XCTestCase {
    private final class ResolverSpy: EditorControllerDelegate {
        var resolutions = 0
        func editorTextDidChange(_ editor: EditorController) {}
        func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
        func editor(_ editor: EditorController, quickLook url: URL) {}
        func editor(_ editor: EditorController, commitTitle title: String) {}
        func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
        func editor(_ editor: EditorController, resolve target: String) -> URL? {
            resolutions += 1
            return URL(fileURLWithPath: "/unowned/delegate.pdf")
        }
        func editorNoteName(_ editor: EditorController) -> String { "" }
    }

    private func snapshot(_ text: String, version: String = "native-1") -> ManagedNotebookDocumentClient.Snapshot {
        .init(scope: .init(accountID: "account", spaceID: "space",
                           engineStartedAt: "engine", generation: UUID()),
              objectID: "rich-doc", title: "מסמך משותף", markdown: text,
              nativeVersion: version, blocks: [])
    }

    private func window(for owner: ManagedNotebookRichPreviewOwner) -> NSWindow {
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 820, height: 940),
                              styleMask: [.titled, .resizable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        owner.editor.view.frame = NSRect(x: 0, y: 0, width: 820, height: 940)
        window.contentView = owner.editor.view
        window.contentView?.layoutSubtreeIfNeeded()
        owner.editor.layoutManager.ensureLayout(for: owner.editor.container)
        return window
    }

    private func objects(in editor: EditorController) -> [(Int, EditorObject)] {
        var result: [(Int, EditorObject)] = []
        editor.storage.enumerateAttribute(.notebookObject,
            in: NSRange(location: 0, length: editor.storage.length)) { value, range, _ in
            if let object = value as? EditorObject { result.append((range.location, object)) }
        }
        return result
    }

    private func assertNoResourceActions(_ editor: EditorController, file: StaticString = #filePath, line: UInt = #line) {
        for (_, object) in objects(in: editor) {
            XCTAssertNil(object.kind.shownFile?.url, file: file, line: line)
            if case .linkEdit = object.kind { XCTFail("Active link editor in managed preview", file: file, line: line) }
        }
        editor.storage.enumerateAttribute(.notebookLink,
            in: NSRange(location: 0, length: editor.storage.length)) { value, _, _ in
            XCTAssertNil(value, file: file, line: line)
        }
    }

    /// Exercise the actual TextKit-backed renderer, not a stand-in or only the
    /// Markdown parser. An optional evidence directory retains the drawn PNG.
    private func draw(_ owner: ManagedNotebookRichPreviewOwner, name: String) throws {
        let editor = owner.editor
        editor.layoutManager.ensureLayout(for: editor.container)
        XCTAssertGreaterThan(editor.layoutManager.numberOfGlyphs, 0)
        let view = editor.textView
        let rect = NSRect(x: 0, y: 0, width: min(820, view.bounds.width),
                          height: min(1800, view.bounds.height))
        XCTAssertGreaterThan(rect.width, 0)
        XCTAssertGreaterThan(rect.height, 0)
        let bitmap = try XCTUnwrap(view.bitmapImageRepForCachingDisplay(in: rect))
        view.cacheDisplay(in: rect, to: bitmap)
        let data = try XCTUnwrap(bitmap.representation(using: .png, properties: [:]))
        XCTAssertGreaterThan(data.count, 0)
        if let directory = ProcessInfo.processInfo.environment["NOTEBOOK_SNAPSHOTS"] {
            let url = URL(fileURLWithPath: directory, isDirectory: true)
            try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
            try data.write(to: url.appendingPathComponent(name + ".png"), options: .atomic)
        }
    }

    func testNoneRefusesResourcesAndPasteBeforeProviderUse() throws {
        _ = NSApplication.shared
        let source = """
        # מסמך מוגן

        ![file](file:///unowned/a.png)

        ![absolute](/unowned/b.png)

        ![relative](.assets/c.png)

        ![network](https://example.invalid/d.png)

        ![[Delegate]]

        ![[video.mp4]]

        [file link](file:///unowned/a.pdf) [web link](https://example.invalid/link)

        <https://example.invalid/autolink>

        <img src="file:///unowned/html.png"><img src="https://example.invalid/html.png">
        <a href="file:///unowned/html.pdf">HTML link</a>
        <video src="https://example.invalid/video.mp4"></video>
        <object data="file:///unowned/embed.pdf"></object>

        | קובץ | רשת |
        | --- | --- |
        | [file](file:///unowned/table.pdf) | ![image](https://example.invalid/table.png) |
        """
        let owner = ManagedNotebookRichPreviewOwner(), spy = ResolverSpy()
        owner.editor.delegate = spy
        owner.show(snapshot(source))
        let window = self.window(for: owner)
        defer { owner.clear(); window.orderOut(nil) }

        XCTAssertEqual(owner.editor.resourcePolicy, .none)
        XCTAssertTrue(owner.editor.isReadOnly)
        XCTAssertFalse(owner.editor.textView.isEditable)
        XCTAssertNil(owner.editor.folder)
        XCTAssertNil(owner.editor.assetsFolder)
        XCTAssertEqual(spy.resolutions, 0)
        assertNoResourceActions(owner.editor)
        try draw(owner, name: "managed-rich-resources-refused")
        XCTAssertEqual(owner.editor.text, source)
        XCTAssertEqual(spy.resolutions, 0)

        var calls = 0
        var environment = StyleEnvironment(folder: nil, resourcePolicy: .none, resolve: { _ in
            calls += 1; return URL(fileURLWithPath: "/unowned/resolved.pdf")
        })
        for address in ["file:///unowned/a.png", "/unowned/a.png", ".assets/a.png",
                        "https://example.invalid/a.png", "http://example.invalid/a.png"] {
            XCTAssertNil(MarkdownStyler.fileURL(address, env: environment))
        }
        XCTAssertNil(environment.resolveResource("Delegate"))
        XCTAssertEqual(calls, 0)
        environment.resourcePolicy = .localFiles
        XCTAssertEqual(environment.resolveResource("Delegate")?.path, "/unowned/resolved.pdf")
        XCTAssertEqual(calls, 1)

        // A private test pasteboard, never the user's clipboard. The policy
        // consumes the operation before inspecting any file/image/provider.
        let board = NSPasteboard(name: NSPasteboard.Name("ManagedRich-\(UUID().uuidString)"))
        defer { board.releaseGlobally() }
        board.setString("must not paste", forType: .string)
        board.setString("file:///unowned/paste.pdf", forType: .fileURL)
        owner.editor.setSelection(NSRange(location: 0, length: owner.editor.text.utf16.count))
        XCTAssertTrue(owner.editor.paste(from: board, at: nil))
        XCTAssertTrue(owner.editor.copySelection(cut: true))
        XCTAssertFalse(owner.editor.performEdit(NSRange(location: 0, length: 1), with: "changed"))
        let clipping = try XCTUnwrap(owner.editor.clipping(cut: false))
        XCTAssertNil(clipping.file)
        XCTAssertEqual(clipping.markdown, source)
        XCTAssertEqual(owner.editor.text, source)
        assertNoResourceActions(owner.editor)
    }

    func testSingleParagraphAsciiDocUsesOriginalTextAndRefusesIncludes() throws {
        _ = NSApplication.shared
        let source = "= מסמך\n\n|===\n|שם |Value\n|שלום |7\n|===\n\ninclude::/unowned/secret.adoc[]\n\nimage::file:///unowned/picture.png[]"
        let block = try JSONSerialization.data(withJSONObject: ["id": "p", "type": "paragraph",
            "text": source, "nav": ["parentId": "", "pos": "a"]])
        let base = snapshot("a different native Markdown projection")
        let single = ManagedNotebookDocumentClient.Snapshot(scope: base.scope, objectID: base.objectID,
            title: base.title, markdown: base.markdown, nativeVersion: base.nativeVersion,
            blocks: [try JSONDecoder().decode(ManagedNotebookDocumentClient.Block.self, from: block)])
        let owner = ManagedNotebookRichPreviewOwner(), spy = ResolverSpy()
        owner.editor.delegate = spy
        owner.show(single, syntax: .asciidoc)
        let window = self.window(for: owner)
        defer { owner.clear(); window.orderOut(nil) }
        XCTAssertEqual(owner.editor.text, source)
        XCTAssertTrue(objects(in: owner.editor).contains { _, object in
            if case .table = object.kind { return true }
            return false
        })
        assertNoResourceActions(owner.editor)
        try draw(owner, name: "managed-rich-hebrew-asciidoc")
        XCTAssertEqual(spy.resolutions, 0)
        owner.show(single)
        XCTAssertEqual(owner.editor.text, base.markdown)
    }

    func testActualHebrewTablePreviewAndOrdinaryDefaultContract() throws {
        _ = NSApplication.shared
        let source = """
        ## כותרת בעברית

        שלום **עולם** ו-English.

        > ציטוט עם עברית

        - פריט ראשון
          - פריט פנימי
        - [x] משימה

        | שם | Value |
        | --- | --- |
        | שָׁלוֹם | **7** |
        | עולם | 8 |

        ~~~swift
        let message = "שלום"
        ~~~
        """
        let owner = ManagedNotebookRichPreviewOwner()
        owner.show(snapshot(source))
        let window = self.window(for: owner)
        defer { owner.clear(); window.orderOut(nil) }
        let tables = objects(in: owner.editor).filter { _, object in
            if case .table = object.kind { return true }
            return false
        }
        XCTAssertFalse(tables.isEmpty, "Expected the real native table object")
        XCTAssertEqual(owner.editor.text, source)
        assertNoResourceActions(owner.editor)
        try draw(owner, name: "managed-rich-hebrew-table")

        // Default resolution remains the existing file-editor contract. These
        // are URL projections only; no directory or file is created or read.
        let ordinary = EditorController()
        XCTAssertEqual(ordinary.resourcePolicy, .localFiles)
        let folder = URL(fileURLWithPath: "/ordinary-reference", isDirectory: true)
        let environment = StyleEnvironment(folder: folder)
        XCTAssertEqual(MarkdownStyler.fileURL("file:///ordinary-reference/a.png", env: environment)?.path,
                       "/ordinary-reference/a.png")
        XCTAssertEqual(MarkdownStyler.fileURL("/ordinary-reference/a.png", env: environment)?.path,
                       "/ordinary-reference/a.png")
        XCTAssertEqual(MarkdownStyler.fileURL(".assets/a.png", env: environment)?.path,
                       "/ordinary-reference/.assets/a.png")
        XCTAssertNil(MarkdownStyler.fileURL("https://example.invalid/a.png", env: environment))
        ordinary.load(text: "[link](https://example.invalid/link)", folder: nil, title: "", meta: "")
        var activeLinks = 0
        ordinary.storage.enumerateAttribute(.notebookLink,
            in: NSRange(location: 0, length: ordinary.storage.length)) { value, _, _ in
            if value != nil { activeLinks += 1 }
        }
        XCTAssertGreaterThan(activeLinks, 0)
        let restricted = EditorController(resourcePolicy: .none)
        restricted.isReadOnly = true
        restricted.load(text: "[link](https://example.invalid/link)", folder: nil, title: "", meta: "")
        assertNoResourceActions(restricted)
        owner.clear()
        XCTAssertTrue(owner.editor.text.isEmpty)
        XCTAssertNil(owner.editor.folder)
    }
}
#endif
