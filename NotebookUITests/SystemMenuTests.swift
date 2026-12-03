import XCTest

/// Every menu on the iPhone and the iPad is the system's own, with the app's entries and symbols: a row's, touched and
/// held, and the bars' buttons', such as ⋯ and Attach. A finger that holds a row or a button slides to an entry and
/// picks it as it lets go, on an open menu a finger slides from entry to entry, and Move To asks for the folder in a
/// sheet. Held selection requires a fitting action list, checked on the iPad's note menu.
/// The iPhone's tall note preview has a separate overflow, scrolling and action test.
/// The app starts on fresh sample notes in its own home folder, so nothing of yours is touched. With
/// `TEST_RUNNER_MENU_SHOTS` set to a folder, it keeps pictures there.
final class SystemMenuTests: XCTestCase {
    var app: XCUIApplication!
    private var diagnosticsRoot: URL!
    private var commands: URL!

    override func setUpWithError() throws {
        try super.setUpWithError()
        continueAfterFailure = false
        if isPad { XCUIDevice.shared.orientation = .landscapeLeft }
        diagnosticsRoot = FileManager.default.temporaryDirectory
            .appendingPathComponent("SystemMenuDiagnostics-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: diagnosticsRoot, withIntermediateDirectories: true)
        commands = diagnosticsRoot.appendingPathComponent("commands.txt")
        try Data().write(to: commands)
        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", "~/Documents/UITests-\(UUID().uuidString)", "-NotebookLibraryName", "Library",
                               "-NotebookDemo", "YES", "-NotebookTips", "hide", "-AppleLanguages", "(en)", "-AppleLocale", "en_US",
                               "-debugCommandFile", commands.path]
        app.launch()
        try waitForIsolatedLaunch(app, commands: commands, libraryName: "Library", in: self)
    }

    override func tearDown() {
        app?.terminate()
        keepDebugCommandLog(commands, in: self)
        if let diagnosticsRoot { try? FileManager.default.removeItem(at: diagnosticsRoot) }
        super.tearDown()
    }

    // MARK: A row's menu

    func testNoteContextMenuShowsLargePreviewAndPreservesActions() throws {
        let weekend = note()
        weekend.press(forDuration: 0.8)
        let preview = try waitForVisibleNoteContextPreview(app, timeout: 8)
        XCTAssertGreaterThan(preview.frame.height, 200)
        XCTAssertTrue(labelled("Duplicate").exists)
        XCTAssertTrue(labelled("Open").exists)
        XCTAssertTrue(app.windows.firstMatch.frame.insetBy(dx: -1, dy: -1).contains(preview.frame),
                      "The visible native preview must fit the window: \(preview.frame)")
        keepPicture("note-preview", preview: preview)
        try dismissNoteContextPreview(app, preview: preview, actionLabels: ["Open", "Duplicate", "Rename"])
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate"], timeout: 5),
                      app.debugDescription)
        XCTAssertTrue(weekend.exists)
    }

    func testPreviewMenuOpenOpensCorrectNote() throws {
        note().press(forDuration: 0.8)
        _ = try waitForVisibleNoteContextPreview(app, timeout: 8)
        let open = labelled("Open")
        XCTAssertTrue(open.waitForExistence(timeout: 5))
        open.tap()
        XCTAssertTrue(app.textViews.firstMatch.waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate"], timeout: 5),
                      app.debugDescription)
    }

    /// A tall rich preview makes the phone's note menu scroll: in the recorded
    /// 874-point window, its 390-point preview placed Delete at y=935...977.
    /// Lower actions must remain reachable, and Duplicate must create a real copy.
    func testPhoneRichNoteMenuScrollsToLowerActionsAndDuplicates() throws {
        try XCTSkipIf(isPad, "The iPad presents the preview and actions beside one another.")
        note().press(forDuration: 0.8)
        let preview = try waitForVisibleNoteContextPreview(app, timeout: 8)
        let windowFrame = app.windows.firstMatch.frame
        XCTAssertGreaterThan(preview.frame.height, 200)
        XCTAssertTrue(windowFrame.contains(preview.frame), "The tall card must initially fit the phone window.")
        let duplicate = labelled("Duplicate")
        let delete = labelled("Delete")
        XCTAssertTrue(duplicate.waitForExistence(timeout: 5), app.debugDescription)
        XCTAssertTrue(delete.exists, "The lower action must be retained in the rich menu.")
        XCTAssertGreaterThan(delete.frame.maxY, windowFrame.maxY,
                             "This case exercises the overflowing phone menu, not a fitting menu.")
        let menu = app.collectionViews.containing(.button, identifier: "Delete").firstMatch
        XCTAssertTrue(menu.waitForExistence(timeout: 5), app.debugDescription)
        XCTAssertTrue(menu.frame.contains(delete.frame), "Use the native action collection, not the note list.")
        keepPicture("rich-menu-before-scroll", preview: preview)

        scrollMenu(menu, upward: true, evidenceName: "rich-menu-scroll-up-geometry")
        let lowerActionIsVisible = NSPredicate { _, _ in
            delete.exists && delete.isHittable && windowFrame.contains(delete.frame)
        }
        XCTAssertEqual(XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: lowerActionIsVisible, object: nil)],
                                     timeout: 10), .completed,
                       "Native upward scrolling must make Delete fully reachable without selecting it.\n" + app.debugDescription)
        keepPicture("rich-menu-lower-actions")

        // A short viewport can scroll Duplicate above its visible area. Return
        // once through the same native menu, then select its actual action.
        if !duplicate.isHittable || !windowFrame.contains(duplicate.frame) {
            scrollMenu(menu, upward: false, evidenceName: "rich-menu-scroll-down-geometry")
        }
        XCTAssertTrue(duplicate.isHittable && windowFrame.contains(duplicate.frame), app.debugDescription)
        duplicate.tap()
        XCTAssertTrue(starting("Weekend copy").waitForExistence(timeout: 10),
                      "Duplicate must create the real note copy.\n" + app.debugDescription)
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate", "Delete"], timeout: 5),
                      "Selecting Duplicate must dismiss the card and native menu.\n" + app.debugDescription)
        keepPicture("rich-menu-duplicated")
    }

    /// On the fitting home menu, a finger slides from Keep Folders on Top to
    /// Settings and releases. The rich note menu's scrolling is covered above.
    func testSlideOverAnOpenMenu() {
        let more = app.buttons[isPad ? "More for Notebook" : "More"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 20), app.debugDescription)
        more.tap()
        let foldersOnTop = labelled("Keep Folders on Top")
        let settings = labelled("Settings")
        XCTAssertTrue(settings.waitForExistence(timeout: 5), app.debugDescription)
        XCTAssertTrue(foldersOnTop.isHittable && settings.isHittable, app.debugDescription)
        let window = app.windows.firstMatch
        let frame = window.frame
        let source = foldersOnTop.frame
        let target = settings.frame
        XCTAssertTrue(frame.contains(source) && frame.contains(target), "Both actions in the fitting menu must be on screen.")
        let geometry = XCTAttachment(string: "window=\(frame)\nsource=\(source)\naction=\(target)")
        geometry.name = "open-menu-selection-geometry"
        geometry.lifetime = .keepAlways
        add(geometry)
        keepPicture("fitting-menu-before-slide")
        let origin = window.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: source.midX - frame.minX, dy: source.midY - frame.minY))
        let finish = origin.withOffset(CGVector(dx: target.midX - frame.minX, dy: target.midY - frame.minY))
        start.press(forDuration: 0.15, thenDragTo: finish, withVelocity: 200, thenHoldForDuration: 0.2)
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout: 10),
                      "Releasing on Settings must select that action.\n" + app.debugDescription)
        keepPicture("slid")
    }

    /// Move To can't list every folder of an iCloud Drive in the system's menu: it asks in a sheet, as Files does.
    func testMoveToAsksInASheet() {
        let personal = labelled("Personal")
        XCTAssertTrue(personal.waitForExistence(timeout: 20), app.debugDescription)
        personal.press(forDuration: 0.8)
        let moveTo = labelled("Move To")
        XCTAssertTrue(moveTo.waitForExistence(timeout: 5), app.debugDescription)
        moveTo.tap()
        XCTAssertTrue(labelled("Move “Personal”").waitForExistence(timeout: 5), "Move To opens the folder sheet\n" + app.debugDescription)
        keepPicture("move")
    }

    /// The name over a folder's files, touched and held as a row is, brings up its menu, as a tap does: a list's section
    /// header took the touch and hold first, so SwiftUI's menus there never opened (TestFlight, 2026-11-13: a Nextcloud
    /// folder Notebook can't read couldn't be removed on an iPad).
    func testHoldAFoldersName() throws {
        // Once the sample notes are read: reading them again rebuilds the header under a finger that holds it.
        XCTAssertTrue(labelled("Personal").waitForExistence(timeout: 20), app.debugDescription)
        // The name itself: on the iPad the whole header is a button too, which folds the section from its arrow.
        let library = try XCTUnwrap(app.buttons.matching(NSPredicate(format: "label == %@", "Library")).allElementsBoundByIndex.last,
                                    app.debugDescription)
        library.press(forDuration: 0.8)
        let remove = labelled("Remove from Notebook")
        XCTAssertTrue(remove.waitForExistence(timeout: 5), "touching and holding the name opens its menu\n" + app.debugDescription)
        XCTAssertTrue(labelled("New Note").exists, app.debugDescription)
        keepPicture("folder-name-held")
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.97, dy: 0.97)).tap()
        XCTAssertTrue(remove.waitForNonExistence(timeout: 5), "a tap elsewhere closes the menu")

        library.tap()
        XCTAssertTrue(remove.waitForExistence(timeout: 5), "a tap opens it too\n" + app.debugDescription)
        let handwritten = labelled("New Handwritten Note")
        handwritten.tap()
        XCTAssertTrue(labelled("Lined").waitForExistence(timeout: 5), "its submenus open\n" + app.debugDescription)
    }

    /// A card of Recent, touched and held, brings up its note's menu, and Move To in it asks in a sheet. The cards share
    /// one row of a list, which lifted the whole row for the menu (the iPhone, 2026-11-14): each card has a menu of its
    /// own now, which lifts it alone.
    func testHoldARecentCard() throws {
        note().tap()
        if !isPad {
            // Back to the first screen, where Recent is.
            for title in ["Personal", "Notebook"] {
                app.navigationBars.buttons.element(boundBy: 0).tap()
                XCTAssertTrue(app.navigationBars[title].waitForExistence(timeout: 5), app.debugDescription)
            }
        }
        // The card, not the note's row in the iPad's sidebar: it is as tall as its picture.
        let cards = app.buttons.matching(NSPredicate(format: "label == %@", "Weekend"))
        let card = try XCTUnwrap(waitFor { cards.allElementsBoundByIndex.first { $0.frame.height > 100 && $0.isHittable } },
                                 "Recent has a card for Weekend\n" + app.debugDescription)
        card.press(forDuration: 0.8)
        let moveTo = labelled("Move To")
        XCTAssertTrue(moveTo.waitForExistence(timeout: 5), "touching and holding a card opens its menu\n" + app.debugDescription)
        XCTAssertTrue(labelled("Remind Me…").exists, "the note's menu\n" + app.debugDescription)
        keepPicture("recent-card-held")
        moveTo.tap()
        XCTAssertTrue(starting("Move “Weekend").waitForExistence(timeout: 5), "Move To opens the folder sheet\n" + app.debugDescription)
    }

    // MARK: The bars' menus

    /// The ⋯ of the first screen (of the sidebar on the iPad), held: the finger slides down to Settings and lets go on it,
    /// as on any button's menu of the system's.
    func testHoldTheMoreButtonAndSlideToPick() {
        let more = app.buttons[isPad ? "More for Notebook" : "More"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 20), app.debugDescription)
        more.tap()
        let settings = labelled("Settings")
        XCTAssertTrue(settings.waitForExistence(timeout: 5), app.debugDescription)
        XCTAssertTrue(labelled("Keep Folders on Top").exists, app.debugDescription)
        XCTAssertFalse(app.textFields["Type to find…"].exists, "the system's menu, without the glass one's field")
        keepPicture("more")
        let target = settings.frame
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.03, dy: 0.25)).tap()
        XCTAssertTrue(labelled("Keep Folders on Top").waitForNonExistence(timeout: 5), "a tap elsewhere closes the menu")

        // Briskly, over Sort By on the way: a finger that lingers on a submenu's row opens it, as on the iPad.
        let origin = app.coordinate(withNormalizedOffset: .zero)
        more.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            .press(forDuration: 0.4, thenDragTo: origin.withOffset(CGVector(dx: target.midX, dy: target.midY)),
                   withVelocity: 900, thenHoldForDuration: 0.3)
        keepPicture("more-slid")
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout: 10), "letting go on Settings opens them\n" + app.debugDescription)
    }

    /// The ⋯ of an open note: Move To in it asks for the folder in a sheet too.
    func testNoteMenuMovesInASheet() {
        note().tap()
        let more = app.buttons["More"].firstMatch
        XCTAssertTrue(more.waitForExistence(timeout: 10), app.debugDescription)
        more.tap()
        let moveTo = labelled("Move To")
        XCTAssertTrue(moveTo.waitForExistence(timeout: 5), app.debugDescription)
        keepPicture("note-more")
        moveTo.tap()
        XCTAssertTrue(starting("Move “Weekend").waitForExistence(timeout: 5), "Move To opens the folder sheet\n" + app.debugDescription)
    }

    /// Attach while writing: in the writing bar over the keyboard, which is in the keyboard's window, or in the toolbar
    /// where a keyboard is attached and the bar steps aside: its menu comes up in either.
    func testAttachWhileWriting() {
        note().tap()
        let text = app.textViews.firstMatch
        XCTAssertTrue(text.waitForExistence(timeout: 10), app.debugDescription)
        text.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.4)).tap()
        let keyboard = app.keyboards.firstMatch
        let showsKeyboard = keyboard.waitForExistence(timeout: 5)
        // The lowest Attach on the screen: the writing bar's, over the keyboard, or else the toolbar's.
        let attaches = app.buttons.matching(identifier: "Attach").allElementsBoundByIndex.filter { $0.isHittable }
        guard let attach = attaches.max(by: { $0.frame.minY < $1.frame.minY }) else { return XCTFail("no Attach\n" + app.debugDescription) }
        if showsKeyboard {
            XCTAssertGreaterThan(attach.frame.minY, keyboard.frame.minY - 120, "the writing bar's Attach, just over the keyboard")
        }
        attach.tap()
        XCTAssertTrue(labelled("Photo Library").waitForExistence(timeout: 5), app.debugDescription)
        keepPicture("attach")
    }

    // MARK: -

    private var isPad: Bool { UIDevice.current.userInterfaceIdiom == .pad }

    /// The note Weekend, in the folder Personal: opened on the iPhone, unfolded in the iPad's sidebar.
    private func note() -> XCUIElement {
        let personal = labelled("Personal")
        XCTAssertTrue(personal.waitForExistence(timeout: 20), app.debugDescription)
        personal.tap()
        let weekend = starting("Weekend")
        XCTAssertTrue(weekend.waitForExistence(timeout: 10), app.debugDescription)
        return weekend
    }

    /// What `find` finds within `timeout` seconds, asked again every quarter of a second.
    private func waitFor<T>(timeout: TimeInterval = 10, _ find: () -> T?) -> T? {
        let end = Date().addingTimeInterval(timeout)
        repeat {
            if let found = find() { return found }
            RunLoop.current.run(until: Date().addingTimeInterval(0.25))
        } while Date() < end
        return nil
    }

    private func labelled(_ label: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).firstMatch
    }

    /// A note's row, which reads its date and first line after its name.
    private func starting(_ label: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH %@", label)).firstMatch
    }

    /// The native collection's AX frame can extend below the display. Touch only
    /// its visible intersection with the window so a swipe cannot start offscreen.
    private func scrollMenu(_ menu: XCUIElement, upward: Bool, evidenceName: String) {
        let window = app.windows.firstMatch
        let frame = window.frame
        let visible = menu.frame.intersection(frame.insetBy(dx: 16, dy: 36))
        XCTAssertFalse(visible.isNull || visible.isEmpty, "The native menu needs a visible scrolling region.")
        XCTAssertGreaterThan(visible.height, 100)
        let high = CGPoint(x: visible.midX, y: visible.minY + 24)
        let low = CGPoint(x: visible.midX, y: visible.maxY - 24)
        let startPoint = upward ? low : high
        let endPoint = upward ? high : low
        let geometry = XCTAttachment(string: "window=\(frame)\nmenu=\(menu.frame)\nvisible=\(visible)\nstart=\(startPoint)\nfinish=\(endPoint)")
        geometry.name = evidenceName
        geometry.lifetime = .keepAlways
        add(geometry)
        let origin = window.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: startPoint.x - frame.minX, dy: startPoint.y - frame.minY))
        let finish = origin.withOffset(CGVector(dx: endPoint.x - frame.minX, dy: endPoint.y - frame.minY))
        start.press(forDuration: 0.05, thenDragTo: finish, withVelocity: 400, thenHoldForDuration: 0.1)
    }

    private func keepPicture(_ name: String, preview: XCUIElement? = nil) {
        let screenshot = XCUIScreen.main.screenshot()
        let attachment = XCTAttachment(screenshot: screenshot)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
        if let preview {
            let card = XCTAttachment(screenshot: preview.screenshot())
            card.name = name + "-card"
            card.lifetime = .keepAlways
            add(card)
        }
        guard let folder = ProcessInfo.processInfo.environment["MENU_SHOTS"] else { return }
        let device = isPad ? "pad" : "phone"
        try? screenshot.pngRepresentation.write(to: URL(fileURLWithPath: folder).appendingPathComponent("\(device)-\(name).png"))
    }
}

/// Simulator acceptance using an isolated on-disk library, like PageOverviewUITests.
/// Use dark appearance for the Hebrew rendering case. Other focused cases verify
/// fitting-menu selection and real file dragging without reading personal notes.
final class NoteContextPreviewAcceptanceTests: XCTestCase {
    private var app: XCUIApplication!
    private var fixtureRoot: URL!
    private var library: URL!
    private var commands: URL!
    private var noteURL: URL!
    private let title = "תצוגה ארוכה"
    private let firstLine = "שורה ראשונה מימין — English 123"

    override func setUp() {
        super.setUp()
        continueAfterFailure = false
        XCUIDevice.shared.orientation = UIDevice.current.userInterfaceIdiom == .pad ? .landscapeLeft : .portrait
        fixtureRoot = FileManager.default.temporaryDirectory
            .appendingPathComponent("NotePreview-\(UUID().uuidString)", isDirectory: true)
        library = fixtureRoot.appendingPathComponent("Library", isDirectory: true)
        commands = fixtureRoot.appendingPathComponent("commands.txt")
        noteURL = library.appendingPathComponent("בדיקות/\(title).md")
    }

    override func tearDown() {
        app?.terminate()
        keepDebugCommandLog(commands, in: self)
        if let fixtureRoot { try? FileManager.default.removeItem(at: fixtureRoot) }
        super.tearDown()
    }

    /// The upstream held-selection contract requires a menu that fits. The phone's
    /// fixed tall preview overflows; its scroll/action behavior has a separate case.
    func testFittingNoteMenuHoldAndSlideDuplicates() throws {
        try XCTSkipUnless(UIDevice.current.userInterfaceIdiom == .pad,
                          "The fitting note-menu gesture uses iPad; testPhoneRichNoteMenuScrollsToLowerActionsAndDuplicates covers phone overflow.")
        let folder = library.appendingPathComponent("Hold checks", isDirectory: true)
        let sourceURL = folder.appendingPathComponent("Held note.md")
        let copyURL = folder.appendingPathComponent("Held note copy.md")
        let unrelatedURL = folder.appendingPathComponent("Keep note.md")
        let sourceBytes = Data("# Held note\n\nOriginal content for continuous menu selection.\n".utf8)
        let unrelatedBytes = Data("# Keep note\n\nThis note must remain unchanged.\n".utf8)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        try sourceBytes.write(to: sourceURL)
        try unrelatedBytes.write(to: unrelatedURL)
        try Data().write(to: commands)
        let sourceModified = try FileManager.default.attributesOfItem(atPath: sourceURL.path)[.modificationDate] as? Date
        let unrelatedModified = try FileManager.default.attributesOfItem(atPath: unrelatedURL.path)[.modificationDate] as? Date

        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", "Hold QA",
                               "-NotebookDemo", "NO", "-NotebookTips", "hide",
                               "-AppleLanguages", "(en)", "-AppleLocale", "en_US",
                               "-debugCommandFile", commands.path]
        app.launch()
        try waitForFixtureLaunch(libraryName: "Hold QA")

        let folderRow = labelled("Hold checks")
        XCTAssertTrue(folderRow.waitForExistence(timeout: 20), app.debugDescription)
        folderRow.tap()
        let sourceTitle = app.collectionViews.staticTexts
            .matching(NSPredicate(format: "label == %@", "Held note")).firstMatch
        XCTAssertTrue(sourceTitle.waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertTrue(sourceTitle.isHittable, app.debugDescription)
        let sourceCell = app.collectionViews.cells.containing(.staticText, identifier: "Held note").firstMatch
        XCTAssertTrue(sourceCell.waitForExistence(timeout: 5), app.debugDescription)
        XCTAssertTrue(sourceCell.isHittable && sourceCell.frame.contains(sourceTitle.frame), app.debugDescription)
        XCTAssertNil(try currentPath(), "Preparing the menu must not open the note.")

        pressFixtureRow(sourceTitle, evidenceName: "fitting-held-initial-long-press")
        let preview = try waitForVisibleNoteContextPreview(app, timeout: 10)
        let previewFrame = preview.frame
        let window = app.windows.firstMatch
        let windowFrame = window.frame
        let menu = app.collectionViews.containing(.button, identifier: "Duplicate").firstMatch
        XCTAssertTrue(menu.waitForExistence(timeout: 5), app.debugDescription)
        let actions = menu.buttons.allElementsBoundByIndex
        let expected = ["Open", "Remind Me…", "Rename", "Move To", "Duplicate",
                        "Add to Favorites", "Copy", "Copy Link", "Share", "Delete"]
        let actionGeometry = actions.map { "\($0.label)=\($0.frame), hittable=\($0.isHittable)" }.joined(separator: "\n")
        let fit = XCTAttachment(string: "window=\(windowFrame)\npreview=\(previewFrame)\n\(actionGeometry)")
        fit.name = "fitting-held-action-bounds"
        fit.lifetime = .keepAlways
        add(fit)
        capture("fitting-held-menu", preview: preview)
        XCTAssertGreaterThan(windowFrame.width, windowFrame.height, "Use the fitting iPad landscape layout.")
        XCTAssertGreaterThan(previewFrame.height, 200)
        XCTAssertTrue(windowFrame.contains(previewFrame), "The native preview must fit the window.")
        XCTAssertEqual(Set(actions.map(\.label)), Set(expected), "All ten note actions must be retained.")
        for action in actions {
            XCTAssertFalse(action.frame.isEmpty, "Every action needs a real target: \(action.label)")
            XCTAssertTrue(action.isHittable && windowFrame.contains(action.frame),
                          "The complete action list must fit before a continuous selection gesture: \(action.label)=\(action.frame)")
        }
        let target = menu.buttons["Duplicate"].frame
        try dismissNoteContextPreview(app, preview: preview, actionLabels: ["Open", "Duplicate", "Rename"])
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate"], timeout: 5),
                      "The measurement menu must close before the continuous gesture.\n" + app.debugDescription)
        XCTAssertTrue(sourceTitle.isHittable && sourceCell.isHittable, app.debugDescription)
        let source = sourceCell.frame
        XCTAssertTrue(source.contains(sourceTitle.frame) && windowFrame.contains(source) && windowFrame.contains(target),
                      "Use the actual visible source cell and measured action.")
        let origin = window.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: source.midX - windowFrame.minX, dy: source.midY - windowFrame.minY))
        let finish = origin.withOffset(CGVector(dx: target.midX - windowFrame.minX, dy: target.midY - windowFrame.minY))
        let geometry = XCTAttachment(string: "window=\(windowFrame)\nsourceCell=\(source)\nsourceTitle=\(sourceTitle.frame)\npreview=\(previewFrame)\naction=\(target)\ninitialHoldSeconds=0.8\nvelocityPointsPerSecond=250\nfinalDwellSeconds=0.3")
        geometry.name = "held-menu-selection-geometry"
        geometry.lifetime = .keepAlways
        add(geometry)
        // Restore the upstream center-to-action gesture and cadence on a proven fitting menu.
        start.press(forDuration: 0.8, thenDragTo: finish, withVelocity: 250, thenHoldForDuration: 0.3)
        capture("fitting-held-slide-result", preview: nil)

        let copied = NSPredicate { _, _ in (try? Data(contentsOf: copyURL)) == sourceBytes }
        XCTAssertEqual(XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: copied, object: nil)], timeout: 10),
                       .completed, "Releasing on Duplicate must create the exact copied file.\n" + app.debugDescription)
        XCTAssertTrue(app.collectionViews.staticTexts.matching(NSPredicate(format: "label == %@", "Held note copy"))
            .firstMatch.waitForExistence(timeout: 10), app.debugDescription)
        XCTAssertEqual(try Data(contentsOf: copyURL), sourceBytes)
        XCTAssertTrue(sourceTitle.exists, "Duplicating must retain the original row.")
        XCTAssertEqual(try Data(contentsOf: sourceURL), sourceBytes, "The original file must remain intact.")
        XCTAssertEqual(try FileManager.default.attributesOfItem(atPath: sourceURL.path)[.modificationDate] as? Date, sourceModified)
        XCTAssertEqual(try Data(contentsOf: unrelatedURL), unrelatedBytes)
        XCTAssertEqual(try FileManager.default.attributesOfItem(atPath: unrelatedURL.path)[.modificationDate] as? Date, unrelatedModified)
        let contents = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil,
                                                                 options: .skipsHiddenFiles)
        XCTAssertEqual(contents.map(\.lastPathComponent).sorted(), ["Held note copy.md", "Held note.md", "Keep note.md"])
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate", "Delete"], timeout: 5),
                      "Selecting Duplicate must close the native card and menu.\n" + app.debugDescription)
        XCTAssertNil(try currentPath(), "Duplicating a sidebar note must not open an editor.")
        XCTAssertEqual(app.keyboards.count, 0)
        capture("fitting-held-verified", preview: nil)
    }

    func testHebrewLongPreviewIsBoundedReadOnlyAndOpensExactNote() throws {
        let folder = noteURL.deletingLastPathComponent()
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let text = """
        # \(title)

        \(firstLine)

        - [ ] משימה שטרם הושלמה
        - [x] משימה שהושלמה

        > [!note] הערה
        > תוכן עברי עם English בתוך אותה פסקה.

        """ + String(repeating: "\nפסקה ארוכה לבדיקת תצוגה מקדימה. The original note must remain complete.\n", count: 900)
            + "\nסוף הפתק — נשמר במלואו.\n"
        let original = Data(text.utf8)
        XCTAssertGreaterThan(original.count, 64 * 1024, "The fixture crosses the bounded preview read limit.")
        try original.write(to: noteURL)
        try Data("A different note.\n".utf8).write(to: folder.appendingPathComponent("פתק אחר.md"))
        try Data().write(to: commands)
        let originalModified = try FileManager.default.attributesOfItem(atPath: noteURL.path)[.modificationDate] as? Date

        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", "Preview QA",
                               "-NotebookDemo", "NO", "-NotebookTips", "hide",
                               "-AppleLanguages", "(he)", "-AppleLocale", "he_IL",
                               "-debugCommandFile", commands.path]
        app.launch()
        try waitForFixtureLaunch(libraryName: "Preview QA")

        let folderRow = labelled("בדיקות")
        XCTAssertTrue(folderRow.waitForExistence(timeout: 20), app.debugDescription)
        folderRow.tap()
        // iPad list rows expose the note icon and title separately; the icon
        // shares the title label but is not a hittable note target.
        let row = UIDevice.current.userInterfaceIdiom == .pad
            ? app.collectionViews.staticTexts.matching(NSPredicate(format: "label == %@", title)).firstMatch
            : app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", title)).firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 10), app.debugDescription)
        let before = try currentPath()

        pressFixtureRow(row, evidenceName: "preview-initial-long-press-geometry")
        let preview = try waitForVisibleNoteContextPreview(app, timeout: 10)
        let source = app.descendants(matching: .any)[noteContextPreviewReadyIdentifier].firstMatch
        XCTAssertEqual(source.label, title)
        XCTAssertGreaterThan(preview.frame.height, 200)
        let windowFrame = app.windows.firstMatch.frame
        XCTAssertTrue(windowFrame.insetBy(dx: -1, dy: -1).contains(preview.frame),
                      "The whole visible preview must fit the current device: \(preview.frame) in \(windowFrame)")
        capture("preview-he-long-dark", preview: preview)
        let paragraph = source.descendants(matching: .any)
            .matching(NSPredicate(format: "label == %@", firstLine)).firstMatch
        XCTAssertTrue(paragraph.waitForExistence(timeout: 5), app.debugDescription)
        // UIKit renders this source offscreen, then scales it into the native card.
        // Compare text in source-local coordinates; neither source frame is a screen rectangle.
        let paragraphFrame = paragraph.frame.offsetBy(dx: -source.frame.minX, dy: -source.frame.minY)
        let sourceBounds = CGRect(origin: .zero, size: source.frame.size)
        XCTAssertGreaterThan(paragraphFrame.width, 0)
        XCTAssertGreaterThan(paragraphFrame.height, 0)
        XCTAssertTrue(sourceBounds.insetBy(dx: -1, dy: -1).contains(paragraphFrame),
                      "The first mixed-direction paragraph must fit the rendered card source: \(paragraphFrame) in \(sourceBounds)")
        XCTAssertTrue(labelled("פתיחה").exists)
        XCTAssertTrue(labelled("שכפול").exists)
        XCTAssertEqual(app.keyboards.count, 0, "A long press must not begin editing.")
        XCTAssertEqual(try currentPath(), before, "Preview must not change the selected note.")

        try dismissNoteContextPreview(app, preview: preview, actionLabels: ["פתיחה", "שכפול", "שינוי שם"],
                                      beforeTap: { point in try self.captureBackdropHit(at: point) })
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["פתיחה", "שכפול"], timeout: 5),
                      app.debugDescription)
        XCTAssertEqual(try currentPath(), before, "Dismiss must preserve the original selection.")
        XCTAssertEqual(try Data(contentsOf: noteURL), original, "Preview and dismissal must not alter the source.")
        XCTAssertEqual(try FileManager.default.attributesOfItem(atPath: noteURL.path)[.modificationDate] as? Date, originalModified)

        // A direct tap on the card is a separate path from the menu's Open action.
        XCTAssertTrue(row.isHittable, app.debugDescription)
        pressFixtureRow(row, evidenceName: "preview-reopened-long-press-geometry")
        let reopenedPreview = try waitForVisibleNoteContextPreview(app, timeout: 10)
        XCTAssertTrue(reopenedPreview.isHittable, app.debugDescription)
        reopenedPreview.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.35)).tap()
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["פתיחה", "שכפול"], timeout: 10),
                      app.debugDescription)
        let opened = try XCTUnwrap(try currentPath())
        XCTAssertEqual(URL(fileURLWithPath: opened).resolvingSymlinksInPath().standardizedFileURL,
                       noteURL.resolvingSymlinksInPath().standardizedFileURL,
                       "Tapping the preview must open that exact file.")
        XCTAssertEqual(try Data(contentsOf: noteURL), original, "Opening must preserve the complete long note.")
        capture("preview-he-long-opened", preview: nil)
    }

    private func labelled(_ label: String) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).firstMatch
    }

    /// A real file drag shares the note row with its native context menu.
    func testDraggingNoteIntoFolderMovesOnlySource() throws {
        try XCTSkipUnless(UIDevice.current.userInterfaceIdiom == .pad, "This case verifies the iPad sidebar drop target.")
        let folder = library.appendingPathComponent("Drag checks", isDirectory: true)
        let destination = folder.appendingPathComponent("Destination", isDirectory: true)
        let sourceURL = folder.appendingPathComponent("Source note.md")
        let movedURL = destination.appendingPathComponent("Source note.md")
        let unrelatedURL = folder.appendingPathComponent("Keep note.md")
        let sourceBytes = Data("# Source note\n\nExact drag payload: English 123 and עברית.\n".utf8)
        let unrelatedBytes = Data("# Keep note\n\nThis separate note must not change.\n".utf8)
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
        try sourceBytes.write(to: sourceURL)
        try unrelatedBytes.write(to: unrelatedURL)
        try Data().write(to: commands)
        let unrelatedModified = try FileManager.default.attributesOfItem(atPath: unrelatedURL.path)[.modificationDate] as? Date

        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", "Drag QA",
                               "-NotebookDemo", "NO", "-NotebookTips", "hide",
                               "-AppleLanguages", "(en)", "-AppleLocale", "en_US",
                               "-debugCommandFile", commands.path]
        app.launch()
        try waitForFixtureLaunch(libraryName: "Drag QA")

        let folderRow = labelled("Drag checks")
        XCTAssertTrue(folderRow.waitForExistence(timeout: 20), app.debugDescription)
        folderRow.tap()
        let sourceRow = app.collectionViews.staticTexts
            .matching(NSPredicate(format: "label == %@", "Source note")).firstMatch
        let destinationRow = app.buttons.matching(NSPredicate(format: "label == %@", "Destination")).firstMatch
        XCTAssertTrue(sourceRow.waitForExistence(timeout: 20), app.debugDescription)
        XCTAssertTrue(destinationRow.waitForExistence(timeout: 20), app.debugDescription)
        XCTAssertTrue(sourceRow.isHittable && destinationRow.isHittable, app.debugDescription)
        XCTAssertNil(try currentPath(), "Preparing the drag must not open a note.")
        XCTAssertEqual(app.keyboards.count, 0)
        capture("note-drag-before", preview: nil)

        let window = app.windows.firstMatch
        let windowFrame = window.frame
        let sourceFrame = sourceRow.frame
        let destinationFrame = destinationRow.frame
        XCTAssertTrue(windowFrame.contains(sourceFrame) && windowFrame.contains(destinationFrame),
                      "Both file-drag targets must be visible in the same window.")
        let origin = window.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: sourceFrame.midX - windowFrame.minX,
                                              dy: sourceFrame.midY - windowFrame.minY))
        let finish = origin.withOffset(CGVector(dx: destinationFrame.midX - windowFrame.minX,
                                               dy: destinationFrame.midY - windowFrame.minY))
        let geometry = XCTAttachment(string: "window=\(windowFrame)\nsource=\(sourceFrame)\ndestination=\(destinationFrame)\n")
        geometry.name = "note-drag-geometry"
        geometry.lifetime = .keepAlways
        add(geometry)
        // A deliberate hold starts the actual drag; no debug command moves the file.
        start.press(forDuration: 2, thenDragTo: finish, withVelocity: .slow, thenHoldForDuration: 0.8)
        capture("note-drag-after", preview: nil)

        let moved = NSPredicate { _, _ in
            !FileManager.default.fileExists(atPath: sourceURL.path) &&
                (try? Data(contentsOf: movedURL)) == sourceBytes
        }
        XCTAssertEqual(XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: moved, object: nil)], timeout: 20),
                       .completed, "The native drop must move the exact source file into Destination.\n" + app.debugDescription)
        XCTAssertFalse(FileManager.default.fileExists(atPath: sourceURL.path))
        XCTAssertEqual(try Data(contentsOf: movedURL), sourceBytes)
        XCTAssertEqual(try Data(contentsOf: unrelatedURL), unrelatedBytes)
        XCTAssertEqual(try FileManager.default.attributesOfItem(atPath: unrelatedURL.path)[.modificationDate] as? Date,
                       unrelatedModified)
        let contents = try FileManager.default.contentsOfDirectory(at: destination, includingPropertiesForKeys: nil,
                                                                 options: .skipsHiddenFiles)
        XCTAssertEqual(contents.map(\.lastPathComponent).sorted(), ["Source note.md"],
                       "The drag must create exactly the intended destination file.")
        let remaining = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil,
                                                                  options: .skipsHiddenFiles)
        XCTAssertEqual(remaining.map(\.lastPathComponent).sorted(), ["Destination", "Keep note.md"],
                       "The original folder must contain no duplicate or renamed source.")
        XCTAssertNil(try currentPath(), "Moving a sidebar note must not select it or open an editor.")
        XCTAssertEqual(app.keyboards.count, 0, "A drag must not begin editing.")
        XCTAssertTrue(waitForNoteContextPreviewDismissal(app, actionLabels: ["Open", "Duplicate"], timeout: 5),
                      "A completed drop must leave no context menu behind.\n" + app.debugDescription)
        capture("note-drag-verified", preview: nil)
    }

    /// Preserve the visible row-label point and press duration while anchoring the
    /// synthesized touch to the landscape window instead of a zero-size parent.
    private func pressFixtureRow(_ row: XCUIElement, evidenceName: String) {
        XCTAssertTrue(row.isHittable, app.debugDescription)
        let window = app.windows.firstMatch
        let frame = window.frame
        let source = row.frame
        let point = CGPoint(x: source.midX, y: source.midY)
        XCTAssertGreaterThan(source.width, 0)
        XCTAssertGreaterThan(source.height, 0)
        XCTAssertTrue(frame.contains(source) && frame.contains(point), "The row target must fit the actual window.")
        if UIDevice.current.userInterfaceIdiom == .pad {
            XCTAssertGreaterThan(frame.width, frame.height, "The iPad fixture must remain in landscape.")
        }
        let geometry = XCTAttachment(string: "window=\(frame)\nsource=\(source)\npoint=\(point)\nduration=0.8")
        geometry.name = evidenceName
        geometry.lifetime = .keepAlways
        add(geometry)
        window.coordinate(withNormalizedOffset: .zero)
            .withOffset(CGVector(dx: point.x - frame.minX, dy: point.y - frame.minY))
            .press(forDuration: 0.8)
    }

    private func waitForFixtureLaunch(libraryName: String) throws {
        try waitForIsolatedLaunch(app, commands: commands, libraryName: libraryName, in: self)
    }

    /// Read-only UIKit hit testing through the fixture's existing debug channel.
    /// Preserve this independently of the acceptance assertions to diagnose tap routing.
    private func captureBackdropHit(at point: CGPoint) throws {
        let log = commands.appendingPathExtension("log")
        let before = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
        let handle = try FileHandle(forWritingTo: commands)
        try handle.seekToEnd()
        try handle.write(contentsOf: Data("hit \(point.x) \(point.y)\nwait 0.01\n".utf8))
        try handle.close()
        let end = Date().addingTimeInterval(5)
        var response = ""
        repeat {
            let now = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
            response = String(now.dropFirst(before.count))
            if response.contains("hit: ") { break }
            RunLoop.current.run(until: Date().addingTimeInterval(0.1))
        } while Date() < end
        if !response.contains("hit: ") { response += "\nNo hit-test response within five seconds.\n" }
        let attachment = XCTAttachment(string: "backdrop=\(point)\n" + response)
        attachment.name = "preview-backdrop-hit-test"
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    private func currentPath() throws -> String? {
        let log = commands.appendingPathExtension("log")
        let before = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
        let handle = try FileHandle(forWritingTo: commands)
        try handle.seekToEnd()
        try handle.write(contentsOf: Data("dump\nwait 0.01\n".utf8))
        try handle.close()
        let end = Date().addingTimeInterval(10)
        repeat {
            let now = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
            let added = String(now.dropFirst(before.count))
            if let start = added.range(of: "current "),
               let finish = added.range(of: " editing ", range: start.upperBound..<added.endIndex) {
                let path = String(added[start.upperBound..<finish.lowerBound])
                return path == "none" ? nil : path
            }
            RunLoop.current.run(until: Date().addingTimeInterval(0.1))
        } while Date() < end
        XCTFail("No state response from the isolated debug channel.\n" + app.debugDescription)
        throw CocoaError(.fileReadUnknown)
    }

    private func capture(_ name: String, preview: XCUIElement?) {
        let screen = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screen.name = name
        screen.lifetime = .keepAlways
        add(screen)
        if let preview {
            let card = XCTAttachment(screenshot: preview.screenshot())
            card.name = name + "-card"
            card.lifetime = .keepAlways
            add(card)
        }
    }
}

/// The recorded first Simulator launch can ignore the library and debug options
/// and show Welcome. Both menu fixtures recover only that exact state, once.
private func waitForIsolatedLaunch(_ app: XCUIApplication, commands: URL,
                                   libraryName: String, in test: XCTestCase) throws {
    let log = commands.appendingPathExtension("log")
    let readyLine = "ready \(commands.path)"
    func waitForReady() -> XCTWaiter.Result {
        let ready = NSPredicate { _, _ in
            ((try? String(contentsOf: log, encoding: .utf8)) ?? "")
                .components(separatedBy: .newlines).contains(readyLine)
        }
        return XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: ready, object: nil)], timeout: 45)
    }
    func captureLaunch(_ name: String, reason: String) {
        let response = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
        let detail = XCTAttachment(string: "\(reason)\nexpected=\(readyLine)\nresponse=\(response)\n" + app.debugDescription)
        detail.name = name + "-diagnostics"
        detail.lifetime = .keepAlways
        test.add(detail)
        let screen = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screen.name = name
        screen.lifetime = .keepAlways
        test.add(screen)
    }
    var result = waitForReady()
    if result == .timedOut {
        let response = (try? String(contentsOf: log, encoding: .utf8)) ?? ""
        let library = app.descendants(matching: .any)
            .matching(NSPredicate(format: "label == %@", libraryName)).firstMatch
        let chooseFolder = app.buttons.matching(NSPredicate(
            format: "label == %@ OR label == %@", "Choose a Folder", "בחירת תיקייה"
        )).firstMatch
        let sampleNotes = app.buttons.matching(NSPredicate(
            format: "label == %@ OR label == %@", "Try Sample Notes", "התנסות בפתקים לדוגמה"
        )).firstMatch
        if response.isEmpty, app.state == .runningForeground, !library.exists,
           chooseFolder.exists, sampleNotes.exists, chooseFolder.isHittable, sampleNotes.isHittable {
            let reason = "PREVIEW_FIXTURE_LAUNCH_RECOVERY: Welcome is visible, the configured library is absent, "
                + "and the debug log is empty after the startup deadline. Relaunching once."
            captureLaunch("preview-fixture-ignored-launch", reason: reason)
            print(reason)
            app.terminate()
            try Data().write(to: commands)
            try Data().write(to: log)
            app.launch()
            result = waitForReady()
        }
    }
    if result != .completed {
        captureLaunch("preview-fixture-launch-timeout",
                      reason: "The app did not acknowledge this fixture's exact debug command path.")
    }
    XCTAssertEqual(result, .completed, "The isolated app must acknowledge its exact debug command path.")
}

/// Keep the isolated channel even when an assertion aborts a gesture test.
private func keepDebugCommandLog(_ commands: URL?, in test: XCTestCase) {
    guard let commands else { return }
    let log = commands.appendingPathExtension("log")
    let contents = (try? String(contentsOf: log, encoding: .utf8)) ?? "No debug command log was generated."
    let attachment = XCTAttachment(string: contents)
    attachment.name = "native-context-menu-debug-log"
    attachment.lifetime = .keepAlways
    test.add(attachment)
}

private let noteContextPreviewReadyIdentifier = "note.context.preview.ready"

/// These are the native Other container labels recorded in the English and Hebrew
/// simulator AX trees. Query the card directly: index-bound ancestor queries failed
/// to resolve even while this container remained present in the failure snapshot.
private func nativeNoteContextPreview(_ app: XCUIApplication) -> XCUIElement {
    let english = app.otherElements.matching(NSPredicate(format: "label == %@", "Preview")).firstMatch
    if english.exists { return english }
    return app.otherElements.matching(NSPredicate(format: "label == %@", "תצוגה מקדימה")).firstMatch
}

/// The ready identifier belongs to UIKit's offscreen render source. Only the actual
/// native card supplies screen geometry, screenshots and the direct-tap target.
private func visibleNoteContextPreview(_ app: XCUIApplication) -> XCUIElement? {
    let preview = nativeNoteContextPreview(app)
    guard preview.exists else { return nil }
    let frame = preview.frame
    let windowFrame = app.windows.firstMatch.frame.insetBy(dx: -1, dy: -1)
    guard frame.width > 0, frame.height > 0, windowFrame.contains(frame) else { return nil }
    return preview
}

private func waitForVisibleNoteContextPreview(_ app: XCUIApplication, timeout: TimeInterval) throws -> XCUIElement {
    let source = app.descendants(matching: .any)[noteContextPreviewReadyIdentifier].firstMatch
    XCTAssertTrue(source.waitForExistence(timeout: timeout), app.debugDescription)
    let visible = NSPredicate { _, _ in visibleNoteContextPreview(app) != nil }
    XCTAssertEqual(XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: visible, object: nil)], timeout: timeout),
                   .completed, app.debugDescription)
    return try XCTUnwrap(visibleNoteContextPreview(app), "No visible native preview card.\n" + app.debugDescription)
}

/// The offscreen render source may remain cached after dismissal. The visible card
/// and its native menu actions must both disappear, including after the Open action.
private func waitForNoteContextPreviewDismissal(_ app: XCUIApplication, actionLabels: [String],
                                               timeout: TimeInterval) -> Bool {
    let dismissed = NSPredicate { _, _ in
        !nativeNoteContextPreview(app).exists && actionLabels.allSatisfy { label in
            !app.buttons.matching(NSPredicate(format: "label == %@", label)).firstMatch.exists
        }
    }
    return XCTWaiter.wait(for: [XCTNSPredicateExpectation(predicate: dismissed, object: nil)], timeout: timeout) == .completed
}

/// Choose an actual backdrop point outside the card and the native menu. The old fixed
/// iPad coordinate can land inside the card on a narrow phone; the bottom corners can be
/// occupied by iPad window controls. No menu action is substituted for dismissal.
private func dismissNoteContextPreview(_ app: XCUIApplication, preview: XCUIElement,
                                       actionLabels: [String], beforeTap: ((CGPoint) throws -> Void)? = nil) throws {
    let window = app.windows.firstMatch
    let frame = window.frame
    let entries = actionLabels.compactMap { label -> CGRect? in
        let entry = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).firstMatch
        return entry.exists ? entry.frame : nil
    }
    let previewFrame = preview.frame
    var occupied = [previewFrame] + app.menus.allElementsBoundByIndex.map(\.frame)
    // UIKit exposes this context menu as a collection view on current iOS.
    for label in actionLabels {
        occupied += app.collectionViews.containing(.button, identifier: label).allElementsBoundByIndex.map(\.frame)
    }
    if let first = entries.first { occupied.append(entries.dropFirst().reduce(first) { $0.union($1) }) }
    occupied = occupied.map { $0.insetBy(dx: -12, dy: -12) }
    let verticalFractions: [CGFloat] = [0.18, 0.40, 0.62, 0.78]
    // Keep the first candidates in the card's presentation column. A global-left
    // point hit the unrelated detail column when the iPad sidebar was on the right.
    let columnCandidates = verticalFractions.map { fraction in
        CGPoint(x: previewFrame.midX, y: frame.minY + frame.height * fraction)
    }
    let perimeterCandidates = verticalFractions.flatMap { fraction in
        [CGPoint(x: frame.minX + 24, y: frame.minY + frame.height * fraction),
         CGPoint(x: frame.maxX - 24, y: frame.minY + frame.height * fraction),
         CGPoint(x: frame.midX, y: frame.minY + frame.height * fraction)]
    }
    let candidates = columnCandidates + perimeterCandidates
    let point = try XCTUnwrap(candidates.first { point in
        frame.insetBy(dx: 16, dy: 32).contains(point) && !occupied.contains { $0.contains(point) }
    }, "No unobstructed backdrop point outside preview/menu: \(occupied)")
    try beforeTap?(point)
    // Base the touch on the actual native card, not its offscreen render source.
    let offset = CGVector(dx: point.x - previewFrame.minX, dy: point.y - previewFrame.minY)
    XCTContext.runActivity(named: "Dismiss native preview from its backdrop") { activity in
        let geometry = XCTAttachment(string: "window=\(frame)\npreview=\(previewFrame)\noccupied=\(occupied)\nbackdrop=\(point)\noffset=\(offset)\n")
        geometry.name = "preview-dismissal-geometry"
        geometry.lifetime = .keepAlways
        activity.add(geometry)
        preview.coordinate(withNormalizedOffset: .zero).withOffset(offset).tap()
    }
}
