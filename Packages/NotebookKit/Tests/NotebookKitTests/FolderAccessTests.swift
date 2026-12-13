#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

@MainActor
final class FolderAccessTests: XCTestCase {
    func testEachFolderPickerKeepsItsOwnSelectionDelegate() throws {
        let firstFolder = URL(fileURLWithPath: "/tmp/first-folder", isDirectory: true)
        let secondFolder = URL(fileURLWithPath: "/tmp/second-folder", isDirectory: true)
        var firstResults: [URL?] = []
        var secondResults: [URL?] = []
        let first = FolderAccess.makeFolderPicker(at: firstFolder) { firstResults.append($0) }
        let second = FolderAccess.makeFolderPicker(at: secondFolder) { secondResults.append($0) }

        let firstDelegate = try XCTUnwrap(first.delegate)
        let secondDelegate = try XCTUnwrap(second.delegate)
        XCTAssertFalse((firstDelegate as AnyObject) === (secondDelegate as AnyObject))
        XCTAssertEqual(first.directoryURL, firstFolder)
        XCTAssertEqual(second.directoryURL, secondFolder)
        XCTAssertFalse(first.allowsMultipleSelection)
        XCTAssertFalse(second.allowsMultipleSelection)

        // The second picker must not disconnect a first request that still awaits its answer.
        firstDelegate.documentPicker?(first, didPickDocumentsAt: [firstFolder])
        secondDelegate.documentPickerWasCancelled?(second)
        XCTAssertEqual(firstResults, [firstFolder])
        XCTAssertEqual(secondResults.count, 1)
        XCTAssertNil(secondResults[0])

        // Dismissal callbacks cannot turn a completed choice into a second answer.
        firstDelegate.documentPickerWasCancelled?(first)
        secondDelegate.documentPicker?(second, didPickDocumentsAt: [secondFolder])
        XCTAssertEqual(firstResults, [firstFolder])
        XCTAssertEqual(secondResults.count, 1)
        XCTAssertNil(secondResults[0])
    }

    func testFolderPickerCancellationIsTerminalAndReleasesCompletionOwner() throws {
        weak var retainedOwner: FolderCompletionOwner?
        var callbacks = 0
        let picker: UIDocumentPickerViewController
        do {
            let owner = FolderCompletionOwner()
            retainedOwner = owner
            picker = FolderAccess.makeFolderPicker(at: URL(fileURLWithPath: "/tmp/folder", isDirectory: true)) { _ in
                owner.didComplete = true
                callbacks += 1
            }
        }
        XCTAssertNotNil(retainedOwner)
        let delegate = try XCTUnwrap(picker.delegate)
        delegate.documentPickerWasCancelled?(picker)
        XCTAssertEqual(callbacks, 1)
        XCTAssertNil(retainedOwner)

        // UIKit can retain the picker and its delegate until dismissal finishes.
        delegate.documentPickerWasCancelled?(picker)
        delegate.documentPicker?(picker, didPickDocumentsAt: [URL(fileURLWithPath: "/tmp/late-folder")])
        XCTAssertEqual(callbacks, 1)
    }
}

private final class FolderCompletionOwner {
    var didComplete = false
}
#endif
