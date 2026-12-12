import XCTest

/// Runs in the EXISTING NotebookUITests target on its owned iPad, with the
/// coherent original HanlinApplication product installed. These are UI cases,
/// not a substitute for the registered-context package tests.
///
/// Every source is an actual note in the original app's fresh demo library.
/// Torah navigation and reads use the original Sefaria owner and Kit controls.
/// The only draft mutations below are real keyboard input or the real "Use
/// text" Menu action. No endpoint, lifetime token, model, provider or runtime is
/// fabricated. In particular, these cases do not claim an in-flight read race.
/// The genuine Application must satisfy its original model/provider readiness
/// through real settings; this cohort neither supplies credentials nor qualifies
/// that authority. Live Sefaria availability is also an execution prerequisite.
@MainActor
final class NotebookHanlinPromptUITests: XCTestCase {
    private enum Failure: Error { case unmetNativeState }
    private var app: XCUIApplication!

    private let menuID = "notebook.hanlin.prompt.menu"
    private let inputID = "hanlin-chat-input"
    private let reference = "Genesis 1:1"

    override func setUpWithError() throws {
        continueAfterFailure = false
        guard UIDevice.current.userInterfaceIdiom == .pad else {
            XCTFail("This cohort requires the original iPad UI/keyboard route")
            throw Failure.unmetNativeState
        }
        XCUIDevice.shared.orientation = .landscapeLeft
        app = XCUIApplication()
        app.launchArguments = [
            "-NotebookLibrary", "~/Documents/UITests-HanlinPrompt-\(UUID().uuidString)",
            "-NotebookLibraryName", "Library", "-NotebookDemo", "YES",
            "-NotebookTips", "hide", "-AppleLanguages", "(en)", "-AppleLocale", "en_US"
        ]
        // The shipping Notebook app constructs its one genuine Application
        // owner. Do not enable another app's acceptance host or store fixture.
        app.launch()
        try require("Notebook must be the actual foreground app") {
            self.app.state == .runningForeground
        }
    }

    override func tearDownWithError() throws {
        if let app {
            if app.state == .runningForeground,
               (testRun?.totalFailureCount ?? 0) > 0 {
                attach("original-notebook-prompt-failure", tree: true)
            }
            app.terminate()
        }
        app = nil
    }

    func testActivationDoesNotSeedAndExplicitNoteActionDoesNotReplayOnReopen() throws {
        let selectedText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        _ = try openOriginalKitSegmentAndAI()
        let transcript = try transcriptText()
        try assertDraft("")
        XCTAssertFalse(app.buttons.matching(identifier("hanlin-chat-stop")).element.exists)

        try useText(source: "note-selection", action: "ask")
        let expected = "I would like to ask about this text:\n\nSelected note text\n\n" + selectedText
        try assertDraft(expected)
        try assertNoObservedSend(transcript)
        attach("explicit-note-selection", tree: false)

        // Clear through the native editor, then close the original Kit surface.
        // Reopening exercises a new Kit context and the same note association.
        try replaceComposerText(with: "")
        try closeOriginalInspector()
        try assertOriginalNoteText(selectedText)
        try selectCurrentNote()
        _ = try openOriginalKitSegmentAndAI()
        try assertDraft("")
        try assertNoObservedSend(transcript)
        attach("reopened-without-replay", tree: false)
    }

    func testExistingNativeTypingIsPreservedAndRefusedIntentDoesNotReplay() throws {
        let selectedText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        _ = try openOriginalKitSegmentAndAI()
        let transcript = try transcriptText()
        let typed = "Keep my own draft " + UUID().uuidString
        try replaceComposerText(with: typed)

        try useText(source: "note-selection", action: "explain")
        let alerts = app.alerts.matching(NSPredicate(format: "label == %@", "Couldn't add text"))
        let alert = try one(alerts, "The real existing-draft refusal must be visible")
        XCTAssertTrue(alert.staticTexts.matching(NSPredicate(format: "label == %@",
            "Your message already contains text. Send or clear it before adding a selection.")).element.exists)
        try one(alert.buttons.matching(NSPredicate(format: "label == %@", "OK")),
                "The original refusal has one OK action").tap()
        try require("The original refusal must dismiss") { alerts.count == 0 }
        try assertDraft(typed)
        try assertNoObservedSend(transcript)

        try replaceComposerText(with: "")
        // A real original Composer popover supplies a completed UI transition;
        // it is neither a timing sleep nor a new prompt intention.
        let window = try conversationWindow()
        try one(window.buttons.matching(identifier("hanlin-composer-model-picker")),
                "The original model popover must be reachable").tap()
        try one(app.buttons.matching(identifier("hanlin-model-picker-close")),
                "Close only the original model popover").tap()
        _ = try conversationWindow()
        try assertDraft("")
        try assertNoObservedSend(transcript)

        // Only this NEW explicit click may now insert the captured note text.
        try useText(source: "note-selection", action: "explain")
        try assertDraft("Explain this text:\n\nSelected note text\n\n" + selectedText)
        try assertNoObservedSend(transcript)
        attach("native-typing-refusal-and-new-click", tree: false)
        try replaceComposerText(with: "")
        try closeOriginalInspector()
    }

    func testPassageActionUsesTheActualKitSegmentInsteadOfTheNoteSelection() throws {
        let selectedText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        let segmentText = try openOriginalKitSegmentAndAI()
        XCTAssertFalse(segmentText.isEmpty)
        XCTAssertNotEqual(segmentText, selectedText)
        let transcript = try transcriptText()
        try assertDraft("")

        try useText(source: "passage", action: "translate")
        // segmentText was read from the real Kit NavigationLink before it was
        // activated. The original resolved-segment route carries that same
        // source text/provenance into the AI context; no provider payload or
        // expected string is derived from the resulting composer value.
        let expected = "Translate this text:\n\nSource: " + reference + "\n\n" + segmentText
        try assertDraft(expected)
        try assertNoObservedSend(transcript)
        attach("actual-kit-passage-selection", tree: false)
        try replaceComposerText(with: "")
        try closeOriginalInspector()
        try assertOriginalNoteText(selectedText)
    }

    func testAnotherNativeNoteGetsItsOwnExplicitSelectionWithoutOldIntentReplay() throws {
        let firstText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        _ = try openOriginalKitSegmentAndAI()
        try useText(source: "note-selection", action: "summarize")
        try assertDraft("Summarize this text:\n\nSelected note text\n\n" + firstText)
        try replaceComposerText(with: "")
        try closeOriginalInspector()
        try assertOriginalNoteText(firstText)

        let secondText = try openAndSelectOriginalNote(folder: "Inbox", title: "Errands")
        XCTAssertNotEqual(secondText, firstText)
        _ = try openOriginalKitSegmentAndAI()
        let transcript = try transcriptText()
        try assertDraft("")
        try useText(source: "note-selection", action: "translate")
        try assertDraft("Translate this text:\n\nSelected note text\n\n" + secondText)
        try assertNoObservedSend(transcript)
        attach("second-native-note-selection", tree: false)
        try replaceComposerText(with: "")
        try closeOriginalInspector()
        try assertOriginalNoteText(secondText)
    }

    // MARK: - Existing application and Kit UI

    private func openAndSelectOriginalNote(folder: String, title: String) throws -> String {
        let folderButton = try one(app.buttons.matching(NSPredicate(format: "label == %@", folder)),
                                   "Find the original sidebar folder")
        let state = folderButton.value as? String
        guard state == "expanded" || state == "collapsed" else {
            XCTFail("The native folder must report its original expanded/collapsed state")
            throw Failure.unmetNativeState
        }
        if state == "collapsed" { folderButton.tap() }
        try one(app.buttons.matching(NSPredicate(format: "label == %@ OR label BEGINSWITH %@",
            title, title + ",")), "Open only the requested native note").tap()
        let note = try noteEditor()
        let text = try XCTUnwrap(note.value as? String, "The original note exposes its actual text")
        XCTAssertFalse(text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
        try selectCurrentNote()
        return text
    }

    private func selectCurrentNote() throws {
        let note = try noteEditor()
        note.tap()
        // Reuses Notebook's existing iPad hardware-keyboard test route.
        // The subsequent exact seeded bytes independently check the selection.
        app.typeKey("a", modifierFlags: .command)
    }

    /// Returns the actual source text shown by the original Kit segment link.
    /// This intentionally uses the real public Sefaria lookup, so source/network
    /// unavailability is a failure with retained UI evidence, never a skip or
    /// a fabricated replacement document.
    private func openOriginalKitSegmentAndAI() throws -> String {
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "More")),
                "The current note owns its More menu").tap()
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "Torah Sources")),
                "Invoke the actual scoped native extension").tap()
        let lookup = try one(app.textFields.matching(NSPredicate(format: "label == %@", "Reference or book")),
                             "Use the original reference-entry field")
        lookup.tap()
        lookup.typeText("Genesis 1")
        try one(app.navigationBars.buttons.matching(NSPredicate(format: "label == %@", "Open")),
                "Resolve only the explicitly typed public reference").tap()

        let segmentID = "torah-reader-segment-" + reference
        let segments = app.buttons.matching(identifier(segmentID))
        try require("The original source must resolve; no replacement text is supplied", timeout: 30) {
            segments.count == 1 || self.app.buttons.matching(self.identifier(self.menuID)).count == 1
        }
        // The original host retains the selected study tool. Reopening after AI
        // may show root AI first; leave it through its actual original Picker.
        if app.buttons.matching(identifier(menuID)).count == 1 {
            try selectStudyTool("Commentaries")
        }
        let segment = try one(segments, "Activate the exact original Genesis 1:1 segment", timeout: 30)
        let text = segment.label
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            XCTFail("The original segment link must expose its actual source text")
            throw Failure.unmetNativeState
        }
        segment.tap()
        try selectStudyTool("AI")
        let window = try conversationWindow()
        let context = try one(window.descendants(matching: .any)
            .matching(identifier("torah-inspector-ai-context")),
            "The genuine Kit context header must remain attached", hittable: false)
        XCTAssertTrue(context.label.contains(reference), "The actual Kit focus must remain the selected segment")
        return text
    }

    private func selectStudyTool(_ title: String) throws {
        let tools = app.segmentedControls.matching(identifier("torah-inspector-tools"))
        let reveal = app.buttons.matching(identifier("torah-inspector-show-tools"))
        try require("The original Kit must expose its tool selector or reveal control") {
            tools.count == 1 || reveal.count == 1
        }
        if tools.count == 0 {
            try one(reveal, "Reveal the original study tools").tap()
        }
        let selector = try one(tools, "Use the original Kit study-tool Picker")
        try one(selector.buttons.matching(NSPredicate(format: "label == %@", title)),
                "Select exactly the requested original study tool").tap()
    }

    private func closeOriginalInspector() throws {
        let window = try conversationWindow()
        try one(window.buttons.matching(identifier("torah-inspector-close")),
                "Close the actual original Kit presentation").tap()
        try require("The original AI surface must leave the UI") {
            self.app.buttons.matching(self.identifier(self.menuID)).count == 0
        }
        _ = try noteEditor()
    }

    private func noteEditor() throws -> XCUIElement {
        try one(app.textViews.matching(NSPredicate(format: "label == %@", "Note")),
                "Use the original native Note editor")
    }

    private func assertOriginalNoteText(_ expected: String) throws {
        let actual = try XCTUnwrap(try noteEditor().value as? String)
        XCTAssertEqual(Array(actual.utf8), Array(expected.utf8), "The prompt action must not edit the note")
    }

    // MARK: - Actual full Composer controls and observations

    private func conversationWindow() throws -> XCUIElement {
        let windows = app.windows.containing(identifier(menuID))
        let window = try one(windows, "One actual app window must own the original prompt Menu",
                             hittable: false)
        _ = try one(window.buttons.matching(identifier(menuID)),
                    "The real prompt Menu must be enabled in that same window")
        _ = try one(window.textViews.matching(identifier(inputID)),
                    "The actual full Composer belongs to that same window")
        return window
    }

    private func useText(source: String, action: String) throws {
        let window = try conversationWindow()
        let menu = try one(window.buttons.matching(identifier(menuID)),
                           "Use only the real source Menu")
        menu.tap()
        // Literal public control IDs distinguish identically localized labels.
        // They carry no private generation, authority, selection or UUID.
        let actionID = "notebook.hanlin.prompt." + source + "." + action
        try one(window.buttons.matching(identifier(actionID)),
                "Click one exact source/action in the SAME original window").tap()
        try require("The chosen original Menu action must dismiss") {
            window.buttons.matching(self.identifier(actionID)).count == 0
        }
    }

    private func replaceComposerText(with text: String) throws {
        let window = try conversationWindow()
        let input = try one(window.textViews.matching(identifier(inputID)), "Use the actual native Composer")
        input.tap()
        app.typeKey("a", modifierFlags: .command)
        input.typeText(XCUIKeyboardKey.delete.rawValue)
        if !text.isEmpty { input.typeText(text) }
        try assertDraft(text)
    }

    private func assertDraft(_ expected: String) throws {
        let window = try conversationWindow()
        let input = try one(window.textViews.matching(identifier(inputID)),
                            "Read the original native Composer")
        try require("The actual native draft must equal the expected source bytes") {
            guard let current = input.value as? String else { return expected.isEmpty && input.value == nil }
            return current.utf8.elementsEqual(expected.utf8)
        }
    }

    private func transcriptText() throws -> [String] {
        let window = try conversationWindow()
        let transcript = try one(window.scrollViews.matching(identifier("hanlin-chat-transcript")),
                                 "The original full conversation transcript must be mounted", hittable: false)
        return transcript.staticTexts.allElementsBoundByIndex.map(\.label)
    }

    private func assertNoObservedSend(_ before: [String]) throws {
        let window = try conversationWindow()
        XCTAssertEqual(window.buttons.matching(identifier("hanlin-chat-stop")).count, 0)
        XCTAssertEqual(try transcriptText(), before,
                       "The explicit text action must leave the original transcript unchanged")
        // This is a native UI oracle, not a claim that an HTTP request counter
        // was observed. None of these tests taps Send or configures a provider.
    }

    private func identifier(_ value: String) -> NSPredicate {
        NSPredicate(format: "identifier == %@", value)
    }

    private func one(_ query: XCUIElementQuery, _ reason: String, timeout: TimeInterval = 10,
                     hittable: Bool = true) throws -> XCUIElement {
        try require(reason, timeout: timeout) {
            guard query.count == 1 else { return false }
            let value = query.element(boundBy: 0)
            return value.exists && value.isEnabled && !value.frame.isEmpty &&
                (!hittable || value.isHittable)
        }
        return query.element(boundBy: 0)
    }

    private func require(_ reason: String, timeout: TimeInterval = 10,
                         _ predicate: @escaping () -> Bool) throws {
        let expectation = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in predicate() },
                                                    object: nil)
        guard XCTWaiter.wait(for: [expectation], timeout: timeout) == .completed else {
            attach("failed-native-state", tree: true)
            XCTFail(reason)
            throw Failure.unmetNativeState
        }
    }

    private func attach(_ name: String, tree: Bool) {
        guard let app else { return }
        let screenshot = XCTAttachment(screenshot: app.screenshot())
        screenshot.name = name
        screenshot.lifetime = .keepAlways
        add(screenshot)
        if tree {
            let hierarchy = XCTAttachment(string: app.debugDescription)
            hierarchy.name = name + "-accessibility"
            hierarchy.lifetime = .keepAlways
            add(hierarchy)
        }
    }
}
