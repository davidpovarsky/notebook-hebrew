#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

/// Going back on the iPhone from a new note nothing was written in: the first screen comes as it was before the note, with
/// no "Untitled" card in Recent and nothing more in the folder, not for a moment either. One written in is there.
@MainActor
final class NewNoteGoingBackTests: XCTestCase {
    private var library: URL!
    private var papers: URL { library.appendingPathComponent("Papers") }

    override func setUp() async throws {
        library = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-back-\(UUID().uuidString)").standardizedFileURL
        try FileManager.default.createDirectory(at: papers, withIntermediateDirectories: true)
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        UserDefaults.standard.set("Notes", forKey: "NotebookLibraryName")
        NotebookSettings.shared.deletesEmptyNotes = true
        Workspace.recentCardsDelay = .zero
    }

    override func tearDown() async throws {
        for key in ["NotebookLibrary", "NotebookLibraryName"] { UserDefaults.standard.removeObject(forKey: key) }
        Workspace.recentCardsDelay = .seconds(2)
        try? FileManager.default.removeItem(at: library)
    }

    private func makeWorkspace() async throws -> Workspace {
        let workspace = Workspace()
        workspace.start()
        try await until("the library was read") { workspace.hasReadLocations && workspace.reader.isIdle }
        await withCheckedContinuation { done in workspace.readFolders(to: papers, including: true) { done.resume() } }
        return workspace
    }

    private func until(_ what: String, _ condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(20)
        while !condition() {
            guard Date() < end else { return XCTFail("never: \(what)") }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    /// Goes back, then looks at what the first screen shows until well after the note has gone from the disk.
    private func goBackAndWatch(_ workspace: Workspace, _ note: URL) async throws {
        workspace.closeFile()
        var cards = 0, rows = 0
        let end = Date().addingTimeInterval(1.5)
        repeat {
            cards = max(cards, workspace.recentCardURLs.count)
            rows = max(rows, workspace.visibleChildren(of: papers).count)
            try await Task.sleep(for: .milliseconds(10))
        } while Date() < end
        XCTAssertEqual(cards, 0, "its card was on the screen you went back to")
        XCTAssertEqual(rows, 0, "it was still in its folder")
        await workspace.changeFiles { _ in }.value
        XCTAssertFalse(FileManager.default.fileExists(atPath: note.path))
    }

    func testABlankNewNoteIsNeverOnTheScreenYouGoBackTo() async throws {
        let workspace = try await makeWorkspace()
        for _ in 0..<3 {
            let made = await workspace.newNote(in: papers).value
            try await goBackAndWatch(workspace, try XCTUnwrap(made))
        }
    }

    func testABlankHandwrittenNoteIsNeverOnTheScreenYouGoBackTo() async throws {
        let workspace = try await makeWorkspace()
        let made = await workspace.newHandwrittenNote(in: papers).value
        try await goBackAndWatch(workspace, try XCTUnwrap(made))
    }

    /// The first screen is seen under the note while you swipe back from it, before you let go.
    func testTheOpenBlankNoteHasNoCardOnTheIPhone() async throws {
        try XCTSkipUnless(UIDevice.current.userInterfaceIdiom == .phone, "the iPad shows Recent beside the note")
        let workspace = try await makeWorkspace()
        _ = await workspace.newNote(in: papers).value
        XCTAssertNotNil(workspace.freshNote)
        XCTAssertEqual(workspace.recentCardURLs, [])
    }

    func testANewNoteWithTextStaysWithItsCard() async throws {
        let workspace = try await makeWorkspace()
        let made = await workspace.newNote(in: papers).value
        let note = try XCTUnwrap(made)
        workspace.editor.textView.insertText("Milk")
        workspace.closeFile()
        await workspace.changeFiles { _ in }.value
        await NoteDocument.allWritten()
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines), "Milk")
        try await until("its card was there") { workspace.recentCardURLs.count == 1 }
        XCTAssertEqual(workspace.visibleChildren(of: papers).count, 1)
    }

    /// Settings can keep notes left empty: then it is there, with its card.
    func testABlankNoteSettingsKeepIsThere() async throws {
        NotebookSettings.shared.deletesEmptyNotes = false
        defer { NotebookSettings.shared.deletesEmptyNotes = true }
        let workspace = try await makeWorkspace()
        let made = await workspace.newNote(in: papers).value
        workspace.closeFile()
        await workspace.changeFiles { _ in }.value
        XCTAssertTrue(FileManager.default.fileExists(atPath: try XCTUnwrap(made).path))
        try await until("its card was there") { workspace.recentCardURLs.count == 1 }
    }
}
#endif
