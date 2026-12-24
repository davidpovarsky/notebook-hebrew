import Foundation

/// An address looked for in notes, however it is written there: `matches` says whether a link's address is it.
public struct NoteAddressQuery: Sendable {
    /// Every link looked for has this in it, so notes without it aren't read any further.
    public var mark: String
    public var matches: @Sendable (String) -> Bool
    /// Names that count when they stand in round brackets without a link, as in "(Genesis 1:1)".
    public var citations: [String]

    public init(mark: String, citations: [String] = [], matches: @escaping @Sendable (String) -> Bool) {
        self.mark = mark
        self.citations = citations
        self.matches = matches
    }
}

/// A note with the address in it.
public struct NoteAddressHit: Sendable, Equatable {
    public var url: URL
    public var title: String
    public var modified: Date?
    /// The note is about the address: its text starts with the link, alone on its line.
    public var isSubject: Bool
    /// There is a link to take out. An address written bare, or a name in brackets, is the note's own words.
    public var canUnlink: Bool
    /// The words of the link or citation, as they read.
    public var shown: String
    /// The line it is in, as it reads.
    public var line: String
    /// For a note about the address, how the text after the link starts.
    public var text: String
}

public struct NoteAddressResults: Sendable {
    public var hits: [NoteAddressHit]
    /// Notes may be missing: search is still reading, or a note's text isn't on this device.
    public var isPartial: Bool
    /// There were more than asked for; these are the newest.
    public var reachedLimit: Bool
}

enum TextChanges {
    /// Changes in the order to make them, from the last back, so the ranges before stay where they are. Nil when two
    /// overlap or one is outside the text: the second would then replace words it wasn't meant for.
    static func lastFirst(_ changes: [(range: NSRange, replacement: String)], length: Int) -> [(range: NSRange, replacement: String)]? {
        let sorted = changes.sorted { ($0.range.location, $0.range.upperBound) > ($1.range.location, $1.range.upperBound) }
        guard sorted.allSatisfy({ $0.range.location >= 0 && $0.range.length >= 0 && $0.range.upperBound <= length }),
              zip(sorted, sorted.dropFirst()).allSatisfy({ $1.range.upperBound <= $0.range.location }) else { return nil }
        return sorted
    }
}

enum NoteAddresses {
    private static let longestExcerpt = 280

    /// The notes with the address in them, newest first. `texts`: what notes say now, by path, where that is newer than
    /// what the index read.
    static func search(_ query: NoteAddressQuery, in entries: [String: SearchIndex.Entry], texts: [String: String],
                       hidden: [String], isReading: Bool, limit: Int) throws -> NoteAddressResults {
        struct Candidate {
            var url: URL
            var modified: Date?
            var text: String
        }
        var texts = texts
        var candidates: [Candidate] = []
        var isPartial = isReading
        let needles = [query.mark].map(SearchIndex.fold) + query.citations.map { SearchIndex.fold("(\($0))") }
        func consider(_ url: URL, _ modified: Date?, _ text: String, _ folded: String) {
            guard needles.contains(where: { SearchIndex.offset(of: $0, in: folded) != nil }) else { return }
            candidates.append(Candidate(url: url, modified: modified, text: text))
        }
        for entry in entries.values where entry.kind == .note {
            try Task.checkCancellation()
            let newer = texts.removeValue(forKey: HiddenFolders.withoutPrivate(entry.path))
            guard !SearchIndex.isHidden(entry.path, in: hidden) else { continue }
            if let newer {
                consider(entry.url, entry.modified, newer, SearchIndex.fold(newer))
            } else if let text = entry.text, let folded = entry.folded {
                consider(entry.url, entry.modified, text, folded)
            } else {
                isPartial = true
            }
        }
        // Made a moment ago, before the index read their folder.
        let now = Date()
        for (path, text) in texts where !SearchIndex.isHidden(path, in: hidden) {
            consider(URL(fileURLWithPath: path), now, text, SearchIndex.fold(text))
        }
        candidates.sort { ($0.modified ?? .distantPast, $1.url.path) > ($1.modified ?? .distantPast, $0.url.path) }
        var hits: [NoteAddressHit] = []
        for candidate in candidates {
            try Task.checkCancellation()
            guard let hit = hit(query, in: candidate.text, of: candidate.url, modified: candidate.modified) else { continue }
            guard hits.count < limit else { return NoteAddressResults(hits: hits, isPartial: isPartial, reachedLimit: true) }
            hits.append(hit)
        }
        return NoteAddressResults(hits: hits, isPartial: isPartial, reachedLimit: false)
    }

    static func hit(_ query: NoteAddressQuery, in text: String, of url: URL, modified: Date?) -> NoteAddressHit? {
        let string = text as NSString
        let syntax = NoteSyntax(url: url)
        let document = MarkdownParser.parse(string, syntax: syntax)
        let first = document.lines.firstIndex { !isBesideText($0.kind) }
        var hit = NoteAddressHit(url: url, title: url.deletingPathExtension().lastPathComponent, modified: modified,
                                 isSubject: false, canUnlink: false, shown: "", line: "", text: "")
        var isFound = false
        for (index, line) in document.lines.enumerated() {
            for span in line.spans where address(of: span).map(query.matches) == true {
                if !isFound {
                    isFound = true
                    hit.shown = plain(string.substring(with: span.content), syntax)
                    hit.line = excerpt(plain(string.substring(with: line.content), syntax))
                }
                if replacement(for: span, in: string, query) != nil { hit.canUnlink = true }
                if index == first, isTextOrHeading(line.kind),
                   string.substring(with: line.content).trimmingCharacters(in: .whitespaces) == string.substring(with: span.range) {
                    hit.isSubject = true
                }
            }
        }
        if hit.isSubject, let first {
            hit.text = opening(of: document.lines.dropFirst(first + 1), in: string, syntax)
        }
        if !isFound {
            for line in document.lines where !isBesideText(line.kind) && !isCode(line.kind) {
                let words = string.substring(with: line.content)
                guard let name = query.citations.first(where: { words.contains("(\($0))") }) else { continue }
                isFound = true
                hit.shown = name
                hit.line = excerpt(plain(words, syntax))
                break
            }
        }
        return isFound ? hit : nil
    }

    /// The changes that take the links to the address out of a note and leave their words. They delete what is around
    /// the words rather than replace the whole link: links can be in one another, and whole ones would overlap.
    static func unlinking(_ query: NoteAddressQuery, in string: NSString, syntax: NoteSyntax) -> [(range: NSRange, replacement: String)] {
        MarkdownParser.parse(string, syntax: syntax).lines.flatMap(\.spans).flatMap { span -> [(range: NSRange, replacement: String)] in
            guard address(of: span).map(query.matches) == true, replacement(for: span, in: string, query) != nil else { return [] }
            return [NSRange(location: span.range.location, length: span.content.location - span.range.location),
                    NSRange(location: span.content.upperBound, length: span.range.upperBound - span.content.upperBound)]
                .filter { $0.length > 0 }.map { ($0, "") }
        }
    }

    /// The text with the changes made; nil when they can't all be made as they are meant (`TextChanges.lastFirst`).
    static func applying(_ changes: [(range: NSRange, replacement: String)], to string: NSString) -> String? {
        guard let changes = TextChanges.lastFirst(changes, length: string.length) else { return nil }
        let result = NSMutableString(string: string)
        for change in changes {
            result.replaceCharacters(in: change.range, with: change.replacement)
        }
        return result as String
    }

    /// The words a link leaves behind; nil when they are the address itself, which would still lead there.
    private static func replacement(for span: InlineSpan, in string: NSString, _ query: NoteAddressQuery) -> String? {
        guard case .link = span.kind else { return nil }
        let words = string.substring(with: span.content)
        return query.matches(words) ? nil : words
    }

    private static func address(of span: InlineSpan) -> String? {
        switch span.kind {
        case .link(let destination): destination
        case .autolink(let url): url
        default: nil
        }
    }

    private static func opening(of lines: ArraySlice<MarkdownLine>, in string: NSString, _ syntax: NoteSyntax) -> String {
        var text = ""
        for line in lines where !isBesideText(line.kind) {
            let words = plain(string.substring(with: line.content), syntax)
            guard !words.isEmpty else { continue }
            text += (text.isEmpty ? "" : "\n") + words
            if text.count >= longestExcerpt { break }
        }
        return excerpt(text)
    }

    private static func excerpt(_ text: String) -> String {
        text.count > longestExcerpt ? String(text.prefix(longestExcerpt)) + "…" : text
    }

    private static func plain(_ text: String, _ syntax: NoteSyntax) -> String {
        syntax == .asciidoc ? SearchIndex.plainAsciiDoc(text) : SearchIndex.plainMarkdown(text)
    }

    private static func isBesideText(_ kind: LineKind) -> Bool {
        switch kind {
        case .blank, .frontmatter, .frontmatterDelimiter, .comment, .markup, .fence, .mathDelimiter, .tableDelimiter, .thematicBreak: true
        default: false
        }
    }

    private static func isCode(_ kind: LineKind) -> Bool {
        switch kind {
        case .code, .math: true
        default: false
        }
    }

    private static func isTextOrHeading(_ kind: LineKind) -> Bool {
        switch kind {
        case .paragraph, .heading: true
        default: false
        }
    }
}
