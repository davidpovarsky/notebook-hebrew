# Original UIKit table caret and arrow acceptance: 3 new cases

Source eb9fd00f adds two focused runtime corrections to source607492 and three
new methods to the original EditorSDKUIKitHostIdentityTests fixture.
MarkdownTextView forwards the requested UITextPosition offset to the original
controller caret overload. Crossing a cell boundary uses the original native
grid hit test at that cell's physical edge and the current caret height.
TextKit and the existing source-to-display map handle visible text, bidi runs
and hidden rich metadata.

The same existing foreground UIWindow/SwiftUI host, original storage boundary,
first responder and original UIKeyCommand action route are used. The new cases
cover requested positions independent of the current collapsed selection,
requested positions while a range is selected, and left/right entry into
Hebrew/English rich cells with automatic or explicit paragraph direction.
The arrow case also covers the original last-column/next-row transition and
its return. Source bytes, selection queries and absence of writes are checked.

All nine older host methods and all original helper bodies are preserved:
removing exactly the pinned appended section and one new NotesRichImport
import reconstructs their prior entire file SHA256 f92e943c98b0448b3333d5aea4d089ea056f7999d6812209ba1c265910594df1.
The source ledger verifies both whole current fixture and that reconstruction.
Only the three newly appended selectors are passed to xcodebuild. Accepted
reload3, serialized3, Table3, FileOpener2, Mac table4 and Kit141 are not rerun.
The separate frozen direction3 cohort is neither changed nor selected.

The 448-input source closure retains the exact prior path set. The original
b8b10baf UIKit driver remains byte-identical, including strict build commands,
four-signature/resource/descriptor checks and Darwin process identities.
This source requires fresh BFT. The standard public xcode-27 route uses one
unique VM, jobs1, 2GiB work plus separate512MiB RAM reserve, four exact pins
and an existing shutdown iPad/iOS27 simulator. All original native deadlines,
independent process/GUI/simulator closure and Products/raw xcresult retention
remain. No shared Mac, new runtime or permission change is involved.

The external acceptance adapter requires all three cases exactly once in
raw starts/passes and xcresult, with zero failures, skips or unexpected cases.
A prepare branch cannot start CI. After concrete review, one guarded normal
push to test/notebook-uikit-caret3-selector-ci-20261213-ilan triggers this cohort.
No Apple compilation or native PASS follows from source or synthetic checks.

## SDK27 compile followup

CI01 run49130413643 preserved its original exit65 and49 raw receipts.
The new original helper uses `try XCTUnwrap(key.action)` before the same
`sendAction` assertion, because SDK27 declares that property optional.
No runtime code, old fixture body, expectation, selector or assertion was
removed. Partial244 Products are retained and are not a valid BFT.
This successor uses fresh BFT and the same three new cases only.
