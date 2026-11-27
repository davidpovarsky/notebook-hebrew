#if os(macOS)
import AppKit
#else
import UIKit
#endif

/// A note follows the language of each paragraph, independently of the interface language. In particular, a
/// checklist's hidden `x`, a callout's type and a link's address must not make Hebrew prose read left to right.
enum NoteTextDirection {
    static func firstStrong(in text: String) -> NSWritingDirection {
        for scalar in text.unicodeScalars {
            switch scalar.value {
            case 0x200E, 0x202A, 0x202D, 0x2066: return .leftToRight
            case 0x200F, 0x061C, 0x202B, 0x202E, 0x2067: return .rightToLeft
            default: break
            }
            // Numbers, punctuation, emoji and combining vowel marks do not establish a paragraph's direction.
            switch scalar.properties.generalCategory {
            case .uppercaseLetter, .lowercaseLetter, .titlecaseLetter, .modifierLetter, .otherLetter:
                switch scalar.value {
                case 0x0590...0x08FF, 0xFB1D...0xFDFF, 0xFE70...0xFEFF,
                     0x10800...0x10FFF, 0x1E800...0x1EDFF, 0x1EE00...0x1EEFF:
                    return .rightToLeft
                default: return .leftToRight
                }
            default: continue
            }
        }
        return .natural
    }

    /// The visible prose of a parsed line, with syntax, addresses and inline code left out. This reads only the
    /// line being styled, so typing in a long note does not inspect the rest of the document.
    static func paragraph(_ line: MarkdownLine, in text: NSString) -> NSWritingDirection {
        guard line.content.length > 0, line.content.upperBound <= text.length else { return .natural }
        var skipped = line.spans.flatMap(\.markers)
        for span in line.spans {
            switch span.kind {
            case .code, .autolink, .image, .math, .todoMark: skipped.append(span.range)
            default: break
            }
        }
        // The type in `[!note]` is syntax, not part of a callout's title.
        let content = text.substring(with: line.content)
        if content.hasPrefix("[!"), let end = content.firstIndex(of: "]") {
            skipped.append(NSRange(location: line.content.location, length: content[..<content.index(after: end)].utf16.count))
        }
        var start = line.content.location
        for range in skipped.sorted(by: { $0.location < $1.location }) {
            let range = NSIntersectionRange(range, line.content)
            guard range.length > 0 else { continue }
            if range.location > start {
                let direction = firstStrong(in: text.substring(with: NSRange(location: start, length: range.location - start)))
                if direction != .natural { return direction }
            }
            start = max(start, range.upperBound)
        }
        if start < line.content.upperBound {
            let direction = firstStrong(in: text.substring(with: NSRange(location: start, length: line.content.upperBound - start)))
            if direction != .natural { return direction }
        }
        return firstStrong(in: content)
    }

    /// An inline program or address retains its logical punctuation inside a Hebrew sentence. Embedding leaves
    /// Hebrew inside a quoted string readable; an override would reverse those letters.
    static let leftToRightEmbedding = [NSWritingDirection.leftToRight.rawValue | NSWritingDirectionFormatType.embedding.rawValue]
}
