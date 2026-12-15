#if os(iOS)
import XCTest

/// The three original reload obligations with supported out-of-process UI input.
/// The target is the original small NotebookEditorSDKNativeHost, not Notebook.
@MainActor
final class EditorSDKUIKitReloadUITests: XCTestCase {
    private var app: XCUIApplication?
    private var runID = ""
    private var scenario = ""
    private var lastObservation = 0
    private var expectedCommandSequence = 0
    private var expectedPhases: Set<String> = ["ready"]
    private let contentIdentifier = "notebook-sdk-original-reload-content"

    override func tearDown() async throws {
        app?.terminate()
        app = nil
    }

    private func launch(_ scenario: String) throws {
        continueAfterFailure = false
        runID = UUID().uuidString
        self.scenario = scenario
        lastObservation = 0
        expectedCommandSequence = 0
        expectedPhases = ["ready"]
        let application = XCUIApplication()
        application.launchArguments = [
            "-NotebookSDKReloadScenario", scenario, "-NotebookSDKReloadRun", runID
        ]
        app = application
        application.launch()
        XCTAssertTrue(application.wait(for: .runningForeground, timeout: 5))
        let windows = application.windows.containing(
            NSPredicate(format: "identifier == %@", "notebook-sdk-reload-status-\(runID)"))
        XCTAssertTrue(windows.element.waitForExistence(timeout: 5),
                      "The original fixture must expose its actual owned UIWindow")
        let initial = try observeUntil("The original native fixture must be ready") {
            $0.phase == "ready" && $0.commandSequence == 0
        }
        assertOwned(initial)
        XCTAssertEqual(initial.created, 0)
        XCTAssertEqual(initial.probeCount, 0)
        XCTAssertEqual(initial.writes, 0)
    }

    // The actual native status UILabel is attached to the same retained UIWindow
    // as the editor (measured in each fresh observation). Its per-run identifier
    // scopes the UIAutomation window ancestor; frame overlap alone never does.
    private func ownedWindow() throws -> XCUIElement {
        let application = try XCTUnwrap(app)
        let windows = application.windows.containing(
            NSPredicate(format: "identifier == %@", "notebook-sdk-reload-status-\(runID)"))
        guard windows.count == 1 else {
            XCTFail("Exactly one original owned native window is required: \(application.debugDescription)")
            throw RouteFailure.window
        }
        return windows.element
    }

    private func control(_ suffix: String, type: XCUIElement.ElementType) throws -> XCUIElement {
        let matches = try ownedWindow().descendants(matching: type).matching(
            NSPredicate(format: "identifier == %@", "notebook-sdk-reload-\(suffix)-\(runID)"))
        guard matches.count == 1 else {
            XCTFail("Exactly one native fixture control is required: \(suffix)")
            throw RouteFailure.control
        }
        return matches.element
    }

    private func observe(deadline suppliedDeadline: Date? = nil) throws -> EditorSDKUIKitReloadObservation {
        let deadline = suppliedDeadline ?? Date().addingTimeInterval(5)
        guard Date() < deadline else { throw RouteFailure.timeout }
        let previous = lastObservation
        try control("observe", type: .button).tap()
        repeat {
            let label = try control("status", type: .staticText).label
            if let data = label.data(using: .utf8),
               let value = try? JSONDecoder().decode(EditorSDKUIKitReloadObservation.self, from: data),
               value.observationSequence > previous {
                guard value.schema == 1, value.runID == runID, value.scenario == scenario,
                      value.windowIdentifier == "notebook-sdk-reload-window-\(runID)",
                      value.failure == nil, value.phase != "failed" else {
                    let attachment = XCTAttachment(string: label)
                    attachment.lifetime = .keepAlways
                    add(attachment)
                    XCTFail("The current run's native observation must be valid")
                    throw RouteFailure.observation
                }
                guard value.observationSequence == previous + 1,
                      value.commandSequence <= expectedCommandSequence else {
                    XCTFail("A later request or command cannot satisfy an earlier observation")
                    throw RouteFailure.observation
                }
                if value.commandSequence == expectedCommandSequence,
                   expectedPhases.contains(value.phase) {
                    lastObservation = value.observationSequence
                    return value
                }
            }
            RunLoop.current.run(until: Date().addingTimeInterval(0.01))
        } while Date() < deadline
        XCTFail("A fresh current-run native observation is required")
        throw RouteFailure.timeout
    }

    private func observeUntil(_ message: String,
                              _ condition: (EditorSDKUIKitReloadObservation) -> Bool) throws
        -> EditorSDKUIKitReloadObservation {
        let deadline = Date().addingTimeInterval(5)
        repeat {
            let value = try observe(deadline: deadline)
            if condition(value) { return value }
            RunLoop.current.run(until: Date().addingTimeInterval(0.01))
        } while Date() < deadline
        XCTFail(message)
        throw RouteFailure.timeout
    }

    private func assertOwned(_ value: EditorSDKUIKitReloadObservation,
                             file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertEqual(value.runID, runID, file: file, line: line)
        XCTAssertEqual(value.scenario, scenario, file: file, line: line)
        XCTAssertEqual(value.windowIdentifier, "notebook-sdk-reload-window-\(runID)", file: file, line: line)
        XCTAssertTrue(value.applicationActive && value.sceneForegroundActive &&
            value.keyWindow && !value.windowHidden, file: file, line: line)
        XCTAssertTrue(value.editorAttachedToOwnedWindow &&
            value.editorDescendsFromOwnedWindow && value.originalControllerRetained &&
            value.statusAttachedToOwnedWindow, file: file, line: line)
        XCTAssertEqual(app?.state, .runningForeground, file: file, line: line)
    }

    private func activateContent() throws {
        let deadline = Date().addingTimeInterval(5)
        var candidate: XCUIElement?
        repeat {
            let matches = try ownedWindow().descendants(matching: .button).matching(
                NSPredicate(format: "identifier == %@", contentIdentifier))
            if matches.count == 1 {
                let button = matches.element
                if button.identifier == contentIdentifier, button.isEnabled, button.isHittable,
                   !button.frame.isEmpty, !button.frame.isNull {
                    candidate = button
                    break
                }
            }
            RunLoop.current.run(until: Date().addingTimeInterval(0.01))
        } while Date() < deadline
        guard candidate != nil else {
            if let app {
                let attachment = XCTAttachment(string: app.debugDescription)
                attachment.name = "original-owned-window-xcui-activation-lookup"
                attachment.lifetime = .keepAlways
                add(attachment)
            }
            XCTFail("The actual original SwiftUI activation button must expose one native element")
            throw RouteFailure.activation
        }
        let observation = try observe(deadline: deadline)
        assertOwned(observation)
        let window = try ownedWindow()
        let matches = window.descendants(matching: .button).matching(
            NSPredicate(format: "identifier == %@", contentIdentifier))
        guard matches.count == 1 else { throw RouteFailure.activation }
        let currentCandidate = matches.element
        guard Date() < deadline, currentCandidate.identifier == contentIdentifier,
              currentCandidate.elementType == .button, currentCandidate.isEnabled, currentCandidate.isHittable,
              observation.applicationActive, observation.sceneForegroundActive,
              observation.keyWindow, !observation.windowHidden,
              observation.editorAttachedToOwnedWindow, observation.editorDescendsFromOwnedWindow,
              observation.originalControllerRetained, observation.statusAttachedToOwnedWindow,
              app?.state == .runningForeground,
              !currentCandidate.frame.isEmpty, !currentCandidate.frame.isNull,
              [currentCandidate.frame.minX, currentCandidate.frame.minY, currentCandidate.frame.width, currentCandidate.frame.height]
                .allSatisfy(\.isFinite),
              window.frame.intersects(currentCandidate.frame) else {
            XCTFail("The same original owned window and unique actual button must remain authoritative")
            throw RouteFailure.activation
        }
        // Only this supported native event activates the original SwiftUI Button.
        // No fixture control, direct callback, synthetic AX node or coordinate fallback.
        currentCandidate.tap()
    }

    private func advance(_ sequence: Int, phase: String) throws -> EditorSDKUIKitReloadObservation {
        guard sequence == expectedCommandSequence + 1 else { throw RouteFailure.observation }
        expectedCommandSequence = sequence
        expectedPhases = ["advancing", phase]
        try control("advance", type: .button).tap()
        let completed = try observeUntil("The original native fixture command must complete") {
            $0.commandSequence == sequence && $0.phase == phase
        }
        expectedPhases = [phase]
        return completed
    }

    private func settleContent() {
        for _ in 0..<8 {
            RunLoop.current.run(until: Date().addingTimeInterval(0.02))
        }
    }

    func testSameDocumentUIKitReloadDismantlesContentUntilNewExplicitActivation() throws {
        try launch("sessionReload")
        try activateContent()
        let mounted = try observeUntil("The actual supplied UIKit content must attach to the owned window") {
            $0.created == 1 && $0.probeCount == 1 && $0.firstProbeAttachedToOwnedWindow
        }
        XCTAssertEqual(mounted.activationEvents, 1)
        let load = mounted.loadCount
        let reloaded = try advance(1, phase: "advanced")
        let immediate = try XCTUnwrap(reloaded.loadCompletion)
        XCTAssertTrue(immediate.documentUnchanged)
        XCTAssertEqual(immediate.loadCount, load + 1)
        XCTAssertEqual(immediate.embeddedContentLoadCount, immediate.loadCount)
        _ = try observeUntil("A successful same-ID reload must retire the previous supplied UIView") {
            $0.dismantled == 1 && $0.firstProbeDetached
        }
        settleContent()
        let retired = try observe()
        XCTAssertEqual(retired.created, 1)
        XCTAssertFalse(retired.editingAuthorityRevoked)
        XCTAssertEqual(retired.writes, 0)
        let checked = try advance(2, phase: "checkpointChecked")
        XCTAssertEqual(checked.checkpointOutcome, "threw",
                       "Unmounting alone does not attest to the external owner's drain")

        try activateContent()
        let remounted = try observeUntil("Only a new explicit activation may mount the reloaded projection") {
            $0.created == 2 && $0.probeCount == 2 && $0.lastProbeAttachedToOwnedWindow
        }
        XCTAssertEqual(remounted.activationEvents, 2)
        XCTAssertTrue(remounted.firstProbeDetached)
        XCTAssertEqual(remounted.dismantled, 1)
        assertOwned(remounted)
    }

    func testDirectSameByteUIKitLoadRetiresContentWithoutSessionEditedEvent() throws {
        try launch("directLoad")
        try activateContent()
        let mounted = try observeUntil("The actual supplied UIKit content must attach to the owned window") {
            $0.created == 1 && $0.probeCount == 1 && $0.firstProbeAttachedToOwnedWindow
        }
        XCTAssertEqual(mounted.activationEvents, 1)
        let load = mounted.loadCount
        let reloaded = try advance(1, phase: "advanced")
        let immediate = try XCTUnwrap(reloaded.loadCompletion)
        XCTAssertEqual(immediate.loadCount, load + 1)
        XCTAssertEqual(immediate.embeddedContentLoadCount, immediate.loadCount)
        _ = try observeUntil("A public same-byte native load must retire the old supplied content") {
            $0.dismantled == 1 && $0.firstProbeDetached
        }
        settleContent()
        let retired = try observe()
        XCTAssertEqual(retired.created, 1)
        XCTAssertEqual(retired.editedEvents, 0)
        XCTAssertTrue(retired.documentUnchanged)
        XCTAssertEqual(retired.sourceUTF8Base64,
                       Data("# Same native bytes\nשלום e\u{301}".utf8).base64EncodedString())
        XCTAssertEqual(retired.writes, 0)

        try activateContent()
        let remounted = try observeUntil("The completed native load still needs a new explicit activation") {
            $0.created == 2 && $0.probeCount == 2 && $0.lastProbeAttachedToOwnedWindow
        }
        XCTAssertEqual(remounted.activationEvents, 2)
        XCTAssertTrue(remounted.firstProbeDetached)
        XCTAssertEqual(remounted.dismantled, 1)
        assertOwned(remounted)
    }

    func testSynchronousUIKitActivationReloadNeverMountsRetiredContent() throws {
        try launch("synchronousReload")
        let initial = try observe()
        let load = initial.loadCount
        try activateContent()
        _ = try observeUntil("The original activation callback must actually run") {
            $0.activationEvents == 1
        }
        settleContent()
        let refused = try observe()
        XCTAssertNil(refused.callbackError)
        XCTAssertTrue(refused.documentUnchanged)
        XCTAssertEqual(refused.loadCount, load + 1)
        XCTAssertEqual(refused.embeddedContentLoadCount, refused.loadCount)
        XCTAssertFalse(refused.editingAuthorityRevoked)
        XCTAssertEqual(refused.created, 0)
        XCTAssertEqual(refused.probeCount, 0)
        XCTAssertEqual(refused.dismantled, 0)
        XCTAssertEqual(refused.writes, 0)

        _ = try advance(1, phase: "advanced") // Original editor.onEvent = nil.
        try activateContent()
        let mounted = try observeUntil("A later explicit activation may attach current content to the owned window") {
            $0.created == 1 && $0.probeCount == 1 && $0.lastProbeAttachedToOwnedWindow
        }
        assertOwned(mounted)
    }

    private enum RouteFailure: Error { case timeout, window, control, observation, activation }
}
#endif
