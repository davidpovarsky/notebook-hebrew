import XCTest
#if canImport(AppIntentsTesting) && targetEnvironment(simulator)
import AppIntentsTesting
#endif

/// Native settings coverage on isolated synthetic folders. Core durability tests own the engine matrix.
final class NotesSyncWave3UITests: XCTestCase {
    private var app: XCUIApplication!
    private let commands = URL(fileURLWithPath: NSTemporaryDirectory())
        .appendingPathComponent("notes-sync-ui-" + UUID().uuidString + ".txt")

    override func setUp() {
        super.setUp()
        continueAfterFailure = false
        XCUIDevice.shared.orientation = UIDevice.current.userInterfaceIdiom == .pad ? .landscapeLeft : .portrait
    }

    override func tearDown() {
        app?.terminate()
        try? FileManager.default.removeItem(at: commands)
        try? FileManager.default.removeItem(at: commands.appendingPathExtension("log"))
        super.tearDown()
    }

    #if canImport(AppIntentsTesting) && targetEnvironment(simulator)
    /// Match the installed app's system intent to the real, isolated ledger.
    @available(iOS 27.0, *)
    @MainActor
    func testSystemSyncIntentReadsCommittedSession() async throws {
        struct ProgressReceipt: Decodable, Equatable {
            let sessionID: String
            let leaseEpoch: Int
            let committedCount: Int
            let status: String
        }
        try launch(language: "en", locale: "en_US")
        try fixture("completed")
        let log = try String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8)
        let marker = "notessyncfixture "
        let entry = try XCTUnwrap(log.split(separator: "\n").first { $0.hasPrefix(marker + "{") })
        let expected = try JSONDecoder().decode(ProgressReceipt.self, from: Data(entry.dropFirst(marker.count).utf8))
        XCTAssertEqual(expected.committedCount, 1)
        XCTAssertEqual(expected.status, "completed")
        XCTAssertFalse(expected.sessionID.isEmpty)

        let definitions = IntentDefinitions(bundleIdentifier: "com.davidpovarsky.NotebookHebrew")
        let status = definitions.enums["AppleNotesSyncAction"].makeCase("syncStatus")
        let intent = definitions.intents["AppleNotesSyncIntent"].makeIntent(action: status)
        let response = try await intent.run()
        let value: String = try response.value
        let observed = try JSONDecoder().decode(ProgressReceipt.self, from: Data(value.utf8))
        XCTAssertEqual(observed, expected)
    }
    #endif

    func testEnglishSettingsAndCommittedProgress() throws {
        try launch(language: "en", locale: "en_US")
        try fixture("paused")
        try openSyncSettings(label: "Apple Notes Sync")
        XCTAssertTrue(app.buttons["notesSync.resume"].waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.start"].exists)
        XCTAssertTrue(app.switches["notesSync.enabled"].exists)
        XCTAssertFalse(app.staticTexts["Import destination"].exists)
        XCTAssertFalse(app.staticTexts["Notes per batch"].exists)
        XCTAssertFalse(app.staticTexts["Your notes in both apps"].exists)
        XCTAssertFalse(app.staticTexts["Keep your Notebook and Apple Notes in sync."].exists,
                       "The main sync screen should contain status and controls without explanatory paragraphs.")
        let progress = app.descendants(matching: .any).matching(identifier: "notesSync.progress").firstMatch
        XCTAssertTrue(progress.exists, app.debugDescription)
        capture("notes-sync-en-paused")
        try fixture("running")
        XCTAssertTrue(app.buttons["notesSync.pause"].waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.resume"].exists, "An uncertain active export cannot offer direct replay.")
        capture("notes-sync-en-running")
        try fixture("completed")
        XCTAssertTrue(app.buttons["notesSync.start"].waitForExistence(timeout: 10), app.debugDescription)
        capture("notes-sync-en-completed")
        assertShortcutInstallLinks()
        capture("notes-sync-en-shortcut-installs")
    }

    func testHebrewSettingsAndRecoveryControls() throws {
        try launch(language: "he", locale: "he_IL")
        try fixture("paused")
        try openSyncSettings(label: "סנכרון עם Apple Notes")
        XCTAssertTrue(app.buttons["notesSync.resume"].waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.staticTexts["Sync status"].exists, "The new status interface must use Hebrew.")
        XCTAssertFalse(app.staticTexts["הפתקים שלך, בשתי האפליקציות"].exists)
        XCTAssertFalse(app.staticTexts["סנכרון הפתקים בין מחברת ל־Apple Notes."].exists,
                       "The Hebrew main screen should use the same compact layout.")
        capture("notes-sync-he-paused")
        assertShortcutInstallLinks()
        capture("notes-sync-he-shortcut-installs")
        let advanced = app.descendants(matching: .any).matching(identifier: "notesSync.advanced").firstMatch
        XCTAssertTrue(reveal(advanced), app.debugDescription)
        advanced.tap()
        XCTAssertTrue(app.descendants(matching: .any)["notesSync.destinationInfo"].firstMatch.waitForExistence(timeout: 8), app.debugDescription)
        capture("notes-sync-he-advanced")
    }

    private func assertShortcutInstallLinks() {
        let sync = app.descendants(matching: .any)
            .matching(identifier: "notesSync.installSyncShortcut").firstMatch
        XCTAssertTrue(reveal(sync), "The main shortcut must have an accessible install/update action.\n" + app.debugDescription)
        XCTAssertEqual(sync.label, "Notebook Notes Sync")
        let resume = app.descendants(matching: .any)
            .matching(identifier: "notesSync.installResumeShortcut").firstMatch
        XCTAssertTrue(reveal(resume), "The resume shortcut must have its own accessible install/update action.\n" + app.debugDescription)
        XCTAssertEqual(resume.label, "Notebook Notes Resume")
    }

    private func launch(language: String, locale: String) throws {
        try Data().write(to: commands)
        app = XCUIApplication()
        // A fresh process must consume this test's isolated library and debug channel.
        app.terminate()
        let libraryID = UUID().uuidString
        let libraryName = "Sync QA " + libraryID
        app.launchArguments = ["-NotebookLibrary", "~/Documents/SyncWave3QA-" + libraryID,
                               "-NotebookLibraryName", libraryName, "-NotebookDemo", "YES", "-NotebookTips", "hide",
                               "-NotebookSyncQAFixture", "YES", "-AppleLanguages", "(\(language))",
                               "-AppleLocale", locale, "-debugCommandFile", commands.path]
        app.launch()
        let ready = "ready " + commands.path
        var result = waitForResponse(ready, timeout: 45, exactLine: true)
        // A recorded Simulator launch displayed Welcome without consuming either launch option.
        // Only that observed launch-contract failure gets one fresh process, never a slow fixture or app error.
        if result == .timedOut, launchConfigurationWasIgnored(libraryName: libraryName) {
            let reason = "NOTES_SYNC_LAUNCH_CONTRACT_RECOVERY: Welcome is visible, the isolated library is absent, "
                + "and the command response is empty after the startup deadline. Relaunching once."
            captureDiagnostics("notes-sync-ignored-launch-configuration", waitingFor: ready, reason: reason)
            print(reason)
            app.terminate()
            try Data().write(to: commands)
            try Data().write(to: commands.appendingPathExtension("log"))
            app.launch()
            result = waitForResponse(ready, timeout: 45, exactLine: true)
        }
        if result != .completed {
            captureDiagnostics("notes-sync-command-timeout", waitingFor: ready)
        }
        XCTAssertEqual(result, .completed, "The isolated app did not acknowledge its exact debug command path.")
    }

    private func launchConfigurationWasIgnored(libraryName: String) -> Bool {
        let log = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8)) ?? ""
        guard log.isEmpty, app.state == .runningForeground else { return false }
        let library = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", libraryName)).firstMatch
        guard !library.exists else { return false }
        let chooseFolder = app.buttons.matching(NSPredicate(
            format: "label == %@ OR label == %@", "Choose a Folder", "בחירת תיקייה"
        )).firstMatch
        let sampleNotes = app.buttons.matching(NSPredicate(
            format: "label == %@ OR label == %@", "Try Sample Notes", "התנסות בפתקים לדוגמה"
        )).firstMatch
        return chooseFolder.exists && sampleNotes.exists && chooseFolder.isHittable && sampleNotes.isHittable
    }

    private func fixture(_ phase: String) throws {
        try append("notessyncfixture " + phase)
        try waitForLog("notessyncfixture {", timeout: 45)
        let log = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8)) ?? ""
        XCTAssertFalse(log.contains("notessyncfixture ERROR"), log)
    }

    private func openSyncSettings(label: String) throws {
        try append("settings")
        let settingsBar = app.navigationBars.matching(NSPredicate(
            format: "identifier == %@ OR identifier == %@", "Settings", "הגדרות"
        )).firstMatch
        XCTAssertTrue(settingsBar.waitForExistence(timeout: 15), app.debugDescription)
        let link = app.descendants(matching: .any).matching(NSPredicate(
            format: "label == %@ OR label == %@ OR label == %@", label, "Apple Notes Sync", "סנכרון עם Apple Notes"
        )).firstMatch
        XCTAssertTrue(reveal(link), app.debugDescription)
        link.tap()
        XCTAssertTrue(app.descendants(matching: .any).matching(identifier: "notesSync.settings")
            .firstMatch.waitForExistence(timeout: 15), app.debugDescription)
    }

    /// SwiftUI can report a row as hittable when its center is behind a sheet's navigation bar.
    /// Use short drags inside the visible form, and require an unobscured row before tapping it.
    private func reveal(_ element: XCUIElement) -> Bool {
        for _ in 0..<12 {
            let appFrame = app.frame
            let center = CGPoint(x: appFrame.midX, y: appFrame.midY)
            let form = app.collectionViews.allElementsBoundByIndex.last { $0.frame.contains(center) }
            let bounds = form?.frame ?? appFrame
            let navigationBottom = app.navigationBars.allElementsBoundByIndex
                .map(\.frame).filter { $0.intersects(bounds) }.map(\.maxY).max() ?? bounds.minY
            let top = max(bounds.minY, navigationBottom) + 24
            // The form's last row can stop within 24 points of its visible bottom.
            // Keep an 8-point inset and the independent hittability check.
            let bottom = bounds.maxY - 8
            let exists = element.exists
            let frame = exists ? element.frame : .zero
            if exists, frame.minY >= top, frame.maxY <= bottom, element.isHittable { return true }

            let direction: CGFloat = exists && frame.midY < top ? 1 : -1
            let distance = min(bounds.height * 0.22, 160) * direction
            let origin = app.coordinate(withNormalizedOffset: .zero)
            let start = origin.withOffset(CGVector(dx: bounds.midX, dy: bounds.midY - distance / 2))
            let end = origin.withOffset(CGVector(dx: bounds.midX, dy: bounds.midY + distance / 2))
            start.press(forDuration: 0.05, thenDragTo: end)
        }
        return false
    }

    private func append(_ command: String) throws {
        // Each command has its own response log, keeping asynchronous fixtures unambiguous.
        try Data().write(to: commands.appendingPathExtension("log"))
        let handle = try FileHandle(forWritingTo: commands)
        try handle.seekToEnd()
        try handle.write(contentsOf: Data((command + "\n").utf8))
        try handle.close()
    }

    private func waitForResponse(_ marker: String, timeout: TimeInterval, exactLine: Bool = false) -> XCTWaiter.Result {
        let predicate = NSPredicate { [commands] _, _ in
            let text = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8)) ?? ""
            if exactLine { return text.components(separatedBy: .newlines).contains(marker) }
            return text.contains(marker) || text.contains("notessyncfixture ERROR")
        }
        return XCTWaiter.wait(
            for: [XCTNSPredicateExpectation(predicate: predicate, object: nil)], timeout: timeout
        )
    }

    private func waitForLog(_ marker: String, timeout: TimeInterval) throws {
        let result = waitForResponse(marker, timeout: timeout)
        if result != .completed {
            captureDiagnostics("notes-sync-command-timeout", waitingFor: marker)
        }
        XCTAssertEqual(result, .completed, "The debug command channel did not produce: " + marker)
    }

    private func captureDiagnostics(_ name: String, waitingFor marker: String, reason: String? = nil) {
        capture(name)
        let log = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8))
            ?? "(response log was not created)"
        let diagnostics = XCTAttachment(string:
            (reason.map { $0 + "\n" } ?? "")
                + "Waiting for: " + marker + "\nLaunch arguments: " + app.launchArguments.joined(separator: " ")
                + "\nResponse log:\n" + log + "\nAccessibility tree:\n" + app.debugDescription
        )
        diagnostics.name = name + "-diagnostics"
        diagnostics.lifetime = .keepAlways
        add(diagnostics)
    }

    private func capture(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}

extension NotesSyncWave3UITests {
    func testHebrewNotebookSupportAndActionsOptIn() throws {
        try launch(language: "he", locale: "he_IL")
        try append("settings")
        XCTAssertTrue(app.navigationBars["הגדרות"].waitForExistence(timeout: 15))
        let support = app.buttons["notebook-settings-contribution-support"]
        XCTAssertTrue(reveal(support))
        support.tap()
        let captureToggle = app.switches["notebook.actions.capture"].firstMatch
        XCTAssertTrue(captureToggle.waitForExistence(timeout: 10))
        XCTAssertEqual(captureToggle.value as? String, "0")
        flip(captureToggle)
        XCTAssertEqual(captureToggle.value as? String, "1")
        flip(captureToggle)
        XCTAssertEqual(captureToggle.value as? String, "0")
        let diagnostics = app.switches["אבחון אוטומטי"].firstMatch
        XCTAssertEqual(diagnostics.value as? String, "0")
        flip(diagnostics)
        let allow = app.alerts.buttons["אישור"].firstMatch
        XCTAssertTrue(allow.waitForExistence(timeout: 5))
        allow.tap()
        XCTAssertTrue(app.alerts.firstMatch.waitForNonExistence(timeout: 5))
        XCTAssertEqual(diagnostics.value as? String, "1")
        flip(diagnostics)
        XCTAssertEqual(diagnostics.value as? String, "0")
        app.buttons["notebook.support.report"].tap()
        let report = app.staticTexts["host_diagnostics_json"]
        XCTAssertTrue(report.waitForExistence(timeout: 5))
        XCTAssertFalse(report.label.contains("Sync QA"))
        XCTAssertFalse(report.label.contains("Documents/"))
        XCTAssertTrue(app.buttons["host_diagnostics_share"].isEnabled)
        capture("notebook-support-he")
        app.buttons["host_diagnostics_cancel"].tap()
        XCTAssertTrue(report.waitForNonExistence(timeout: 5))
    }

    /// A row's switch is at its end, the left in Hebrew, and a tap in the middle of the row does nothing.
    private func flip(_ row: XCUIElement) {
        let control = row.switches.firstMatch
        (control.exists ? control : row).tap()
    }
}
