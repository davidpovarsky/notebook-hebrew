# Original inline MiniApps native staging integration

The original RichDocument renderer now receives the native editor's bound staging capability. Workspace constructs that factory for each actual target editor, including separate native windows. The existing host switches to this factory; it does not capture one workspace editor as authority for every note.

Both the legacy callback factory and bound factory retain the same original HanlinRichDocumentController, view, input frontier, replacement and revocation lifecycle. A local expected reference advances only after an actual native applied result still matches the current note, or after an authoritative native replacement is read back. The native editor owns full-reference CAS, Undo, staged commits and the outer atomic NoteDocument persistence boundary.

If TextKit applies an edit and a synchronous delegate then closes, cancels or replaces the renderer, NotebookInlineMiniAppNativeStagingError preserves the original native result separately from the delivery failure. It is a transient error, not a second receipt journal or proof that the file was saved. Staging does not invoke flush.

## Dependencies and review

This change depends directly on Notebook6140096e2846ee76b83d97e2f717e43ba7574c79. Production review488acb2d and five-case review58443bc4 are copied unchanged alongside this document. INPUTS.json records exact file hashes and selectors. Original consumer fixture and package files remain unchanged.

## Execution status

The five new macOS cases and the producer's ten native cases are NOT_RUN and uncompiled. Source review and diff checks do not qualify them as native acceptance. The tests use real NoteDocument, EditorController and TextKit with the original RichDocument consumer; they distinguish original input staging from durable file persistence.

Mounted web runtime behavior, fullscreen retention, media/assets, the canonical instance platform, and original native59/mounted14 remain separate acceptance work. This component has not been merged into the final product branch or uploaded to TestFlight.
