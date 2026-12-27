import XCTest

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
        checkAddOnsSheet(grid, close: close, leadingIsRight: false)
        assertMiniAppCards(["Text Studio", "Sefaria", "Wikipedia", "Translation", "Document and Data Scanner",
                            "Photos", "Screen capture"],
                           excluding: ["Alarms and timers", "Swift Parity", "Contacts", "Mail and Messages", "Apple Music"],
                           in: grid)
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
        screenshot("hebrew-miniapps-catalog")
        // The original iOS 27 catalog on an isolated, fresh installation.
        // Use local edits only. Never approve permissions, send,
        // record, or alter system data on behalf of this test.
        let builtins = [
            "סטודיו טקסט", "ספריא", "ויקיפדיה", "תרגום", "סריקת מסמכים ונתונים", "תמונות", "לכידת מסך"
        ]
        assertMiniAppCards(builtins, excluding: ["שעונים וטיימרים", "מקבילת Swift", "אנשי קשר", "דואר והודעות", "Apple Music"],
                           in: catalog)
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

    func testHebrewAddOnsOpenInASheetWithoutMenus() {
        if UIDevice.current.userInterfaceIdiom == .pad { XCUIDevice.shared.orientation = .portrait }
        launch(language: "he", locale: "he_IL")
        XCTAssertTrue(element(beginning: "משימות").waitForExistence(timeout: 45))
        remote("open טיולים/טיול לירושלים.md")
        remote("wait 1")
        let more = app.buttons["עוד"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10))
        more.tap()
        let browser = element(beginning: "מיני־אפליקציות")
        XCTAssertTrue(browser.waitForExistence(timeout: 5))
        browser.tap()
        let catalog = app.descendants(matching: .any)["hanlin-apps-catalog"].firstMatch
        XCTAssertTrue(catalog.waitForExistence(timeout: 30))
        let close = app.buttons["hanlin-miniapps-navigation-close"].firstMatch
        XCTAssertTrue(close.waitForExistence(timeout: 10))
        screenshot("hebrew-add-ons-sheet")
        checkAddOnsSheet(catalog, close: close, leadingIsRight: true)
        close.tap()
        XCTAssertTrue(catalog.waitForNonExistence(timeout: 10))
    }

    /// The add-ons are a sheet over the note, with Close at the leading side and none of Hanlin's menus on top.
    private func checkAddOnsSheet(_ catalog: XCUIElement, close: XCUIElement, leadingIsRight: Bool, line: UInt = #line) {
        if UIDevice.current.userInterfaceIdiom == .pad {
            XCTAssertLessThan(catalog.frame.width, app.frame.width - 48, "A sheet, not the whole window.", line: line)
        }
        XCTAssertEqual(close.frame.midX > catalog.frame.midX, leadingIsRight, "Close at the side.", line: line)
        for id in ["hanlin-apps-more", "miniapps-preferences"] {
            XCTAssertFalse(app.buttons[id].exists, id, line: line)
        }
        let bar = app.navigationBars.containing(.button, identifier: "hanlin-miniapps-navigation-close").firstMatch
        XCTAssertFalse(bar.buttons["hanlin-apps-add"].exists, "Adding is below the grid.", line: line)
    }

    private func assertMiniAppCards(_ expected: [String], excluding excluded: [String], in catalog: XCUIElement) {
        let cards = catalog.descendants(matching: .any)
            .matching(NSPredicate(format: "identifier BEGINSWITH %@", "hanlin-package-card-"))
        XCTAssertTrue(cards.firstMatch.waitForExistence(timeout: 10))
        // The grid is lazy. Keep every card seen on the way to the Add button below the last row.
        let add = app.buttons["hanlin-apps-add"].firstMatch
        var seen = Set<String>()
        var hittable = Set<String>()
        for step in 0...8 {
            for card in cards.allElementsBoundByAccessibilityElement {
                let name = card.label
                XCTAssertEqual(card.identifier, "hanlin-package-card-" + name)
                seen.insert(name)
                if card.isHittable { hittable.insert(name) }
            }
            if add.exists && add.isHittable { break }
            if step < 8 { catalog.swipeUp(velocity: .slow) }
        }
        XCTAssertTrue(add.exists && add.isHittable)
        for name in expected { XCTAssertTrue(hittable.contains(name), name) }
        for name in excluded { XCTAssertFalse(seen.contains(name), name) }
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

    /// The bar above the keyboard opens on its first page, the leading tool on the right, and is still there when a
    /// list's buttons take room and its pages change. Pages mirrored a second time left it on the last one, only Edit.
    func testHebrewWritingBarKeepsItsFirstPageInAList() {
        launch(language: "he", locale: "he_IL")
        XCTAssertTrue(element(beginning: "משימות").waitForExistence(timeout: 45))
        remote("newnote")
        remote("wait 1")
        remote("focus")
        let hide = app.buttons["הסתרת המקלדת"].firstMatch
        XCTAssertTrue(hide.waitForExistence(timeout: 20), app.debugDescription)
        checkFirstPage(beside: hide)
        remote("type - פריט אחד\\nפריט שני")
        XCTAssertTrue(app.buttons["הגדלת הזחה"].firstMatch.waitForExistence(timeout: 10), app.debugDescription)
        remote("wait 1")
        checkFirstPage(beside: hide)
        screenshot("hebrew-writing-bar-list")
    }

    /// The bar's own Format, as an iPad's toolbar has one too: in the bar's line, and there to tap.
    private func checkFirstPage(beside hide: XCUIElement, line: UInt = #line) {
        let format = app.buttons.matching(NSPredicate(format: "label == %@", "עיצוב")).allElementsBoundByIndex
            .first { abs($0.frame.midY - hide.frame.midY) < 10 }
        XCTAssertEqual(format?.isHittable, true, app.debugDescription, line: line)
        XCTAssertGreaterThan(format?.frame.midX ?? 0, hide.frame.midX, "The first tool leads, on the right.", line: line)
        XCTAssertFalse(app.buttons["עריכת סרגל הכתיבה"].firstMatch.isHittable, "Edit waits on the last page.", line: line)
    }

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
