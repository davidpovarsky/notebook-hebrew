# Original native workspace composition for Notebook

This optional iOS consumer attaches the original Notebook editor to an existing
`AnyNativeManagedWorkspace`. It keeps the original service, protected journal,
document identity, SDK and native runtime. The headless adapter remains a
separate package.

The recovered API baseline is anytype-swift
`b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`, Unified Documents contract 0.1.6.
The current candidate source graph is
`e16c4ddffa7b6e594e50a2296b36556398c902c3`; exact joins and differences are in
[SOURCE-COHORT-20261213.md](SOURCE-COHORT-20261213.md). Inspection of that
candidate is not Apple compilation or native acceptance.

## Original owner and presentation

The caller already owns an authenticated native workspace, selected account and
Space, logical workspace mapping and reference registry. Call
`NotebookNativeManagedEditor.attach` with that owner and the existing registry.
The binding derives its actual scope inside the original cooperative operation
and registers synchronous revocation before it returns. Mount its original
`session` using the existing Notebook editor view.

The supplied presentation callback synchronously revokes or unmounts the host's
actual editor presentation. Operation admission, original storage publication
and original editor editing authority are fenced together. Registration retains
weak child references, so a session or storage kept for recovery still receives
the fence without a native-owner retention cycle.

Every document, queue and reference-registry await remains inside the original
workspace's `performEditorOperation`. Adapter and queue values are constructed
over the same borrowed service and journal, remain inside the awaited callback
and do not escape. The original `hostManaged` queue policy remains selected.

For ordinary navigation, resolve the existing dirty or uncertain state decision,
revoke the binding, then cancel and join actual caller tasks outside any original
operation or registered drain. Call `unregisterAfterCallerDrain` afterward.
It refuses observable active calls or a busy session and permits an exact retry
after the join. Pending input, draft and receipts remain available to the
existing recovery or handoff workflow. A transient `onDisappear` is not a
completed child teardown.

The native owner cancels and joins its own operations. The registered consumer
drain does not wait on those same operations or request owner close: either
would create a dependency on its own completion.

## Existing caller journal and source-v1 import

`prepareSourceImport` prepares the original immutable operation with the real
provider/workspace/source namespace/source ID, caller operation ID, payload
hashes and actual native binding. The caller must retain the supplied exact
serialized bytes in its existing durable importer journal before its callback
returns.

`commitSourceImport` first reads those retained bytes back through the caller's
journal callback and compares them with the original operation. The callback
must read durable storage, not merely re-serialize the argument. After that
await, the consumer re-enters original admission before dispatch. Retiring the
child during readback therefore prevents a later dispatch even if the native
parent remains alive. It forwards the original `retainOutcome` hook, which must
durably record the verified outcome before the producer's final lifetime check.

`recoverSourceImport` restores the exact journal bytes and uses the original
read-only recovery endpoint. An absent operation remains unresolved; recovery
does not refresh its original engine/CAS or allocate another ID.
`resolveSourceImport` resolves the original identity without creating an
item, asset or batch acknowledgement.

Source-v1 supports the producer's bounded title and one plain paragraph. These
methods do not provide atomic rich-document import. The original importer
ledger, durable callbacks, all-item/all-asset completion and PRO-02 batch ACK
composition still require integration and acceptance. A signed local outcome is
not a remote/global acknowledgement. Notebook schema2 and sharedWrites=false
remain unchanged.

## Ordinary managed asset import

`attachImportedAsset` uploads one image, PDF or other supported attachment
through the original `ManagedDocumentsAdapter.attachAsset`. Pass the selected
original snapshot/CAS, the existing import operation UUID, the retained source
file and the actual consent value. The original uploader owns protected journal
reservation, reconciliation and native content verification.

The host's `retainOutcome` callback receives the original verified
`AnyManagedAssetReference`. It must durably retain that exact receipt under the
same import operation before returning. The callback runs inside the original
workspace operation, before the Notebook child's final admission check. It must
finish its awaited work without closing or draining that owner.

These boundaries have different meanings:

| Observation | Meaning for the caller |
|---|---|
| `retainOutcome` receives a verified receipt | The original uploader returned its verified outcome; durable retention still depends on the callback succeeding. |
| The callback succeeds, then the child is revoked | The retained outcome survives, but method delivery is refused by the final child fence. |
| The method returns successfully | Original upload, awaited retention and final child admission all succeeded. This is one asset outcome. |
| The method throws or no callback was received | A native write may already have occurred. Preserve the operation, captured snapshot and source file for the original recovery flow. |

A failure does not authorize a fresh mutation ID or prove that a repeated upload
is safe. This consumer does not expose a new asset status/recovery endpoint or
replace the producer's captured CAS. The host still composes all document and
asset outcomes through its existing durable importer ledger before publishing
an item or batch acknowledgement. Ordinary attachment import does not provide
atomic rich-document import or enable structural/shared writes.

## Rich snapshot, images and attachments

`readExportSnapshot` returns the original native snapshot to the host's existing
exporter: object, rich/opaque blocks, Markdown projection and typed native
response bytes. The native object remains authoritative.

`readExportAssetPage` preserves the original bounded cursor protocol.
`readExportAsset` uses original signed document identity, scope and downloaded
content/digest checks. The same path can feed an image/PDF/file preview or the
existing exporter. A page or independently read snapshot is not a complete,
atomic whole-document export. The host stages its existing export and publishes
it only after all required original data has been read successfully.

`withOriginalStructuralAssets` enters the original structural store over the
same borrowed service and journal. Its original mode, capability, activation,
authorization, retained-input and prepare/status/commit checks remain in force.
No store, facade or detached task may escape the awaited callback. Append and
reference operations retain separate outcomes; they are not a new cross-dataset
transaction. This helper does not issue selected-writer authority.

## Read-only structural export

`readExportStructuralAssetCapabilities` and
`readExportStructuralAssetReferences` use the original read-only structural
service. They do not open a writer Store or require append/reference mutation
activation. The host supplies the selected original epoch. The returned original
window retains rich blocks, unsupported rows and their opaque values.

`readExportStructuralAssetContent` verifies a retained witness against the
binding's exact account, Space and object before using the original bounded
content reader. A witness from another scope grants no content access.

`stageStructuralExport` stages that window and each referenced image/PDF/file
through the host's existing exporter callbacks. Reads and writes are sequential;
each callback belongs to an original owner operation and re-enters the child's
admission. The final original reference read must satisfy the producer's
`requireSameWindow` comparison. A changed document, failed write, cancellation
or revocation prevents a successful return. Partial output remains in the
caller's staging destination; publication belongs to its existing export flow
after success. The callbacks must preserve opaque rows and report write errors.
No new transfer representation, writer permission or atomic transaction is
introduced. Callback return alone is not proof of durable storage or a sync ACK.

This addition has source/API inspection and syntax validation only. Apple type
checking and actual structural export acceptance remain open. It does not change
the frozen 98d52e3c hosted candidate or relabel its pending Native result.

## Installation and source boundaries

Use the same verified `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` as the headless adapter,
or its original `Vendor/UnifiedDocuments` fallback. `PinkhaAnyNative` brings the
original iOS27/Cxx/full-runtime graph. Its physical `Dependencies/Hanlin` and the
Notebook Hanlin SDK root must refer to the same qualified original SDK closure.
Current producer manifests support the original
`TORAH_INSPECTOR_KIT_ROOT` override, consistently with their fc4 fallback pin.

No producer source, native artifact, enrollment flag, synchronization library,
importer ledger or product pin is changed by this package. The current graph
still requires actual dependency resolution, qualified native artifact,
original resources and hosted entitlements before execution.

## Authored native acceptance

The original hosted method is:

`NotebookUnifiedNativeHostTests/NotebookNativeManagedEditorHostedTests/testOriginalWorkspaceRevokesMountedEditorAndRetainsCommittedCreationAcrossReopen`

It uses `AnyNativeApplication`, an isolated disposable account/Space,
`AnyNativeLibraryRecovery`, protected journals and the original unified native
artifact. It mounts the actual `NotebookEditorView`, reads the full snapshot and
attaches then exports valid PNG/PDF bytes through the original SDK. It retires
only the first child and verifies that a retired child cannot export through its
still-live native parent.

A second mounted editor pauses the real host registry after native creation
ACK. Parent revocation must remove its UI synchronously; unregister must refuse
the admitted caller; original drain must await it. Exact pending request and
ACK remain retained. Reopening the same account reconciles that original
creation without another mutation. A failure preserves the disposable fixture
and private recovery descriptor.

The hosted method and source-v1 execution are **NOT_RUN**. No fallback transport,
fake workspace, silent skip or compile-time exclusion can qualify this gate.
Apple compilation and actual mounted execution require the coordinated native
phase. Historical native21/native31/serialized UIKit3 results retain their
original sources and scopes; they do not qualify this new binding.

Syntax receipts are retained under `Verification/` with their exact input
hashes, commands and toolchain versions. The initial receipts use Linux Swift
6.3.3; later consumer additions record Swift 6.4.3. Syntax parsing does not
resolve imports, type-check modules, link native artifacts or establish a
passing XCTest method.

The separate `--fixture managed-assets` successor exercises
`attachImportedAsset` and the three ordinary export methods using original PNG
and PDF bytes. Its PDF callback durably retains the original receipt and then
revokes the child. The method must refuse delivery with `ownerRevoked`; a new
child reads the same attachment without another upload. The callback's private
fixture journal does not qualify the production importer or batch ledger.
[The managed asset acceptance scenario](Validation/ManagedAssets/ACCEPTANCE.md)
and [the separate host02 receipt](Verification/ManagedAssetsHost02/README.md)
record the exact candidate and preparation scope. Apple typecheck and this
XCTest remain **NOT_RUN**; the earlier managed-editor fixture and source39 host
receipts retain their original inputs.

## Source identity inspection

`inspectSourceImport(in:)` delegates to the original source-v1 `inspectManagedSource`
endpoint inside this child's native operation. It joins the returned signed
logical identity to the selected `UnifiedDocumentReference`; account, network,
Space, object and workspace checks remain in the original producer. Inspection
can remain available when an original editor has removed the importer's paragraph.
It does not recover write authority, permit overwrite, create a source mapping or
return an operation/batch acknowledgement. Callers must preserve the original
`currentState` and optional current reference.

A separate native candidate,
`NotebookNativeSourceInspectionHostedTests/testOriginalSourceInspectionRetainsCommittedIdentityAfterChildRevocation`,
creates its own original account/Space and source-v1 input. The callback retains
the verified commit fields and retires only the Notebook child before delivery.
A new child on the same live native owner resolves and inspects the committed
identity without another commit. It also checks a wrong logical ID, retired-child
admission, exact retained input bytes and the unchanged callback record. The
callback journal is private **test evidence**, not acceptance of PRO-02's batch
journal or production crash durability. This test does not remove a structural
paragraph or qualify structural mutation.

To prepare a separate project for this candidate, the existing
`Validation/prepare-host.py` accepts `--fixture source-inspection` together with
its required verified source-root/revision arguments and a new output directory.
Its default `--fixture managed-editor` retains the earlier selector. Both choices
use the same original native host files, resource finalization, Cxx linkage and
entitlements. Neither choice opens a producer SPI or changes capability flags.

The earlier managed-editor fixture at `98d52e3c95e81324c96666a7741aaaa5119a4a93`
is byte-for-byte unchanged. The new inspection candidate currently has Swift
syntax validation only; Apple typecheck and XCTest are **NOT_RUN**.
The distinct structural-export native gate and exact missing original fixture
conditions are recorded in `Validation/StructuralExport/ACCEPTANCE.md`.
