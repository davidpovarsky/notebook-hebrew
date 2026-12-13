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
    /// Physical cell insets in points. They affect the native table box, not text runs.
    public var cellPaddingTop: Double?
    public var cellPaddingRight: Double?
    public var cellPaddingBottom: Double?
    public var cellPaddingLeft: Double?
    public var cellVerticalAlignment: String?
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
              [cellPaddingTop, cellPaddingRight, cellPaddingBottom, cellPaddingLeft].compactMap({ $0 })
                .allSatisfy({ $0.isFinite && (0...96).contains($0) }),
              cellVerticalAlignment.map({ ["top", "middle", "bottom"].contains($0) }) ?? true,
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

    /// Apple Markdown exports can contain bare div direction wrappers. Interpret
    /// only these exact balanced wrappers, never arbitrary HTML or literal code.
    public static func normalizeAppleDirectionBlocks(_ markdown: String) -> String {
        guard markdown.contains("<div"), markdown.contains("dir="),
              let opening = try? NSRegularExpression(pattern: #"^\s*<div\s+dir=["'](rtl|ltr|auto)["']\s*>\s*$"#),
              let single = try? NSRegularExpression(pattern: #"^\s*<div\s+dir=["'](rtl|ltr|auto)["']\s*>(.*?)</div>\s*$"#),
              let structural = try? NSRegularExpression(pattern: #"^\s*(?:#{1,6}\s+|[-+*]\s+(?:\[[ xX]\]\s+)?|\d+\.\s+|>\s*)"#) else { return markdown }
        var directions = [String](), lines = [String](), fence: String?
        func styled(_ line: String, _ direction: String) -> String {
            let trim = line.trimmingCharacters(in: .whitespaces)
            if trim.isEmpty || trim.hasPrefix("|") || trim.hasPrefix("![") || trim.hasPrefix("<span data-nb-style=") ||
                trim == "---" || line.hasPrefix("    ") || line.hasPrefix("\t") { return line }
            var style = Self(); style.paragraph = true; style.direction = direction
            let ns = line as NSString
            let prefix = structural.firstMatch(in:line, range:NSRange(location:0,length:ns.length))?.range.length ?? 0
            return ns.substring(to:prefix) + style.wrap("") + ns.substring(from:prefix)
        }
        for line in markdown.components(separatedBy:"\n") {
            let trim = line.trimmingCharacters(in: .whitespaces)
            if let active = fence {
                lines.append(line)
                if trim.hasPrefix(active) { fence = nil }
                continue
            }
            if trim.hasPrefix("```") || trim.hasPrefix("~~~") {
                let character = trim.first!
                fence = String(trim.prefix(while: { $0 == character }))
                lines.append(line); continue
            }
            let ns = line as NSString, range = NSRange(location:0,length:ns.length)
            if let match = single.firstMatch(in:line,range:range) {
                lines.append(styled(ns.substring(with:match.range(at:2)),ns.substring(with:match.range(at:1))))
            } else if let match = opening.firstMatch(in:line,range:range) {
                directions.append(ns.substring(with:match.range(at:1)))
            } else if trim == "</div>", !directions.isEmpty {
                directions.removeLast()
            } else {
                lines.append(directions.last.map{styled(line,$0)} ?? line)
            }
        }
        return directions.isEmpty ? lines.joined(separator:"\n") : markdown
    }

}
