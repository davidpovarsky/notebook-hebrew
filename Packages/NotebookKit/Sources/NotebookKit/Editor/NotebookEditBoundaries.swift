import Foundation

extension MarkdownEditing {
    // A shared prefix can end before a vowel mark or a shared suffix can start
    // inside a joined emoji. Undo needs a complete character on both sides.
    static func keepWholeCharacters(_ old: NSString, _ new: NSString, prefix: inout Int, suffix: inout Int) {
        // NSString can report CR and LF separately even though Swift treats the pair as one character.
        func splitsCRLF(_ text: NSString, _ offset: Int) -> Bool {
            offset > 0 && offset < text.length && text.character(at: offset - 1) == 13 && text.character(at: offset) == 10
        }
        func start(_ text: NSString, _ offset: Int) -> Int {
            if splitsCRLF(text, offset) { return offset - 1 }
            return offset == text.length ? offset : text.rangeOfComposedCharacterSequence(at: offset).location
        }
        func trailing(_ text: NSString, _ count: Int) -> Int {
            if splitsCRLF(text, text.length - count) { return count - 1 }
            return count == text.length ? count : text.length - text.rangeOfComposedCharacterSequence(at: text.length - count - 1).upperBound
        }
        while prefix > 0 {
            let safe = min(start(old, prefix), start(new, prefix))
            guard safe < prefix else { break }
            prefix = safe
        }
        while suffix > 0 {
            let safe = min(trailing(old, suffix), trailing(new, suffix))
            guard safe < suffix else { break }
            suffix = safe
        }
    }
}
