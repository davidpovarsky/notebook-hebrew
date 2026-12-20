import XCTest
#if canImport(AppIntentsTesting) && targetEnvironment(simulator)
import AppIntentsTesting
#endif

/// Exercises the actual localized app on both device families, including a mixed-language file save/reopen.
final class HebrewLocalizationUITests: XCTestCase {
    private var app: XCUIApplication!
    private var commands = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("hebrew-commands-\(UUID().uuidString).txt")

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

    func testHebrewHomeAndLeadingLayout() {
        launch(language: "he", locale: "he_IL")
        let todos = element(beginning: "משימות")
        let favorites = element(beginning: "מועדפים")
        XCTAssertTrue(todos.waitForExistence(timeout: 45), app.debugDescription)
        XCTAssertTrue(favorites.waitForExistence(timeout: 15), app.debugDescription)
        XCTAssertFalse(app.buttons["Settings"].exists)
        if UIDevice.current.userInterfaceIdiom == .phone {
            XCTAssertGreaterThan(todos.frame.midX, favorites.frame.midX, "The first home tile belongs on the leading (right) side in Hebrew.")
        } else {
            let personal = element(beginning: "אישי")
            XCTAssertTrue(personal.waitForExistence(timeout: 15), app.debugDescription)
            XCTAssertGreaterThan(personal.frame.midX, app.windows.firstMatch.frame.midX, "The sidebar belongs on the right in Hebrew.")
        }
        screenshot("hebrew-home")
    }

    func testOriginalMiniAppsCatalogInEnglishPortrait() {
        XCUIDevice.shared.orientation = .portrait
        launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45))
        remote("open Travel/Kyoto trip.md")
        remote("wait 1")
        let before = remote("text")
        XCTAssertTrue(before.contains("Five days in October."))
        let more = app.buttons["More"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10))
        more.tap()
        let browser = element(beginning: "Mini Apps")
        XCTAssertTrue(browser.waitForExistence(timeout: 5))
        browser.tap()
        let tools = app.descendants(matching: .any)
        let grid = tools["hanlin-apps-catalog"].firstMatch
        XCTAssertTrue(grid.waitForExistence(timeout: 30))
        let close = app.buttons["hanlin-miniapps-navigation-close"].firstMatch
        XCTAssertTrue(close.waitForExistence(timeout: 10))
        XCTAssertEqual(close.label, "Close")
        XCTAssertTrue(close.isHittable)
        XCTAssertGreaterThanOrEqual(grid.frame.width, app.frame.width - 48)
        let parity = revealMiniAppCard(named: "Swift Parity", in: grid)
        XCTAssertTrue(parity.exists && parity.isHittable)
        screenshot("original-catalog-en-portrait")
        close.tap()
        XCTAssertTrue(grid.waitForNonExistence(timeout: 10))
        XCTAssertEqual(remote("text"), before)
    }

    func testHebrewMiniAppsLaunchInsideNotebook() {
        launch(language: "he", locale: "he_IL")
        XCTAssertTrue(element(beginning: "משימות").waitForExistence(timeout: 45))
        remote("open טיולים/טיול לירושלים.md")
        remote("wait 1")
        let before = remote("text")
        XCTAssertTrue(before.contains("# טיול לירושלים"))
        let more = app.buttons["עוד"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10))
        more.tap()
        let browser = element(beginning: "מיני־אפליקציות")
        XCTAssertTrue(browser.waitForExistence(timeout: 5))
        browser.tap()
        let tools = app.descendants(matching: .any)
        let catalog = tools["hanlin-apps-catalog"].firstMatch
        XCTAssertTrue(catalog.waitForExistence(timeout: 30))
        XCTAssertGreaterThanOrEqual(catalog.frame.width, app.frame.width - 48,
                                    "The original grid must use the host window, not a page sheet.")
        screenshot("hebrew-miniapps-catalog")
        // The original iOS 27 catalog on an isolated, fresh installation.
        // Use local edits only. Never approve permissions, send,
        // record, or alter system data on behalf of this test.
        let builtins = [
            "סטודיו טקסט", "ספריא", "ויקיפדיה", "מקבילת Swift",
            "אנשי קשר", "דואר והודעות", "Apple Music", "לכידת מסך",
            "סריקת מסמכים ונתונים", "שעונים וטיימרים", "תמונות", "תרגום"
        ]
        for name in builtins {
            tryOpenMiniApp(named: name, catalog: catalog)
        }
        let close = app.buttons["hanlin-miniapps-navigation-close"].firstMatch
        XCTAssertTrue(close.waitForExistence(timeout: 5))
        XCTAssertEqual(close.label, "סגירה")
        close.tap()
        XCTAssertTrue(close.waitForNonExistence(timeout: 5))
        XCTAssertEqual(remote("text"), before)
    }

    private func revealMiniAppCard(named name: String, in catalog: XCUIElement) -> XCUIElement {
        let card = app.descendants(matching: .any)["hanlin-package-card-" + name].firstMatch
        // LazyVGrid mounts cards as they approach the viewport. The catalog
        // restores its scroll position after closing a Mini App.
        for _ in 0..<6 where !card.exists || !card.isHittable {
            catalog.swipeDown()
        }
        for _ in 0..<8 where !card.exists || !card.isHittable {
            catalog.swipeUp()
        }
        return card
    }

    private func tryOpenMiniApp(named name: String, catalog: XCUIElement) {
        let card = revealMiniAppCard(named: name, in: catalog)
        guard card.exists && card.isHittable else {
            screenshot("missing-" + name)
            XCTFail("Missing original card: " + name)
            return
        }
        screenshot("card-" + name)
        card.tap()
        let done = app.buttons["hanlin-miniapps-app-close"].firstMatch
        let unavailable = app.buttons["hanlin-miniapps-app-unavailable-close"].firstMatch
        let presented = app.buttons.matching(NSPredicate(format: "identifier IN %@",
            ["hanlin-miniapps-app-close", "hanlin-miniapps-app-unavailable-close"])).firstMatch
        guard presented.waitForExistence(timeout: 30), !unavailable.exists, done.exists else {
            screenshot("launch-failed-" + name)
            XCTFail(unavailable.exists ? "Original module unavailable: " + name : "No in-app window: " + name)
            return
        }
        XCTAssertEqual(app.state, .runningForeground, name)
        XCTAssertFalse(app.alerts.firstMatch.exists, name)
        XCTAssertTrue(done.isHittable, name)
        XCTAssertLessThanOrEqual(done.frame.width, done.frame.height * 1.5, name)
        if name == "סטודיו טקסט" {
            let editor = app.descendants(matching: .any)["miniapps.textstudio.editor"].firstMatch
            exerciseLocalInput(editor, name: name)
        }
        if name == "מקבילת Swift" {
            XCTAssertTrue(app.steppers.firstMatch.waitForExistence(timeout: 10))
            // The fresh parity fixture starts with a populated Name field.
            // Bind the visible field by index so its query still resolves after typing.
            let nameFields = app.textFields.allElementsBoundByIndex.filter { field in
                field.value as? String == "Hanlin" && field.isHittable
            }
            guard nameFields.count == 1, let field = nameFields.first else {
                screenshot("swift-parity-name-field")
                XCTFail("Expected one editable Swift Parity name field, found \(nameFields.count).")
                return
            }
            exerciseLocalInput(field, name: name)
        }
        screenshot("inside-" + name)
        done.tap()
        XCTAssertTrue(done.waitForNonExistence(timeout: 10), name)
        XCTAssertTrue(catalog.waitForExistence(timeout: 10), name)
        XCTAssertEqual(app.state, .runningForeground, name)
    }

    // Exercise the actual embedded control on a fresh simulator, without
    // tapping Save, using the clipboard or sending a request to a service.
    private func exerciseLocalInput(_ field: XCUIElement, name: String) {
        XCTAssertTrue(field.waitForExistence(timeout: 10), name)
        XCTAssertTrue(field.isHittable, name)
        field.tap()
        let original = field.value as? String
        let marker = "837264"
        field.typeText(marker)
        let changed = NSPredicate(format: "value CONTAINS %@", marker)
        let entered = XCTNSPredicateExpectation(predicate: changed, object: field)
        XCTAssertEqual(XCTWaiter.wait(for: [entered], timeout: 5), .completed, name)
        XCTAssertEqual(app.state, .runningForeground, name)
        screenshot("editing-" + name)
        field.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: marker.count))
        let restored = XCTNSPredicateExpectation(predicate: NSPredicate { element, _ in
            (element as? XCUIElement)?.value as? String == original
        }, object: field)
        XCTAssertEqual(XCTWaiter.wait(for: [restored], timeout: 5), .completed, name)
    }

    func testHebrewMiniAppToolbarAndLibraryRoundTrip() {
        launch(language: "he", locale: "he_IL")
        XCTAssertTrue(element(beginning: "משימות").waitForExistence(timeout: 45))
        remote("open טיולים/טיול לירושלים.md")
        remote("wait 1")
        let before = remote("text")
        XCTAssertTrue(before.contains("# טיול לירושלים"))
        let more = app.buttons["עוד"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10))
        more.tap()
        let add = element(beginning: "הוספת מיני־אפליקציה")
        XCTAssertTrue(add.waitForExistence(timeout: 5))
        add.tap()

        func control(_ id: String, _ label: String) -> XCUIElement {
            let button = app.buttons[id].firstMatch
            XCTAssertTrue(button.waitForExistence(timeout: 10))
            XCTAssertEqual(button.label, label)
            XCTAssertTrue(app.frame.contains(button.frame))
            XCTAssertGreaterThan(button.frame.height, 0)
            XCTAssertLessThanOrEqual(button.frame.width, button.frame.height * 1.5)
            return button
        }

        let cancel = control("notebook-miniapp-cancel", "ביטול")
        let insert = control("notebook-miniapp-insert", "הוספה")
        XCTAssertGreaterThan(cancel.frame.midX, insert.frame.midX)
        screenshot("hebrew-miniapp-composer")
        let library = app.buttons["notebook-miniapp-choose-library"].firstMatch
        XCTAssertTrue(library.waitForExistence(timeout: 10))
        library.tap()
        let back = control("hanlin-miniapps-navigation-back", "חזור")
        screenshot("hebrew-miniapp-library")
        back.tap()
        XCTAssertTrue(back.waitForNonExistence(timeout: 5))
        XCTAssertTrue(cancel.isHittable)
        cancel.tap()
        XCTAssertTrue(cancel.waitForNonExistence(timeout: 5))
        XCTAssertEqual(remote("text"), before)
    }

    func testMixedHebrewEnglishNoteSurvivesEditingAndReopening() {
        launch(language: "he", locale: "he_IL")
        XCTAssertTrue(element(beginning: "משימות").waitForExistence(timeout: 45), app.debugDescription)
        remote("open טיולים/טיול לירושלים.md")
        remote("wait 1")
        let before = remote("text")
        XCTAssertTrue(before.contains("# טיול לירושלים"), before)
        XCTAssertTrue(before.contains("A short English paragraph stays left to right."), before)
        remote("select \((before as NSString).length) 0")
        remote("focus end")
        remote("type \\nשורת בדיקה Hebrew 123")
        remote("blurall")
        XCTAssertTrue(remote("text").contains("שורת בדיקה Hebrew 123"))
        screenshot("hebrew-mixed-editor")
        remote("close")
        remote("wait 1")
        remote("open טיולים/טיול לירושלים.md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains("שורת בדיקה Hebrew 123"), "The mixed-language edit must be saved to the file.")
    }

    #if canImport(AppIntentsTesting) && targetEnvironment(simulator)
    @MainActor
    func testSafariShareOpensInOriginalEditor() throws {
        launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45), app.debugDescription)
        let safari = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")
        let token = "NotebookProbe-" + UUID().uuidString
        let link = try XCTUnwrap(URL(string: "https://www.apple.com/accessibility/"))
        safari.open(link)
        let welcome = safari.buttons["Continue"].firstMatch
        if welcome.waitForExistence(timeout: 4), welcome.isHittable { welcome.tap() }
        let share = safari.descendants(matching: .any).matching(NSPredicate(format: "label == 'Share' OR label == 'Share…' OR identifier == 'ShareButton'")).firstMatch
        if !share.waitForExistence(timeout: 6) {
            let menu = safari.buttons["MoreMenuButton"].firstMatch
            if menu.exists && menu.isHittable { menu.tap() }
        }
        XCTAssertTrue(share.waitForExistence(timeout: 8), safari.debugDescription)
        share.tap()
        let target = safari.descendants(matching: .any).matching(NSPredicate(format: "label == 'Notebook Hebrew' OR label == 'Notebook'")).firstMatch
        if !target.waitForExistence(timeout: 6) {
            let more = safari.descendants(matching: .any).matching(NSPredicate(format: "label == 'More'")).firstMatch
            if more.exists && more.isHittable {
                more.tap()
            } else if more.exists {
                more.swipeLeft()
                if more.isHittable { more.tap() }
            }
        }
        XCTAssertTrue(target.waitForExistence(timeout: 8), safari.debugDescription)
        target.tap()
        let title = safari.textFields.matching(NSPredicate(format: "label == 'Title' OR placeholderValue == 'Untitled'")).firstMatch
        XCTAssertTrue(title.waitForExistence(timeout: 10), safari.debugDescription)
        title.coordinate(withNormalizedOffset: CGVector(dx: 0.95, dy: 0.5)).tap()
        if let value = title.value as? String {
            title.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: value.count + 1))
        }
        title.typeText(token)
        XCTAssertEqual(title.value as? String, token)
        screenshot("safari-original-share-sheet")
        let save = safari.buttons["Save"].firstMatch
        XCTAssertTrue(save.waitForExistence(timeout: 8), safari.debugDescription)
        save.tap()
        XCTAssertTrue(save.waitForNonExistence(timeout: 10), safari.debugDescription)
        app.activate()
        remote("wait 2")
        remote("open Inbox/\(token).md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains(link.absoluteString), remote("dump"))
        screenshot("safari-share-reopened")
    }

    /// Exercise the system runner with the installed app and a throwaway library.
    @available(iOS 27.0, *)
    @MainActor
    func testNewNoteSystemIntentReopensMixedText() async throws {
        launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45), app.debugDescription)
        let marker = "מחברת Notebook " + UUID().uuidString
        let definitions = IntentDefinitions(bundleIdentifier: "com.davidpovarsky.NotebookHebrew")
        let intent = definitions.intents["NewNoteIntent"].makeIntent(text: marker)
        _ = try await intent.run()
        XCTAssertTrue(app.wait(for: .runningForeground, timeout: 15))
        let deadline = Date().addingTimeInterval(20)
        while !remote("text").contains(marker) && Date() < deadline {
            try await Task.sleep(for: .milliseconds(250))
        }
        XCTAssertTrue(remote("text").contains(marker), remote("dump"))
        let path = try XCTUnwrap(remote("dump").components(separatedBy: " editing ").first)
        XCTAssertTrue(path.hasSuffix("/Inbox/Untitled.md"), path)
        remote("close")
        remote("wait 1")
        remote("open Inbox/Untitled.md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains(marker), "The intent's text must survive reopening.")
        screenshot("new-note-system-intent-reopened")
    }
    #endif

    #if targetEnvironment(simulator)
    /// Run on a portrait iPhone and a landscape iPad with the software keyboard.
    func testEditorShareRemainsSeparateFromBridgeWhileTyping() {
        launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45), app.debugDescription)
        remote("open Travel/Kyoto trip.md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains("Five days in October."))
        remote("focus end")
        XCTAssertTrue(app.keyboards.firstMatch.waitForExistence(timeout: 15), app.debugDescription)

        let bridge = app.buttons["hanlin.bridge.settings"].firstMatch
        let share = app.buttons["Share"].firstMatch
        XCTAssertTrue(bridge.waitForExistence(timeout: 10) && bridge.isHittable, app.debugDescription)
        XCTAssertTrue(share.waitForExistence(timeout: 10) && share.isHittable, app.debugDescription)
        screenshot("editor-keyboard-share-geometry")
        XCTAssertLessThanOrEqual(bridge.frame.maxY, share.frame.minY,
                                 "Bridge settings \(bridge.frame) cover the editor bar \(share.frame)")
        if UIDevice.current.userInterfaceIdiom == .pad {
            let outline = app.buttons.matching(NSPredicate(format: "label IN %@", ["Show Outline", "Hide Outline"])).firstMatch
            XCTAssertTrue(outline.waitForExistence(timeout: 5), "Expected the split-view editor")
            XCTAssertFalse(bridge.frame.intersects(outline.frame))
        }

        share.tap()
        let copy = app.buttons.matching(NSPredicate(format: "identifier == 'com.apple.UIKit.activity.CopyToPasteboard' OR label == 'Copy'")).firstMatch
        XCTAssertTrue(copy.waitForExistence(timeout: 15) && copy.isHittable, app.debugDescription)
        screenshot("editor-keyboard-original-share-sheet")
    }
    #endif

    func testEnglishRemainsAvailable() {
        launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45), app.debugDescription)
        XCTAssertTrue(element(beginning: "Favorites").waitForExistence(timeout: 15), app.debugDescription)
        remote("open Travel/Kyoto trip.md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains("Five days in October."))
        screenshot("english-editor-regression")
    }

    private func launch(language: String, locale: String) {
        FileManager.default.createFile(atPath: commands.path, contents: nil)
        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", "~/Documents/HebrewAcceptance-\(UUID().uuidString)",
                               "-NotebookLibraryName", language == "he" ? "הספרייה שלי" : "Library",
                               "-NotebookDemo", "YES", "-NotebookTips", "hide",
                               "-AppleLanguages", "(\(language))", "-AppleLocale", locale,
                               "-debugCommandFile", commands.path]
        app.launch()
    }

    private func element(beginning label: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH %@", label)).firstMatch
    }

    private func screenshot(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    @discardableResult
    private func remote(_ command: String, file: StaticString = #filePath, line: UInt = #line) -> String {
        let log = commands.appendingPathExtension("log")
        let before = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
        let handle = try? FileHandle(forWritingTo: commands)
        handle?.seekToEndOfFile()
        handle?.write(Data((command + "\nwait 0.3\n").utf8))
        try? handle?.close()
        let deadline = Date().addingTimeInterval(20)
        while Date() < deadline {
            let now = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
            let added = String(now.dropFirst(before.count))
            if let start = added.range(of: "> \(command)\n"),
               let end = added.range(of: "> wait 0.3", range: start.upperBound..<added.endIndex) {
                return String(added[start.upperBound..<end.lowerBound]).trimmingCharacters(in: .newlines)
            }
            RunLoop.current.run(until: Date().addingTimeInterval(0.1))
        }
        XCTFail("No debug response to \(command)", file: file, line: line)
        return ""
    }
}
