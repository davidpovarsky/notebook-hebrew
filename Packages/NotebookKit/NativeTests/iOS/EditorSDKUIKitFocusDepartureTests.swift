#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

/// Negative focus controls in the original native UIKit test host.
@MainActor
final class EditorSDKUIKitFocusDepartureTests: XCTestCase {
    private var window: UIWindow!
    private weak var previousKeyWindow: UIWindow?
    private var host: UIViewController!
    private var editor: EditorController!

    override func setUp() async throws {
        let deadline = Date().addingTimeInterval(5)
        while UIApplication.shared.applicationState != .active ||
                !UIApplication.shared.connectedScenes.contains(where: {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }) {
            guard Date() < deadline else {
                XCTFail("The original UIKit test host must own a foreground scene")
                throw Failure.foregroundScene
            }
            try await Task.sleep(for: .milliseconds(10))
        }
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        previousKeyWindow = scene.windows.first(where: \.isKeyWindow)
        window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        host = UIViewController()
        host.loadViewIfNeeded()
        editor = EditorController()
        editor.load(text: "Original focus control", folder: nil, title: "Title", meta: "")
        let container = EditorContainer(editor: editor)
        container.frame = CGRect(x: 0, y: 90, width: window.bounds.width,
                                 height: window.bounds.height - 90)
        host.view.addSubview(container)
        window.rootViewController = host
        window.makeKeyAndVisible()
        window.layoutIfNeeded()
        await nextMainTurn()
        XCTAssertTrue(window.isKeyWindow)
        XCTAssertTrue(editor.textView.window === window)
        XCTAssertEqual(scene.activationState, .foregroundActive)
    }

    override func tearDown() async throws {
        window?.endEditing(true)
        window?.isHidden = true
        window?.rootViewController = nil
        if previousKeyWindow?.windowScene?.activationState == .foregroundActive {
            previousKeyWindow?.makeKeyAndVisible()
        }
        editor = nil
        host = nil
        window = nil
    }

    private func nextMainTurn() async {
        await withCheckedContinuation { continuation in
            DispatchQueue.main.async { continuation.resume() }
        }
    }

    private func moveOriginalEditor() {
        let replacement = EditorContainer(editor: editor)
        replacement.frame = CGRect(x: 0, y: 90, width: window.bounds.width,
                                   height: window.bounds.height - 90)
        host.view.addSubview(replacement)
        replacement.claim()
        XCTAssertTrue(editor.view.superview === replacement)
        XCTAssertTrue(editor.view.window === window)
    }

    func testDeliberateResignationDoesNotRefocusOnALaterMove() async throws {
        for title in [true, false] {
            editor.load(text: "Original focus control", folder: nil, title: "Title", meta: "")
            let field: UIView = title ? editor.textView.titleField : editor.textView
            XCTAssertNil(editor.requestedFocus)
            XCTAssertTrue(field.becomeFirstResponder())
            XCTAssertTrue(field.isFirstResponder)
            XCTAssertTrue(field.resignFirstResponder())
            await nextMainTurn()
            moveOriginalEditor()
            await nextMainTurn()
            XCTAssertFalse(editor.textView.isFirstResponder)
            XCTAssertFalse(editor.textView.titleField.isFirstResponder)
            XCTAssertNil(editor.pendingFocus)
        }
    }

    func testAnotherFieldKeepsItsFocusDuringTheSameTurnMove() async throws {
        let other = UITextField(frame: CGRect(x: 20, y: 20, width: 300, height: 44))
        other.borderStyle = .roundedRect
        other.text = "Other field"
        host.view.addSubview(other)
        for title in [true, false] {
            editor.load(text: "Original focus control", folder: nil, title: "Title", meta: "")
            let field: UIView = title ? editor.textView.titleField : editor.textView
            XCTAssertNil(editor.requestedFocus)
            XCTAssertTrue(field.becomeFirstResponder())
            XCTAssertTrue(field.isFirstResponder)
            XCTAssertTrue(other.becomeFirstResponder())
            XCTAssertTrue(other.isFirstResponder)
            moveOriginalEditor()
            await nextMainTurn()
            XCTAssertTrue(other.isFirstResponder)
            XCTAssertFalse(editor.textView.isFirstResponder)
            XCTAssertFalse(editor.textView.titleField.isFirstResponder)
            XCTAssertNil(editor.pendingFocus)
        }
    }

    private enum Failure: Error { case foregroundScene }
}
#endif
