import XCTest
@testable import NotebookKit

@MainActor
final class NextcloudSyncManagerTests: XCTestCase {
    func testPauseRetainsOwnershipUntilCompletionAndResumesExplicitly() async throws {
        let suite = "Notebook.Nextcloud.PauseTests." + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite) }
        let manager = NextcloudSyncManager(defaults: defaults)
        let started = expectation(description: "real owned task started")
        var continuation: CheckedContinuation<Void, Never>?
        var observedCancellation = false
        let original = Task { @MainActor in
            await manager.runSynchronization {
                await withCheckedContinuation { continuation = $0; started.fulfill() }
                observedCancellation = Task.isCancelled
            }
        }
        await fulfillment(of: [started], timeout: 5)
        XCTAssertTrue(manager.isRunning)
        XCTAssertTrue(manager.canPause)
        manager.pauseSynchronization()
        XCTAssertTrue(manager.isPausing)
        XCTAssertTrue(manager.isPaused)
        XCTAssertTrue(manager.isRunning, "cancellation is a request, not proof that the writer stopped")
        XCTAssertTrue(NextcloudSyncManager(defaults: defaults).isPaused, "explicit pause survives reopening")
        var competingRunStarted = false
        await manager.runSynchronization { competingRunStarted = true }
        XCTAssertFalse(competingRunStarted)
        try XCTUnwrap(continuation).resume()
        await original.value
        XCTAssertTrue(observedCancellation)
        XCTAssertFalse(manager.isRunning)
        XCTAssertFalse(manager.isPausing)
        XCTAssertFalse(manager.canPause)
        XCTAssertTrue(manager.isPaused)

        var resumed = false
        await manager.runSynchronization { resumed = true; XCTAssertFalse(Task.isCancelled) }
        XCTAssertTrue(resumed)
        XCTAssertFalse(manager.isPaused)
        XCTAssertFalse(NextcloudSyncManager(defaults: defaults).isPaused)
    }

    func testParentCancellationReachesOwnedWorkAndCannotReleaseItEarly() async throws {
        let suite = "Notebook.Nextcloud.ParentCancellation." + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite) }
        let manager = NextcloudSyncManager(defaults: defaults)
        let started = expectation(description: "owned work started")
        var continuation: CheckedContinuation<Void, Never>?
        var observedCancellation = false
        let caller = Task { @MainActor in
            await manager.runSynchronization {
                await withCheckedContinuation { continuation = $0; started.fulfill() }
                observedCancellation = Task.isCancelled
            }
        }
        await fulfillment(of: [started], timeout: 5)
        caller.cancel()
        XCTAssertTrue(manager.isRunning)
        var competingRunStarted = false
        await manager.runSynchronization { competingRunStarted = true }
        XCTAssertFalse(competingRunStarted)
        try XCTUnwrap(continuation).resume()
        await caller.value
        XCTAssertTrue(observedCancellation)
        XCTAssertFalse(manager.isRunning)
        XCTAssertTrue(manager.isPaused)
    }
}
