# Native Text Studio instance access

This source leaf is based on Notebook731a1eea3def9d20bca9369ebf9dfaa7bcbd8036. It adds the original Text Studio instance protocol adapter at Notebook's existing native editor authority. It changes only the adapter, the existing MiniApps package manifest and a new eight-case native fixture. The full source delta and exact independent reviews are retained alongside this note.

## Public consumer surface

- `NotebookTextStudioInstanceAccess(native:)` accepts only a genuine `NotebookEmbeddedContentAccess` issued during native activation. Root owns actual provider/catalog/mount composition.
- `initialPayload(draft:)` delegates to the original public Text Studio payload constructor.
- `payloadForDuplicate(_:)` validates the genuine Text Studio envelope and retains its complete opaque bytes; the original native duplicate operation owns native IDs.
- The original instance protocol transports the complete native Codable reference and commit. Mutation calls the existing native stage operation with the producer operation ID. Current-snapshot validation stays separate from the original current-operation replay rule.
- Applied results remain unconfirmed, including after cancellation or retirement. The existing outer native flush alone confirms persistence. `lastNativeResult` is one transient observation of the genuine native effect, not authority or a replay/receipt store.
- Export is the original Markdown instance envelope plus its native document marker. It is not a promise about assets or disk persistence.

## Dependencies and acceptance boundary

The adapter and manifest were independently source-reviewed as08c69/ac4c. The final eight-case fixture710d68 was separately reviewed. The old source and test entries retain their original Git blobs/modes. The source-scoped `git diff --check` passed. Archived diff artifacts keep their original context-only blank lines and exact reviewed hashes. No Swift parser, compiler, native test or Mac operation was run for this leaf.

The exact M source capsule and original Core/payload/product hashes are in SOURCE-BINDING02.json. The capsule is a Git blob, not a producer commit. REVIEWED-SOURCE-BINDING03.json records the later SDK11d publication and separately pending M input/render correction without treating either as a coherent adopted runtime. Select the same original HanlinSDK root or its same-root original nested products when the owners publish the complete composition. This leaf does not repin the SDK or install/register a producer.

The eight new tests use real EditorController, NoteDocument, NSWindow, the actual native bound access and the original instance Context. They cover full-reference opaque state, current-operation replay, substituted inputs, applied effects across retirement/cancellation, a held outer flush, native restoration/generation revocation, native duplicate/export and an actual AppKit edit refusal/retry. The test presentation exercises this port without granting permissions or creating a TextStudio runtime. All eight remain NOT_RUN.

Actual mounted Text Studio, fullscreen-handle continuity, cold reopen and asset acceptance remain separate obligations. Existing accepted cohorts are not rerun or relabeled by this source publication.
