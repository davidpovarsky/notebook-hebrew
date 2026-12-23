import XCTest
@testable import NotebookKit

/// Notes found by an address in them, and that address taken out again.
final class NoteAddressTests: XCTestCase {
    private let note = URL(fileURLWithPath: "/Notes/Note.md")
    private let query = NoteAddressQuery(mark: "example.org", citations: ["בראשית א א"]) { $0 == "https://example.org/a" }

    private func hit(_ text: String) -> NoteAddressHit? {
        NoteAddresses.hit(query, in: text, of: note, modified: nil)
    }

    func testANoteIsAboutAnAddressWhenItStartsWithTheLinkAlone() {
        let about = hit("---\ntags: a\n---\n\n[בראשית](https://example.org/a)\n\n**מחשבה** שלי\n")
        XCTAssertEqual(about?.isSubject, true)
        XCTAssertEqual(about?.shown, "בראשית")
        XCTAssertEqual(about?.text, "מחשבה שלי")
        let citing = hit("ראו [בראשית](https://example.org/a) שם")
        XCTAssertEqual(citing?.isSubject, false)
        XCTAssertEqual(citing?.line, "ראו בראשית שם")
    }

    func testCodeAndOtherAddressesDoNotCount() {
        XCTAssertNil(hit("```\n[a](https://example.org/a)\n```"))
        XCTAssertNil(hit("[a](https://example.org/ab)"))
        XCTAssertNil(hit("בראשית א א"))
    }

    /// What the note's writer wrote without a link is found, and isn't offered to be taken out.
    func testBareAddressesAndCitationsCannotBeUnlinked() {
        XCTAssertEqual(hit("https://example.org/a")?.canUnlink, false)
        XCTAssertEqual(hit("בראשית ברא\n(בראשית א א)\n")?.canUnlink, false)
        XCTAssertEqual(hit("[a](https://example.org/a)")?.canUnlink, true)
    }

    func testUnlinkingLeavesTheWordsAndEverythingElse() {
        let text = "[a](https://example.org/a)\r\n\r\nb [**c**](https://example.org/a) [d](https://example.org/d) https://example.org/a" as NSString
        XCTAssertEqual(NoteAddresses.applying(NoteAddresses.unlinking(query, in: text, syntax: .markdown), to: text),
                       "a\r\n\r\nb **c** [d](https://example.org/d) https://example.org/a")
        let asciidoc = "see https://example.org/a[this] now" as NSString
        XCTAssertEqual(NoteAddresses.applying(NoteAddresses.unlinking(query, in: asciidoc, syntax: .asciidoc), to: asciidoc), "see this now")
    }

    func testSearchStopsWhenCancelledAndAtItsLimit() async throws {
        let texts = Dictionary(uniqueKeysWithValues: (0..<5).map { ("/Notes/\($0).md", "[a](https://example.org/a)") })
        let query = query
        let some = try NoteAddresses.search(query, in: [:], texts: texts, hidden: [], isReading: false, limit: 3)
        XCTAssertEqual(some.hits.count, 3)
        XCTAssertTrue(some.reachedLimit)
        XCTAssertTrue(try NoteAddresses.search(query, in: [:], texts: texts, hidden: ["/Notes"], isReading: false, limit: 3).hits.isEmpty)
        let cancelled = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try NoteAddresses.search(query, in: [:], texts: texts, hidden: [], isReading: false, limit: 3)
        }
        do {
            _ = try await cancelled.value
            XCTFail("a cancelled search gave results")
        } catch is CancellationError {}
    }
}

#if os(macOS)
/// The same in a library, a temporary one: in notes' files and in the note open in the editor.
@MainActor
final class WorkspaceAddressTests: XCTestCase {
    private var library: URL!
    private var window: NSWindow?
    private let query = NoteAddressQuery(mark: "example.org") { $0 == "https://example.org/a" }
    private var about: URL { library.appendingPathComponent("About.md") }
    private var citing: URL { library.appendingPathComponent("Citing.md") }
    private var other: URL { library.appendingPathComponent("Other.md") }
    private let citingText = "See [this](https://example.org/a).\n"

    override func setUp() async throws {
        library = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-addresses-\(UUID().uuidString)").standardizedFileURL
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        try "[A](https://example.org/a)\n\nMine\n".write(to: about, atomically: true, encoding: .utf8)
        try citingText.write(to: citing, atomically: true, encoding: .utf8)
        try "Nothing\n".write(to: other, atomically: true, encoding: .utf8)
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        UserDefaults.standard.set("Notes", forKey: "NotebookLibraryName")
    }

    override func tearDown() async throws {
        for key in ["NotebookLibrary", "NotebookLibraryName"] { UserDefaults.standard.removeObject(forKey: key) }
        window?.close()
        await NoteDocument.allWritten()
        try? FileManager.default.removeItem(at: library)
    }

    private func until(_ what: String, _ condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(TestRun.patience)
        while !condition() {
            guard Date() < end else { return XCTFail("never: \(what)") }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    private func makeWorkspace() async throws -> Workspace {
        let workspace = Workspace()
        workspace.start()
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 640, height: 600), styleMask: [.titled], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.contentView!.addSubview(workspace.editor.view)
        self.window = window
        try await until("the index was built") { workspace.hasReadLocations && workspace.index.hasBuilt && !workspace.index.isBuilding }
        return workspace
    }

    private func text(_ url: URL) -> String? { try? String(contentsOf: url, encoding: .utf8) }

    func testNotesWithAnAddressAreFoundAndUnlinkedInTheirFiles() async throws {
        let workspace = try await makeWorkspace()
        let found = try await workspace.notes(with: query)
        XCTAssertEqual(Set(found.hits.map(\.title)), ["About", "Citing"])
        XCTAssertEqual(found.hits.filter(\.isSubject).map(\.text), ["Mine"])
        XCTAssertFalse(found.isPartial)

        let outcome = await workspace.unlink(query, in: citing)
        XCTAssertEqual(outcome, .removed)
        XCTAssertEqual(text(citing), "See this.\n")
        XCTAssertEqual(text(about), "[A](https://example.org/a)\n\nMine\n")
        // At once, whether or not search has read the note again.
        let left = try await workspace.notes(with: query)
        XCTAssertEqual(left.hits.map(\.title), ["About"])
        let again = await workspace.unlink(query, in: citing)
        XCTAssertEqual(again, .notThere)

        try await until("the group closed") { workspace.fileUndoManager.groupingLevel == 0 }
        workspace.fileUndoManager.undo()
        try await until("put back") { self.text(self.citing) == self.citingText }
    }

    func testTheOpenNoteIsUnlinkedInTheEditor() async throws {
        let workspace = try await makeWorkspace()
        workspace.open(citing)
        try await until("open") { workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText }
        let outcome = await workspace.unlink(query, in: citing)
        XCTAssertEqual(outcome, .removed)
        XCTAssertEqual(workspace.editor.text, "See this.\n")
        try await until("saved") { self.text(self.citing) == "See this.\n" }
    }

    func testAFileOutsideTheLibraryIsLeftAlone() async throws {
        let workspace = try await makeWorkspace()
        let outside = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-outside-\(UUID().uuidString).md")
        try citingText.write(to: outside, atomically: true, encoding: .utf8)
        defer { try? FileManager.default.removeItem(at: outside) }
        let outcome = await workspace.unlink(query, in: outside)
        XCTAssertEqual(outcome, .failed)
        XCTAssertEqual(text(outside), citingText)
    }

    func testANewNoteStartsWithItsTextAndOpens() async throws {
        let workspace = try await makeWorkspace()
        workspace.open(other)
        try await until("open") { workspace.note?.isLoaded == true }
        let made = await workspace.newNote(titled: "A 1:1", beginning: "[A](https://example.org/a)\n\n")
        let url = try XCTUnwrap(made)
        XCTAssertEqual(url.lastPathComponent, "A 1-1.md")
        XCTAssertEqual(text(url), "[A](https://example.org/a)\n\n")
        XCTAssertEqual(workspace.currentURL?.lastPathComponent, url.lastPathComponent)
        XCTAssertEqual(text(other), "Nothing\n")
        let found = try await workspace.notes(with: query)
        XCTAssertTrue(found.hits.contains { $0.title == "A 1-1" && $0.isSubject })
    }
}
#endif
