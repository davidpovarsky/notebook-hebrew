import XCTest
@testable import NotebookKit

final class NotesSyncTransportReceiptTests: XCTestCase {
    private let route = #"{"kind":"notebook-notes-connection-v1","nonce":"077B6403-8F96-4C2B-B58C-0A7A9D42CD13"}"#
    private let host = "com.davidpovarsky.NotebookHebrew"

    private func match(_ payload: String? = nil, stored: String? = nil,
                       action: String = "notebook.notes-sync.connection",
                       source: String? = nil, name: String? = "Notebook Notes Sync",
                       status: String = "acknowledged", cleanup: String = "removed") -> Bool {
        NotesSyncTransportReceipt.matches(payload: payload ?? route, storedPayload: stored ?? route,
            action: action, sourceApp: source ?? host, hostBundleID: host, shortcutName: name,
            status: status, cleanup: cleanup)
    }

    func testExactAcknowledgedConnectionAndReplay() {
        XCTAssertTrue(match())
        XCTAssertTrue(match(status: "completed"))
        XCTAssertTrue(match(action: "notebook.notes-sync.start"))
        XCTAssertTrue(match(action: "notebook.notes-sync.resume"))
        XCTAssertTrue(match(action: "notebook.notes-sync.nextBatch"))
    }
    func testForeignOrUnreceivedOrUncleanRequestRejected() {
        XCTAssertFalse(match(action: "other.action"))
        XCTAssertFalse(match(source: "other.host"))
        XCTAssertFalse(match(name: "Notebook Notes Resume"))
        XCTAssertFalse(match(name: nil))
        XCTAssertFalse(match(status: "scheduled"))
        XCTAssertFalse(match(status: "failed"))
        XCTAssertFalse(match(status: "cancelled"))
        XCTAssertFalse(match(cleanup: "removing"))
    }
    func testDifferentPayloadAndOversizeRejected() {
        XCTAssertFalse(match(route.replacingOccurrences(of: "077B6403", with: "077B6404")))
        XCTAssertFalse(match(stored: route + " "))
        XCTAssertFalse(match(""))
        let large = String(repeating: "a", count: 65537)
        XCTAssertFalse(match(large, stored: large))
    }
}
