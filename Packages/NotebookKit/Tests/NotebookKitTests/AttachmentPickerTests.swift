#if os(iOS)
import UIKit
import XCTest
@testable import NotebookKit

/// Uses the original presentation API, actual UIKit pickers and the original
/// editor's file-copy path. Delegate delivery is explicit; this is not a Files
/// provider UI, camera, Photos permission or physical multi-scene acceptance.
@MainActor
final class AttachmentPickerTests: XCTestCase {
    private var windows: [UIWindow] = []
    private var previousKey: UIWindow?
    private var directory: URL!

    override func setUp() async throws {
        try await until("The native host must own an active foreground scene") {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        directory = FileManager.default.temporaryDirectory
            .appendingPathComponent("NotebookAttachmentPicker-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
    }

    override func tearDown() async throws {
        for window in windows {
            if let root = window.rootViewController {
                await dismiss(root)
            }
            window.endEditing(true)
            window.isHidden = true
            window.rootViewController = nil
        }
        windows.removeAll()
        if previousKey?.windowScene?.activationState == .foregroundActive {
            previousKey?.makeKeyAndVisible()
        }
        previousKey = nil
        if let directory {
            try FileManager.default.removeItem(at: directory)
        }
        directory = nil
    }

    func testOverlappingPickersKeepTheirOwnEditorAndCompleteOnce() async throws {
        let first = try makeEditor("first", text: "First שלום")
        let second = try makeEditor("second", text: "Second עברית")
        XCTAssertEqual(first.editor.loadCount, second.editor.loadCount)
        let firstPicker = try await presentFiles(for: first)
        let secondPicker = try await presentFiles(for: second)
        let firstDelegate = try XCTUnwrap(firstPicker.delegate)
        let secondDelegate = try XCTUnwrap(secondPicker.delegate)
        XCTAssertFalse((firstDelegate as AnyObject) === (secondDelegate as AnyObject),
                       "Each live picker must retain its original editor's delegate")
        XCTAssertTrue(firstPicker.allowsMultipleSelection && secondPicker.allowsMultipleSelection)
        XCTAssertTrue(firstPicker.presentingViewController === first.root)
        XCTAssertTrue(secondPicker.presentingViewController === second.root)

        let firstBytes = Data([0, 1, 255, 10, 31])
        let secondBytes = Data([9, 8, 7, 0, 254])
        let firstURL = try input("first.bin", bytes: firstBytes)
        let secondURL = try input("second.bin", bytes: secondBytes)
        await dismiss(first.root)
        firstDelegate.documentPicker?(firstPicker, didPickDocumentsAt: [firstURL])
        try await until("The first original callback must reach an editor") {
            first.editor.text != "First שלום" || second.editor.text != "Second עברית"
        }
        XCTAssertTrue(first.editor.text.contains(".assets/first.bin"))
        XCTAssertEqual(second.editor.text, "Second עברית")
        XCTAssertEqual(try? Data(contentsOf: first.folder.appendingPathComponent(".assets/first.bin")), firstBytes)
        XCTAssertEqual(try assets(in: second.folder), [])
        let committedFirst = first.editor.text

        // The first picker remains retained during dismissal. A repeated callback
        // must not copy another asset or borrow the second picker's destination.
        firstDelegate.documentPicker?(firstPicker, didPickDocumentsAt: [firstURL])
        await dismiss(second.root)
        secondDelegate.documentPicker?(secondPicker, didPickDocumentsAt: [secondURL])
        try await until("The second original callback must insert its own file") {
            second.editor.text.contains(".assets/second.bin")
        }
        try await observeCallbacks()
        XCTAssertEqual(first.editor.text, committedFirst)
        XCTAssertFalse(second.editor.text.contains("first.bin"))
        XCTAssertEqual(try assets(in: first.folder), ["first.bin"])
        XCTAssertEqual(try assets(in: second.folder), ["second.bin"])
        XCTAssertEqual(try Data(contentsOf: second.folder.appendingPathComponent(".assets/second.bin")), secondBytes)
        XCTAssertEqual(try Data(contentsOf: firstURL), firstBytes)
        XCTAssertEqual(try Data(contentsOf: secondURL), secondBytes)
    }

    func testReloadAndCancellationCannotRetargetLateCallbacks() async throws {
        let first = try makeEditor("first", text: "Original ראשון")
        let second = try makeEditor("second", text: "Other שני")
        let retiredPicker = try await presentFiles(for: first)
        let retiredDelegate = try XCTUnwrap(retiredPicker.delegate)
        let retiredCount = first.editor.loadCount
        await dismiss(first.root)
        first.editor.load(text: "Replacement חדש", folder: first.folder, title: "Replacement", meta: "")
        XCTAssertEqual(first.editor.loadCount, retiredCount + 1)

        // The newer picker deliberately has a different editor and loadCount.
        // A singleton retarget would accept the retired callback into this editor.
        let cancelledPicker = try await presentFiles(for: second)
        let cancelledDelegate = try XCTUnwrap(cancelledPicker.delegate)
        let bytes = Data([37, 0, 255, 19])
        let url = try input("late.bin", bytes: bytes)
        retiredDelegate.documentPicker?(retiredPicker, didPickDocumentsAt: [url])
        cancelledDelegate.documentPickerWasCancelled?(cancelledPicker)
        await dismiss(second.root)
        cancelledDelegate.documentPicker?(cancelledPicker, didPickDocumentsAt: [url])
        cancelledDelegate.documentPickerWasCancelled?(cancelledPicker)
        try await observeCallbacks()

        XCTAssertEqual(first.editor.text, "Replacement חדש")
        XCTAssertEqual(second.editor.text, "Other שני")
        XCTAssertEqual(first.editor.loadCount, retiredCount + 1)
        XCTAssertEqual(try assets(in: first.folder), [])
        XCTAssertEqual(try assets(in: second.folder), [])
        XCTAssertEqual(try Data(contentsOf: url), bytes)
    }

    private struct MountedEditor {
        let editor: EditorController
        let folder: URL
        let window: UIWindow
        let root: UIViewController
    }

    private func makeEditor(_ name: String, text: String) throws -> MountedEditor {
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }.first { $0.activationState == .foregroundActive })
        if previousKey == nil { previousKey = try XCTUnwrap(scene.keyWindow) }
        let folder = directory.appendingPathComponent(name, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let editor = EditorController()
        editor.load(text: text, folder: folder, title: name, meta: "")
        let root = UIViewController()
        root.view = editor.view
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        window.rootViewController = root
        windows.append(window)
        window.makeKeyAndVisible()
        root.view.layoutIfNeeded()
        XCTAssertTrue(editor.textView.window === window)
        return MountedEditor(editor: editor, folder: folder, window: window, root: root)
    }

    private func presentFiles(for mounted: MountedEditor) async throws -> UIDocumentPickerViewController {
        mounted.window.makeKeyAndVisible()
        AttachmentPicker.shared.present(.files, for: mounted.editor)
        try await until("The original picker must be presented by its editor's window") {
            mounted.root.presentedViewController is UIDocumentPickerViewController &&
                mounted.root.presentedViewController?.viewIfLoaded?.window === mounted.window
        }
        return try XCTUnwrap(mounted.root.presentedViewController as? UIDocumentPickerViewController)
    }

    private func input(_ name: String, bytes: Data) throws -> URL {
        let url = directory.appendingPathComponent(name)
        try bytes.write(to: url)
        return url
    }

    private func assets(in folder: URL) throws -> [String] {
        let assets = folder.appendingPathComponent(".assets", isDirectory: true)
        guard FileManager.default.fileExists(atPath: assets.path) else { return [] }
        return try FileManager.default.contentsOfDirectory(atPath: assets.path).sorted()
    }

    private func dismiss(_ root: UIViewController) async {
        guard root.presentedViewController != nil else { return }
        await withCheckedContinuation { continuation in
            root.dismiss(animated: false) { continuation.resume() }
        }
    }

    private func observeCallbacks() async throws {
        // Original delegates enqueue MainActor tasks. Observe a bounded interval
        // after explicit delivery; no task, importer or picker implementation is replaced.
        for _ in 0..<20 {
            try await Task.sleep(for: .milliseconds(10))
        }
    }

    private func until(_ message: String, _ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(5)
        repeat {
            windows.forEach { $0.layoutIfNeeded() }
            if condition() { return }
            try await Task.sleep(for: .milliseconds(10))
        } while Date() < deadline
        XCTFail(message, file: file, line: line)
        throw AttachmentPickerFixtureFailure.timeout
    }
}

private enum AttachmentPickerFixtureFailure: Error {
    case timeout
}
#endif
