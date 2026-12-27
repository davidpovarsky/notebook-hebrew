import Foundation

/// Add-ons on the text selected: from its menu and from the bar above the keyboard.
extension EditorController {
    /// The words in a range as they read in the note, without their Markdown, a line for each of its lines; code as it
    /// is written. Nil where there are none, as with only a picture selected.
    func readableText(in range: NSRange) -> String? {
        guard range.length > 0, range.upperBound <= storage.length else { return nil }
        let string = storage.string as NSString
        let lines = document.lines.compactMap { line -> String? in
            // A line the range only touches at its end isn't in it.
            let shared = NSIntersectionRange(line.range, range)
            guard shared.length > 0 || (line.range.length == 0 && NSLocationInRange(line.range.location, range)) else { return nil }
            if case .fence = line.kind { return nil }
            if case .code = line.kind { return string.substring(with: shared).trimmingCharacters(in: .newlines) }
            return NotePoints.plain(line, in: string, within: range)
        }
        let text = lines.joined(separator: "\n").trimmingCharacters(in: .whitespacesAndNewlines)
        return text.isEmpty ? nil : text
    }

    /// Opens the window's add-ons with the words selected, or without any where nothing is.
    func openAddOns() {
        delegate?.editorOpenAddOns(self, text: readableText(in: selection))
    }
}
