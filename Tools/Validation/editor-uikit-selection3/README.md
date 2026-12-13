# Original UIKit selection endpoints — three unchanged native cases

Frozen source: 783493cf6230b55a321b36184f65264fb8e2e669.
Parent: d324f182b7d384ba170b8693a3065e2b1132a45b.

The exact three Selection3 methods and every assertion, 0.5-point tolerance and
read-only diagnostic remain byte-identical to actual source df5fdbae. Those cases
failed in run 49146948565; complete raw/xcresult/geometry/return evidence remains
in proof 5b872fec. This candidate fixes the shared endpoint mapping in TableModel.

Glyph-run highlight geometry/direction is preserved. One private retained native
UITextView/TextKit 1 query per rendered cell/range supplies handle envelopes and
logical endpoint identity. Its width, insets, padding and font-leading match the
original cell inputs. The existing CellText stack is never reparented or changed;
original glyph-based and empty/hidden fallbacks remain. There is no fixed direction
or pixel correction and no test assertion is altered to fit the product.

The original fresh controller af23561 is reused without lifecycle/deadline changes.
Source449, four pins, native host, unit scheme, resources, signatures and generated
descriptor are checked. Fresh BFT is required for changed product code; no prior
Products are admitted. Build900/native360 and the independent bounded diagnostic
remain exact. Strict raw/xcresult agreement and physical return are mandatory.

All 15 editor host methods remain present, but only the same three failed selection
cases run. Accepted cohorts are not selected again. Caret reuse and FolderWindow2
are separate frozen runs. Apple compilation and Native acceptance are NOT_RUN until
the single reviewed trigger actually executes. All failures and Products are retained.
