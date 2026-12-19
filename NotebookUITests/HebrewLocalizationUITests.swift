import XCTest

/// Exercises the actual localized app on both device families, including a mixed-language file save/reopen.
final class HebrewLocalizationUITests: XCTestCase {
    private var app: XCUIApplication!
    private let library = FileManager.default.temporaryDirectory
        .appendingPathComponent("HebrewAcceptance-\(UUID().uuidString)", isDirectory: true)
    private let commands = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("hebrew-commands-\(UUID().uuidString).txt")

    override func setUp() {
        super.setUp()
        continueAfterFailure = false
        XCUIDevice.shared.orientation = UIDevice.current.userInterfaceIdiom == .pad ? .landscapeLeft : .portrait
    }

    override func tearDown() {
        app?.terminate()
        try? FileManager.default.removeItem(at: library)
        try? FileManager.default.removeItem(at: commands)
        try? FileManager.default.removeItem(at: commands.appendingPathExtension("log"))
        super.tearDown()
    }

    func testHebrewHomeAndLeadingLayout() throws {
        try launch(language: "he", locale: "he_IL")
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

    func testOriginalMiniAppsCatalogInEnglishPortrait() throws {
        XCUIDevice.shared.orientation = .portrait
        let (grid, before) = try openMiniAppsCatalog(hebrew: false)
        let close = app.buttons["hanlin-miniapps-navigation-close"].firstMatch
        XCTAssertTrue(close.waitForExistence(timeout: 10))
        XCTAssertEqual(close.label, "Close")
        XCTAssertTrue(close.isHittable)
        let parity = revealMiniAppCard(named: "Swift Parity", in: grid)
        XCTAssertTrue(parity.exists && parity.isHittable)
        screenshot("original-catalog-en-portrait")
        close.tap()
        XCTAssertTrue(grid.waitForNonExistence(timeout: 10))
        XCTAssertEqual(remote("text"), before)
    }

    func testHebrewMiniAppsLaunchInsideNotebook() throws {
        let (catalog, before) = try openMiniAppsCatalog(hebrew: true)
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

    func testSwiftParityInHebrew() throws {
        try verifySwiftParity(hebrew: true)
    }

    func testSwiftParityInEnglish() throws {
        try verifySwiftParity(hebrew: false)
    }

    private func verifySwiftParity(hebrew: Bool) throws {
        // The runner opts in after verifying the resolved root SDK and its bundled resources.
        try XCTSkipUnless(ProcessInfo.processInfo.environment["NOTEBOOK_PARITY_SDK_SHA"] ==
            "3d16ac4b19d7c4157d91dc406b4fb0a453a351e7", "Requires the localized Hanlin root package")
        let (catalog, before) = try openMiniAppsCatalog(hebrew: hebrew)
        let cardID = "hanlin-package-card-hanlin.demo.swift-parity"
        let card = app.buttons.matching(NSPredicate(format: "identifier == %@", cardID)).firstMatch
        reveal(card, in: catalog)
        XCTAssertTrue(card.exists && card.isHittable)
        XCTAssertEqual(card.label, hebrew ? "מקבילת Swift" : "Swift Parity")
        let language = hebrew ? "he" : "en"
        screenshot("parity-catalog-" + language)
        card.tap()
        let done = app.buttons["hanlin-miniapps-app-close"].firstMatch
        XCTAssertTrue(done.waitForExistence(timeout: 30))
        XCTAssertFalse(app.buttons["hanlin-miniapps-app-unavailable-close"].exists)
        let field = app.textFields["swift-parity-name"].firstMatch
        XCTAssertTrue(field.waitForExistence(timeout: 10))
        XCTAssertEqual(field.identifier, "swift-parity-name")
        XCTAssertEqual(field.label, hebrew ? "שם" : "Name")
        XCTAssertEqual(field.value as? String, "Hanlin")
        XCTAssertTrue(app.buttons.matching(NSPredicate(format: "label == %@", hebrew ? "טעינה מחדש" : "Reload")).firstMatch.exists)
        screenshot("parity-content-" + language)
        exerciseLocalInput(field, name: "swift-parity-" + language)
        done.tap()
        XCTAssertTrue(done.waitForNonExistence(timeout: 10))
        XCTAssertTrue(catalog.waitForExistence(timeout: 10))
        let close = app.buttons["hanlin-miniapps-navigation-close"].firstMatch
        XCTAssertEqual(close.label, hebrew ? "סגירה" : "Close")
        close.tap()
        XCTAssertTrue(catalog.waitForNonExistence(timeout: 10))
        XCTAssertEqual(remote("text"), before)
    }

    private func openMiniAppsCatalog(hebrew: Bool) throws -> (XCUIElement, String) {
        try launch(language: hebrew ? "he" : "en", locale: hebrew ? "he_IL" : "en_US")
        XCTAssertTrue(element(beginning: hebrew ? "משימות" : "To-dos").waitForExistence(timeout: 45))
        remote(hebrew ? "open טיולים/טיול לירושלים.md" : "open Travel/Kyoto trip.md")
        remote("wait 1")
        let before = remote("text")
        XCTAssertTrue(before.contains(hebrew ? "# טיול לירושלים" : "Five days in October."))
        let more = app.buttons[hebrew ? "עוד" : "More"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10))
        more.tap()
        let browser = element(beginning: hebrew ? "מיני־אפליקציות" : "Mini Apps")
        XCTAssertTrue(browser.waitForExistence(timeout: 5))
        browser.tap()
        let catalog = app.descendants(matching: .any)["hanlin-apps-catalog"].firstMatch
        XCTAssertTrue(catalog.waitForExistence(timeout: 30))
        XCTAssertGreaterThanOrEqual(catalog.frame.width, app.frame.width - 48,
                                    "The original grid must use the host window, not a page sheet.")
        return (catalog, before)
    }

    private func revealMiniAppCard(named name: String, in catalog: XCUIElement) -> XCUIElement {
        // Supplemental packages still use a name-based identifier and a combined label.
        let prefix = "hanlin-package-card-"
        let match = NSPredicate(format: "identifier == %@ OR (identifier BEGINSWITH %@ AND label == %@)",
                                prefix + name, prefix, name)
        let card = app.buttons.matching(match).firstMatch
        reveal(card, in: catalog)
        return card
    }

    private func reveal(_ card: XCUIElement, in catalog: XCUIElement) {
        // LazyVGrid mounts cards as they approach the viewport. The catalog
        // restores its scroll position after closing a Mini App.
        for _ in 0..<6 where !card.exists || !card.isHittable {
            catalog.swipeDown()
        }
        for _ in 0..<8 where !card.exists || !card.isHittable {
            catalog.swipeUp()
        }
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

    func testHebrewMiniAppToolbarAndLibraryRoundTrip() throws {
        try launch(language: "he", locale: "he_IL")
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

    func testMixedHebrewEnglishNoteSurvivesEditingAndReopening() throws {
        try launch(language: "he", locale: "he_IL")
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

    func testEnglishRemainsAvailable() throws {
        try launch(language: "en", locale: "en_US")
        XCTAssertTrue(element(beginning: "To-dos").waitForExistence(timeout: 45), app.debugDescription)
        XCTAssertTrue(element(beginning: "Favorites").waitForExistence(timeout: 15), app.debugDescription)
        remote("open Travel/Kyoto trip.md")
        remote("wait 1")
        XCTAssertTrue(remote("text").contains("Five days in October."))
        screenshot("english-editor-regression")
    }

    private func launch(language: String, locale: String) throws {
        app = XCUIApplication()
        app.terminate()
        let log = commands.appendingPathExtension("log")
        try Data().write(to: commands)
        try Data().write(to: log)
        app.launchArguments = ["-NotebookLibrary", library.path,
                               "-NotebookLibraryName", language == "he" ? "הספרייה שלי" : "Library",
                               "-NotebookDemo", "YES", "-NotebookTips", "hide",
                               "-AppleLanguages", "(\(language))", "-AppleLocale", locale,
                               "-debugCommandFile", commands.path]
        app.launch()

        let ready = "ready " + commands.path
        let acknowledged = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            let contents = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
            return contents.components(separatedBy: .newlines).contains(ready)
        }, object: nil)
        XCTAssertEqual(XCTWaiter.wait(for: [acknowledged], timeout: 45), .completed,
                       "The fresh \(locale) launch did not acknowledge debug path \(commands.path).")

        let notePath = language == "he" ? "טיולים/טיול לירושלים.md" : "Travel/Kyoto trip.md"
        let note = library.appendingPathComponent(notePath)
        let marker = language == "he" ? "# טיול לירושלים" : "Five days in October."
        let seeded = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            (try? String(contentsOf: note, encoding: .utf8))?.contains(marker) == true
        }, object: nil)
        XCTAssertEqual(XCTWaiter.wait(for: [seeded], timeout: 15), .completed,
                       "The \(locale) sample note was not seeded at \(note.path).")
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
