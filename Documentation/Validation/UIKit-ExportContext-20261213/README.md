# Original export copy resolver context

## Original failure path

The original export copy resolves wiki and embedded-asset targets through its ResolvingDelegate. That delegate previously forwarded every lookup through the live source editor's current delegate. UIKit layOut awaits the original image/thumbnail/diagram/drawing work and draw subsequently calls settle, which restyles the copied note. Workspace resolves relative to its mutable currentURL. A later source load, delegate replacement, or asset-base change could therefore rebind targets in an old copy to a different live context.

This source candidate preserves both original platform exporters, EditorControllerDelegate, MarkdownStyler, copy layout/rendering, PDF generation, and existing Data?/URL?/thumbnail error boundaries. It introduces no replacement document, parser, renderer, public protocol, or provider. NotebookNativeRichExport and Unified Documents are untouched.

## Change

Each original ResolvingDelegate caches the first original resolution for the exact UTF-8 bytes of a target. A cached nil is a legitimate originally unresolved target and is retained explicitly. Cache hits remain values belonging to the old copy after its live source changes. The source and its original delegate are weak; the cache owns URL values only.

An uncached lookup requires the original loadCount, standardized folder and delegate identity. A previously absent delegate remains a valid unresolved context, whereas an original delegate that disappears is retired. The same checks follow the original host callback, which may synchronously load or rebind the source. A refused new lookup marks the export invalidated; invalidation is terminal and is distinct from a cached unresolved result.

UIKit checks invalidation after its final PDF/thumbnail rendering and returns nil through the original API. pdfFile and print already refuse nil PDF data. AppKit data(.pdf/.png) and top similarly check after their native rendering; the print task also refuses an invalidated copy before creating its native print operation.

## Focused original UIKit acceptance prepared

Three added methods in the original EditorSDKUIKitHostIdentityTests use its unchanged real foreground SwiftUI/UIKit host, NotebookEditorSession, actual controller, and original resolver callback:

- testUIKitExportSnapshotKeepsExactTargetsAndUnresolvedResults: byte-distinct composed/decomposed targets and cached nil survive original restyling without another mutable resolver call. Separately generates a real PDF, parses it with CGPDFDocument, generates a thumbnail, and verifies that an originally nil delegate remains a valid unresolved export.
- testUIKitExportCopyRetainsOldLinksAndRejectsRetiredMisses: same-byte load, delegate replacement, and folder rebind. The copied native block embed keeps its original EditorObject.shownFile URL even after the live mapping points to a different actual file. Existing cached URL/nil survive; new lookups invalidate without calling the retired owner, and restoring the delegate/folder cannot revive the export.
- testUIKitExportRefusesReentrantResolverRetirement: an actual public host resolver performs the original same-byte load inside its callback. The original pdfData, pdfFile and thumbnail paths must refuse publication; the fixture proves the reentrant load happened before output completed.

All 27 prior host methods and every pre-existing byte of that file are preserved. Native is NOT_RUN. Swift 6.4.3 Linux frontend parsing for both Apple target triples is syntax evidence only, not SDK type checking.

## Explicit scope and open acceptance

This is a first-resolution context snapshot, not a snapshot of external file bytes. Cached URLs do not freeze files that another actor later edits. These UIKit cases do not establish source deallocation, every nested/table target, or a whole application export flow.

AppKit print remains open beyond its pre-panel guard: its native modal preview/printing view can live after the task returns. This candidate does not claim to cancel or complete that later print lifecycle. All Mac native behavior and Apple compilation remain NOT_RUN; no existing acceptance is reused for the changed exporters.

## Preserved preparation failure

The first preparation script caught an ambiguous AppKit text replacement (the same NSPrintOperation statement exists in print and data) before writing AppKit. Its completed UIKit draft and the assertion failure are retained under Preparation. The following edit was scoped to the original print function. No build, test, source reset, force push, or changed assertion was used to resolve that preparation error.

The full staged whitespace check separately reports two original blank context lines in the retained partial-diff evidence. That exact failure is preserved in STAGED-DIFF-CHECK.json; all product, fixture and other documentation files pass their scoped check. The raw evidence bytes were not rewritten.
