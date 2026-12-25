import NotebookCapture
import XCTest
@testable import NotebookKit

/// Dates in the calendar chosen in Settings: Hebrew with Hebrew numerals, Gregorian as before, or both.
final class NotebookDatesTests: XCTestCase {
    private let hebrew = Locale(identifier: "he_IL"), english = Locale(identifier: "en_US")
    private var calendar: Calendar {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(identifier: "Asia/Jerusalem")!
        return calendar
    }

    private func date(_ year: Int, _ month: Int, _ day: Int, hour: Int = 12, minute: Int = 0) throws -> Date {
        try XCTUnwrap(calendar.date(from: DateComponents(year: year, month: month, day: day, hour: hour, minute: minute)))
    }

    private func text(_ date: Date, _ form: NotebookDates.Form, time: Bool = false, in locale: Locale, _ shown: DatesShown) -> String {
        NotebookDates.text(date, form, time: time, locale: locale, calendar: calendar, shown: shown)
    }

    func testHebrewDatesAreInHebrewNumerals() throws {
        let day = try date(2026, 12, 24)
        XCTAssertEqual(text(day, .long, in: hebrew, .hebrew), "י״ד בטבת ה׳תשפ״ז")
        XCTAssertEqual(text(day, .numeric, in: hebrew, .hebrew), "י״ד בטבת ה׳תשפ״ז")
        XCTAssertEqual(text(day, .day(weekday: .wide, month: .wide), in: hebrew, .hebrew), "יום חמישי, י״ד בטבת")
        XCTAssertEqual(text(day, .month(.wide, year: true), in: hebrew, .hebrew), "טבת ה׳תשפ״ז")
        XCTAssertEqual(text(day, .long, in: english, .hebrew), "14 Tevet 5787")
    }

    func testATimeKeepsItsDigits() throws {
        let day = try date(2026, 12, 24, hour: 17, minute: 5)
        XCTAssertEqual(text(day, .abbreviated, time: true, in: hebrew, .hebrew), "י״ד בטבת ה׳תשפ״ז, 17:05")
        XCTAssertEqual(text(day, .abbreviated, time: true, in: hebrew, .both), "י״ד בטבת ה׳תשפ״ז · 24 בדצמ׳ 2026, 17:05")
    }

    func testBothNamesTheWeekdayOnce() throws {
        XCTAssertEqual(text(try date(2026, 12, 24), .day(weekday: .wide, month: .wide), in: hebrew, .both),
                       "יום חמישי, י״ד בטבת · 24 בדצמבר")
    }

    /// 5787 is a leap year, with two months of Adar.
    func testTheTwoAdars() throws {
        XCTAssertEqual(text(try date(2027, 2, 20), .day(month: .wide), in: hebrew, .hebrew), "י״ג באדר א׳")
        XCTAssertEqual(text(try date(2027, 3, 23), .day(month: .wide), in: hebrew, .hebrew), "י״ד באדר ב׳")
    }

    /// The year is left out within the Hebrew year, which begins in Tishrei, and not within the Gregorian one.
    func testAYearIsNamedByItsOwnNewYear() throws {
        let now = try date(2026, 12, 24), afterNewYear = try date(2027, 1, 5), before = try date(2026, 9, 1)
        let form = NotebookDates.Form.day(month: .wide, year: .unlessIn(now))
        XCTAssertFalse(text(afterNewYear, form, in: hebrew, .hebrew).contains("ה׳תשפ״ז"))
        XCTAssertTrue(text(before, form, in: hebrew, .hebrew).contains("ה׳תשפ״ו"))
        XCTAssertTrue(text(afterNewYear, form, in: hebrew, .gregorian).contains("2027"))
        XCTAssertFalse(text(before, form, in: hebrew, .gregorian).contains("2026"))
    }

    func testGregorianDatesReadAsBefore() throws {
        let day = try date(2026, 12, 24)
        func expected(_ style: Date.FormatStyle) -> String {
            var style = style.locale(hebrew)
            style.calendar = calendar
            style.timeZone = calendar.timeZone
            return day.formatted(style)
        }
        XCTAssertEqual(text(day, .numeric, in: hebrew, .gregorian), expected(Date.FormatStyle(date: .numeric, time: .omitted)))
        XCTAssertEqual(text(day, .complete, time: true, in: hebrew, .gregorian), expected(Date.FormatStyle(date: .complete, time: .shortened)))
        XCTAssertEqual(text(day, .day(weekday: .abbreviated, month: .abbreviated), time: true, in: hebrew, .gregorian),
                       expected(.dateTime.weekday(.abbreviated).day().month(.abbreviated).hour().minute()))
    }

    /// Even where the device's own calendar is the Hebrew one.
    func testGregorianIsGregorianOnAnyDevice() throws {
        var device = Calendar(identifier: .hebrew)
        device.timeZone = calendar.timeZone
        XCTAssertEqual(NotebookDates.text(try date(2026, 12, 24), .long, locale: english, calendar: device, shown: .gregorian), "December 24, 2026")
        XCTAssertEqual(NotebookDates.grid(device, shown: .gregorian).identifier, .gregorian)
    }

    func testAHebrewMonthIsLaidOutByItsOwnDays() throws {
        let grid = NotebookDates.grid(calendar, shown: .hebrew)
        let month = CalendarMonth(month: try date(2026, 12, 24), now: try date(2026, 12, 24), calendar: grid)
        let days = month.cells.filter(\.inMonth)
        XCTAssertEqual(days.count, 29)
        XCTAssertEqual(NotebookDates.number(try XCTUnwrap(days.first).date, in: grid, locale: hebrew), "א׳")
        XCTAssertEqual(NotebookDates.number(try XCTUnwrap(days.last).date, in: grid, locale: hebrew), "כ״ט")
        XCTAssertEqual(text(month.steppingMonth(by: 1), .month(.wide, year: false), in: hebrew, .hebrew), "שבט")
        XCTAssertEqual(NotebookDates.grid(calendar, shown: .both).identifier, .gregorian)
    }
}
