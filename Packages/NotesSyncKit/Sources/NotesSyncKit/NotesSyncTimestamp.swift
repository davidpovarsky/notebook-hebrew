import Foundation

/// The metadata path handles many thousands of dates. Compile the parser once and retain a bounded
/// cache instead of allocating a formatter during every identity comparison. The lock protects Formatter.
enum NotesSyncTimestamp {
    private static let lock = NSLock()
    private static let expression = try! NSRegularExpression(pattern: #"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})$"#)
    private static let formatter: ISO8601DateFormatter = {
        let parser = ISO8601DateFormatter()
        parser.formatOptions = [.withInternetDateTime]
        parser.timeZone = TimeZone(secondsFromGMT: 0)
        return parser
    }()
    private static var cache: [String: String] = [:]

    static func canonical(_ text: String) -> String? {
        guard text.utf8.count <= 80 else { return nil }
        lock.lock(); defer { lock.unlock() }
        if let value = cache[text] { return value }
        guard let match = expression.firstMatch(in: text, range: NSRange(text.startIndex..., in: text)) else { return nil }
        let value = text as NSString
        guard let date = formatter.date(from: value.substring(with: match.range(at: 1)) + value.substring(with: match.range(at: 3))) else { return nil }
        let seconds = formatter.string(from: date)
        var fraction = match.range(at: 2).location == NSNotFound ? "" : value.substring(with: match.range(at: 2))
        while fraction.hasSuffix("0") { fraction.removeLast() }
        let result = fraction.isEmpty ? seconds : String(seconds.dropLast()) + "." + fraction + "Z"
        if cache.count >= 50_000 { cache.removeAll(keepingCapacity: true) }
        cache[text] = result
        return result
    }
}
