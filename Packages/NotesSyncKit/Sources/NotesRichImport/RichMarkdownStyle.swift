import Foundation

/// Versioned, data-only Markdown extension. The payload is not HTML/CSS to execute.
/// Unknown or invalid markers are left as ordinary source, never evaluated.
public struct RichMarkdownStyle: Codable, Equatable, Sendable {
    public var fontFamily: String?
    public var fontSize: Double?
    public var foreground: String?
    public var background: String?
    public var bold: Bool?
    public var italic: Bool?
    public var underline: Bool?
    public var strike: Bool?
    public var direction: String?
    public var alignment: String?
    public var spacingBefore: Double?
    public var spacingAfter: Double?
    public var paragraph: Bool?
    public var tableHeaderless: Bool?
    public init() {}

    public static let prefix = "<span data-nb-style=\""
    public static let suffix = "</span>"
    public static let maximumTokenLength = 2048

    public var isEmpty: Bool { self == Self() }

    public func validated() -> Self? {
        guard fontSize.map({ $0.isFinite && (6...128).contains($0) }) ?? true,
              spacingBefore.map({ $0.isFinite && (0...96).contains($0) }) ?? true,
              spacingAfter.map({ $0.isFinite && (0...96).contains($0) }) ?? true,
              fontFamily.map({ $0.utf8.count <= 128 && !$0.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) }) ?? true,
              direction.map({ ["rtl", "ltr", "auto"].contains($0) }) ?? true,
              alignment.map({ ["left", "right", "center", "justify", "start", "end"].contains($0) }) ?? true,
              [foreground, background].compactMap({ $0 }).allSatisfy(Self.validColor) else { return nil }
        return self
    }

    private static func validColor(_ color: String) -> Bool {
        (color.count == 6 || color.count == 8) && color.utf8.allSatisfy { (48...57).contains($0) || (65...70).contains($0) || (97...102).contains($0) }
    }

    public func wrap(_ markdown: String) -> String {
        guard !isEmpty, validated() != nil, !markdown.contains("\n") else { return markdown }
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        guard let data = try? encoder.encode(self) else { return markdown }
        let token = data.base64EncodedString().replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: "=", with: "")
        return Self.prefix + token + "\">" + markdown + Self.suffix
    }

    public static func decode(_ token: String) -> Self? {
        guard !token.isEmpty, token.utf8.count <= maximumTokenLength,
              token.utf8.allSatisfy({ (48...57).contains($0) || (65...90).contains($0) || (97...122).contains($0) || $0 == 45 || $0 == 95 }) else { return nil }
        var value = token.replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/")
        value += String(repeating: "=", count: (4 - value.count % 4) % 4)
        guard let data = Data(base64Encoded: value), let style = try? JSONDecoder().decode(Self.self, from: data),
              !style.isEmpty else { return nil }
        return style.validated()
    }

    /// Remove only complete, recognized Notebook markers. Useful for plain text
    /// consumers which do not support rich Markdown yet.
    public static func plainMarkup(_ input: String) -> String {
        var output = "", rest = input[...]
        while let start = rest.range(of: prefix) {
            output += rest[..<start.lowerBound]
            let after = rest[start.upperBound...]
            guard let end = after.prefix(maximumTokenLength + 2).range(of: "\">"),
                  let close = after[end.upperBound...].range(of: suffix),
                  decode(String(after[..<end.lowerBound])) != nil else {
                output += rest[start.lowerBound..<start.upperBound]
                rest = rest[start.upperBound...]
                continue
            }
            output += after[end.upperBound..<close.lowerBound]
            rest = after[close.upperBound...]
        }
        return output + rest
    }
}
