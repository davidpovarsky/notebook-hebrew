import Foundation
import NotebookCapture
import XCTest

final class NotesSyncActivityPublicationTests: XCTestCase {
    func testOnlyAnUnfinishedWriterHasAStaleDeadline() {
        let updatedAt = Date(timeIntervalSince1970: 1_000)
        var state = NotesSyncViewState(
            sessionID: "synthetic-session", batchID: nil, leaseEpoch: 3,
            phase: "waitingNext", committedCount: 100, totalCount: 201,
            batchNumber: 1, updatedAt: updatedAt, canResume: true, errorCode: nil)
        XCTAssertNil(state.staleDeadline)
        XCTAssertFalse(state.isStale)
        state.phase = "paused"
        XCTAssertNil(state.staleDeadline)
        state.phase = "committing"
        XCTAssertEqual(state.staleDeadline, updatedAt.addingTimeInterval(90))
        state.phase = "waitingNext"
        state.cancelRequested = true
        XCTAssertEqual(state.staleDeadline, updatedAt.addingTimeInterval(90))
        state.phase = "cancelled"
        XCTAssertNil(state.staleDeadline)
    }

    func testNewLeasePublishesImmediatelyWhileHeartbeatRemainsThrottled() {
        let publishedAt = Date(timeIntervalSince1970: 1_000)
        let previous = NotesSyncViewState(
            sessionID: "synthetic-session", batchID: nil, leaseEpoch: 7,
            phase: "waitingNext", committedCount: 100, totalCount: 201,
            batchNumber: 1, updatedAt: publishedAt, canResume: true, errorCode: nil)
        let oneSecondLater = publishedAt.addingTimeInterval(1)
        var heartbeat = previous
        heartbeat.updatedAt = oneSecondLater
        XCTAssertFalse(heartbeat.shouldPublishActivity(comparedTo: previous,
            lastPublishedAt: publishedAt, now: oneSecondLater),
            "A heartbeat alone must retain the 15-second throttle")

        var resumed = heartbeat
        resumed.leaseEpoch = 8
        XCTAssertTrue(resumed.shouldPublishActivity(comparedTo: previous,
            lastPublishedAt: publishedAt, now: oneSecondLater),
            "A waitingNext Resume must publish its new lease immediately, even when status/counts are unchanged")
        XCTAssertTrue(heartbeat.shouldPublishActivity(comparedTo: previous,
            lastPublishedAt: publishedAt, now: publishedAt.addingTimeInterval(15)),
            "Heartbeat publication must resume at the existing interval")
        XCTAssertTrue(heartbeat.shouldPublishActivity(comparedTo: previous,
            lastPublishedAt: publishedAt, now: oneSecondLater, force: true),
            "An explicit publication must retain its existing bypass")
        XCTAssertTrue(heartbeat.shouldPublishActivity(comparedTo: nil,
            lastPublishedAt: publishedAt, now: oneSecondLater),
            "The first state must publish")
    }
}
