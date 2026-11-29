import XCTest

/// Verifies discovery in Apple's actual Shortcuts editor, not just compiled metadata.
final class ShortcutsDiscoveryUITests: XCTestCase {
    func testSyncActionIsDiscoverableInSystemEditor() {
        continueAfterFailure = false
        let notebook = XCUIApplication()
        notebook.launchArguments = ["-AppleLanguages", "(en)", "-AppleLocale", "en_US"]
        notebook.launch()
        let shortcuts = XCUIApplication(bundleIdentifier: "com.apple.shortcuts")
        shortcuts.activate()
        let welcome = shortcuts.buttons["Continue"]
        if welcome.waitForExistence(timeout: 5) && welcome.isHittable { welcome.tap() }
        capture("shortcuts-discovery-library")
        // A consent sheet from an earlier synthetic import may still be open.
        if shortcuts.buttons["Add Shortcut"].exists && shortcuts.buttons["Cancel"].exists {
            shortcuts.buttons["Cancel"].tap()
        }
        if shortcuts.navigationBars["All Shortcuts"].exists == false {
            let all = shortcuts.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "All Shortcuts")).firstMatch
            if all.exists && all.isHittable { all.tap() }
        }
        let add = shortcuts.buttons.matching(NSPredicate(format: "label == 'Create Shortcut' OR label == 'New Shortcut' OR label == 'Add Shortcut' OR label == 'Add' OR identifier == 'add'")).firstMatch
        if add.waitForExistence(timeout: 15) && add.isHittable { add.tap() }
        let newShortcut = shortcuts.buttons["New Shortcut"]
        if newShortcut.exists && newShortcut.isHittable { newShortcut.tap() }
        let edit = shortcuts.buttons["Edit"].firstMatch
        let preparing = shortcuts.staticTexts["Preparing support for Describe a Shortcut"].firstMatch
        if edit.waitForExistence(timeout: 10) && edit.isHittable {
            edit.tap()
        } else if preparing.exists || shortcuts.navigationBars["New Shortcut"].exists {
            // The iOS 27 Describe screen can report its visible Edit control as
            // non-hittable in AX. The observed iPhone toolbar is at top right.
            shortcuts.coordinate(withNormalizedOffset: CGVector(dx: 0.885, dy: 0.097)).tap()
        }
        Thread.sleep(forTimeInterval: 2)
        if preparing.exists {
            capture("describe-screen-blocked")
            XCTFail("Could not reach manual action editor; system Describe screen still visible.")
            return
        }
        capture("shortcuts-discovery-editor-entry")
        let searchField = shortcuts.searchFields.firstMatch
        let textField = shortcuts.textFields.matching(NSPredicate(format: "label CONTAINS[c] 'Search' OR placeholderValue CONTAINS[c] 'Search'")).firstMatch
        let search = searchField.exists ? searchField : textField
        guard search.waitForExistence(timeout: 20) else {
            capture("shortcuts-discovery-no-search")
            XCTFail("Shortcuts editor search unavailable: " + shortcuts.debugDescription)
            return
        }
        guard search.isHittable else {
            capture("shortcuts-search-not-visible")
            XCTFail("Editor search is not hittable: " + shortcuts.debugDescription)
            return
        }
        search.tap()
        let clear = shortcuts.buttons["Clear text"].firstMatch
        if clear.exists && clear.isHittable { clear.tap() }
        else if let text = search.value as? String, !text.isEmpty && text != "Search" {
            search.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: text.count + 10))
        }
        // The system editor can persist a query across tests. Require an exact
        // fresh prefix instead of accepting an accidentally concatenated query.
        search.typeText("Synchronize")
        XCTAssertEqual(search.value as? String, "Synchronize", "Unexpected search query")
        let matches = shortcuts.descendants(matching: .any).matching(NSPredicate(format: "label == 'Synchronize Apple Notes' OR label == 'Import Apple Notes' OR label == 'סנכרון פתקים מ־Apple Notes'"))
        let action = matches.allElementsBoundByIndex.first(where: { $0.elementType != .searchField && $0.elementType != .textField && $0.isHittable })
        if action == nil {
            // Allow the system catalog a bounded indexing interval.
            Thread.sleep(forTimeInterval: 5)
        }
        capture("shortcuts-discovery-search")
        let result = matches.allElementsBoundByIndex.first(where: { $0.elementType != .searchField && $0.elementType != .textField && $0.isHittable })
        XCTAssertNotNil(result, "Action absent from the real system catalog: " + shortcuts.debugDescription)
        guard let result else { return }
        result.tap()
        capture("shortcuts-discovery-inserted")
        XCTAssertFalse(shortcuts.staticTexts.matching(NSPredicate(format: "label CONTAINS[c] 'Unknown Action' OR label CONTAINS[c] 'Missing Action'")).firstMatch.exists)
        let configured = shortcuts.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS[c] 'Import exported notes' OR label CONTAINS[c] 'Import configured folder' OR label CONTAINS[c] 'Synchronize Apple Notes'")).firstMatch
        XCTAssertTrue(configured.waitForExistence(timeout: 10), shortcuts.debugDescription)
    }

    private func capture(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
