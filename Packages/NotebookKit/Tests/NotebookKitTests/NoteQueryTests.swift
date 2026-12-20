import NotebookCapture
import XCTest

@MainActor
final class NoteQueryTests: XCTestCase {
    private var previousFolder: URL?
    private var folder: URL!

    override func setUp() async throws {
        previousFolder = WidgetData.folder
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("note-query-\(UUID().uuidString)")
        WidgetData.folder = folder
    }

    override func tearDown() async throws {
        WidgetData.folder = previousFolder
        try FileManager.default.removeItem(at: folder)
    }

    func testSearchReturnsAllPublishedMatchesInCatalogOrder() async throws {
        let catalog = (1...74).map { index in
            let path = "/Notes/\(index).md"
            return WidgetData.CatalogEntry(id: WidgetData.noteID(path: path, created: nil), path: path,
                                           title: "מקור Café \(index)", place: "Notes")
        }
        WidgetData.catalog = catalog
        let matches = try await NoteQuery().entities(matching: "CAFE מקור")
        XCTAssertEqual(matches.map(\.id), catalog.map(\.id))
        let none = try await NoteQuery().entities(matching: "CAFE absent")
        XCTAssertTrue(none.isEmpty)
    }

    func testMissingSelectionsAreExcludedWhileCatalogStillContainsTheirTitles() async throws {
        let hidden = WidgetData.CatalogEntry(id: "1|/Hidden.md", path: "/Hidden.md", title: "Private", place: "Hidden")
        let gone = WidgetData.CatalogEntry(id: "2|/Gone.md", path: "/Gone.md", title: "Private", place: "Trash")
        let visible = WidgetData.CatalogEntry(id: "3|/Visible.md", path: "/Visible.md", title: "Public", place: "Notes")
        WidgetData.catalog = [hidden, gone, visible]
        WidgetData.notes = [hidden.id: .missing(.hidden, path: hidden.path), gone.id: .missing(.gone, path: gone.path)]
        let query = NoteQuery()
        let suggested = try await query.suggestedEntities()
        let matches = try await query.entities(matching: "private")
        let selected = try await query.entities(for: [hidden.id])
        XCTAssertEqual(suggested.map(\.id), [visible.id])
        XCTAssertTrue(matches.isEmpty)
        XCTAssertEqual(selected.first?.id, hidden.id)
        XCTAssertNotEqual(selected.first?.title, hidden.title)
        XCTAssertEqual(selected.first?.place, "")
    }
}
