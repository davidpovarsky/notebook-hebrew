import Foundation
import NotebookKit
import XCTest

final class NotesSyncTriggerBudgetTests: XCTestCase {
    private func receipt(session: String = "session-a", count: Int = 100, epoch: Int,
                         attempts: Int = 1, time: TimeInterval) -> NotesSyncTriggerBudget.Receipt {
        .init(key: "\(session)|\(epoch)|\(count)", requestID: "request-\(epoch)",
              sessionID: session, leaseEpoch: epoch, committedCount: count,
              sdkRequestID: nil, attempts: attempts, updatedAt: Date(timeIntervalSince1970: time))
    }

    func testAttemptsAcrossEpochsKeepBackoffAndThreeAttemptLimit() {
        let first = receipt(epoch: 7, time: 1_000)
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [first], sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 1_009)),
            .waitUntil(Date(timeIntervalSince1970: 1_010)))
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [first], sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 1_010)), .allowed)

        let second = receipt(epoch: 8, time: 1_010)
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [first, second], sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 1_029)),
            .waitUntil(Date(timeIntervalSince1970: 1_030)))
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [first, second], sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 1_030)), .allowed)

        let third = receipt(epoch: 9, time: 1_030)
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [first, second, third], sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 9_999)), .exhausted,
            "A new lease must not create another three-attempt budget")
    }

    func testOnlyCommittedProgressOrAnotherSessionChangesBudgetScope() {
        let exhausted = [receipt(epoch: 7, attempts: 3, time: 1_000)]
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: exhausted, sessionID: "session-a",
            committedCount: 100, now: Date(timeIntervalSince1970: 9_999)), .exhausted)
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: exhausted, sessionID: "session-a",
            committedCount: 101, now: Date(timeIntervalSince1970: 1_001)), .allowed)
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: exhausted, sessionID: "session-b",
            committedCount: 100, now: Date(timeIntervalSince1970: 1_001)), .allowed)
    }

    func testOlderSDKRecoveryPreservesAttemptTimeAndInstalledReceiptShape() throws {
        // Same keys as the previously shipped private Codable host receipt.
        let installed = Data(#"{"session-a|7|100":{"key":"session-a|7|100","requestID":"request-7","sessionID":"session-a","leaseEpoch":7,"committedCount":100,"sdkRequestID":"sdk-old","attempts":2,"updatedAt":50}}"#.utf8)
        let decoded = try JSONDecoder().decode([String: NotesSyncTriggerBudget.Receipt].self, from: installed)
        var recovered = try XCTUnwrap(decoded["session-a|7|100"])
        let attemptedAt = Date(timeIntervalSinceReferenceDate: 50)
        recovered.recoverSDKRequest(id: "sdk-recovered", createdAt: Date(timeIntervalSinceReferenceDate: 10), matchingCount: 1)
        XCTAssertEqual(recovered.attempts, 2)
        XCTAssertEqual(recovered.updatedAt, attemptedAt,
            "An older SDK row must not shorten the newer failed attempt's backoff")
        XCTAssertEqual(recovered.requestID, "request-7")
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [recovered], sessionID: "session-a",
            committedCount: 100, now: attemptedAt.addingTimeInterval(19)), .waitUntil(attemptedAt.addingTimeInterval(20)))
        recovered.recoverSDKRequest(id: "sdk-recovered", createdAt: Date(timeIntervalSinceReferenceDate: 10), matchingCount: 1)
        XCTAssertEqual(recovered.attempts, 2, "Recovering the same send again must not increment attempts")
        recovered.recoverSDKRequest(id: "sdk-newer", createdAt: attemptedAt.addingTimeInterval(5), matchingCount: 3)
        XCTAssertEqual(recovered.updatedAt, attemptedAt.addingTimeInterval(5))
        XCTAssertEqual(NotesSyncTriggerBudget.admission(receipts: [recovered], sessionID: "session-a",
            committedCount: 100, now: attemptedAt.addingTimeInterval(100)), .exhausted)
    }
}
