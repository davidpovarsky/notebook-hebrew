import Foundation

public extension EditorController {
    /// A source range, not the visually shortened rich text range.
    var sourceSelection: NSRange { selection }

    @discardableResult
    func selectSourceRange(_ range: NSRange) -> Bool {
        guard range.location != NSNotFound, range.location >= 0, range.length >= 0,
              range.location <= storage.length, range.length <= storage.length - range.location else { return false }
        setSelection(range)
        selectionChanged()
        return true
    }

    func supports(_ command: FormatCommand) -> Bool {
        !isReadOnly && !isWaitingForText && supportedCommands.contains(command)
    }
}
