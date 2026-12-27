import Foundation

enum NotebookLinkDeletion {
    static func backwardLink(at caret: Int, in line: MarkdownLine) -> InlineSpan? {
        line.spans.first {
            guard case .link = $0.kind else { return false }
            return caret == $0.content.location || (caret > $0.content.upperBound && caret <= $0.range.upperBound)
        }
    }

    static func neighbor(of link: InlineSpan, forward: Bool, in line: MarkdownLine, text: NSString,
                         isAtomic: (InlineSpan) -> Bool) -> NSRange {
        let edge = forward ? link.range.upperBound : link.range.location
        if let adjacent = line.spans.first(where: {
            guard case .link = $0.kind else { return false }
            return forward ? $0.range.location == edge : $0.range.upperBound == edge
        }) {
            guard adjacent.content.length > 0 else { return adjacent.range }
            let index = forward ? adjacent.content.location : adjacent.content.upperBound - 1
            return character(in: text, at: index, within: adjacent.content, line: line, isAtomic: isAtomic)
        }
        let bounds = forward ? NSRange(location: edge, length: line.range.upperBound - edge)
                             : NSRange(location: line.range.location, length: edge - line.range.location)
        return character(in: text, at: forward ? edge : edge - 1, within: bounds, line: line, isAtomic: isAtomic)
    }

    // A combining mark just after the closing punctuation can belong to the same
    // composed sequence. Never extend the deletion into the link's syntax.
    static func character(in text: NSString, at index: Int, within bounds: NSRange,
                          line: MarkdownLine, isAtomic: (InlineSpan) -> Bool) -> NSRange {
        var removed = text.rangeOfComposedCharacterSequence(at: index)
        // Deleting through hidden punctuation must follow the same object rules as a direct Delete.
        for span in line.spans where NSLocationInRange(index, span.range) {
            if isAtomic(span) { return span.range }
            if case .escape = span.kind { removed = NSUnionRange(removed, span.range) }
        }
        return NSIntersectionRange(removed, bounds)
    }
}
