import XCTest
@testable import NotebookKit

/// What a test sets reaches no other test run on the Mac, and the tests stay out of the app's own stores, also when
/// they run with `swift test` (#136, #198).
final class TestRunTests: XCTestCase {
    func testEarlierCheckCannotUndoANewerLibraryOrHideALateWrite() throws {
        let settings = TestRun.settings()
        let first = try TestRun.setLibrary("/first", in: settings)
        settings.removeObject(forKey: "NotebookLibrary")
        let second = try TestRun.setLibrary("/second", in: settings)
        XCTAssertThrowsError(try first()) { error in
            XCTAssertTrue(error.localizedDescription.contains("Expected /first, read /second"))
        }
        try second()
        settings.set("/first", forKey: "NotebookLibrary")
        XCTAssertThrowsError(try second())
        try first()
    }

    func testNextLibraryReplacesThePreviousOneOnlyForThisRun() throws {
        let key = "NotebookLibrary"
        let settings = UserDefaults.standard
        let suite = TestRun.folder.appendingPathComponent("Settings").path
        let disk = try XCTUnwrap(UserDefaults(suiteName: suite))
        let arguments = settings.volatileDomain(forName: UserDefaults.argumentDomain)
        defer { settings.removeObject(forKey: key) }

        try TestRun.setLibrary("/first")
        settings.removeObject(forKey: key)
        XCTAssertNil(settings.string(forKey: key))
        let second = try TestRun.setLibrary("/second")
        XCTAssertEqual(settings.volatileDomain(forName: UserDefaults.argumentDomain)[key] as? String, "/second")
        XCTAssertNil(settings.persistentDomain(forName: suite)?[key])

        // Force an older persistent value to arrive after setup, then a real change through the run's defaults.
        disk.set("/first", forKey: key)
        XCTAssertEqual(settings.persistentDomain(forName: suite)?[key] as? String, "/first")
        try second()
        settings.removeObject(forKey: key)
        XCTAssertNil(settings.persistentDomain(forName: suite)?[key])
        XCTAssertNil(settings.string(forKey: key))

        try TestRun.setLibrary("/second")
        disk.set("/first", forKey: key)
        XCTAssertEqual(settings.persistentDomain(forName: suite)?[key] as? String, "/first")
        try second()
        settings.set(nil, forKey: key)
        XCTAssertNil(settings.persistentDomain(forName: suite)?[key])
        XCTAssertNil(settings.string(forKey: key))

        try TestRun.setLibrary("/second")
        settings.set("/first", forKey: key)
        XCTAssertThrowsError(try second())
        XCTAssertEqual(UserDefaults.standard.string(forKey: key), "/first")
        settings.removeObject(forKey: key)
        XCTAssertNil(UserDefaults.standard.string(forKey: key))
        XCTAssertEqual(settings.volatileDomain(forName: UserDefaults.argumentDomain) as NSDictionary, arguments as NSDictionary)
    }

    func testStaleFirstReadFailsEvenIfTheNextReadWouldMatch() throws {
        final class StaleSettings: UserDefaults {
            var reads = 0
            override func string(forKey key: String) -> String? {
                guard key == "NotebookLibrary" else { return super.string(forKey: key) }
                reads += 1
                return reads == 1 ? "/private/var/notes" : super.string(forKey: key)
            }
        }
        let settings = try XCTUnwrap(StaleSettings(suiteName: TestRun.folder.appendingPathComponent("Stale").path))
        XCTAssertThrowsError(try TestRun.setLibrary("/var/notes", in: settings)) { error in
            XCTAssertTrue(error.localizedDescription.contains("Expected /var/notes, read /private/var/notes"))
        }
        XCTAssertEqual(settings.reads, 1)
        XCTAssertEqual(settings.string(forKey: "NotebookLibrary"), "/var/notes")
    }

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
