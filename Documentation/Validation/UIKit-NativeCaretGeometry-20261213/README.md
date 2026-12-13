# Native UIKit caret geometry and Notebook physical entry

Parent source: b8709ea7bebe41ebd852884a32bbc7c19ae526fc. This candidate preserves the accepted private CellSelection endpoint implementation from source 783493cf and changes only TableModel plus the original arrow method in the original UIKit host fixture. Native and Apple compilation are NOT_RUN for this candidate.

## Measured problem and separate oracle error

Arrow affinity run 49156528384, source 14050a391cea4867a7d4b98644ee671a7238fdb7, control 309fe347d5768035b1e0d1d3bc7b5be8bfc3f2b7, executed exactly one original method. It failed with four assertions; all twelve read-only diagnostic records were captured. Independent readback a1abcac2726fc5b6da5b8caf80860108f94eabffe236cce9a571bbacf115b61e and original raw log 65423b508a53f5d0fd9e749f3c358d2b81d2c16acd3c3d881a05b6437a946e92 remain unchanged in the CI03 failure proof.

For Hebrew with an explicit LTR paragraph, the original logical hit agrees with the independent UITextView closestPosition query, but the drawing helper chooses the other bidi insertion point: logical offset 0 is drawn on the opposite side. Normal English and Hebrew cases also show that an insertion-point x is not the complete UIKit caret rectangle or its pixel rounding.

The old fixture independently guessed logical 0/4 from the word's script, then compared a caret rectangle against a full-range selection endpoint. Those are different native queries. The data proves both the product inconsistency and the oracle mismatch. It does not establish UIKit keyboard navigation semantics, and no numeric offset or enlarged tolerance is introduced.

## Narrow implementation

The existing private CellSelection TextKit 1 view now supplies caret CGRect value snapshots as well as selection endpoints. Its preparation sequence is factored without changing attributed text, width, zero insets/padding, font-leading or explicit container-size handling. No new view or runtime is added; no editor stack is reparented; no document, editor or window is retained.

The ordinary nonempty UIKit caret uses native caretRect for the requested logical text position. Horizontal navigation gets one batch of native caret values per cell for all composed-character positions, retaining the original TextKit line grouping, nearest-x search, wrap ordering and row transition rules. Opaque UIKit positions remain inside the measurement. Selection and live editor state are not assigned.

AppKit's original caret/point/line logic and the original empty-cell fallback remain. Missing or unusable UIKit geometry falls back to the original path. Empty and hidden-only content are verified by source preservation, not by a new native result.

## Original fixture and required regression

Only testUIKitTableArrowsEnterTheVisibleRichCellEdge changes. It now states Notebook's existing contract explicitly: enter the neighbour at the physical text-frame edge and the previous caret's y. A separate native UITextView queries that point, and the expected offset and complete caret CGRect come from the same returned position. All four word/direction combinations, both entry sides, forward/backward row transitions, source mapping, hidden metadata, first responder and store/source invariants remain. All rectangle comparisons keep 0.5 tolerance. The other fourteen original host methods and surrounding fixture bytes are preserved exactly.

The required fresh Native9 is recorded in SOURCE-CHECKS-01.json: three caret methods, the three accepted selection methods affected by shared preparation, the one original RichTableLayout caret/hit-test method, and two original RichTextDirection cell methods that call caretRect. The remaining original table/paragraph, file/folder, reload, Mac and Kit141 cohorts are outside this change and are not scheduled again.

SYNTAX-PARSE-01.json records Swift 6.4.3 Linux syntax parsing for the iOS/macOS conditional branches. It is not type checking, Apple compilation or native acceptance. Fresh build-for-testing and the exact nine methods remain required through the original host and four dependency pins.
