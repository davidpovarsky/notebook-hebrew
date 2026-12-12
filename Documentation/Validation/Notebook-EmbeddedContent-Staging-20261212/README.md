# Bound native embedded-content staging

This source leaf extends the existing Notebook native editor boundary. It does not add a persistence store, a second CAS, a renderer runtime, or a durability acknowledgement.

Base: Notebook 19aed235830f8241ba59ed18eb6bc50e183ef03a.

## Actual public entry points

Use Workspace.installBoundEmbeddedContent(allowedAppIDs:factory:remapDuplicate:) for the shared Workspace configuration. Its factory is constructed from each actual target editor at the existing bindEmbeddedContent point, including separate native windows. The old installEmbeddedContent signature remains available and shares the unchanged original installation/drain/close lifecycle.

EditorController.makeBoundEmbeddedContentFactory returns the original NotebookEmbeddedContentFactory type for that exact editor. Native Undo can therefore reuse its original captured binding.factory. A returned factory can issue access only inside the original activateEmbeddedContent invocation, with the matching private construction generation.

The bound factory receives the original NotebookEmbeddedContent and NotebookEmbeddedContentAccess. The access weakly captures the original editor, binding, NoteDocument, session and presentation, with exact load and renderer generations. It does not retain another native note or create another editor.

| Capability | Meaning |
| --- | --- |
| initialReference | The complete reference at issuance; not a new current-authority claim. |
| requireCurrent() | Validates the captured original owner and construction/live-presentation scope. |
| readContent() | Reads the original current native draft content, including its opaque payload bytes. |
| requireSnapshot(reference:payload:) | Requires the exact full current reference and payload for mounting/replacement. |
| stage(expected:payload:fallbackSummary:operationID:) | Passes the producer's full expected reference and operation UUID through the original Format.replacing and restore/Undo path. |

## Truthful native effect

NotebookEmbeddedContentStagingResult has three outcomes:

- notApplied(error:): the operation did not apply through this native staging call.
- applied(content:commit:): the exact original native source/operation was observed. The commit is the original NotebookEmbeddedContentCommit, not a newly constructed receipt authority. An exact current-operation replay returns that same commit without another edit, Undo registration or pending receipt.
- unresolved(error:): the original applied source could not be established. No merely prepared commit is presented as an actual effect, and the caller must use original recovery rather than replay blindly.

Every staging outcome is unconfirmed for disk durability. This call never invokes flushEmbeddedContent, including when it runs inside commitPendingChanges during the original outer flush. Only the unchanged original outer flush and NoteDocument.persistEmbeddedContent receipt checks establish durability.

The original restore Bool is insufficient as an application witness: the nested AppKit shouldChangeText gate may refuse its edit. The existing TextKit refresh therefore observes this one synchronous restore's exact reference, operation UUID and payload and records the same commit into the existing binding.staged before the host text-change callback. This observation is transient and is not another replay/history store. A later callback can retire the binding, cancel delivery or stage a newer operation; the returned applied value survives and an older operation cannot overwrite the newer staged receipt.

The old Void callback preserves its original same-payload/summary no-op behavior and original operation UUID creation. Actual changes use the same typed staging implementation.

## Regression scope

The new NotebookEmbeddedContentStagingTests.swift uses the existing EditorHarness, real NoteDocument, native TextKit delegate and original save-hold APIs. It contains ten methods:

1. Full-reference CAS, independent-instance preservation and original current-operation replay.
2. Revocation after original authoritative restore and same-byte document reload.
3. Applied effect retained across synchronous host retirement and actual Task cancellation.
4. Nested later staging retains the latest original receipt and both returned effects.
5. Original AppKit edit refusal cannot turn a prepared commit into an applied receipt.
6. Input-frontier staging and held-save failure, followed by the original successful outer native persistence boundary and saved-operation replay.
7. Direct factory calls before/after actual activation cannot mint native access.
8. A failed factory cannot retain staging authority.
9. The same native reference in two real editor windows receives two correctly bound capabilities.
10. The legacy Void callback keeps its original no-op and staging behavior.

These tests have not been compiled or run. No parser, native build, simulator or Mac operation was performed for this source leaf. All 146 pre-existing test inputs in the declared source roots retain their original Git blobs and modes.

## Preserved boundaries and remaining integration

The original Format/Commit, NoteDocument and native Undo source files are unchanged. Eleven original methods and the shared Workspace installation lifecycle body are byte-identical; the exact comparison is retained in PRESERVED-ORIGINAL-BODIES.json.

The authenticated M source capsule is a Git blob, not a published producer source commit: cb6b73a8e91bc06993b96777e3e3138b975af4e4, SHA256 f8ea161f18e01ffde25a1b61e97ebb3c058e247f7fe8e304664fb6f428604d4c. All 180 artifact hashes were authenticated and published in Hanlin evidence commit a7cf4acfe2593ab3fcd4083a5c5c0b820edf17ec under docs/continuation-20261212/miniapp-instance-source-capsule.

This native leaf imports no Hanlin types. The owning integration must encode the complete original reference and commit values for the producer's opaque fields; no existing Codable conformance on NotebookEmbeddedContentCommit is claimed. The producer's applied outcome maps to unconfirmed durability at this staging boundary.

Original fullscreen revoke/remount behavior is unchanged and remains a separate integration decision from M's desired same-runtime layout retention. Original hanlin.rich-document payload admission, opaque unknown bytes and asset-retention obligations are unchanged. This leaf provides no new joint transaction with an external asset store.
