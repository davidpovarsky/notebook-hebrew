import XCTest
@testable import NotebookKit

/// What a test sets reaches no other test run on the Mac, and the tests stay out of the app's own stores, also when
/// they run with `swift test` (#136, #198).
final class TestRunTests: XCTestCase {
    func testRefusedLibraryWriteFailsAtOnce() throws {
        final class RefusingSettings: UserDefaults {
            var attempts = 0
            override func set(_ value: Any?, forKey defaultName: String) { attempts += 1 }
        }
        let settings = try XCTUnwrap(RefusingSettings(suiteName: TestRun.folder.appendingPathComponent("Refused").path))
        let start = ContinuousClock.now
        XCTAssertThrowsError(try TestRun.setLibrary("/new", in: settings)) { error in
            XCTAssertTrue(error.localizedDescription.contains("NotebookLibrary"))
            XCTAssertTrue(error.localizedDescription.contains("test run's own settings (not the app)"))
        }
        XCTAssertLessThan(start.duration(to: .now), .seconds(2))
        XCTAssertEqual(settings.attempts, 1)
    }

    func testLibraryCheckCatchesALaterMismatchWithoutRewriting() throws {
        let settings = TestRun.settings()
        let check = try TestRun.setLibrary("/new", in: settings)
        settings.removeObject(forKey: "NotebookLibrary")
        XCTAssertThrowsError(try check())
        XCTAssertNil(settings.string(forKey: "NotebookLibrary"))
    }

    func testSettingsAreTheRunsOwn() throws {
        let key = "NotebookTestRunProbe"
        UserDefaults.standard.set("here", forKey: key)
        defer { UserDefaults.standard.removeObject(forKey: key) }
        let own = TestRun.folder.appendingPathComponent("Settings").path
        XCTAssertEqual(UserDefaults.standard.persistentDomain(forName: own)?[key] as? String, "here")
        let shared = try XCTUnwrap(Bundle.main.bundleIdentifier)
        XCTAssertNil(UserDefaults.standard.persistentDomain(forName: shared)?[key], "in the settings every test run shares")
    }

    func testTheAppsStoresAreLeftAlone() {
        XCTAssertTrue(ProcessInfo.isTesting)
        XCTAssertNil(SearchIndex.storeURL(), "the kept index")
        XCTAssertNil(SearchIndex.storeURL(library: "/tmp/Notes", name: "Spotlight", in: .applicationSupportDirectory), "Spotlight's record")
    }

    /// Work that takes no processor time but waits, as on a lock or the disk, is too slow where the Mac has cores to
    /// spare.
    func testATimingSeesTheMainThreadWait() throws {
        guard Timing.loadPerCore <= Timing.idle else {
            throw XCTSkip(String(format: "the Mac has a load of %.1f per core", Timing.loadPerCore))
        }
        XCTExpectFailure("the main thread waited")
        try assertFast("waiting", under: 0.016) { Timing.measure { Thread.sleep(forTimeInterval: 0.05) } }
    }
}
