import Foundation

public enum NoteUnlinkOutcome: Sendable {
    case removed, notThere, failed
}

/// Notes by the addresses in them, for a host that shows something Notebook doesn't have (`NotebookWorkspaceExtension`)
/// and wants the notes about it. The links in the notes are all there is: nothing is kept beside them.
extension Workspace {
    /// The notes with an address in them, newest first: from what search knows, off the main thread, with what the notes
    /// shown in an editor say now. Notes in hidden folders stay out, as they do of search.
    public func notes(with query: NoteAddressQuery, limit: Int = 100) async throws -> NoteAddressResults {
        let entries = index.byPathSnapshot
        let hidden = index.hiddenPaths
        let isReading = index.isBuilding || !index.hasBuilt
        var texts = linkSnapshot().texts
        for note in notesShown() { texts[Self.textKey(note.url)] = note.text }
        let search = Task.detached(priority: .userInitiated) { [texts] in
            try NoteAddresses.search(query, in: entries, texts: texts, hidden: hidden, isReading: isReading, limit: limit)
        }
        return try await withTaskCancellationHandler { try await search.value } onCancel: { search.cancel() }
    }

    /// A new note where New Note puts one, with a title and a beginning, open with the caret after it.
    public func newNote(titled title: String, beginning text: String) async -> URL? {
        guard let url = await newNote(title: title, text: text).value else { return nil }
        if let currentURL, FileNode.samePath(currentURL, url) { editor.focusText(atEnd: true) }
        return url
    }

    /// Whether this is a note in a location, or kept on its own, that is still there.
    public func hasNote(at url: URL) -> Bool {
        FileKind(url: url, isDirectory: false) == .note && (location(containing: url) != nil || isKept(url))
            && FileManager.default.fileExists(atPath: url.path)
    }

    /// Opens a note, at these words if it has them.
    public func openNote(_ url: URL, showing words: String? = nil) {
        guard hasNote(at: url) else { NotebookKit.beep(); return }
        if let words, !words.isEmpty { open(url, at: .words(words)) } else { open(url) }
    }

    /// Opens a link in the open note that is an extension's to open; false when it is none's.
    func openInExtension(_ address: String) -> Bool {
        let openers = linkOpeners.values.joined().filter { $0.opensLink(address) }
        guard !openers.isEmpty else { return false }
        if !openers.contains(where: { $0.openLink(address, in: self) }) { NotebookKit.beep() }
        return true
    }

    /// Takes the links to an address out of a note, leaving their words: as an edit of its text in the editor that shows
    /// it, else in its file, off the main thread. Undo puts them back.
    public func unlink(_ query: NoteAddressQuery, in url: URL) async -> NoteUnlinkOutcome {
        guard hasNote(at: url) else { return .failed }
        await linksFollowed()
        return await changeFiles { [self] follow in
            let url = follow(url)
            let name = String(localized: "Remove Link", bundle: .module)
            if let editor = editorShowing(url) {
                guard !editor.isReadOnly, !hasConflict(url) else { return .failed }
                let changes = NoteAddresses.unlinking(query, in: editor.nsText, syntax: editor.syntax)
                guard !changes.isEmpty else { return .notThere }
                guard editor.changeLinks(changes, actionName: name) else { return .failed }
                saveNote(showing: url)
                recentLinkTexts[Self.textKey(url)] = (editor.text, Date())
                return .removed
            }
            let result = await Task.detached(priority: .userInitiated) { () -> (before: String, after: String?)? in
                var before: String?
                var hadLinks = false
                let after = FileOperations.rewrite(url) { text in
                    before = text
                    let string = text as NSString
                    let changes = NoteAddresses.unlinking(query, in: string, syntax: NoteSyntax(url: url))
                    hadLinks = !changes.isEmpty
                    return hadLinks ? NoteAddresses.applying(changes, to: string) : nil
                }
                guard let before, after != nil || !hadLinks else { return nil }
                return (before, after)
            }.value
            guard let result else { return .failed }
            guard let after = result.after else { return .notThere }
            keepTodoChangeForUndo(name) { [weak self] in self?.putBack(result.before, over: after, in: url, actionName: name) }
            rewritten(url, text: after)
            return .removed
        }.value
    }

    /// Undo of `unlink` in a file, and Redo: what the note said before, if it still says what that made of it.
    private func putBack(_ before: String, over after: String, in url: URL, actionName: String) {
        // Registered now, as Undo runs: once the file is written it would count as a new change, not as Redo.
        let other = keepTodoChangeForUndo(actionName) { [weak self] in self?.putBack(after, over: before, in: url, actionName: actionName) }
        changeFiles { [self] follow in
            let url = follow(url)
            if let editor = editorShowing(url) {
                // Open by now: the editor keeps its own edit for Undo.
                other.forget()
                guard editor.text == after, !editor.isReadOnly, !hasConflict(url),
                      editor.changeLinks([(NSRange(location: 0, length: editor.nsText.length), before)], actionName: actionName) else { return beep() }
                saveNote(showing: url)
                return
            }
            let written = await Task.detached(priority: .userInitiated) { FileOperations.rewrite(url) { $0 == after ? before : nil } }.value
            guard let written else {
                other.forget()
                return beep()
            }
            rewritten(url, text: written)
        }
    }

    private func hasConflict(_ url: URL) -> Bool {
        NoteDocument.documents(atOrInside: url).contains { $0.conflict != nil }
    }

    /// Search reads a note again, and until it has, goes by this text.
    private func rewritten(_ url: URL, text: String) {
        recentLinkTexts[Self.textKey(url)] = (text, Date())
        if isKept(url) {
            index.refreshFiles([url])
        } else {
            index.refresh(folders: [url.deletingLastPathComponent()], locations: locations)
        }
    }

    private static func textKey(_ url: URL) -> String {
        HiddenFolders.withoutPrivate(url.standardizedFileURL.path)
    }
}
