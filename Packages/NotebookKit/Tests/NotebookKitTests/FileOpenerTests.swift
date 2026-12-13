#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

@MainActor
final class FileOpenerTests: XCTestCase {
    func testEachLivePickerKeepsItsOwnSelectionDelegate() throws {
        var firstResults: [[URL]] = []
        var secondResults: [[URL]] = []
        let first = FileOpener.makePicker { firstResults.append($0) }
        let second = FileOpener.makePicker { secondResults.append($0) }
        let firstURL = URL(fileURLWithPath: "/tmp/first-note.md")
        let secondURL = URL(fileURLWithPath: "/tmp/second-note.md")

        let firstDelegate = try XCTUnwrap(first.delegate)
        let secondDelegate = try XCTUnwrap(second.delegate)
        XCTAssertFalse((firstDelegate as AnyObject) === (secondDelegate as AnyObject))
        XCTAssertTrue(first.allowsMultipleSelection)
        XCTAssertTrue(second.allowsMultipleSelection)

        firstDelegate.documentPicker?(first, didPickDocumentsAt: [firstURL])
        secondDelegate.documentPicker?(second, didPickDocumentsAt: [secondURL])
        XCTAssertEqual(firstResults, [[firstURL]])
        XCTAssertEqual(secondResults, [[secondURL]])

        // A late callback cannot open the same selection twice.
        firstDelegate.documentPicker?(first, didPickDocumentsAt: [firstURL])
        XCTAssertEqual(firstResults, [[firstURL]])
        XCTAssertEqual(secondResults, [[secondURL]])
    }

    func testCancellationIsTerminalAndReleasesCompletionOwner() throws {
        weak var retainedOwner: CompletionOwner?
        var results: [[URL]] = []
        let picker: UIDocumentPickerViewController
        do {
            let owner = CompletionOwner()
            retainedOwner = owner
            picker = FileOpener.makePicker { urls in
                owner.didComplete = true
                results.append(urls)
            }
        }
        XCTAssertNotNil(retainedOwner)
        let delegate = try XCTUnwrap(picker.delegate)

        delegate.documentPickerWasCancelled?(picker)
        XCTAssertEqual(results, [[]])
        XCTAssertNil(retainedOwner)

        // The picker/delegate may still be retained during dismissal.
        delegate.documentPickerWasCancelled?(picker)
        delegate.documentPicker?(picker, didPickDocumentsAt: [URL(fileURLWithPath: "/tmp/late.md")])
        XCTAssertEqual(results, [[]])
    }
}

private final class CompletionOwner {
    var didComplete = false
}
#endif
