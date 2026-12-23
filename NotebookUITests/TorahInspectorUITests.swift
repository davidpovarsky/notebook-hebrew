import XCTest

/// The Torah panel in the real app: asked for from a note's menu, with a source, its commentaries and links, the notes
/// about it and search, in both languages and appearances. The notes are the test's own, in a folder of its own, so no
/// iCloud Drive or Apple Notes is read. Texts come from Sefaria, so it needs the network; the one about the library on
/// the device runs only when a small one was put in the Simulator (`TEST_RUNNER_TORAH_LIBRARY=1`).
final class TorahInspectorUITests: XCTestCase {
    private var app: XCUIApplication!
    private var folder: URL!
    private var commands: URL!
    private var prefix = ""
    private var hebrew = false

    override func setUpWithError() throws {
        continueAfterFailure = false
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("TorahInspector-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        commands = folder.appendingPathComponent("commands")
        try Data().write(to: commands)
    }

    override func tearDown() {
        app?.terminate()
        XCUIDevice.shared.appearance = .light
        try? FileManager.default.removeItem(at: folder)
        super.tearDown()
    }

    func testPanelInHebrewLight() throws { try tour(hebrew: true, dark: false) }
    func testPanelInHebrewDark() throws { try tour(hebrew: true, dark: true) }
    func testPanelInEnglishLight() throws { try tour(hebrew: false, dark: false) }
    func testPanelInEnglishDark() throws { try tour(hebrew: false, dark: true) }

    func testLibraryOnTheDeviceInHebrew() throws { try localLibrary(hebrew: true, dark: false) }
    func testLibraryOnTheDeviceInEnglish() throws { try localLibrary(hebrew: false, dark: true) }

    // MARK: What is looked at

    private func tour(hebrew: Bool, dark: Bool) throws {
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        picture("lookup")
        choose("Sefaria · Online", "ספריא · מקוון")
        type("Genesis 1:1", into: app.textFields.firstMatch)
        tap(label("Open", "פתח"))

        // The lookup closes, and the source opens over the note.
        let segment = beginning("torah-reader-segment-")
        XCTAssertTrue(segment.waitForExistence(timeout: 60), app.debugDescription)
        picture("source-medium")
        enlarge()
        picture("source")
        segment.tap()

        XCTAssertTrue(tab("Commentaries", "מפרשים").waitForExistence(timeout: 20), app.debugDescription)
        tab("Commentaries", "מפרשים").tap()
        let group = beginning("torah-inspector-commentary-group-")
        XCTAssertTrue(group.waitForExistence(timeout: 60), app.debugDescription)
        picture("commentaries")
        group.tap()
        let source = beginning("torah-inspector-source-")
        if source.waitForExistence(timeout: 10) {
            settle()
            picture("commentaries-open")
            source.tap()
            settle(3)
            picture("commentary-text")
        }

        tab("Links", "קישורים").tap()
        settle(4)
        picture("links")

        tab("Notes", "הערות").tap()
        XCTAssertTrue(beginning("torah-inspector-note-").waitForExistence(timeout: 20), app.debugDescription)
        picture("notes")

        tab("In Documents", "במסמכים").tap()
        XCTAssertTrue(beginning("torah-inspector-related-row-").waitForExistence(timeout: 20), app.debugDescription)
        picture("documents")

        identified("torah-inspector-search-entry").tap()
        let field = identified("torah-unified-search-query")
        XCTAssertTrue(field.waitForExistence(timeout: 10), app.debugDescription)
        settle()
        picture("search-empty")
        type("אור לגויים\n", into: field)
        _ = beginning("torah-unified-search-result-").waitForExistence(timeout: 45)
        settle()
        picture("search")

        // From a panel opened afresh, so that nothing is left over the settings.
        app.terminate()
        try launch(hebrew: hebrew, dark: dark)
        openLibrarySettings()
        picture("settings-library")
    }

    private func localLibrary(hebrew: Bool, dark: Bool) throws {
        try XCTSkipUnless(ProcessInfo.processInfo.environment["TORAH_LIBRARY"] == "1", "No library was put in the Simulator.")
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        picture("local-lookup")
        type("בראשית", into: app.textFields.firstMatch)
        tap(label("Open", "פתח"))
        let segment = beginning("torah-reader-segment-")
        XCTAssertTrue(segment.waitForExistence(timeout: 30), app.debugDescription)
        enlarge()
        picture("local-source")
        segment.tap()
        XCTAssertTrue(tab("Commentaries", "מפרשים").waitForExistence(timeout: 20), app.debugDescription)
        tab("Commentaries", "מפרשים").tap()
        XCTAssertTrue(beginning("torah-inspector-commentary-group-").waitForExistence(timeout: 20), app.debugDescription)
        beginning("torah-inspector-commentary-group-").tap()
        settle(2)
        picture("local-commentaries")
        identified("torah-inspector-search-entry").tap()
        let field = identified("torah-unified-search-query")
        XCTAssertTrue(field.waitForExistence(timeout: 10), app.debugDescription)
        type("השמים\n", into: field)
        XCTAssertTrue(beginning("torah-unified-search-result-").waitForExistence(timeout: 30), app.debugDescription)
        settle()
        picture("local-search")

        app.terminate()
        try launch(hebrew: hebrew, dark: dark)
        openLibrarySettings()
        XCTAssertTrue(app.staticTexts["notebook-fixture"].waitForExistence(timeout: 20), app.debugDescription)
        picture("local-settings-library")
    }

    // MARK: Steps

    private var library: URL { folder.appendingPathComponent("Notes") }
    private var note: String { hebrew ? "הכנה לשבת" : "Weekly portion" }

    private func launch(hebrew: Bool, dark: Bool) throws {
        self.hebrew = hebrew
        prefix = [UIDevice.current.userInterfaceIdiom == .pad ? "ipad" : "iphone", hebrew ? "he" : "en", dark ? "dark" : "light"]
            .joined(separator: "-")
        let link = "https://www.sefaria.org/Genesis.1.1"
        // A note about the source, which has its link alone on the first line, and one that mentions it.
        let notes = hebrew
            ? ["למה פותחת התורה בבריאה": "[בראשית א׳, א׳](\(link))\n\nרש״י שואל למה לא התחילה התורה במצווה הראשונה. לבדוק את הרמב״ן.\n",
               note: "להתחיל מ[בראשית א׳, א׳](\(link)) ולהשוות לתהילים.\n\n- [ ] להכין דף מקורות\n- [ ] לשאול את החברותא\n"]
            : ["Why the Torah opens with creation": "[Genesis 1:1](\(link))\n\nRashi asks why it doesn’t begin with the first commandment. Look at Ramban too.\n",
               note: "Start from [Genesis 1:1](\(link)) and compare with Psalms.\n\n- [ ] Prepare a source sheet\n- [ ] Ask my study partner\n"]
        for (name, text) in notes {
            try text.write(to: library.appendingPathComponent(name + ".md"), atomically: true, encoding: .utf8)
        }
        try Data().write(to: commands)
        try? FileManager.default.removeItem(at: commands.appendingPathExtension("log"))
        XCUIDevice.shared.appearance = dark ? .dark : .light
        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", hebrew ? "הספרייה שלי" : "Library",
                               "-NotebookTips", "hide", "-AppleLanguages", hebrew ? "(he)" : "(en)",
                               "-AppleLocale", hebrew ? "he_IL" : "en_US", "-debugCommandFile", commands.path]
        app.launch()
    }

    private func openLookup() {
        remote("open \(note).md")
        let more = app.buttons.matching(NSPredicate(format: "label == %@", hebrew ? "עוד" : "More"))
        XCTAssertTrue(more.firstMatch.waitForExistence(timeout: 20), app.debugDescription)
        settle(2)
        guard let button = more.allElementsBoundByIndex.last(where: \.isHittable) else { return XCTFail(app.debugDescription) }
        button.tap()
        tap(label("Torah Sources", "מקורות תורה"))
        XCTAssertTrue(app.textFields.firstMatch.waitForExistence(timeout: 15), app.debugDescription)
        settle()
    }

    private func openLibrarySettings() {
        remote("settings")
        let row = identified("notebook-settings-contribution-notebook.torah.library")
        XCTAssertTrue(app.navigationBars[hebrew ? "הגדרות" : "Settings"].waitForExistence(timeout: 15), app.debugDescription)
        for _ in 0..<6 where !row.exists || !row.isHittable { app.swipeUp(velocity: .slow) }
        row.tap()
        XCTAssertTrue(app.navigationBars[hebrew ? "ספריית התורה" : "Torah Library"].waitForExistence(timeout: 10), app.debugDescription)
        settle(3)
    }

    /// Chooses a provider in the lookup's menu, unless it is chosen already.
    private func choose(_ english: String, _ inHebrew: String) {
        let name = hebrew ? inHebrew : english
        let chosen = app.buttons.matching(NSPredicate(format: "label CONTAINS %@ OR value CONTAINS %@", name, name)).firstMatch
        guard !chosen.exists else { return }
        app.buttons.matching(NSPredicate(format: "label CONTAINS %@", hebrew ? "ספק המקור" : "Source provider")).firstMatch.tap()
        tap(label(english, inHebrew))
    }

    /// Pulls the sheet up to its large size, on an iPhone; on an iPad it has one size.
    private func enlarge() {
        guard UIDevice.current.userInterfaceIdiom == .phone, identified("torah-inspector-sheet-medium").exists,
              let bar = app.navigationBars.allElementsBoundByIndex.last else { return }
        let start = bar.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.1))
        start.press(forDuration: 0.1, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.05)))
        settle(1.5)
    }

    private func type(_ text: String, into field: XCUIElement) {
        field.tap()
        field.typeText(text)
    }

    private func label(_ english: String, _ inHebrew: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", hebrew ? inHebrew : english)).firstMatch
    }

    private func tab(_ english: String, _ inHebrew: String) -> XCUIElement {
        app.segmentedControls.buttons[hebrew ? inHebrew : english].firstMatch
    }

    private func identified(_ identifier: String) -> XCUIElement {
        app.descendants(matching: .any).matching(identifier: identifier).firstMatch
    }

    private func beginning(_ identifier: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH %@", identifier)).firstMatch
    }

    private func tap(_ element: XCUIElement, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(element.waitForExistence(timeout: 15), app.debugDescription, file: file, line: line)
        element.tap()
    }

    private func settle(_ seconds: TimeInterval = 1) { Thread.sleep(forTimeInterval: seconds) }

    private func picture(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = "\(prefix)-\(name)"
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    /// Runs a debug remote command in the app.
    private func remote(_ command: String, file: StaticString = #filePath, line: UInt = #line) {
        let log = commands.appendingPathExtension("log")
        let handle = try? FileHandle(forWritingTo: commands)
        handle?.seekToEndOfFile()
        handle?.write(Data((command + "\n").utf8))
        try? handle?.close()
        let answered = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            ((try? String(contentsOf: log, encoding: .utf8)) ?? "").contains("> \(command)\n")
        }, object: nil)
        XCTAssertEqual(XCTWaiter().wait(for: [answered], timeout: 45), .completed, "no answer to \(command)", file: file, line: line)
    }
}
