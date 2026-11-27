import XCTest
@testable import NotebookKit

final class HebrewReminderTimeParserTests: XCTestCase {
    private var calendar: Calendar {
        var calendar = Calendar(identifier: .gregorian)
        calendar.locale = Locale(identifier: "he_IL")
        calendar.timeZone = TimeZone(identifier: "Asia/Jerusalem")!
        calendar.firstWeekday = 1
        return calendar
    }

    private func date(_ day: Int, _ month: Int = 11, _ hour: Int = 9, _ minute: Int = 0) -> Date {
        calendar.date(from: DateComponents(year: 2026, month: month, day: day, hour: hour, minute: minute))!
    }

    private var now: Date { date(26, 11, 14, 10) }

    private func read(_ text: String) -> [ReminderTimeParser.Suggestion] {
        ReminderTimeParser.suggestions(for: text, now: now, calendar: calendar)
    }

    func testTomorrowWithHebrewTimePrefixAndMaqaf() {
        for query in ["מחר ב־9", "מחר ב-9", "מחר ב9", "מחר בשעה 9"] {
            XCTAssertEqual(Array(read(query).prefix(2).map(\.date)), [date(27), date(27, 11, 21)], query)
        }
    }

    func testWeekdayAndEvening() {
        for query in ["יום שישי בערב", "ביום שישי בערב", "שישי בערב"] {
            XCTAssertEqual(read(query).first?.date, date(27, 11, 18), query)
        }
        XCTAssertEqual(read("יום שני").first?.date, date(30))
    }

    func testHebrewRelativeIntervalsAndDualForms() {
        XCTAssertEqual(read("בעוד 3 שבועות").first?.date, date(17, 12))
        XCTAssertEqual(read("בעוד שלושה שבועות").first?.date, date(17, 12))
        XCTAssertEqual(read("בעוד שעתיים").first?.date, date(26, 11, 16, 10))
        XCTAssertEqual(read("בעוד שעה").first?.date, date(26, 11, 15, 10))
        XCTAssertEqual(read("בעוד חצי שעה").first?.date, date(26, 11, 14, 40))
        XCTAssertEqual(read("בעוד יומיים").first?.date, date(28))
        XCTAssertEqual(read("בעוד שני ימים").first?.date, date(28))
        XCTAssertEqual(read("בעוד שני חודשים").first?.date,
                       calendar.date(from: DateComponents(year: 2027, month: 1, day: 26, hour: 9)))
    }

    func testHebrewMonthsAndNumericDates() {
        XCTAssertEqual(read("12 בדצמבר").first?.date, date(12, 12))
        XCTAssertEqual(read("12.12.").first?.date, date(12, 12))
        XCTAssertEqual(read("12/12").first?.date, date(12, 12))
    }

    func testHebrewNextWeekStartsOnSunday() {
        XCTAssertEqual(read("בשבוע הבא").first?.date, date(29))
    }

    func testEnglishGrammarStillParsesSameDates() {
        XCTAssertEqual(read("tomorrow at 9").map(\.date), read("מחר ב־9").map(\.date))
        XCTAssertEqual(read("friday evening").map(\.date), read("יום שישי בערב").map(\.date))
        XCTAssertEqual(read("in 3 weeks").map(\.date), read("בעוד 3 שבועות").map(\.date))
        XCTAssertEqual(read("in 2 hours").map(\.date), read("בעוד שעתיים").map(\.date))
    }

    func testUnrecognizedHebrewDoesNotCreateReminder() {
        XCTAssertTrue(read("מחברת חדשה").isEmpty)
    }
}
