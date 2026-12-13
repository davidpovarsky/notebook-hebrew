> Active successor: see ADAPTATION-REUSE.md. The original fresh-build route below is preserved as history; this candidate requalifies retained Products and runs tests only.

# UIKit table selection: three native oracle cases

Frozen source 20df503b2fddeda67655e65321ea084c8ef31533 extends the original
TableModel/TextKit selection path. UIKit fragments retain the native glyph
run direction and logical endpoint ownership, including wrapped lines.
Selecting several cells preserves the exact original full-cell boxes and
positions the handles at native text endpoints using zero-width anchors.
The AppKit selection drawing code is unchanged.

Three new methods extend the original foreground UIKit host fixture. Their
independent oracle is a standard UITextView explicitly backed by TextKit 1,
using the original rendered cell attributes and exact text width. It does
not repeat the fragment algorithm. Removing the pinned appended section
reconstructs all 12 older host methods and helpers, SHA62414d2c..., including
the existing NotesRichImport import. Only the new 3 methods are selected.

The coverage is visible Hebrew/English with automatic and explicit paragraph
directions, logical endpoints across mixed bidi runs and multiple cells,
original whole-cell highlight geometry, and wrapped native lines. The tests
also preserve source, selection, load epoch and absence of storage writes.
The empty-cell or hidden-only endpoint fallback remains UNVERIFIED by this
cohort; no native acceptance is inferred for that separate edge case.

This exact 448-input source requires fresh original build-for-testing.
The b8b10baf driver is byte-identical. The 692 fresh-BFT lifecycle, host,
descriptor, four signatures/resources, pinned dependency graph, original
native 360-second deadline and strict raw/xcresult qualifier are preserved.
The independent bounded startup diagnostic from b4 is byte-identical and
runs outside the native wait. Its 128MiB forecast is added to the original
2GiB test work allowance and separate 512MiB reserve; it cannot change
native PASS/FAIL or signal the native test process.

The standard xcode-27 public CI route uses one unique VM, one Swift job,
the four original pins and an existing shutdown iPad/iOS27 simulator.
No shared Mac, new simulator/runtime or TCC operation is introduced.
Products, xcresult, all raw receipts and independent physical closure are
retained. The separate caret source eb9 and all accepted cohorts remain
unselected. One reviewed normal push to
test/notebook-uikit-selection3-ci-20261213-ilan triggers this cohort.
The prepare branch does not run CI. Native status remains NOT_RUN until
actual Apple compilation, execution and receipt verification.
