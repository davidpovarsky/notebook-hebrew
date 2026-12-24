import XCTest

/// The Torah panel in the real app: asked for from a note's menu, with a source, its commentaries and links, the notes
/// about it and search, in both languages and appearances. The notes are the test's own, in a folder of its own, so no
/// iCloud Drive or Apple Notes is read. Texts come from Sefaria, so it needs the network; the ones about the library
/// on the device need a small one to put in the Simulator's shared folder: `TEST_RUNNER_TORAH_LIBRARY` is its path and
/// `TEST_RUNNER_TORAH_SHARED_FOLDER` that of the App Group. They skip without.
final class TorahInspectorUITests: XCTestCase {
    private var app: XCUIApplication!
    private var folder: URL!
    private var commands: URL!
    private var prefix = ""
    private var hebrew = false

    /// Where the Simulator stays light whatever a test asks for, `simctl ui <device> appearance dark` before the dark ones
    /// and `TEST_RUNNER_TORAH_APPEARANCE_IS_SET=1` do it.
    private var appearanceIsSet: Bool { ProcessInfo.processInfo.environment["TORAH_APPEARANCE_IS_SET"] == "1" }

    override func setUpWithError() throws {
        continueAfterFailure = false
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("TorahInspector-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        commands = folder.appendingPathComponent("commands")
        try Data().write(to: commands)
    }

    override func tearDown() {
        app?.terminate()
        if !appearanceIsSet { XCUIDevice.shared.appearance = .light }
        try? FileManager.default.removeItem(at: folder)
        super.tearDown()
    }

    func testPanelInHebrewLight() throws { try tour(hebrew: true, dark: false) }
    func testPanelInHebrewDark() throws { try tour(hebrew: true, dark: true) }
    func testPanelInEnglishLight() throws { try tour(hebrew: false, dark: false) }
    func testPanelInEnglishDark() throws { try tour(hebrew: false, dark: true) }

    func testLibraryOnTheDeviceInHebrew() throws { try localLibrary(hebrew: true, dark: false) }
    func testLibraryOnTheDeviceInEnglish() throws { try localLibrary(hebrew: false, dark: true) }

    func testLibraryThatCannotBeReadInHebrew() throws { try libraryErrors(hebrew: true, dark: false) }
    func testLibraryThatCannotBeReadInEnglish() throws { try libraryErrors(hebrew: false, dark: false) }

    /// In a build without the search engine (`prepare-corpus.py --without-search`).
    func testSearchIsNotAvailableInHebrew() throws { try searchUnavailable(hebrew: true, dark: false) }
    func testSearchIsNotAvailableInEnglish() throws { try searchUnavailable(hebrew: false, dark: false) }

    /// Taken out from the panel, a link in a link leaves its words, and Undo and Redo go over the whole of it.
    func testAssistantsNameInHebrew() throws { try assistantsName(hebrew: true) }
    func testAssistantsNameInEnglish() throws { try assistantsName(hebrew: false) }

    func testDatesInHebrew() throws { try dates(hebrew: true) }
    func testDatesInEnglish() throws { try dates(hebrew: false) }

    func testUnlinkingInTheOpenNoteAndUndo() throws {
        try launch(hebrew: false, dark: false)
        let link = "https://www.sefaria.org/Genesis.1.1"
        let before = "See [the *very* [first](\(link)) verse](\(link)) again, and all of this stays.\n"
        try before.write(to: library.appendingPathComponent(note + ".md"), atomically: true, encoding: .utf8)
        openLookup()
        choose("Sefaria · Online", "ספריא · מקוון")
        type("Genesis 1:1", into: reference)
        tap(label("Open", "פתח"))
        let segment = beginning("torah-reader-segment-")
        XCTAssertTrue(segment.waitForExistence(timeout: 60), app.debugDescription)
        enlarge()
        segment.tap()
        tap(tab("In Documents", "במסמכים"))
        let row = app.descendants(matching: .any).matching(NSPredicate(
            format: "identifier BEGINSWITH %@ AND identifier ENDSWITH %@", "torah-inspector-related-row-", note + ".md")).firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 20), app.debugDescription)
        row.press(forDuration: 1.2)
        tap(label("Unlink source", "הסר קישור למקור"))
        let after = "See the *very* first verse again, and all of this stays."
        waitForText(after)
        picture("unlinked")
        // The panel closes itself, as the note it was asked for in has another text now.
        XCTAssertTrue(segment.waitForNonExistence(timeout: 20), app.debugDescription)
        settle()
        remote("undo")
        waitForText(before.trimmingCharacters(in: .newlines))
        remote("redo")
        waitForText(after)
    }

    // MARK: What is looked at

    private func tour(hebrew: Bool, dark: Bool) throws {
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        picture("lookup")
        choose("Sefaria · Online", "ספריא · מקוון")
        type("Genesis 1:1", into: reference)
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

        // By the assistant's name in Names.strings, not the kit's "AI".
        tab("Navon", "נבון").tap()
        settle(4)
        picture("assistant")
        // The chat itself, not only its name: it was refused in every plain note, for want of a document identifier.
        XCTAssertFalse(containing(hebrew ? "השיחה המקורית אינה זמינה" : "This original conversation is not available").exists,
                       app.debugDescription)
        XCTAssertFalse(containing("Hanlin").exists, app.debugDescription)
        tab("In Documents", "במסמכים").tap()

        openSearch()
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
        try install()
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        picture("local-lookup")
        type("בראשית", into: reference)
        tap(label("Open", "פתח"))
        openCommentariesOfLocalSource()
        picture("local-commentaries")
        openSearch()
        let field = identified("torah-unified-search-query")
        XCTAssertTrue(field.waitForExistence(timeout: 10), app.debugDescription)
        type("השמים\n", into: field)
        XCTAssertTrue(beginning("torah-unified-search-result-").waitForExistence(timeout: 30), app.debugDescription)
        settle()
        picture("local-search")
        XCTAssertFalse(app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS 'otzaria:'")).firstMatch.exists,
                       "The library's own address is shown: " + app.debugDescription)
        beginning("torah-unified-search-result-").tap()
        XCTAssertTrue(beginning("torah-reader-segment-").waitForExistence(timeout: 30), app.debugDescription)
        settle()
        picture("local-search-opened")

        // A link to the source, tapped in a note.
        app.terminate()
        try launch(hebrew: hebrew, dark: dark)
        let words = hebrew ? "פסוק ראשון" : "first verse"
        try "[\(words)](torah-source://otzaria/otzaria%3Av1%3A1%3A0?book=genesis.txt)\n"
            .write(to: library.appendingPathComponent(note + ".md"), atomically: true, encoding: .utf8)
        remote("open \(note).md")
        settle(2)
        remote("tapobject \(words)")
        XCTAssertTrue(beginning("torah-reader-segment-").waitForExistence(timeout: 30), app.debugDescription)
        settle()
        picture("local-link")

        app.terminate()
        try launch(hebrew: hebrew, dark: dark)
        openLibrarySettings()
        XCTAssertTrue(app.staticTexts["notebook-fixture"].waitForExistence(timeout: 20), app.debugDescription)
        picture("local-settings-library")
    }

    private func openCommentariesOfLocalSource() {
        let segment = beginning("torah-reader-segment-")
        XCTAssertTrue(segment.waitForExistence(timeout: 30), app.debugDescription)
        enlarge()
        picture("local-source")
        segment.tap()
        tap(tab("Commentaries", "מפרשים"))
        let group = beginning("torah-inspector-commentary-group-")
        XCTAssertTrue(group.waitForExistence(timeout: 20), app.debugDescription)
        // By its book's name, not by its address in the library.
        XCTAssertTrue(app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", "רש״י על בראשית")).firstMatch.exists,
                      app.debugDescription)
        group.tap()
        settle(2)
    }

    /// What Maayanot writes while it puts a new library in place. All of it: with a field missing it reads as damage.
    private static let updateInProgress: Data = {
        let transaction = "6F9619FF-8B86-4011-B42D-00C04FC964FF", digest = String(repeating: "a", count: 64)
        func member(_ kind: String, _ payload: String, _ manifest: String, _ type: FileAttributeType) -> [String: Any] {
            let staged = ".migrating.1-" + transaction
            return ["version": 1, "kind": kind, "profileID": "production", "transactionID": transaction,
                    "destinationPayloadName": payload, "destinationMetadataName": manifest,
                    "stagedPayloadName": payload + staged, "stagedMetadataName": manifest + staged,
                    "incomingPayload": ["device": 1, "inode": 1, "type": type.rawValue, "size": 1],
                    "incomingMetadata": ["device": 1, "inode": 2, "type": FileAttributeType.typeRegular.rawValue, "size": 1]]
        }
        let record: [String: Any] = [
            "schemaVersion": 1, "transactionID": transaction, "profileID": "production", "profileVersion": 1,
            "phase": "publishing", "sourceAssetSHA256": digest, "archiveSHA256": digest, "databaseSHA256": digest,
            "database": member("database", "seforim.db", "seforim-installation.json", .typeRegular),
            "zayit": member("zayitInstallation", "index", "zayit-installation.json", .typeDirectory),
        ]
        return try! JSONSerialization.data(withJSONObject: record)
    }()

    private func libraryErrors(hebrew: Bool, dark: Bool) throws {
        let states: [(String, String, String, (URL) throws -> Void)] = [
            ("missing", "The Maayanot Library isn't on this device yet. Download it in Maayanot.",
             "ספריית מעיינות עדיין לא נמצאת במכשיר. אפשר להוריד אותה במעיינות.", { try FileManager.default.removeItem(at: $0) }),
            ("updating", "The Maayanot Library is being updated. Try again when the update is done.",
             "ספריית מעיינות מתעדכנת כעת. אפשר לנסות שוב כשהעדכון יסתיים.",
             { try Self.updateInProgress.write(to: $0.appendingPathComponent("corpus-generation-pending.json")) }),
            ("incompatible", "The installed Maayanot Library doesn't match this version of Notebook. Update both apps.",
             "ספריית מעיינות המותקנת אינה מתאימה לגרסה הזאת של מחברת. יש לעדכן את שתי האפליקציות.", { root in
                let manifest = root.appendingPathComponent("Zayit/zayit-installation.json")
                let text = try String(contentsOf: manifest, encoding: .utf8)
                try text.replacingOccurrences(of: #""indexSchemaVersion": 3"#, with: #""indexSchemaVersion": 2"#)
                    .write(to: manifest, atomically: true, encoding: .utf8)
            }),
            ("damaged", "The installed Maayanot Library is damaged. Repair it in Maayanot.",
             "ספריית מעיינות המותקנת פגומה. אפשר לתקן אותה במעיינות.", { root in
                let database = root.appendingPathComponent("seforim.db")
                var data = try Data(contentsOf: database)
                data[data.count - 1] ^= 1
                try data.write(to: database)
            }),
        ]
        for (name, english, inHebrew, damage) in states {
            try install()
            try damage(sharedLibrary())
            try launch(hebrew: hebrew, dark: dark)
            openLibrarySettings()
            picture("library-\(name)")
            // The names in it have invisible marks around them, which keep their direction apart from the sentence's.
            let marked = (hebrew ? inHebrew : english).map { NSRegularExpression.escapedPattern(for: String($0)) }
                .joined(separator: "[\u{2068}\u{2069}]*")
            let message = NSPredicate(format: "label MATCHES %@", "(?s).*" + marked + ".*")
            XCTAssertTrue(app.descendants(matching: .any).matching(message).firstMatch.exists, name + ": " + app.debugDescription)
            app.terminate()
        }
        // Asked for in the lookup, the same is said over the note.
        try install()
        try FileManager.default.removeItem(at: sharedLibrary())
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        choose("Otzaria · On device", "אוצריא · במכשיר")
        type("בראשית", into: reference)
        tap(label("Open", "פתח"))
        XCTAssertTrue(app.alerts.firstMatch.waitForExistence(timeout: 20), app.debugDescription)
        settle()
        picture("library-alert")
    }

    private func searchUnavailable(hebrew: Bool, dark: Bool) throws {
        try XCTSkipUnless(ProcessInfo.processInfo.environment["TORAH_WITHOUT_SEARCH"] == "1", "Only in a build without the search engine.")
        try install()
        try launch(hebrew: hebrew, dark: dark)
        openLookup()
        type("בראשית", into: reference)
        tap(label("Open", "פתח"))
        openCommentariesOfLocalSource()
        openSearch()
        XCTAssertTrue(label("Search Isn’t Available", "החיפוש אינו זמין").waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertFalse(identified("torah-unified-search-query").exists)
        settle()
        picture("search-unavailable")
    }

    /// Dates are Hebrew at first in Hebrew and Gregorian in English; Settings shows them in the other calendar, or both.
    private func dates(hebrew: Bool) throws {
        try launch(hebrew: hebrew, dark: false)
        let old = hebrew ? "ישן" : "Old"
        let file = library.appendingPathComponent(old + ".md")
        try "- [ ] \(old) 📅 2027-01-12\n".write(to: file, atomically: true, encoding: .utf8)
        // 24 October 2026, at noon in any place: 13 Heshvan 5787.
        try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: 1_792_843_200)], ofItemAtPath: file.path)
        settle(3)
        remote("open \(old).md")
        let gregorian = "2026", inHebrew = hebrew ? "י״ג בחשון ה׳תשפ״ז" : "13 Heshvan 5787"
        XCTAssertTrue(containing(hebrew ? inHebrew : gregorian).waitForExistence(timeout: 15), app.debugDescription)
        XCTAssertFalse(containing(hebrew ? gregorian : inHebrew).exists, app.debugDescription)
        picture("dates-note")
        remote("settings")
        let row = identified("dates-shown")
        XCTAssertTrue(app.navigationBars[hebrew ? "הגדרות" : "Settings"].waitForExistence(timeout: 15), app.debugDescription)
        for _ in 0..<8 where !row.exists || !row.isHittable { app.swipeUp(velocity: .slow) }
        picture("dates-settings")
        row.tap()
        settle()
        picture("dates-choice")
        tap(app.buttons[hebrew ? "עברי ולועזי" : "Hebrew and Gregorian"].firstMatch)
        settle()
        picture("dates-settings-both")
        tap(label("Done", "סיום"))
        XCTAssertTrue(containing(inHebrew).waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertTrue(containing(gregorian).exists, app.debugDescription)
        settle()
        picture("dates-note-both")
        // Back to the language's own, which leaves the next test the app as it was.
        remote("settings")
        for _ in 0..<8 where !row.exists || !row.isHittable { app.swipeUp(velocity: .slow) }
        row.tap()
        tap(app.buttons[hebrew ? "עברי" : "Gregorian"].firstMatch)
        settle()
    }

    /// The assistant goes by the name in Names.strings, in Settings and on its own pages.
    private func assistantsName(hebrew: Bool) throws {
        try launch(hebrew: hebrew, dark: false)
        remote("open \(note).md")
        remote("settings")
        XCTAssertTrue(app.navigationBars[hebrew ? "הגדרות" : "Settings"].waitForExistence(timeout: 15), app.debugDescription)
        let name = app.buttons[hebrew ? "נבון" : "Navon"].firstMatch
        for _ in 0..<8 where !name.exists || !name.isHittable { app.swipeUp(velocity: .slow) }
        XCTAssertFalse(containing("Hanlin").exists, app.debugDescription)
        name.tap()
        settle(4)
        picture("assistant-settings")
        XCTAssertFalse(containing("Hanlin").exists, app.debugDescription)
    }

    private func containing(_ words: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", words)).firstMatch
    }

    private func sharedLibrary() throws -> URL {
        guard let shared = ProcessInfo.processInfo.environment["TORAH_SHARED_FOLDER"] else {
            throw XCTSkip("No library to put in the Simulator.")
        }
        return URL(fileURLWithPath: shared).appendingPathComponent("Otzaria")
    }

    /// A whole copy of the small library, as Maayanot would have installed it.
    private func install() throws {
        guard let small = ProcessInfo.processInfo.environment["TORAH_LIBRARY"] else {
            throw XCTSkip("No library to put in the Simulator.")
        }
        let place = try sharedLibrary()
        try? FileManager.default.removeItem(at: place)
        try FileManager.default.copyItem(at: URL(fileURLWithPath: small), to: place)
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
        if !appearanceIsSet { XCUIDevice.shared.appearance = dark ? .dark : .light }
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
        XCTAssertTrue(reference.waitForExistence(timeout: 15), app.debugDescription)
        settle()
    }

    /// Search is on the panel's first page: the pages after it have the way back only.
    private func openSearch() {
        let entry = identified("torah-inspector-search-entry")
        for _ in 0..<4 where !entry.exists {
            // By its identifier: on iPad the last bar may be the sidebar's, whose first button is not a way back.
            app.buttons.matching(identifier: "BackButton").allElementsBoundByIndex.last { $0.isHittable }?.tap()
            settle(1.5)
        }
        tap(entry)
    }

    /// The lookup's field. By its name, as the first text field on an iPhone is the title of the note under the lookup.
    private var reference: XCUIElement { app.textFields[hebrew ? "מראה מקום או ספר" : "Reference or book"].firstMatch }

    private func openLibrarySettings() {
        remote("settings")
        let row = identified("notebook-settings-contribution-notebook.torah.library")
        XCTAssertTrue(app.navigationBars[hebrew ? "הגדרות" : "Settings"].waitForExistence(timeout: 15), app.debugDescription)
        for _ in 0..<6 where !row.exists || !row.isHittable { app.swipeUp(velocity: .slow) }
        row.tap()
        let page = app.navigationBars[hebrew ? "ספריית מעיינות" : "Maayanot Library"]
        XCTAssertTrue(page.waitForExistence(timeout: 10), app.debugDescription)
        settle(3)
        XCTAssertTrue(page.exists, "The page closed by itself: " + app.debugDescription)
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

    /// What the open note says, by the debug remote's `text`.
    private func waitForText(_ text: String, file: StaticString = #filePath, line: UInt = #line) {
        let log = commands.appendingPathExtension("log")
        let says = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            let before = ((try? String(contentsOf: log, encoding: .utf8)) ?? "").count
            self.remote("text")
            self.remote("wait 0.2")
            return ((try? String(contentsOf: log, encoding: .utf8)) ?? "").dropFirst(before).contains(text)
        }, object: nil)
        XCTAssertEqual(XCTWaiter().wait(for: [says], timeout: 20), .completed, "never: \(text)", file: file, line: line)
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
        let before = ((try? String(contentsOf: log, encoding: .utf8)) ?? "").count
        let handle = try? FileHandle(forWritingTo: commands)
        handle?.seekToEndOfFile()
        handle?.write(Data((command + "\n").utf8))
        try? handle?.close()
        let answered = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            ((try? String(contentsOf: log, encoding: .utf8)) ?? "").dropFirst(before).contains("> \(command)\n")
        }, object: nil)
        XCTAssertEqual(XCTWaiter().wait(for: [answered], timeout: 45), .completed, "no answer to \(command)", file: file, line: line)
    }
}
