#if os(macOS)
import AppKit
#else
import UIKit
#endif
import NotesRichImport

/// Rich import is a bounded data extension of the native text editor, not a WebView.
@MainActor
enum RichStyleRenderer {
    private static func color(_ hex: String?) -> NSColor? {
        guard let hex, (hex.count == 6 || hex.count == 8), let raw = UInt64(hex, radix: 16) else { return nil }
        let rgba = hex.count == 6 ? (raw << 8) | 255 : raw
        return NSColor(red: CGFloat((rgba >> 24) & 255) / 255, green: CGFloat((rgba >> 16) & 255) / 255,
                       blue: CGFloat((rgba >> 8) & 255) / 255, alpha: CGFloat(rgba & 255) / 255)
    }

    static func apply(_ style: RichMarkdownStyle, to text: NSMutableAttributedString, range: NSRange) {
        guard range.length > 0, range.upperBound <= text.length, style.validated() != nil else { return }
        if let color = color(style.foreground) { text.addAttribute(.foregroundColor, value: color, range: range) }
        if let color = color(style.background) { text.addAttribute(.backgroundColor, value: color, range: range) }
        if let value = style.underline { text.addAttribute(.underlineStyle, value: value ? NSUnderlineStyle.single.rawValue : 0, range: range) }
        if let value = style.strike { text.addAttribute(.strikethroughStyle, value: value ? NSUnderlineStyle.single.rawValue : 0, range: range) }
        if style.direction == "rtl" || style.direction == "ltr" {
            let direction = style.direction == "rtl" ? NSWritingDirection.rightToLeft : .leftToRight
            text.addAttribute(.writingDirection, value: [direction.rawValue | NSWritingDirectionFormatType.embedding.rawValue], range: range)
        }
        if style.fontFamily != nil || style.fontSize != nil || style.bold != nil || style.italic != nil {
            text.enumerateAttribute(.font, in: range) { value, run, _ in
                guard let existing = value as? NSFont else { return }
                let size = style.fontSize.map { CGFloat($0) } ?? existing.pointSize
                var font = existing.resized(size)
                if let name = style.fontFamily {
                    if name.hasPrefix(".AppleSystem") || name.hasPrefix("UICTFontTextStyle") {
                        font = NSFont.systemFont(ofSize: size)
                    } else if let named = NSFont(name: name, size: size) { font = named }
                }
                #if os(macOS)
                var traits = font.fontDescriptor.symbolicTraits
                if let bold = style.bold { if bold { traits.insert(.bold) } else { traits.remove(.bold) } }
                if let italic = style.italic { if italic { traits.insert(.italic) } else { traits.remove(.italic) } }
                font = NSFont(descriptor: font.fontDescriptor.withSymbolicTraits(traits), size: size) ?? font
                #else
                var traits = font.fontDescriptor.symbolicTraits
                if let bold = style.bold { if bold { traits.insert(.traitBold) } else { traits.remove(.traitBold) } }
                if let italic = style.italic { if italic { traits.insert(.traitItalic) } else { traits.remove(.traitItalic) } }
                if let descriptor = font.fontDescriptor.withSymbolicTraits(traits) { font = UIFont(descriptor: descriptor, size: size) }
                #endif
                text.addAttribute(.font, value: font, range: run)
                if style.fontSize != nil { text.addAttribute(.baselineOffset, value: 0, range: run) }
            }
        }
    }

    static func paragraph(_ style: RichMarkdownStyle, into target: NSMutableParagraphStyle,
                          automaticDirection: NSWritingDirection = .natural) {
        switch style.direction {
        case "rtl": target.baseWritingDirection = .rightToLeft
        case "ltr": target.baseWritingDirection = .leftToRight
        case "auto": target.baseWritingDirection = automaticDirection
        default: break
        }
        switch style.alignment {
        case "left": target.alignment = .left
        case "right": target.alignment = .right
        case "center": target.alignment = .center
        case "justify": target.alignment = .justified
        case "start": target.alignment = target.baseWritingDirection == .rightToLeft ? .right : .left
        case "end": target.alignment = target.baseWritingDirection == .rightToLeft ? .left : .right
        default: break
        }
        if let size = style.fontSize, style.paragraph == true {
            // Imported fonts may be larger than Notebook's normal fixed line height.
            let height = max(target.minimumLineHeight, CGFloat(size) * 1.25)
            target.minimumLineHeight = height; target.maximumLineHeight = height
        }
        if let spacing = style.spacingBefore { target.paragraphSpacingBefore = CGFloat(spacing) }
        if let spacing = style.spacingAfter { target.paragraphSpacing = CGFloat(spacing) }
    }

    static func paragraphStyle(in spans: [InlineSpan], fallbackToFirstRun: Bool = false) -> RichMarkdownStyle? {
        let styles = spans.compactMap { span -> RichMarkdownStyle? in
            if case .richStyle(let style) = span.kind { return style }
            return nil
        }
        return styles.first(where: { $0.paragraph == true }) ??
            (fallbackToFirstRun ? styles.first(where: { $0.direction != nil || $0.alignment != nil }) : nil)
    }

    static func applyCellParagraph(in spans: [InlineSpan], to text: NSMutableAttributedString) {
        guard text.length > 0, let style = paragraphStyle(in: spans, fallbackToFirstRun: true) else { return }
        let paragraphStyle = NSMutableParagraphStyle()
        // Resolve automatic alignment from the displayed cell, after its hidden
        // rich metadata has been removed by the original inline renderer.
        paragraphStyle.baseWritingDirection = NoteTextDirection.firstStrong(in: text.string)
        paragraph(style, into: paragraphStyle, automaticDirection: paragraphStyle.baseWritingDirection)
        text.addAttribute(.paragraphStyle, value: paragraphStyle, range: NSRange(location: 0, length: text.length))
    }
}
