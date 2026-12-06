import XCTest
@testable import NotebookKit

final class NotesSyncConnectionTests: XCTestCase {
    @MainActor func testSpinnerEndsBeforeLateReplyAndLateReplyConnects() async throws {
        let presentation = NotesSyncPresentation()
        presentation.probeShortcutConnection = {
            try await Task.sleep(for: .seconds(7))
            return .connected
        }
        let task = Task { await presentation.checkShortcutConnection() }
        try await Task.sleep(for: .milliseconds(100))
        XCTAssertEqual(presentation.shortcutConnection, .checking)
        try await Task.sleep(for: .seconds(5.3))
        XCTAssertEqual(presentation.shortcutConnection, .noResponse)
        await task.value
        XCTAssertEqual(presentation.shortcutConnection, .connected)
    }

    @MainActor func testManualRetrySupersedesPendingProbe() async throws {
        let presentation = NotesSyncPresentation()
        var calls = 0
        presentation.probeShortcutConnection = {
            calls += 1
            if calls == 1 {
                try await Task.sleep(for: .seconds(30))
                return .noResponse
            }
            return .connected
        }
        let task = Task { await presentation.checkShortcutConnection() }
        try await Task.sleep(for: .milliseconds(100))
        await presentation.checkShortcutConnection()
        XCTAssertEqual(calls, 1)
        await presentation.checkShortcutConnection(force: true)
        await task.value
        XCTAssertEqual(calls, 2)
        XCTAssertEqual(presentation.shortcutConnection, .connected)
    }

    @MainActor func testMissingProbeIsNotAnInfiniteSpinner() async {
        let presentation = NotesSyncPresentation()
        await presentation.checkShortcutConnection()
        XCTAssertEqual(presentation.shortcutConnection, .unavailable)
    }
}
