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

    // MARK: - Original native MiniApps gallery

    // These three cases enter MiniApps directly from the original note. They
    // never open an AI conversation or supply a model, provider or runtime.
    // The four prompt cases above retain their separate original prerequisites.

    func testNativeGalleryInsertsBeforeAIAndPreservesCustomTitle() throws {
        let originalText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        let title = "My inline app " + UUID().uuidString
        try assertNoAIConversationVisible()
        let composer = try openMiniAppComposer()
        try setMiniAppTitle(title, in: composer)
        try chooseNativeTextStudio(in: composer)
        try assertNoAIConversationVisible()

        let instance = try activateOnlyNativeMiniApp(title: title)
        let savedText = "Before AI " + UUID().uuidString
        try replaceNativeMiniAppText(with: savedText)
        try closeNativeMiniApp(instance)

        let reopened = try activateOnlyNativeMiniApp(title: title)
        XCTAssertEqual(reopened.id, instance.id, "Closing and reopening must retain the actual native instance")
        try assertNativeMiniAppText(savedText)
        try closeNativeMiniApp(reopened)
        try assertNoAIConversationVisible()
        let note = try XCTUnwrap(try noteEditor().value as? String)
        XCTAssertTrue(note.contains(originalText), "Native insertion must preserve the original note text")
        attach("native-gallery-before-ai-custom-title", tree: true)
    }

    func testNativeGalleryBackAndCancelPreserveTitleAndRichDraft() throws {
        let originalText = try openAndSelectOriginalNote(folder: "Inbox", title: "Errands")
        let title = "Keep this title " + UUID().uuidString
        let draft = "Keep this rich draft " + UUID().uuidString
        let composer = try openMiniAppComposer()
        try setMiniAppTitle(title, in: composer)
        let library = try openMiniAppLibrary(in: composer)
        try one(library.buttons.matching(identifier("notebook-miniapp-library-back")),
                "Return through the original library presentation").tap()
        try require("Back must remove only the library") {
            self.app.buttons.matching(self.identifier("notebook-miniapp-library-back")).count == 0
        }
        let returned = try miniAppComposerWindow()
        try assertMiniAppTitle(title, in: returned)

        try one(returned.buttons.matching(identifier("hanlin-rich-document-add")),
                "Use the original RichDocument authoring menu").tap()
        try one(app.buttons.matching(identifier("hanlin-rich-template-text")),
                "Choose the original text template").tap()
        let input = try one(app.textViews.matching(identifier("hanlin-rich-insert-content")),
                            "Enter a real RichDocument draft through its native control")
        input.tap()
        input.typeText(draft)
        try one(app.buttons.matching(identifier("hanlin-rich-insert-confirm")),
                "Apply the original authoring operation").tap()
        try require("The original text-template sheet must complete") {
            self.app.buttons.matching(self.identifier("hanlin-rich-insert-confirm")).count == 0
        }

        let withDraft = try miniAppComposerWindow()
        try assertMiniAppTitle(title, in: withDraft)
        try assertLibraryChoiceDisabled(in: withDraft)
        try assertOriginalRichDraft(draft)
        try cancelMiniAppComposer()
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "Keep Editing")),
                "Keep the actual unsaved RichDocument draft").tap()
        let kept = try miniAppComposerWindow()
        try assertMiniAppTitle(title, in: kept)
        try assertLibraryChoiceDisabled(in: kept)
        try assertOriginalRichDraft(draft)
        attach("native-gallery-back-keeps-rich-draft", tree: true)

        // Discard only through the original user's confirmation. Nothing was
        // inserted into the native note by opening/backing out of the library.
        try cancelMiniAppComposer()
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "Discard")),
                "Discard only this uninserted authoring draft").tap()
        try require("The original authoring sheet must dismiss after explicit discard") {
            self.app.textFields.matching(self.identifier("notebook-miniapp-title")).count == 0
        }
        try assertOriginalNoteText(originalText)
        try assertNoAIConversationVisible()
        XCTAssertEqual(app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@",
            "notebook-miniapp-close-")).count, 0)
    }

    func testNativeGalleryInstancesRemainDistinctAfterReopeningBothNotes() throws {
        let suffix = UUID().uuidString
        let firstTitle = "First native app " + suffix
        let secondTitle = "Second native app " + suffix
        let firstText = "First saved instance " + suffix
        let secondText = "Second saved instance " + suffix

        _ = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        var composer = try openMiniAppComposer()
        try setMiniAppTitle(firstTitle, in: composer)
        try chooseNativeTextStudio(in: composer)
        let first = try activateOnlyNativeMiniApp(title: firstTitle)
        try replaceNativeMiniAppText(with: firstText)
        try closeNativeMiniApp(first)

        _ = try openAndSelectOriginalNote(folder: "Inbox", title: "Errands")
        composer = try openMiniAppComposer()
        try setMiniAppTitle(secondTitle, in: composer)
        try chooseNativeTextStudio(in: composer)
        let second = try activateOnlyNativeMiniApp(title: secondTitle)
        XCTAssertNotEqual(first.id, second.id, "Independent native notes must not borrow one mounted instance")
        try replaceNativeMiniAppText(with: secondText)
        try closeNativeMiniApp(second)
        try assertNoAIConversationVisible()

        // Relaunch the SAME owned library without its first-launch demo seeding.
        // The only successful persistence path above was each original Close.
        try relaunchExistingMiniAppLibrary()
        _ = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        let firstAfterReopen = try activateOnlyNativeMiniApp(title: firstTitle)
        XCTAssertEqual(firstAfterReopen.id, first.id)
        XCTAssertNotEqual(firstAfterReopen.id, second.id)
        try assertNativeMiniAppText(firstText)
        try closeNativeMiniApp(firstAfterReopen)

        _ = try openAndSelectOriginalNote(folder: "Inbox", title: "Errands")
        let secondAfterReopen = try activateOnlyNativeMiniApp(title: secondTitle)
        XCTAssertEqual(secondAfterReopen.id, second.id)
        XCTAssertNotEqual(secondAfterReopen.id, first.id)
        try assertNativeMiniAppText(secondText)
        try closeNativeMiniApp(secondAfterReopen)
        try assertNoAIConversationVisible()
        attach("native-gallery-distinct-saved-instances", tree: true)
    }

    // The same-note case is separate from the already-published gallery3.
    // Public Open/Close identifiers target actual instances, never list positions.
    func testTwoNativeGalleryInstancesInOneNoteKeepIndependentIdentityAndText() throws {
        let originalText = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        let suffix = UUID().uuidString
        let firstTitle = "First in this note " + suffix
        let secondTitle = "Second in this note " + suffix
        let firstText = "First same-note content " + suffix
        let secondText = "Second same-note content " + suffix

        var composer = try openMiniAppComposer()
        try setMiniAppTitle(firstTitle, in: composer)
        try chooseNativeTextStudio(in: composer)
        let first = try activateNamedNativeMiniApp(title: firstTitle)
        try replaceNativeMiniAppText(with: firstText)
        try closeNativeMiniApp(first)

        composer = try openMiniAppComposer()
        try setMiniAppTitle(secondTitle, in: composer)
        try chooseNativeTextStudio(in: composer)
        let second = try activateNamedNativeMiniApp(title: secondTitle)
        XCTAssertNotEqual(first.id, second.id, "Two blocks in the same note must own different native instances")
        try replaceNativeMiniAppText(with: secondText)
        try closeNativeMiniApp(second)
        try assertTwoInactiveNativeMiniApps(first, second)

        try relaunchExistingMiniAppLibrary()
        _ = try openAndSelectOriginalNote(folder: "Personal", title: "Weekend")
        try assertTwoInactiveNativeMiniApps(first, second)
        let firstAfterReopen = try activateNamedNativeMiniApp(title: firstTitle, expectedID: first.id)
        try assertNativeMiniAppText(firstText)
        let firstUpdated = firstText + " edited after reopen"
        try replaceNativeMiniAppText(with: firstUpdated)
        try closeNativeMiniApp(firstAfterReopen)

        let secondAfterReopen = try activateNamedNativeMiniApp(title: secondTitle, expectedID: second.id)
        try assertNativeMiniAppText(secondText)
        try closeNativeMiniApp(secondAfterReopen)

        let firstAgain = try activateNamedNativeMiniApp(title: firstTitle, expectedID: first.id)
        try assertNativeMiniAppText(firstUpdated)
        try closeNativeMiniApp(firstAgain)
        try assertTwoInactiveNativeMiniApps(first, second)
        try assertNoAIConversationVisible()
        let note = try XCTUnwrap(try noteEditor().value as? String)
        XCTAssertTrue(note.contains(originalText), "Both inline instances must preserve the original note text")
        attach("two-native-instances-one-note-after-reopen", tree: true)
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

    // MARK: - Real gallery, native input and original authoring controls

    private struct NativeMiniAppWitness {
        let id: UUID
        let closeIdentifier: String
        let title: String
    }

    private func assertNoAIConversationVisible() throws {
        XCTAssertEqual(app.buttons.matching(identifier(menuID)).count, 0)
        XCTAssertEqual(app.textViews.matching(identifier(inputID)).count, 0)
        XCTAssertEqual(app.buttons.matching(identifier("hanlin-chat-stop")).count, 0)
        // No AI route or Send action is invoked. This observes native UI only;
        // it is not a network-request counter or a fabricated provider proof.
    }

    private func openMiniAppComposer() throws -> XCUIElement {
        _ = try noteEditor()
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "More")),
                "The current native note owns its More menu").tap()
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "Add Mini App")),
                "Invoke the actual scoped MiniApps extension").tap()
        return try miniAppComposerWindow()
    }

    private func miniAppComposerWindow() throws -> XCUIElement {
        let window = try one(app.windows.containing(identifier("notebook-miniapp-title")),
                             "One actual window owns this authoring sheet", hittable: false)
        _ = try one(window.textFields.matching(identifier("notebook-miniapp-title")),
                    "The original title control must be editable")
        return window
    }

    private func setMiniAppTitle(_ title: String, in window: XCUIElement) throws {
        let field = try one(window.textFields.matching(identifier("notebook-miniapp-title")),
                            "Use the existing native title field")
        field.tap()
        app.typeKey("a", modifierFlags: .command)
        field.typeText(XCUIKeyboardKey.delete.rawValue)
        field.typeText(title)
        try assertMiniAppTitle(title, in: window)
    }

    private func assertMiniAppTitle(_ title: String, in window: XCUIElement) throws {
        let field = try one(window.textFields.matching(identifier("notebook-miniapp-title")),
                            "Read the same original title control")
        try require("The custom title must remain unchanged") {
            (field.value as? String)?.utf8.elementsEqual(title.utf8) == true
        }
    }

    private func openMiniAppLibrary(in window: XCUIElement) throws -> XCUIElement {
        try one(window.buttons.matching(identifier("notebook-miniapp-choose-library")),
                "Choose from the original MiniApps library").tap()
        let library = try one(app.windows.containing(identifier("notebook-miniapp-library-back")),
                              "One actual window owns the original library", hittable: false)
        let items = library.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@", "hanlin-miniapp-"))
        try require("Only the supported original TextStudio item may be offered for native insertion", timeout: 30) {
            items.count == 1 &&
                items.element(boundBy: 0).identifier == "hanlin-miniapp-nativeapp.textstudio" &&
                items.element(boundBy: 0).isHittable
        }
        return library
    }

    private func chooseNativeTextStudio(in window: XCUIElement) throws {
        let library = try openMiniAppLibrary(in: window)
        try one(library.buttons.matching(identifier("hanlin-miniapp-nativeapp.textstudio")),
                "Select the actual canonical TextStudio item").tap()
        try one(library.buttons.matching(identifier("hanlin-miniapps-open")),
                "Invoke the original Library selection callback").tap()
        try require("Only the original completed native save may dismiss authoring", timeout: 30) {
            self.app.textFields.matching(self.identifier("notebook-miniapp-title")).count == 0 &&
                self.app.buttons.matching(self.identifier("notebook-miniapp-library-back")).count == 0
        }
        _ = try noteEditor()
    }

    private func activateOnlyNativeMiniApp(title: String) throws -> NativeMiniAppWitness {
        try one(app.buttons.matching(NSPredicate(format: "label == %@", "Open mini app")),
                "Activate the sole original inline block in this note").tap()
        _ = try nativeMiniAppEditor()
        let prefix = "notebook-miniapp-close-"
        let closes = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@ AND value == %@",
                                                      prefix, title))
        let close = try one(closes, "The real inline block must expose its custom title and instance")
        let suffix = String(close.identifier.dropFirst(prefix.count))
        let id = try XCTUnwrap(UUID(uuidString: suffix), "Read the actual public instance identifier")
        XCTAssertEqual(suffix, id.uuidString.lowercased())
        XCTAssertEqual(close.value as? String, title)
        return NativeMiniAppWitness(id: id, closeIdentifier: close.identifier, title: title)
    }

    private func nativeMiniAppEditor() throws -> XCUIElement {
        try one(app.textViews.matching(identifier("miniapps.textstudio.editor")),
                "Wait for the actual original TextStudio native input, not its pending/error shell", timeout: 30)
    }

    private func replaceNativeMiniAppText(with text: String) throws {
        let editor = try nativeMiniAppEditor()
        editor.tap()
        app.typeKey("a", modifierFlags: .command)
        editor.typeText(XCUIKeyboardKey.delete.rawValue)
        editor.typeText(text)
        try assertNativeMiniAppText(text)
    }

    private func assertNativeMiniAppText(_ text: String) throws {
        let editor = try nativeMiniAppEditor()
        try require("The original native TextStudio input must contain its own exact saved text") {
            (editor.value as? String)?.utf8.elementsEqual(text.utf8) == true
        }
    }

    private func closeNativeMiniApp(_ instance: NativeMiniAppWitness) throws {
        let close = try one(app.buttons.matching(identifier(instance.closeIdentifier)),
                            "Close only the captured actual native instance")
        XCTAssertEqual(close.value as? String, instance.title)
        close.tap()
        try require("Original Close must drain input and finish the native save before retiring its view", timeout: 30) {
            self.app.buttons.matching(self.identifier(instance.closeIdentifier)).count == 0 &&
                self.app.textViews.matching(self.identifier("miniapps.textstudio.editor")).count == 0
        }
    }

    private func assertLibraryChoiceDisabled(in window: XCUIElement) throws {
        let query = window.buttons.matching(identifier("notebook-miniapp-choose-library"))
        try require("A real RichDocument draft must disable the existing gallery choice") {
            query.count == 1 && query.element(boundBy: 0).exists && !query.element(boundBy: 0).isEnabled
        }
        XCTAssertEqual(app.buttons.matching(identifier("notebook-miniapp-library-back")).count, 0)
    }

    private func assertOriginalRichDraft(_ text: String) throws {
        let composer = try miniAppComposerWindow()
        try one(composer.buttons.matching(identifier("hanlin-rich-document-edit-text")),
                "Inspect the same draft through its original text editor").tap()
        let query = app.textViews.matching(NSPredicate(format: "identifier BEGINSWITH %@",
                                                       "hanlin-rich-document-text-"))
        let editor = try one(query, "Exactly one original authored text part must remain")
        try require("The original RichDocument text must survive library and cancel transitions") {
            (editor.value as? String)?.utf8.elementsEqual(text.utf8) == true
        }
        try one(app.navigationBars.buttons.matching(NSPredicate(format: "label == %@", "Cancel")),
                "Leave the existing text inspector without changing its draft").tap()
        try require("The original text inspector must dismiss") { query.count == 0 }
        _ = try miniAppComposerWindow()
    }

    private func cancelMiniAppComposer() throws {
        let composer = try miniAppComposerWindow()
        try one(composer.buttons.matching(NSPredicate(format: "label == %@", "Cancel")),
                "Use the original authoring cancellation and draft confirmation").tap()
    }

    private func relaunchExistingMiniAppLibrary() throws {
        var arguments = app.launchArguments
        let demo = try XCTUnwrap(arguments.firstIndex(of: "-NotebookDemo"))
        guard arguments.indices.contains(demo + 1), arguments[demo + 1] == "YES" else {
            XCTFail("Preserve the actual original demo-library launch contract")
            throw Failure.unmetNativeState
        }
        arguments.removeSubrange(demo...(demo + 1))
        app.terminate()
        app.launchArguments = arguments
        app.launch()
        try require("Reopen the same actual Notebook library without reseeding or an AI surface") {
            self.app.state == .runningForeground
        }
        try assertNoAIConversationVisible()
    }

    private func activateNamedNativeMiniApp(title: String, expectedID: UUID? = nil) throws -> NativeMiniAppWitness {
        XCTAssertEqual(app.textViews.matching(identifier("miniapps.textstudio.editor")).count, 0,
                       "Only the explicitly selected instance may enter native input")
        let prefix = "notebook-miniapp-open-"
        let query = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@ AND value == %@",
                                                    prefix, title))
        let open = try one(query, "Open exactly the named native block through its public control")
        let suffix = String(open.identifier.dropFirst(prefix.count))
        let id = try XCTUnwrap(UUID(uuidString: suffix), "Read the real inactive instance identity")
        XCTAssertEqual(suffix, id.uuidString.lowercased())
        if let expectedID {
            XCTAssertEqual(id, expectedID, "Reopening must address the same saved instance")
        }
        XCTAssertEqual(open.value as? String, title)
        open.tap()
        _ = try nativeMiniAppEditor()
        let closeIdentifier = "notebook-miniapp-close-" + id.uuidString.lowercased()
        let close = try one(app.buttons.matching(identifier(closeIdentifier)),
                            "Activation must keep the same public native instance identity")
        XCTAssertEqual(close.value as? String, title)
        return NativeMiniAppWitness(id: id, closeIdentifier: closeIdentifier, title: title)
    }

    private func assertTwoInactiveNativeMiniApps(_ first: NativeMiniAppWitness,
                                                _ second: NativeMiniAppWitness) throws {
        let prefix = "notebook-miniapp-open-"
        let all = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@", prefix))
        let firstOpen = app.buttons.matching(identifier(prefix + first.id.uuidString.lowercased()))
        let secondOpen = app.buttons.matching(identifier(prefix + second.id.uuidString.lowercased()))
        try require("Both exact saved instances must be present as separate inactive native blocks") {
            all.count == 2 && firstOpen.count == 1 && secondOpen.count == 1 &&
                firstOpen.element.value as? String == first.title &&
                secondOpen.element.value as? String == second.title
        }
        XCTAssertEqual(app.textViews.matching(identifier("miniapps.textstudio.editor")).count, 0)
        XCTAssertEqual(app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@",
            "notebook-miniapp-close-")).count, 0)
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
