# Original AppKit save request ownership

Source base: b7d5a7fa98dda27c34873b32fb8e011323bdb8d2.
This is an independent AppKit candidate. Frozen UIKit source b7d and controllers
8835/34fb are untouched. Their UIKit execution does not qualify this change.

## Observed source defect

The original public export method captured the supplied title before presenting
NSSavePanel, then read the live EditorController only inside the panel completion's
Task. Loading another note while that panel was open could therefore render the
new document using the previous title and selected destination.

## Change

The original export method creates one SaveRequest before creating the panel.
That request uses the original ResolvingDelegate's weak source and delegate,
loadCount, standardized folder and existing identity checks. The original
data(for:title:as:) renders it; the same atomic Data.write writes it only if the
original context remains current both before and after rendering. An observed
retirement stays invalid even if the folder or delegate is subsequently restored.
An initially nil delegate remains valid, as in the original export contract.

The public signature, panel type/configuration/presentation/completion and error
alert remain. Original PDF, PNG, thumbnail and print bodies, resolver lookup body,
UIKit exporter, all30 UIKit host methods, EditorHarness, existing export test,
Package.swift and four-pin lock remain byte-identical. No alternate renderer,
new resolver protocol, panel factory, private setter or UI action override exists.

## Focused Native candidate

New file Tests/NotebookKitTests/NoteExporterSaveRequestTests.swift is discovered by
the existing NotebookKitTests SwiftPM target. It uses the original EditorHarness
and the actual AppKit renderer/file transaction used by the panel completion.

1. Current request writes actual PDF and PNG, validates PDF pages and PNG pixels,
   supports an originally nil resolver, and leaves source/selection/load untouched.
2. Same-byte load, another document, missing original delegate and changed folder
   retire a pending request. Existing destination bytes remain unchanged and no
   new partial file appears; an already refused owner/folder request cannot revive.
3. A real original resolver callback loads the source again during rendering.
   Both PDF and PNG requests refuse publication, leaving destination bytes intact.

Every check awaits the actual write transaction. There is no negative wall-clock
guess about an output file or replacement of the native rendering path.

## Validation and limits

Linux Swift6.4.3 syntax parse passed for macOS/iOS target triples. This is not an
Apple typecheck or native execution. New Native3 remains NOT_RUN. An original
AppKit SwiftPM/Aqua route still needs exact source/dependency binding and fresh
capacity admission; no Mac work was started during source preparation.

These transaction tests do not accept save-panel UI, panel-service validation,
user clicks, window-close semantics, deallocation or the later print-panel
preview/print lifecycle. In particular NSSavePanel.ok(_:) is not invoked
programmatically. Existing delayed AppKit print ownership remains open.
