# Original UIKit arrow affinity diagnostic

This source-only candidate adds read-only diagnostics inside the existing testUIKitTableArrowsEnterTheVisibleRichCellEdge method. The production source is exactly df604230ac3c15e2ffcc1f65206211b4702bd241; the 783493cf selection candidate and its live run remain separate.

The closed native run 49149329574 established two original caret-method passes and one arrow-method failure. For שלום in an explicit LTR paragraph, the fixture's glyph-derived expected logical offset and UIKit's native endpoint affinity point to opposite physical edges. No product offset, assertion, tolerance, test timeout or fixture precondition is changed here.

For each original within-row and next-row entry, the added record reports the original word/direction/right label, source-to-display result, unchanged expected offset, and original requested/clamped Y. A private, unattached native UITextView uses the same original attributed cell, width, TextKit 1 setup, zero insets/padding and font-leading setting as the existing native oracle. It records closestPosition/offset and caretRect at both physical edges; logical endpoint caret rectangles; primary/alternate native insertion points; native character/glyph hits, fractions, glyph bounds and bidi levels. It never changes the editor selection, document source, test expectation or the original measurement stack.

All additions are removable to recover the entire prior fixture byte-for-byte. The other fourteen declared methods and every existing assertion remain unchanged. The focused diagnostic control will select only the one arrow method; the two accepted caret methods will not be rerun unless a subsequent product change affects their contract.

Linux Swift 6.4.3 syntax parse for the iOS and macOS target branches passed. This is not Apple compilation or Native acceptance; both remain NOT_RUN for this candidate. The next original host build/test will preserve the actual diagnostic result, including any unchanged original assertion failures.
