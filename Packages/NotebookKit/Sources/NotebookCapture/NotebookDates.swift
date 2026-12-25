import Foundation
import NotebookCapture
import Observation

/// The calendar dates are shown in. Only how they read: what notes and files keep stays as it is.
public enum DatesShown: String, CaseIterable, Identifiable, Sendable {
    case gregorian, hebrew, both
    public var id: String { rawValue }
}

/// Dates in words, in the calendar chosen in Settings, for the app, its widgets and Quick Look.
///
/// Foundation's own Hebrew calendar and numerals; no package is needed for them. A Hebrew day starts here at midnight,
/// as in the device's calendar, and not at sunset, which depends on a place.
public enum NotebookDates {
    public enum Form: Sendable {
        case numeric, abbreviated, long, complete
        case day(weekday: Date.FormatStyle.Symbol.Weekday? = nil, month: Date.FormatStyle.Symbol.Month, year: Year = .never)
        case month(Date.FormatStyle.Symbol.Month, year: Bool)
    }

    /// When a day is written with its year. Each calendar has its own new year, so each decides for itself.
    public enum Year: Sendable {
        case never, always
        case unlessIn(Date)
    }

    // MARK: The choice

    /// The Hebrew calendar with Hebrew, until you choose.
    public static var shown: DatesShown {
        get { Choice.shared.shown }
        set { Choice.shared.shown = newValue }
    }

    public static var standard: DatesShown { isHebrew(Bundle.main.preferredLocalizations.first ?? "en") ? .hebrew : .gregorian }

    /// Kept in the App Group, which the extensions read too. Observed, so that views showing a date follow the choice.
    private final class Choice: Observable, Sendable {
        static let shared = Choice()
        private let registrar = ObservationRegistrar()
        private static let key = "datesShown"
        nonisolated(unsafe) private static let defaults = AppGroup.defaults ?? .standard

        var shown: DatesShown {
            get {
                registrar.access(self, keyPath: \.shown)
                return Self.defaults.string(forKey: Self.key).flatMap(DatesShown.init(rawValue:)) ?? NotebookDates.standard
            }
            set {
                registrar.withMutation(of: self, keyPath: \.shown) {
                    // The language's own isn't kept, so that it goes on following the language.
                    Self.defaults.set(newValue == NotebookDates.standard ? nil : newValue.rawValue, forKey: Self.key)
                }
            }
        }
    }

    // MARK: In words

    /// The date, with its time after it if `time`: "24 Dec 2026", "י״ד בטבת ה׳תשפ״ז", or both.
    public static func text(_ date: Date, _ form: Form, time: Bool = false, locale: Locale, calendar: Calendar = .current,
                            shown: DatesShown = shown) -> String {
        guard shown != .gregorian else { return gregorian(date, form, time: time, locale: locale, calendar: calendar) }
        var text = hebrew(date, form, locale: locale, calendar: calendar)
        if shown == .both {
            text += " · " + gregorian(date, form.withoutWeekday, time: false, locale: locale, calendar: calendar)
        }
        guard time else { return text }
        return text + ", " + date.formatted(Date.FormatStyle(date: .omitted, time: .shortened, locale: locale, calendar: calendar, timeZone: calendar.timeZone))
    }

    /// The calendar months are laid out in and days are picked from. With both, the Gregorian one.
    public static func grid(_ calendar: Calendar = .current, shown: DatesShown = shown) -> Calendar {
        shown == .hebrew ? converted(calendar, to: .hebrew) : gregorianCalendar(calendar)
    }

    /// The one calendar a month laid out in `grid` is named in.
    public static var gridDates: DatesShown { shown == .hebrew ? .hebrew : .gregorian }

    /// A day's number in a month laid out in `calendar`: "24", or "י״ד" in Hebrew.
    public static func number(_ day: Date, in calendar: Calendar, locale: Locale) -> String {
        guard calendar.identifier == .hebrew else { return "\(calendar.component(.day, from: day))" }
        return day.formatted(style(.dateTime.day(), locale: hebrewLocale(locale), calendar: calendar))
    }

    private static func gregorian(_ date: Date, _ form: Form, time: Bool, locale: Locale, calendar: Calendar) -> String {
        let calendar = gregorianCalendar(calendar)
        let clock: Date.FormatStyle.TimeStyle = time ? .shortened : .omitted
        var result: Date.FormatStyle
        switch form {
        case .numeric: result = Date.FormatStyle(date: .numeric, time: clock)
        case .abbreviated: result = Date.FormatStyle(date: .abbreviated, time: clock)
        case .long: result = Date.FormatStyle(date: .long, time: clock)
        case .complete: result = Date.FormatStyle(date: .complete, time: clock)
        case .day(let weekday, let month, let year):
            result = .dateTime.day().month(month)
            if let weekday { result = result.weekday(weekday) }
            if year.shows(date, calendar) { result = result.year() }
            if time { result = result.hour().minute() }
        case .month(let month, let year):
            result = .dateTime.month(month)
            if year { result = result.year() }
        }
        return date.formatted(style(result, locale: locale, calendar: calendar))
    }

    private static func hebrew(_ date: Date, _ form: Form, locale: Locale, calendar: Calendar) -> String {
        let calendar = converted(calendar, to: .hebrew)
        // Hebrew months have no short names, and their number means little: it moves in a leap year.
        var result: Date.FormatStyle
        switch form {
        case .numeric, .abbreviated, .long: result = .dateTime.day().month(.wide).year()
        case .complete: result = .dateTime.weekday(.wide).day().month(.wide).year()
        case .day(let weekday, _, let year):
            result = .dateTime.day().month(.wide)
            if let weekday { result = result.weekday(weekday) }
            if year.shows(date, calendar) { result = result.year() }
        case .month(_, let year):
            result = .dateTime.month(.wide)
            if year { result = result.year() }
        }
        return date.formatted(style(result, locale: hebrewLocale(locale), calendar: calendar))
    }

    private static func style(_ style: Date.FormatStyle, locale: Locale, calendar: Calendar) -> Date.FormatStyle {
        var style = style
        style.locale = locale
        style.calendar = calendar
        style.timeZone = calendar.timeZone
        return style
    }

    /// In Hebrew with Hebrew numerals, "י״ד" and not "14". Never for a time, whose digits they would change as well.
    private static func hebrewLocale(_ locale: Locale) -> Locale {
        isHebrew(locale.language.languageCode?.identifier ?? "") ? Locale(identifier: "he@numbers=hebr") : locale
    }

    private static func isHebrew(_ language: String) -> Bool { language.hasPrefix("he") || language.hasPrefix("iw") }

    /// The device's own calendar, unless that is the Hebrew one and the choice here is the other.
    private static func gregorianCalendar(_ calendar: Calendar) -> Calendar {
        calendar.identifier == .hebrew ? converted(calendar, to: .gregorian) : calendar
    }

    private static func converted(_ calendar: Calendar, to identifier: Calendar.Identifier) -> Calendar {
        var result = Calendar(identifier: identifier)
        result.locale = calendar.locale
        result.timeZone = calendar.timeZone
        result.firstWeekday = calendar.firstWeekday
        return result
    }
}

private extension NotebookDates.Form {
    /// For the second of two dates of one day.
    var withoutWeekday: Self {
        switch self {
        case .complete: .long
        case .day(_, let month, let year): .day(month: month, year: year)
        default: self
        }
    }
}

private extension NotebookDates.Year {
    func shows(_ date: Date, _ calendar: Calendar) -> Bool {
        switch self {
        case .never: false
        case .always: true
        case .unlessIn(let now): !calendar.isDate(date, equalTo: now, toGranularity: .year)
        }
    }
}
