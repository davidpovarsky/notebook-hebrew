# Original rich draft export and import receipt

Status: source candidate; the nine new original AppKit cases have not run.
The accepted native24, host10 and UIKit2 results retain their original source boundaries.

## Producer scope

NotebookKit now exposes complete bytes for the existing nonterminal
`NotebookEditorDraftCheckpoint`. The original session still owns freshness,
temporary editing freeze, pending operations and retirement. The export does not
replace that live authority.

`NotebookEditorDraftExport.format` is `com.notebook.editor-draft`, version 1.
The representation carries the checkpoint ID; the complete saved provider
baseline or original unsaved reservation; separate current title/source/syntax;
and the native UTF-16 selection. Identity, title and source use exact UTF-8 data.
Provider opaque bytes and asset references are carried unchanged. The decoder
refuses other versions, unknown envelope fields, malformed UTF-8, unsupported
syntax and invalid selection. It does not interpret opaque provider contents.

A decoded value is untrusted transfer data. Its checkpoint ID, capabilities,
asset URL and creation operation do not authenticate a source or grant access.

## Original source

The source wrapper retains all three original values:

```swift
let checkpoint = try source.prepareDraftCheckpoint()
let exported = try source.exportDraftCheckpoint(checkpoint)
let bytes = exported.bytes
```

After every awaited target operation and immediately before publication, call
`source.validateDraftExport(exported)`. This checks the original retained
checkpoint and its original native/configuration/edit generations, source
session, full context and exact exported bytes. Decoding old bytes cannot renew
a stale or revoked source.

A rejected switch retains the original source/export and calls
`source.cancelDraftCheckpoint(checkpoint)` to release only its temporary freeze.
It does not discard the draft, native Undo/Redo, selection or pending recovery.
A retired source remains retired; cancellation cannot grant it a new owner.

## Original Notebook target

An empty original target calls:

```swift
let exported = try NotebookEditorDraftExport(bytes: bytes)
let receipt = try await target.retainDraftExport(exported)
try target.validateRetainedDraftExport(receipt, matching: exported)
```

This route supports **saved contexts only**. The target independently loads the
baseline through its existing original storage and compares document/projection
identity, revision, title, source, syntax, opaque state, asset base and capabilities.
A mismatch, cancellation or target retirement leaves the target empty.

Retention installs the entire current draft and selection in the original
controller, starts fresh original Undo history, emits no editing callback, and
keeps the target frozen. It makes no Save/create call or CAS advancement. The
receipt is created only after that retention and binds the exact original
target instance, complete export and native generations.

The host must validate both producers and its presentation ownership before
publication. Its existing synchronous publication step may reject only before
admitting the candidate. After successful publication and retirement of the
outgoing original owner, `activateRetainedDraftExport(receipt)` validates this
target again and unfreezes it. If a host callback changed that target, activation
refuses; the retained draft remains available for explicit recovery. Activation
does not attest to another producer's source or import receipt and never closes
a workspace owner.

If publication is refused, call
`target.discardRetainedDraftExport(receipt)` and cancel the original source
checkpoint. Discard affects only the exact still-unchanged target. A stale receipt
cannot discard newer target content; retain that target for explicit recovery.

## Unsaved contexts and external consumers

Export preserves an unsaved reservation, operation ID and opaque context, but
serialized restore refuses it. Bytes cannot prove the original storage object.
The accepted typed `retainDraftCheckpoint(_:from:)` route still supports
unsaved movement between original Notebook sessions using the same storage
owner. A future external target needs its genuine typed producer/owner boundary;
this API does not fabricate one.

The Otzaria host's original `AnnotationEditorDraftSession` already defines
opaque format/version/data, a current source witness, and validation of the
original target receipt. A thin original consumer may use this Notebook
producer API only with a supported target importer and original publication
lifetime. Unsupported Pinkha or other rich formats must remain refused.
No foreign `canTransferDraft` flag is enabled by this source candidate.

Live MiniApps/renderer capture still requires their original drain contract.
Read-only UI, disappearance or hidden presentation is not a drain receipt.

The authenticated shared provider/ACL/session contract, source-v1/contract-v2
mapping, native writer drain and shared-write activation remain separate.
These external gates do not replace this Notebook-owned producer implementation.

## Focused acceptance

The nine added methods exercise the original AppKit controller/session and
the existing explicit storage-boundary fixture:

- Complete Markdown/AsciiDoc, opaque fields, media/attachment/MiniApp references
  and UTF-16 selection roundtrip; exact target receipt and fresh history.
- Modified export, wrong target receipt, native reload and source retirement.
- Changed provider baseline and serialized unsaved ownership refusal.
- Original native Undo/Redo and exact export after publication refusal.
- Cancelled/retired target load and source retirement during target preparation.
- Unknown envelope/version, malformed UTF-8 and invalid selection refusal.
- A bounded selection inside an original atomic wiki link: actual native adjustment
  must refuse import and return the freshly empty target without an unusable receipt.

Two specifically affected existing cases are the original checkpoint command
freeze and typed same-storage unsaved transfer/first Save. The other accepted
native24 bodies are preserved, not rerun merely for aggregate counts.

Actual Apple execution, compilation and all cross-editor host integration remain
NOT_RUN for this new source. It is not a three-app or external-provider receipt.
