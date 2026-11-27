import XCTest
@testable import NotebookKit

final class HebrewCoreLocalizationTests: XCTestCase {
    func testRecurrenceLabelDoesNotChangeTheStoredRule() {
        let source = "every week on Tuesday, Friday when done"
        let rule = TodoRepeat(source)
        let label = TodoRepeat.localizedText(source, language: "he")
        XCTAssertTrue(label.contains("כל שבוע"), label)
        XCTAssertTrue(label.contains("שלישי"), label)
        XCTAssertTrue(label.contains("שישי"), label)
        XCTAssertTrue(label.contains("לאחר ההשלמה"), label)
        XCTAssertEqual(TodoRepeat.localizedText(source, language: "en"), source)
        XCTAssertEqual(rule, TodoRepeat(source))
    }

    func testHebrewDualsAndIntervals() {
        XCTAssertEqual(TodoRepeat.localizedText("every 2 weeks", language: "he"), "כל שבועיים")
        XCTAssertEqual(TodoRepeat.localizedText("every 3 months", language: "he"), "כל 3 חודשים")
        XCTAssertEqual(TodoRepeat.localizedText("an unknown rule", language: "he"), "an unknown rule")
    }

    func testHebrewSourceFileNamesAndMixedContentRoundTrip() throws {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let text = "שלום Notebook 123\n- [ ] משימה בעברית 📅 2026-12-01\n```swift\nlet value = 42\n```\n"
        let note = try XCTUnwrap(FileOperations.createNote(in: folder, title: "בדיקת עברית", text: text))
        XCTAssertEqual(note.url.lastPathComponent, "בדיקת עברית.md")
        XCTAssertEqual(try String(contentsOf: note.url, encoding: .utf8), text)
        XCTAssertEqual(TodoRepeat("every week")?.next(after: TodoDay(year: 2026, month: 11, day: 27), doneOn: TodoDay(year: 2026, month: 11, day: 27))?.description, "2026-12-04")
    }
}
