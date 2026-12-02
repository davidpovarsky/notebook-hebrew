import Foundation
import XCTest
@testable import NotebookKit
#if os(macOS)
import AppKit
#endif

@MainActor
final class WorkspaceExtensionTests: XCTestCase {
    private func controller() -> EditorController {
        #if os(macOS)
        _ = NSApplication.shared
        #endif
        let editor = EditorController()
        editor.load(text: "שלום target", folder: nil, title: "מקור", meta: "")
        return editor
    }

    func testSourceRoundTripDoesNotReviveCapturedGeneration() {
        let editor = controller()
        let initial = editor.inspectionGeneration
        let range = (editor.text as NSString).range(of: "target")
        XCTAssertTrue(editor.replace(range, with: "changed"))
        XCTAssertTrue(editor.replace(NSRange(location: range.location, length: 7), with: "target"))
        XCTAssertEqual(editor.text, "שלום target")
        XCTAssertGreaterThan(editor.inspectionGeneration, initial)
    }

    func testSelectionRoundTripDoesNotReviveCapturedGeneration() {
        let editor = controller()
        let range = (editor.text as NSString).range(of: "target")
        XCTAssertTrue(editor.selectSourceRange(range))
        let captured = editor.inspectionGeneration
        XCTAssertTrue(editor.selectSourceRange(NSRange(location: 0, length: 0)))
        XCTAssertTrue(editor.selectSourceRange(range))
        XCTAssertEqual(editor.sourceSelection, range)
        XCTAssertGreaterThan(editor.inspectionGeneration, captured)
    }

    func testUnchangedSelectionNotificationDoesNotRetireScope() {
        let editor = controller()
        let range = (editor.text as NSString).range(of: "target")
        XCTAssertTrue(editor.selectSourceRange(range))
        let captured = editor.inspectionGeneration
        editor.selectionChanged()
        XCTAssertEqual(editor.inspectionGeneration, captured)
    }

}
