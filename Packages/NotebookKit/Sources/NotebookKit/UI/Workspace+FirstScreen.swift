import Foundation
#if os(iOS)
import UIKit
#endif

/// The fork's own part of what the iPhone's first screen shows. `Workspace.swift` is the original's and only calls in here,
/// so that its updates merge easily; every call there is marked "Fork" and listed in CHANGES.md, "The iPhone's first screen".
extension Workspace {
    /// A new note nothing was written in yet goes when you leave it. On the iPhone its card would come in with the screen
    /// under it, pushing the folders down, and go again.
    func isBlankNewNoteOnPhone(_ url: URL) -> Bool {
        #if os(iOS)
        return UIDevice.current.userInterfaceIdiom == .phone && freshNote.map { FileNode.samePath($0, url) } == true
        #else
        return false
        #endif
    }

    /// The name of the folder Notebook makes by itself for new notes, in the app's language; nil for any other folder. Only
    /// what is shown: on disk it stays "Inbox" (or "Notes", `inboxFolder`), by which this and every other device finds it.
    func shownInboxName(_ url: URL) -> String? {
        // The names first: Move To asks for every folder there is.
        guard ["Inbox", "Notes"].contains(url.lastPathComponent), let inbox = inboxFolder,
              FileNode.samePath(inbox, url.standardizedFileURL) else { return nil }
        return inbox.lastPathComponent == "Notes" ? String(localized: "Notes", bundle: .module) : String(localized: "Inbox", bundle: .module)
    }

    func shownFolderName(_ name: String, of url: URL) -> String { shownInboxName(url) ?? name }
}
