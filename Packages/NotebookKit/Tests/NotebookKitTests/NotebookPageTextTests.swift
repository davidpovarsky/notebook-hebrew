import XCTest
@testable import NotebookKit

@MainActor
final class NotebookPageTextTests: XCTestCase {
    /// Text in a panel is as large, and its lines as far apart, as in the note beside it.
    func testPageTextIsSetAsANote() {
        let before = EditorStyle.typography
        defer { EditorStyle.apply(before) }
        for spacing in Typography.Spacing.allCases {
            for size in [Typography.sizes.lowerBound, 17, Typography.sizes.upperBound] {
                var typography = Typography()
                typography.size = size
                typography.spacing = spacing
                EditorStyle.apply(typography)
                let metrics = NotebookPageText.metrics(typography, scale: EditorStyle.textScale)
                XCTAssertEqual(metrics.size, EditorStyle.bodySize)
                XCTAssertEqual(metrics.lineSpacing, EditorStyle.lineHeight - EditorStyle.bodySize * 1.2, accuracy: 0.001)
                XCTAssertGreaterThan(metrics.lineSpacing, 0)
            }
        }
    }
}
