#if ITORAH_BOARD
import XCTest
@testable import NotebookKit

@MainActor
final class NotebookBoardTests: XCTestCase {
    func testBoardLinkKeepsIdentityAndLeavesOtherLinksAlone() {
        let id = UUID()
        let url = URL(string: "itorah://board/\(id.uuidString.lowercased())")!
        XCTAssertTrue(NotebookBoardLinks.markdown(id).contains("](\(url.absoluteString))"))
        XCTAssertFalse(NotebookBoardLinks.route(URL(string: "https://example.org")!))
        XCTAssertFalse(NotebookBoardLinks.route(URL(string: "itorah://note/\(id)")!))
        XCTAssertTrue(NotebookBoardLinks.route(url))
        XCTAssertEqual(NotebookBoardLinks.shared.routeID, id)
        NotebookBoardLinks.shared.routeID = nil
    }
}
#endif
