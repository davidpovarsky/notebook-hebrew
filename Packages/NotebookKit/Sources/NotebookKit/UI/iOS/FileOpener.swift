#if os(iOS)
import ObjectiveC
import UIKit
import UniformTypeIdentifiers

/// Open File on iPhone and iPad: the Files app's picker for one file or several, opened in place, from wherever they
/// are (`Workspace.openChosen`). The way in for apps that give other apps single files but no folders, such as
/// Nextcloud. Shown from UIKit, so the ⋯ menus, ⌘O and the welcome screen all reach the same picker, which SwiftUI's
/// file importer can't share with the folder picker on the same screen.
@MainActor
enum FileOpener {
    private static var delegateKey: UInt8 = 0

    static func choose(for workspace: Workspace) {
        let picker = makePicker { urls in
            if !urls.isEmpty { workspace.openChosen(urls) }
        }
        Task { _ = await FolderAccess.present(picker) }
    }

    /// UIKit keeps its delegate weakly. Each live picker must retain its own
    /// answer, so opening a second picker cannot disconnect the first one.
    static func makePicker(onPick: @escaping ([URL]) -> Void) -> UIDocumentPickerViewController {
        let picker = UIDocumentPickerViewController(forOpeningContentTypes: [.item], asCopy: false)
        picker.allowsMultipleSelection = true
        let pick = FilesPick(onPick)
        picker.delegate = pick
        objc_setAssociatedObject(picker, &delegateKey, pick, .OBJC_ASSOCIATION_RETAIN_NONATOMIC)
        return picker
    }
}

/// The picker's one answer: the files chosen, none for Cancel.
@MainActor
private final class FilesPick: NSObject, UIDocumentPickerDelegate {
    private var done: (([URL]) -> Void)?

    init(_ done: @escaping ([URL]) -> Void) {
        self.done = done
    }

    func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        finish(urls)
    }

    func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
        finish([])
    }

    private func finish(_ urls: [URL]) {
        let answer = done
        done = nil
        answer?(urls)
    }
}
#endif
