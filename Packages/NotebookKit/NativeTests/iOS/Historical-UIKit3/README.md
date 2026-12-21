# Original UIKit rich draft transfer acceptance

Status: **SOURCE ONLY — three new native cases NOT_RUN**.

This candidate adds three foreground UIKit cases to the original Notebook editor
host from `154bdf102ab878ee8d76ac4b405a958143fb06df`. Its production base is
`a9123dc1e41cc1429c2976aa7429b8d75c6f5692`, which carries the accepted rich draft
producer `a648f8ecbeb5cdd9b28bbc73d38b0bc742e95e60` on the current product source.
The real AppKit eleven-case result does not establish these UIKit assertions.

## Three new original runtime cases

1. `testSerializedRichDraftMountsWithExactBytesSelectionAndIndependentUIKitUndo`
   serializes a native edited Markdown draft containing Hebrew, decomposed UTF8,
   an emoji sequence, unknown YAML, a table, attachment references and opaque
   original embedded content. Its exact frozen target mounts at the same SwiftUI
   position. Validation must still retain its bytes and UTF16 selection before
   explicit outgoing authority retirement and target activation. Actual native
   insertion, Undo and Redo affect only that target.
2. `testSerializedPublicationRollbackKeepsMountedUIKitDraftSelectionAndUndoRedo`
   rejects publication and discards only the exact unactivated target. The actual
   outgoing view, load count, selection, bytes and native Undo/Redo survive.
3. `testSameTextUIKitReloadInvalidatesExportReceiptWithoutDiscardingEitherDraft`
   reloads the actual attached target with identical text. Its newer load invalidates
   the old receipt, which cannot activate or discard either retained draft. The
   original source returns with the same view, selection and native history.

All cases use the original `NotebookEditorView`, UIKit editor and real foreground
application/window. The explicit in-memory stores count and reject all writes.
The asset references test lossless transfer; no real image/PDF decoding, provider
CAS, external permission or shared-writer acceptance is claimed.

## Preserved accepted evidence

The original two test bodies, host, PBX project, shared scheme and four pinned
dependencies are byte-for-byte preserved. Those two cases already passed at
source `154bdf1`: RESULT `09268129cf111b45c0a3389c8fd867aae54084a339691d08b02f8700815f6121`,
physical closure `082cf4769d1f46cbd370edd9c4d94df64dba1665cc66cd4a7e72619561ca022b`.
They are not rerun or counted as new acceptance. Their historical source-only
instructions and review remain verbatim in `Historical-UIKit2`.

Run the three selectors in INPUTS.json once through the existing owned Apple
workflow: exact source/pins, original build-for-testing, signatures/resources,
original generated descriptor, then real foreground test-without-building.
Keep all results and actual process/lock/device closure. Compilation or source
review alone is insufficient. No assertions, authentication or deadlines change.
