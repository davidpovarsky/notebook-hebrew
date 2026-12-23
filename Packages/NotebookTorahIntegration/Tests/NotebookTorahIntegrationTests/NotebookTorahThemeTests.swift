import NotebookKit
import SwiftUI
import TorahInspectorCore
import TorahInspectorUI
import XCTest
@testable import NotebookTorahIntegration

@MainActor
final class NotebookTorahThemeTests: XCTestCase {
    func testInspectorTakesNotebooksColoursAndComponents() {
        let theme = TorahInspectorConfiguration.notebook.theme
        XCTAssertEqual(theme.primaryText, NotebookPanelStyle.text)
        XCTAssertEqual(theme.secondaryText, NotebookPanelStyle.textSecondary)
        XCTAssertEqual(theme.accent, NotebookPanelStyle.accent)
        XCTAssertEqual(theme.background, NotebookPanelStyle.background)
        XCTAssertEqual(theme.elevatedSurface, NotebookPanelStyle.cardFill)
        XCTAssertNotNil(theme.components.text)
        XCTAssertNotNil(theme.components.icon)
        XCTAssertNotNil(theme.components.button)
        XCTAssertNotNil(theme.components.container)
        XCTAssertNotNil(theme.components.searchField)
        XCTAssertEqual(theme.components.rowSpacing, NotebookPanelStyle.cardSpacing)
    }

    /// The look must not take a tool away or add one.
    func testInspectorKeepsTheKitsTools() {
        XCTAssertEqual(TorahInspectorConfiguration.notebook.availableTools, TorahInspectorConfiguration().availableTools)
    }

    /// A note looks like a note, unless its owner chose a symbol for it; what the original has no symbol for stays the kit's.
    func testSymbolsAreTheOriginals() {
        func document(_ iconName: String?) -> TorahInspectorIcon {
            .document(TorahRelatedDocument(id: "1", spaceID: "s", objectID: "o", title: "Note", sourceReference: "r",
                                           kind: .note, iconName: iconName))
        }
        XCTAssertEqual(NotebookTorahComponents.symbol(for: document(nil)), "doc.text")
        XCTAssertNil(NotebookTorahComponents.symbol(for: document("star")))
        XCTAssertEqual(NotebookTorahComponents.symbol(for: .expand), "chevron.forward")
        XCTAssertNil(NotebookTorahComponents.symbol(for: .topic))
    }
}
