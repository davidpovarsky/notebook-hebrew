import Foundation
import SwiftSoup

/// Offline WebArchive reader and Markdown converter. It never opens a resource URL,
/// loads remote CSS, evaluates JavaScript or deserializes WebResourceResponse.
public enum NotesRichArchive {
    public static let maximumBytes = 32 * 1024 * 1024
    public static let maximumHTMLBytes = 8 * 1024 * 1024
    public static let maximumResources = 1024
    public static let formatVersion = 1

    public enum Failure: Error, Equatable, LocalizedError {
        case invalidArchive, tooLarge, invalidResource, duplicateResource, tooComplex, unsupportedSubframes
        public var errorDescription: String? {
            switch self {
            case .invalidArchive: return "The Apple Notes archive could not be read."
            case .tooLarge: return "The Apple Notes archive exceeds the supported size."
            case .invalidResource: return "An Apple Notes attachment is invalid."
            case .duplicateResource: return "The archive contains conflicting attachment identifiers."
            case .tooComplex: return "The Apple Notes document is too complex to convert safely."
            case .unsupportedSubframes: return "Embedded web frames cannot yet be converted safely."
            }
        }
    }

    public struct Resource: Equatable, Sendable {
        public let path: String
        public let data: Data
        public let mime: String
    }
    public struct Result: Sendable {
        public let markdown: String
        /// Includes the exact source archive, even if a feature cannot be represented in Markdown.
        public let resources: [Resource]
        /// Fixed codes, never source text or names.
        public let limitations: [String]
    }

    public static func convert(_ archive: Data) throws -> Result {
        guard archive.count <= maximumBytes else { throw Failure.tooLarge }
        guard let root = try? PropertyListSerialization.propertyList(from: archive, options: [], format: nil) as? [String: Any],
              let main = root["WebMainResource"] as? [String: Any],
              (main["WebResourceMIMEType"] as? String)?.lowercased() == "text/html",
              let bytes = main["WebResourceData"] as? Data, bytes.count <= maximumHTMLBytes else { throw Failure.invalidArchive }
        if let frames = root["WebSubframeArchives"] {
            guard let list = frames as? [Any] else { throw Failure.invalidArchive }
            guard list.isEmpty else { throw Failure.unsupportedSubframes }
        }
        let encoding = (main["WebResourceTextEncodingName"] as? String ?? "utf-8").lowercased()
        let textEncoding: String.Encoding
        switch encoding {
        case "utf-8", "utf8", "": textEncoding = .utf8
        case "utf-16": textEncoding = .utf16
        case "utf-16le": textEncoding = .utf16LittleEndian
        case "utf-16be": textEncoding = .utf16BigEndian
        case "windows-1252": textEncoding = .windowsCP1252
        case "iso-8859-1": textEncoding = .isoLatin1
        default: throw Failure.invalidArchive
        }
        guard let html = String(data: bytes, encoding: textEncoding) else { throw Failure.invalidArchive }
        let values: [[String: Any]]
        if let raw = root["WebSubresources"] {
            guard let list = raw as? [[String: Any]] else { throw Failure.invalidArchive }
            values = list
        } else { values = [] }
        guard values.count <= maximumResources else { throw Failure.tooComplex }
        var byURL: [String: Resource] = [:]
        var total = bytes.count
        for entry in values {
            guard let url = entry["WebResourceURL"] as? String, !url.isEmpty, url.utf8.count <= 8192,
                  !url.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains),
                  let mime = entry["WebResourceMIMEType"] as? String, !mime.isEmpty, mime.utf8.count <= 128,
                  let data = entry["WebResourceData"] as? Data else { throw Failure.invalidResource }
            total += data.count
            guard total <= maximumBytes else { throw Failure.tooLarge }
            if mime.lowercased() == "application/pdf" && !data.starts(with: Data("%PDF-".utf8)) { throw Failure.invalidResource }
            if let previous = byURL[url] {
                guard previous.data == data && previous.mime == mime.lowercased() else { throw Failure.duplicateResource }
            } else {
                byURL[url] = Resource(path: "", data: data, mime: mime.lowercased())
            }
        }
        var resources = [Resource]()
        for (index, source) in byURL.keys.sorted().enumerated() {
            let r = byURL[source]!
            let path = "rich-assets/" + String(format: "%04d", index + 1) + "-" + filename(source, mime: r.mime)
            let asset = Resource(path: path, data: r.data, mime: r.mime)
            byURL[source] = asset; resources.append(asset)
        }
        let converter = try Converter(html: html, base: main["WebResourceURL"] as? String, resources: byURL)
        var markdown = try converter.markdown()
        // Orphan resources are kept, not assigned arbitrarily to another note.
        for asset in resources where !converter.referenced.contains(asset.path) && !["text/css", "application/javascript", "text/javascript"].contains(asset.mime) {
            markdown += "\n\n" + (isImage(asset.mime) ? "![]" : "![Attachment]") + "(" + asset.path + ")"
        }
        resources.append(Resource(path: "rich-assets/source.webarchive", data: archive, mime: "application/x-webarchive"))
        if !converter.limitations.isEmpty {
            let encoder = JSONEncoder(); encoder.outputFormatting = [.sortedKeys]
            let report = try encoder.encode(converter.limitations.sorted())
            resources.append(Resource(path: "rich-assets/import-limitations.json", data: report, mime: "application/json"))
        }
        guard markdown.utf8.count <= maximumHTMLBytes else { throw Failure.tooLarge }
        return Result(markdown: markdown, resources: resources, limitations: converter.limitations.sorted())
    }

    /// The same converter is useful for manual HTML import and rich paste; it does not fetch anything.
    public static func convertHTML(_ html: String) throws -> Result {
        guard html.utf8.count <= maximumHTMLBytes else { throw Failure.tooLarge }
        let converter = try Converter(html: html, base: nil, resources: [:])
        let markdown = try converter.markdown()
        guard markdown.utf8.count <= maximumHTMLBytes else { throw Failure.tooLarge }
        return Result(markdown: markdown, resources: [], limitations: converter.limitations.sorted())
    }

    private static func isImage(_ mime: String) -> Bool {
        ["image/png", "image/jpeg", "image/gif", "image/tiff", "image/heic", "image/heif", "image/webp", "image/bmp"].contains(mime)
    }

    private static func filename(_ source: String, mime: String) -> String {
        let candidate = URLComponents(string: source)?.path.split(separator: "/").last.map(String.init) ?? "attachment"
        let decoded = candidate.removingPercentEncoding ?? candidate
        let safe = String(decoded.unicodeScalars.map { scalar -> Character in
            CharacterSet.alphanumerics.contains(scalar) || scalar == "." || scalar == "_" || scalar == "-" ? Character(String(scalar)) : "_"
        }.prefix(100))
        let name = safe.isEmpty || safe == "." || safe == ".." ? "attachment" : safe
        let ext = ["image/png":"png", "image/jpeg":"jpg", "image/gif":"gif", "image/heic":"heic", "image/heif":"heif", "image/webp":"webp", "image/tiff":"tiff", "image/bmp":"bmp", "application/pdf":"pdf", "audio/mpeg":"mp3", "audio/mp4":"m4a", "video/mp4":"mp4", "text/css":"css"][mime]
        if let ext, (name as NSString).pathExtension.lowercased() != ext { return name + "." + ext }
        return name
    }

    private struct Rule {
        let tag: String?
        let classes: Set<String>
        let id: String?
        let properties: [String: String]
        let specificity: Int
        let order: Int
    }

    private final class Converter {
        let doc: Document
        let base: URL?
        let resources: [String: Resource]
        var rules = [Rule]()
        var referenced = Set<String>()
        var limitations = Set<String>()
        var nodes = 0

        init(html: String, base: String?, resources: [String: Resource]) throws {
            doc = try SwiftSoup.parse(html)
            self.base = base.flatMap(URL.init(string:))
            self.resources = resources
            var css = ""
            for element in try doc.select("style").array() { css += element.data() + "\n" }
            // CSS resources are read only when already present inside the archive.
            for key in resources.keys.sorted() where resources[key]?.mime == "text/css" {
                if let data = resources[key]?.data, let text = String(data: data, encoding: .utf8) { css += text + "\n" }
            }
            guard css.utf8.count <= 512 * 1024 else { throw Failure.tooComplex }
            let pattern = try NSRegularExpression(pattern: #"([^{}]+)\{([^{}]*)\}"#)
            let ns = css as NSString
            for match in pattern.matches(in: css, range: NSRange(location: 0, length: ns.length)) {
                let props = Self.declarations(ns.substring(with: match.range(at: 2)))
                for part in ns.substring(with: match.range(at: 1)).split(separator: ",") {
                    let selector = part.trimmingCharacters(in: .whitespacesAndNewlines)
                    guard let rule = Self.rule(selector, properties: props, order: rules.count) else {
                        limitations.insert("complexCSS"); continue
                    }
                    guard rules.count < 2048 else { throw Failure.tooComplex }
                    rules.append(rule)
                }
            }
            rules.sort { ($0.specificity, $0.order) < ($1.specificity, $1.order) }
        }

        private static func declarations(_ css: String) -> [String: String] {
            var result: [String: String] = [:]
            for part in css.split(separator: ";") {
                guard let colon = part.firstIndex(of: ":") else { continue }
                let key = part[..<colon].trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
                let value = part[part.index(after: colon)...].trimmingCharacters(in: .whitespacesAndNewlines)
                guard !key.isEmpty, value.utf8.count <= 1024 else { continue }
                result[key] = value
                if key == "font", let traits = fontShorthandTraits(value) {
                    // Expand traits in declaration order: a later shorthand resets earlier
                    // longhands, while a later explicit longhand still wins.
                    result.merge(traits) { _, new in new }
                }
            }
            return result
        }

        /// Read weight/style only from the supported px/pt shorthand. Size/family
        /// projection stays unchanged in styled; other font features are not enabled.
        private static func fontShorthandTraits(_ value: String) -> [String: String]? {
            let expression = #"^\s*((?:.*?\s+)?)(\d+(?:\.\d+)?(?:px|pt))(?:\s*/\s*(?:normal|\d+(?:\.\d+)?(?:px|pt|%)?))?\s+(.+?)\s*$"#
            guard let pattern = try? NSRegularExpression(pattern: expression) else { return nil }
            let ns = value as NSString
            guard let match = pattern.firstMatch(in: value, range: NSRange(location: 0, length: ns.length)) else { return nil }
            let terms = ns.substring(with: match.range(at: 1)).split(whereSeparator: \.isWhitespace).map { $0.lowercased() }
            guard terms.count <= 2 else { return nil }
            var weight: String?, style: String?
            for term in terms {
                switch term {
                case "normal": break
                case "italic", "oblique":
                    guard style == nil else { return nil }
                    style = term
                case "bold", "bolder":
                    guard weight == nil else { return nil }
                    weight = term
                default:
                    guard let numeric = Int(term), (1...1000).contains(numeric), weight == nil else { return nil }
                    weight = term
                }
            }
            let size = ns.substring(with: match.range(at: 2)).lowercased()
            let family = ns.substring(with: match.range(at: 3)).trimmingCharacters(in: .whitespacesAndNewlines)
            // An unparsed line-height separator cannot be treated as a font family.
            guard !family.hasPrefix("/"),
                  let number = length(size), number >= 0, Self.family(family) != nil else { return nil }
            return ["font-weight": weight ?? "normal", "font-style": style ?? "normal"]
        }

        private static func rule(_ selector: String, properties: [String:String], order: Int) -> Rule? {
            // Cocoa HTML Writer emits tag.class selectors. No untrusted selector execution.
            guard !selector.isEmpty, selector.utf8.count <= 256,
                  selector.range(of: #"^(?:[a-zA-Z][a-zA-Z0-9-]*|\*)?(?:[.#][a-zA-Z0-9_-]+)*$"#, options: .regularExpression) != nil else { return nil }
            let tag = selector.prefix { $0 != "." && $0 != "#" }
            let pattern = try! NSRegularExpression(pattern: #"([.#])([a-zA-Z0-9_-]+)"#)
            let ns = selector as NSString
            var classes = Set<String>(), id: String?
            for m in pattern.matches(in: selector, range: NSRange(location: 0, length: ns.length)) {
                let value = ns.substring(with: m.range(at: 2))
                if ns.substring(with: m.range(at: 1)) == "." { classes.insert(value) }
                else { if id != nil { return nil }; id = value }
            }
            let t = tag.isEmpty || tag == "*" ? nil : tag.lowercased()
            return Rule(tag: t, classes: classes, id: id, properties: properties, specificity: (id == nil ? 0 : 100) + classes.count * 10 + (t == nil ? 0 : 1), order: order)
        }

        private func attr(_ element: Element, _ name: String) -> String { (try? element.attr(name)) ?? "" }
        private func css(_ element: Element) -> [String: String] {
            let tag = element.tagName().lowercased()
            let classes = Set(attr(element,"class").split(whereSeparator: \.isWhitespace).map(String.init))
            let id = attr(element,"id")
            var result: [String: String] = [:]
            for rule in rules where (rule.tag == nil || rule.tag == tag) && (rule.id == nil || rule.id == id) && rule.classes.isSubset(of: classes) {
                result.merge(rule.properties) { _, new in new }
            }
            result.merge(Self.declarations(attr(element,"style"))) { _, new in new }
            return result
        }

        private static func length(_ value: String) -> Double? {
            let s = value.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
            if s == "0" { return 0 }
            let factor = s.hasSuffix("pt") ? 4.0 / 3.0 : 1.0
            guard s.hasSuffix("px") || s.hasSuffix("pt"), let n = Double(s.dropLast(2)), n.isFinite else { return nil }
            return n * factor
        }

        private static func color(_ value: String) -> String? {
            let s = value.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
            if s.hasPrefix("#") {
                let hex = String(s.dropFirst())
                guard hex.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }) else { return nil }
                if hex.count == 6 || hex.count == 8 { return hex }
                if hex.count == 3 || hex.count == 4 { return hex.map { String(repeating: String($0), count: 2) }.joined() }
            }
            if (s.hasPrefix("rgb(") || s.hasPrefix("rgba(")), let start = s.firstIndex(of: "("), s.hasSuffix(")") {
                let components = s[s.index(after:start)..<s.index(before:s.endIndex)].split(separator:",").map { $0.trimmingCharacters(in:.whitespaces) }
                guard components.count == 3 || components.count == 4 else { return nil }
                var values = [Int]()
                for (i, c) in components.enumerated() {
                    guard let n = Double(c), n.isFinite, (i == 3 ? (0...1).contains(n) : (0...255).contains(n)) else { return nil }
                    values.append(Int((n * (i == 3 ? 255 : 1)).rounded()))
                }
                return values.map { String(format:"%02x",$0) }.joined()
            }
            return ["black":"000000", "white":"ffffff", "red":"ff0000", "blue":"0000ff", "yellow":"ffff00", "green":"008000", "transparent":"00000000"][s]
        }

        private static func positiveLayoutLength(_ value: String) -> Bool {
            let value = value.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
            if let parsed = length(value) { return parsed > 0 }
            guard let range = value.range(of: #"^\+?(?:\d+(?:\.\d*)?|\.\d+)"#, options: .regularExpression),
                  let number = Double(value[range]), number.isFinite, number > 0 else { return false }
            // Diagnose declared geometry without adding it to the rendering schema.
            return ["%", "em", "rem", "ex", "ch", "lh", "rlh", "vw", "vh", "vmin", "vmax",
                    "cm", "mm", "q", "in", "pc"].contains(String(value[range.upperBound...]))
        }

        private static func sideValue(_ value: String?, side: Int) -> String? {
            guard let value else { return nil }
            let parts = value.lowercased().split(whereSeparator: \.isWhitespace).map(String.init)
            switch parts.count {
            case 1: return parts[0]
            case 2: return parts[side % 2]
            case 3: return parts[side == 0 ? 0 : (side == 2 ? 2 : 1)]
            case 4: return parts[side]
            default: return nil
            }
        }

        private static func hasDeclaredBorder(_ properties: [String: String]) -> Bool {
            let activeStyles = ["dotted", "dashed", "solid", "double", "groove", "ridge", "inset", "outset"]
            let widthNames = ["thin", "medium", "thick"]
            for (index, side) in ["top", "right", "bottom", "left"].enumerated() {
                let shorthand = (properties["border-\(side)"] ?? properties["border"] ?? "")
                    .lowercased().split(whereSeparator: \.isWhitespace).map(String.init)
                let style = properties["border-\(side)-style"]?.lowercased()
                    ?? sideValue(properties["border-style"], side: index)
                    ?? shorthand.first { activeStyles.contains($0) || ["none", "hidden"].contains($0) }
                guard let style, activeStyles.contains(style) else { continue }
                let width = properties["border-\(side)-width"]?.lowercased()
                    ?? sideValue(properties["border-width"], side: index)
                    ?? shorthand.first { widthNames.contains($0) || length($0) != nil || positiveLayoutLength($0) }
                if let width, !widthNames.contains(width), !positiveLayoutLength(width) { continue }
                return true
            }
            return false
        }

        private func recordLayoutLimitations(_ element: Element, properties: [String: String]) {
            // Fixed codes describe lost representation, not a measured rendering failure.
            // Only matched declarations on visited elements reach this method.
            if let value = properties["min-height"], Self.positiveLayoutLength(value) {
                limitations.insert("unrepresentedMinimumHeight")
            }
            let tag = element.tagName().lowercased()
            guard ["table", "td", "th"].contains(tag) else { return }
            if Self.hasDeclaredBorder(properties) { limitations.insert("unrepresentedTableBorder") }
            for (index, side) in ["top", "right", "bottom", "left"].enumerated() {
                if let value = properties["padding-\(side)"] ?? Self.sideValue(properties["padding"], side: index),
                   Self.positiveLayoutLength(value),
                   tag == "table" || Self.cellPaddingLength(value) == nil {
                    limitations.insert("unrepresentedTablePadding")
                }
            }
            if ["td", "th"].contains(tag) {
                let value = (properties["vertical-align"] ?? attr(element, "valign")).lowercased()
                if ["text-top", "text-bottom", "sub", "super"].contains(value)
                    || Self.positiveLayoutLength(value) || Self.length(value).map({ $0 < 0 }) == true {
                    limitations.insert("unrepresentedTableVerticalAlignment")
                }
            }
            if tag == "table", properties["border-collapse"]?.lowercased() == "collapse" {
                limitations.insert("unrepresentedTableBorderCollapse")
            }
        }

        private static func cellPaddingLength(_ value: String) -> Double? {
            guard let value = length(value), value.isFinite, (0...96).contains(value) else { return nil }
            return value
        }

        /// Cell geometry is carried once in an empty existing style marker. It is
        /// neither inherited by inline text nor applied to neighbouring cells.
        private func cellLayout(_ element: Element) -> RichMarkdownStyle {
            let properties = css(element)
            let values = ["top", "right", "bottom", "left"].enumerated().map { index, side -> Double? in
                guard let value = properties["padding-\(side)"] ?? Self.sideValue(properties["padding"], side: index) else { return nil }
                return Self.cellPaddingLength(value)
            }
            var layout = RichMarkdownStyle()
            layout.cellPaddingTop = values[0]
            layout.cellPaddingRight = values[1]
            layout.cellPaddingBottom = values[2]
            layout.cellPaddingLeft = values[3]
            let vertical = (properties["vertical-align"] ?? attr(element, "valign")).lowercased()
            if ["top", "middle", "bottom"].contains(vertical) { layout.cellVerticalAlignment = vertical }
            return layout
        }

        private func styled(_ element: Element, inherited: RichMarkdownStyle) -> RichMarkdownStyle {
            var style = inherited
            style.paragraph = nil; style.spacingBefore = nil; style.spacingAfter = nil
            let tag = element.tagName().lowercased()
            if ["b","strong","th"].contains(tag) { style.bold = true }
            if ["i","em"].contains(tag) { style.italic = true }
            if tag == "u" { style.underline = true }
            if ["s","strike","del"].contains(tag) { style.strike = true }
            if tag == "mark" { style.background = "ffff00" }
            let props = css(element)
            recordLayoutLimitations(element, properties: props)
            if let font = props["font"],
               let range = font.range(of: #"\d+(?:\.\d+)?(?:px|pt)"#, options: .regularExpression),
               let size = Self.length(String(font[range])) {
                style.fontSize = min(128, max(6,size))
                let family = font[range.upperBound...].trimmingCharacters(in:.whitespacesAndNewlines)
                if !family.isEmpty && !family.hasPrefix("/") { style.fontFamily = Self.family(family) }
            }
            if let value = props["font-size"], let size = Self.length(value) { style.fontSize = min(128,max(6,size)) }
            if let value = props["font-family"] { style.fontFamily = Self.family(value) }
            if let value = props["font-weight"]?.lowercased() {
                if value == "bold" || value == "bolder" || (Int(value) ?? 0) >= 600 { style.bold = true }
                else if value == "normal" || Int(value) != nil { style.bold = false }
            }
            if let value = props["font-style"]?.lowercased() { style.italic = value == "italic" || value == "oblique" }
            if let value = props["text-decoration"] ?? props["text-decoration-line"] {
                if value.contains("underline") { style.underline = true }
                if value.contains("line-through") { style.strike = true }
                if value == "none" { style.underline = false; style.strike = false }
            }
            if let value = props["color"] { style.foreground = Self.color(value) ?? style.foreground }
            if let value = props["background-color"] ?? props["background"] { style.background = Self.color(value) ?? style.background }
            let direction = (props["direction"] ?? attr(element,"dir")).lowercased()
            if ["rtl","ltr","auto"].contains(direction) { style.direction = direction }
            let alignment = (props["text-align"] ?? attr(element,"align")).lowercased()
            if ["left","right","center","justify","start","end"].contains(alignment) { style.alignment = alignment }
            if let margin = props["margin"] {
                let parts = margin.split(whereSeparator: \.isWhitespace).map { Self.length(String($0)) }
                if let first = parts.first ?? nil { style.spacingBefore = min(96,max(0,first)) }
                if let last = (parts.count >= 3 ? parts[2] : parts.first ?? nil) { style.spacingAfter = min(96,max(0,last)) }
            }
            if let value = props["margin-top"], let n = Self.length(value) { style.spacingBefore = min(96,max(0,n)) }
            if let value = props["margin-bottom"], let n = Self.length(value) { style.spacingAfter = min(96,max(0,n)) }
            return style.validated() ?? RichMarkdownStyle()
        }

        private static func family(_ value: String) -> String? {
            let name = value.split(separator:",").first?.trimmingCharacters(in: CharacterSet.whitespacesAndNewlines.union(CharacterSet(charactersIn:"'\""))) ?? ""
            return !name.isEmpty && name.utf8.count <= 128 ? name : nil
        }

        private static func escape(_ value: String) -> String {
            // Markdown punctuation is literal source text, not newly interpreted Markdown.
            var output = ""
            for char in value {
                if "\\`*_{}[]<>#+!|~=$".contains(char) { output.append("\\") }
                output.append(char)
            }
            return output
        }

        private static func clean(_ value: String) -> String {
            value.replacingOccurrences(of: #"[ \t\r\n]+"#, with: " ", options: .regularExpression)
        }
        private func text(_ value: String, style: RichMarkdownStyle) -> String {
            let value = Self.clean(value)
            guard !value.isEmpty else { return value }
            var style = style
            style.paragraph = nil; style.spacingBefore = nil; style.spacingAfter = nil; style.alignment = nil
            // Keep standard Markdown emphasis for simple cases; advanced data is a bounded inline extension.
            var result = Self.escape(value)
            // Whitespace next to a delimiter is not reliably rendered by CommonMark.
            // Rich style is used directly so the text and spacing are not changed.
            if style.isEmpty { return result }
            result = style.wrap(result)
            return result
        }
        private func tick(_ depth: Int) throws {
            nodes += 1
            guard depth <= 128 && nodes <= 100_000 else { throw Failure.tooComplex }
        }

        private func resource(_ raw: String) -> Resource? {
            if let exact = resources[raw] { return exact }
            let absolute = base.flatMap { URL(string: raw, relativeTo: $0)?.absoluteURL.absoluteString }
            if let absolute, let found = resources[absolute] { return found }
            // Decode both the literal reference and its full resolved URL. A relative
            // escaped name can refer to an archived absolute URL containing literal spaces.
            // Only one archived resource may match; never guess by last path component.
            var decodedURLs = Set<String>()
            if let decoded = raw.removingPercentEncoding { decodedURLs.insert(decoded) }
            if let decoded = absolute?.removingPercentEncoding { decodedURLs.insert(decoded) }
            let matches = resources.filter { entry in
                guard let decoded = entry.key.removingPercentEncoding else { return false }
                return decodedURLs.contains(decoded)
            }
            return matches.count == 1 ? matches.first?.value : nil
        }
        private func safeLink(_ raw: String) -> String? {
            guard raw.utf8.count <= 8192, !raw.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains),
                  let parsed = URLComponents(string: raw), let scheme = parsed.scheme?.lowercased(),
                  ["https","http","mailto","applenotes","notes"].contains(scheme) else { return nil }
            // Angle-bracket destinations protect spaces and parentheses. The literal address is not fetched.
            return raw.replacingOccurrences(of:"<",with:"%3C").replacingOccurrences(of:">",with:"%3E").replacingOccurrences(of:" ",with:"%20")
        }
        private func asset(_ value: Resource, label: String) -> String {
            referenced.insert(value.path)
            return "![\(Self.escape(label))](\(value.path))"
        }

        private func inline(_ node: Node, style inherited: RichMarkdownStyle, depth: Int) throws -> String {
            try tick(depth)
            if let node = node as? TextNode { return text(node.getWholeText(), style: inherited) }
            guard let e = node as? Element else { return "" }
            let tag = e.tagName().lowercased()
            if ["script","style","head","iframe","noscript","template"].contains(tag) { limitations.insert("inactiveHTML"); return "" }
            let style = styled(e, inherited: inherited)
            if tag == "br" { return "\n" }
            if ["img","object","embed","video","audio","source"].contains(tag) {
                let raw = tag == "object" ? attr(e,"data") : attr(e,"src")
                if let resource = resource(raw) { return asset(resource,label: attr(e,"alt")) }
                limitations.insert("missingEmbeddedResource")
                let alt = attr(e,"alt"); return alt.isEmpty ? "" : text(alt,style:style)
            }
            let value = try e.getChildNodes().map { try inline($0,style:style,depth:depth+1) }.joined()
            if tag == "a" {
                let href = attr(e,"href")
                if let res = resource(href) {
                    referenced.insert(res.path)
                    if value.contains("](\(res.path))") { return value }
                    return value.isEmpty ? asset(res,label:"Attachment") : "[\(value)](\(res.path))"
                }
                if let url = safeLink(href), !value.contains("\n"), !value.isEmpty { return "[\(value)](<\(url)>)" }
                if !href.isEmpty { limitations.insert("unresolvedLink") }
            }
            return value
        }

        private func paragraph(_ body: String, style: RichMarkdownStyle, preserveEmpty: Bool = false) -> String {
            var meta = RichMarkdownStyle()
            meta.direction = style.direction; meta.alignment = style.alignment
            meta.spacingBefore = style.spacingBefore; meta.spacingAfter = style.spacingAfter; meta.fontSize = style.fontSize
            let lines = body.split(separator:"\n",omittingEmptySubsequences:false).map(String.init)
            guard lines.contains(where: {!$0.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty}) else {
                guard !meta.isEmpty || preserveEmpty else { return "" }
                // One HTML paragraph is one marker, including an empty paragraph containing <br>.
                meta.paragraph = true
                return meta.wrap("")
            }
            if meta.isEmpty { return body }
            meta.paragraph = true
            return lines.map { line in
                // Keep standalone attachment syntax unchanged so Notebook's native block object recognizes it.
                if line.trimmingCharacters(in:.whitespaces).hasPrefix("![") || line.isEmpty { return line }
                return meta.wrap("") + line
            }.joined(separator:"\n")
        }

        private func children(_ e: Element, style: RichMarkdownStyle, depth: Int) throws -> String {
            try e.getChildNodes().map { try inline($0,style:style,depth:depth+1) }.joined()
        }
        private func block(_ node: Node, inherited: RichMarkdownStyle, depth: Int) throws -> [String] {
            try tick(depth)
            if let node = node as? TextNode {
                let raw = node.getWholeText()
                return raw.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty ? [] : [text(raw, style: inherited)]
            }
            guard let e = node as? Element else { return [] }
            let tag = e.tagName().lowercased()
            if ["script","style","head","iframe","noscript","template"].contains(tag) { limitations.insert("inactiveHTML"); return [] }
            let style = styled(e, inherited: inherited)
            if tag == "table" { return [try table(e, style: style, depth: depth+1)] }
            if tag == "ul" || tag == "ol" { return [try list(e,style:style,indent:0,depth:depth+1)] }
            if tag == "pre" {
                let value = try e.text(trimAndNormaliseWhitespace: false)
                let longest = value.components(separatedBy:"\n").map { line in line.prefix(while: { $0 == "`" }).count }.max() ?? 0
                let fence = String(repeating:"`",count:max(3,longest+1))
                return [fence+"\n"+value+"\n"+fence]
            }
            if tag == "blockquote" {
                let lines = try e.getChildNodes().flatMap { try block($0,inherited:style,depth:depth+1) }.joined(separator:"\n\n")
                return [lines.split(separator:"\n",omittingEmptySubsequences:false).map { "> "+$0 }.joined(separator:"\n")]
            }
            if tag == "hr" { return ["---"] }
            if tag.count == 2 && tag.hasPrefix("h"), let level = Int(tag.dropFirst()), (1...6).contains(level) {
                let body = try children(e,style:style,depth:depth)
                return [String(repeating:"#",count:level)+" "+paragraph(body,style:style)]
            }
            if ["div","section","article","main","body","td","th"].contains(tag) {
                let isContainer = e.children().array().contains { ["p","div","section","table","ul","ol","h1","h2","h3","h4","h5","h6","blockquote","pre"].contains($0.tagName().lowercased()) }
                if isContainer {
                    var output = [String](), pending = ""
                    for child in e.getChildNodes() {
                        if let element = child as? Element, ["p","div","section","table","ul","ol","h1","h2","h3","h4","h5","h6","blockquote","pre"].contains(element.tagName().lowercased()) {
                            if !pending.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty { output.append(paragraph(pending,style:style)) }
                            pending = ""
                            output += try block(child,inherited:style,depth:depth+1)
                        } else { pending += try inline(child,style:style,depth:depth+1) }
                    }
                    if !pending.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty { output.append(paragraph(pending,style:style)) }
                    return output
                }
            }
            if tag == "p" || ["div","section","article","main","body","td","th"].contains(tag) {
                let preserveEmpty = tag == "p" && css(e)["min-height"].map(Self.positiveLayoutLength) == true
                return [paragraph(try children(e,style:style,depth:depth),style:style,preserveEmpty:preserveEmpty)]
            }
            return [try inline(node,style:inherited,depth:depth+1)]
        }

        private func list(_ element: Element, style: RichMarkdownStyle, indent: Int, depth: Int) throws -> String {
            try tick(depth)
            let ordered = element.tagName().lowercased() == "ol"
            var number = Int(attr(element,"start")) ?? 1
            var lines = [String]()
            for item in element.children().array() where item.tagName().lowercased() == "li" {
                try tick(depth+1)
                var body = "", nested = [Element]()
                var checked: Bool?
                for child in item.getChildNodes() {
                    if let e = child as? Element {
                        if ["ul","ol"].contains(e.tagName().lowercased()) { nested.append(e); continue }
                        if e.tagName().lowercased() == "input" && attr(e,"type").lowercased() == "checkbox" { checked = e.hasAttr("checked"); continue }
                    }
                    body += try inline(child,style:styled(item,inherited:style),depth:depth+2)
                }
                let marker = checked.map { $0 ? "- [x] " : "- [ ] " } ?? (ordered ? "\(number). " : "- ")
                let prefix = String(repeating:" ",count:indent*4)
                lines.append(prefix+marker+body.replacingOccurrences(of:"\n",with:"\n"+prefix+"    "))
                if number < Int.max { number += 1 }
                for sub in nested { lines.append(try list(sub,style:style,indent:indent+1,depth:depth+1)) }
            }
            return lines.joined(separator:"\n")
        }

        private func table(_ element: Element, style: RichMarkdownStyle, depth: Int) throws -> String {
            try tick(depth)
            var rows = [[String]](), hasHeader = false
            let trs = try element.select("tr").array()
            guard trs.count <= 512 else { throw Failure.tooComplex }
            for tr in trs {
                let rowStyle = styled(tr, inherited: style)
                var cells = [String]()
                for cell in tr.children().array() where ["td","th"].contains(cell.tagName().lowercased()) {
                    if rows.isEmpty && cell.tagName().lowercased() == "th" { hasHeader = true }
                    if cell.hasAttr("colspan") || cell.hasAttr("rowspan") { limitations.insert("mergedTableCells") }
                    let hasNestedTable = !(try cell.select("table").array()).isEmpty
                    if hasNestedTable { limitations.insert("nestedTable") }
                    // Keep the existing limited nested-table projection; a Markdown table cannot
                    // contain another pipe table. Ordinary cell paragraphs retain their boundaries.
                    let body = hasNestedTable
                        ? try children(cell,style:styled(cell,inherited:rowStyle),depth:depth+1)
                        : try block(cell,inherited:rowStyle,depth:depth+1).joined(separator:"\n")
                    cells.append(cellLayout(cell).wrap("") + body.replacingOccurrences(of:"\n",with:"\u{2028}"))
                }
                if !cells.isEmpty { rows.append(cells) }
            }
            guard let columns = rows.map(\.count).max() else { return "" }
            // Refuse an unsupported table instead of acknowledging a silently empty projection.
            guard columns <= 64 else { throw Failure.tooComplex }
            if !hasHeader {
                var metadata = RichMarkdownStyle(); metadata.tableHeaderless = true
                rows[0][0] = metadata.wrap("") + rows[0][0]
            }
            func row(_ values: [String]) -> String { "| "+(values+Array(repeating:"",count:columns-values.count)).joined(separator:" | ")+" |" }
            return ([row(rows[0]),row(Array(repeating:"---",count:columns))]+rows.dropFirst().map(row)).joined(separator:"\n")
        }

        func markdown() throws -> String {
            guard let body = doc.body() else { throw Failure.invalidArchive }
            return try block(body,inherited:RichMarkdownStyle(),depth:0).joined(separator:"\n\n")
        }
    }
}
