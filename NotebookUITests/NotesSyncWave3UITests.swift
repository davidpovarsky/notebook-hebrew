import XCTest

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

    func testEnglishSettingsAndCommittedProgress() throws {
        try launch(language: "en", locale: "en_US")
        try fixture("paused")
        try openSyncSettings(label: "Apple Notes Sync")
        XCTAssertTrue(app.buttons["notesSync.resume"].waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.start"].exists)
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
    }

    func testHebrewSettingsAndRecoveryControls() throws {
        try launch(language: "he", locale: "he_IL")
        try fixture("paused")
        try openSyncSettings(label: "סנכרון עם Apple Notes")
        XCTAssertTrue(app.buttons["notesSync.resume"].waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.staticTexts["Sync status"].exists, "The new status interface must use Hebrew.")
        capture("notes-sync-he-paused")
        let advanced = app.descendants(matching: .any).matching(identifier: "notesSync.advanced").firstMatch
        XCTAssertTrue(reveal(advanced), app.debugDescription)
        advanced.tap()
        capture("notes-sync-he-advanced")
    }

    func testNativeCancellationConfirmationAndRestartSurface() throws {
        try launch(language: "he", locale: "he_IL")
        try fixture("running")
        try openSyncSettings(label: "סנכרון עם Apple Notes")
        let cancel = app.buttons["notesSync.cancel"]
        XCTAssertTrue(reveal(cancel), app.debugDescription)
        cancel.tap()
        let confirm = app.buttons.matching(NSPredicate(format: "label == %@ AND identifier != %@", "ביטול הסנכרון", "notesSync.cancel")).firstMatch
        XCTAssertTrue(confirm.waitForExistence(timeout: 10), app.debugDescription)
        capture("notes-sync-he-cancel-confirmation")
        try dismissConfirmation(cancelLabel: "המשך הסנכרון")
        XCTAssertTrue(app.buttons["notesSync.pause"].exists, "Dismissing confirmation must keep the current sync running.")
        XCTAssertTrue(reveal(cancel), app.debugDescription)
        cancel.tap()
        XCTAssertTrue(confirm.waitForExistence(timeout: 10), app.debugDescription)
        confirm.tap()
        let waiting = app.staticTexts.containing(NSPredicate(format: "label CONTAINS %@", "הביטול ממתין למקבץ הנוכחי")).firstMatch
        XCTAssertTrue(waiting.waitForExistence(timeout: 15), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.resume"].exists)
        capture("notes-sync-he-cancel-retains-active-claim")
        let advanced = app.descendants(matching: .any).matching(identifier: "notesSync.advanced").firstMatch
        XCTAssertTrue(reveal(advanced), app.debugDescription)
        advanced.tap()
        let finish = app.buttons["notesSync.finishCancellation"]
        XCTAssertTrue(reveal(finish), app.debugDescription)
        finish.tap()
        let ended = app.buttons["הקיצור הקודם הסתיים — ביטול יתרת הסנכרון"]
        XCTAssertTrue(ended.waitForExistence(timeout: 10), app.debugDescription)
        capture("notes-sync-he-confirm-previous-run-ended")
        ended.tap()
        let restart = app.buttons["notesSync.restartCancelled"]
        XCTAssertTrue(reveal(restart), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.resume"].exists)
        restart.tap()
        XCTAssertTrue(app.buttons["חידוש יתרת הסנכרון"].waitForExistence(timeout: 10), app.debugDescription)
        capture("notes-sync-he-restart-explicit-confirmation")
        try dismissConfirmation(cancelLabel: "השארת הסנכרון מבוטל")
        XCTAssertTrue(restart.waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(app.buttons["notesSync.resume"].exists, "Dismissing restart confirmation must retain the cancelled state.")
    }



    /// In regular size classes SwiftUI uses tap-outside dismissal instead of showing a cancel button.
    /// Keep the compact presentation's explicit cancel action, and verify the native popover closes.
    private func dismissConfirmation(cancelLabel: String) throws {
        let cancel = app.buttons[cancelLabel]
        if cancel.exists, cancel.isHittable {
            cancel.tap()
            return
        }
        let popover = app.popovers.firstMatch
        XCTAssertTrue(popover.waitForExistence(timeout: 5), app.debugDescription)
        let bounds = app.frame
        let frame = popover.frame
        let candidates = [
            CGPoint(x: frame.minX - 24, y: frame.midY),
            CGPoint(x: frame.maxX + 24, y: frame.midY),
            CGPoint(x: frame.midX, y: frame.minY - 24),
            CGPoint(x: frame.midX, y: frame.maxY + 24)
        ]
        let point = try XCTUnwrap(candidates.first { bounds.contains($0) && !frame.contains($0) },
                                 "A regular-size confirmation must expose an outside dismissal region.")
        app.coordinate(withNormalizedOffset: .zero)
            .withOffset(CGVector(dx: point.x - bounds.minX, dy: point.y - bounds.minY)).tap()
        let dismissed = NSPredicate { _, _ in !popover.exists }
        XCTAssertEqual(XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: dismissed, object: nil)],
                                     timeout: 5), .completed, app.debugDescription)
    }

    private func launch(language: String, locale: String) throws {
        try Data().write(to: commands)
        app = XCUIApplication()
        // A fresh process must consume this test's isolated library and debug channel.
        app.terminate()
        app.launchArguments = ["-NotebookLibrary", "~/Documents/SyncWave3QA-" + UUID().uuidString,
                               "-NotebookLibraryName", "Sync QA", "-NotebookDemo", "YES", "-NotebookTips", "hide",
                               "-NotebookSyncQAFixture", "YES", "-AppleLanguages", "(\(language))",
                               "-AppleLocale", locale, "-debugCommandFile", commands.path]
        app.launch()
        try waitForLog("ready ", timeout: 45)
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

    private func waitForLog(_ marker: String, timeout: TimeInterval) throws {
        let predicate = NSPredicate { [commands] _, _ in
            let text = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8)) ?? ""
            return text.contains(marker) || text.contains("notessyncfixture ERROR")
        }
        let result = XCTWaiter.wait(
            for: [XCTNSPredicateExpectation(predicate: predicate, object: nil)], timeout: timeout
        )
        if result != .completed {
            capture("notes-sync-command-timeout")
            let log = (try? String(contentsOf: commands.appendingPathExtension("log"), encoding: .utf8))
                ?? "(response log was not created)"
            let diagnostics = XCTAttachment(string:
                "Waiting for: " + marker + "\nLaunch arguments: " + app.launchArguments.joined(separator: " ")
                    + "\nResponse log:\n" + log + "\nAccessibility tree:\n" + app.debugDescription
            )
            diagnostics.name = "notes-sync-command-diagnostics"
            diagnostics.lifetime = .keepAlways
            add(diagnostics)
        }
        XCTAssertEqual(result, .completed, "The debug command channel did not produce: " + marker)
    }

    private func capture(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
