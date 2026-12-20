import NotebookCapture
import XCTest

@MainActor
final class TickTodoIntentTests: XCTestCase {
    private var previous: URL?
    private var folder: URL!
    private let todo = WidgetData.TodoRow(kind: .todo, text: "מקור", path: "/Notes/Study.md",
                                          note: "Study", line: 2, source: "- [ ] מקור", due: .distantFuture,
                                          hasTime: false)

    override func setUp() async throws {
        previous = WidgetData.folder
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("tick-intent-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        WidgetData.folder = folder
    }

    override func tearDown() async throws {
        WidgetData.folder = previous
        try FileManager.default.removeItem(at: folder)
    }

    private func expectFailure(_ intent: TickTodoIntent) async {
        do {
            _ = try await intent.perform()
            XCTFail("The intent acknowledged a change that could not be committed")
        } catch {}
    }

    func testMalformedRowAndUnavailableContainerFail() async {
        let invalid = TickTodoIntent()
        invalid.row = "invalid"
        await expectFailure(invalid)
        WidgetData.folder = nil
        await expectFailure(TickTodoIntent(todo))
    }

    func testInvalidContainerDoesNotAcknowledgeOrChangeFile() async throws {
        let file = folder.appendingPathComponent("unavailable")
        let original = Data("existing".utf8)
        try original.write(to: file)
        WidgetData.folder = file
        await expectFailure(TickTodoIntent(todo))
        XCTAssertEqual(try Data(contentsOf: file), original)
    }

    func testUnreadableQueueSurvivesAnotherTick() async throws {
        let queue = folder.appendingPathComponent("ticked.json")
        let original = Data("incomplete".utf8)
        try original.write(to: queue)
        await expectFailure(TickTodoIntent(todo))
        XCTAssertEqual(try Data(contentsOf: queue), original)
    }

    func testNoteReminderCannotUndoPendingTodoWithSameIdentifier() async throws {
        _ = try await TickTodoIntent(todo).perform()
        var reminder = todo
        reminder.kind = .note
        await expectFailure(TickTodoIntent(reminder))
        XCTAssertEqual(WidgetData.ticks.map(\.row), [todo])
    }

    func testRoundTripThroughPersistedWidgetQueue() async throws {
        let intent = TickTodoIntent(todo)
        _ = try await intent.perform()
        XCTAssertEqual(WidgetData.ticks.map(\.row.id), [todo.id])
        _ = try await intent.perform()
        XCTAssertTrue(WidgetData.ticks.isEmpty)
    }
}
