# Native UIKit table selection endpoints

The original diagnostic run 49146948565 executed all three selection cases and
failed at endpoint metadata/geometry comparisons. Its exact source, raw XCTest,
xcresult, 33 geometry records and physical return remain in proof 5b872fecef1b.

TableModel retains its original glyph-run highlight rectangles and bidi levels.
The handles now come from one native UITextView/TextKit 1 query per rendered
cell and requested range. The query receives the original attributed text and
width with zero insets/padding and the same font-leading setting. Its native
endpoint rectangle, direction and logical identity become value snapshots,
translated once into the cell's frame. No LTR value or pixel correction is invented.

A single private measurement view is retained for this purpose. It is never
attached to an editor, live document, window, or the existing CellText container.
It retains only its current rendered attributed cell, not opaque UITextRange
objects or editor state. CellText's original drawing, hit-test and caret stack
is unchanged. Existing glyph-based and empty/hidden fallbacks remain available.

The full-cell highlight geometry and every original test assertion, tolerance
and fixture byte are preserved. Syntax parsing with Linux Swift 6.4.3 passed
for the iOS/macOS targets; this is not Apple compilation or Native acceptance.
The same three actual failing selection cases require a fresh original BFT and
Native run before this candidate can be accepted.
