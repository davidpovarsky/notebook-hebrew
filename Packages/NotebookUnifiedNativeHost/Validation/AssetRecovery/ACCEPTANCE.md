# Original managed attachment status recovery

Status: **SOURCE CANDIDATE — APPLE TYPECHECK AND NATIVE NOT_RUN**.

This successor requires original anytype producer
`3f00685fb75d7b2bee07c2792637ac5c33a227ce` (parent
`c821f0c60a640cb2f6e8771919edcc700461caa9`). It is a separate Notebook
candidate on `b8709ea7bebe41ebd852884a32bbc7c19ae526fc`.

The default original e16 checkout has **not** been repinned. This source must
not be integrated into an e16-only build: that producer has no public
`reconcileAssetAttachment` API. Coordinated adoption needs the verified
original 3f source and its coherent dependencies, selected through the existing
`NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` override or the normal app producer pin.
A syntax parse is not that adoption or an Apple compilation.

## Consumer contract

`NotebookNativeManagedEditor.reconcileImportedAsset` passes the original
snapshot, operation UUID, file URL, exact selected bytes/name, MIME and consent
to the original `ManagedDocumentsAdapter.reconcileAssetAttachment`.
The original protected journal, native request, signed identity, native run
and owner generation remain authoritative.

The wrapper uses the existing workspace operation and child admission:
a missing original operation returns nil without invoking caller retention.
It never calls `attachAsset`, creates another operation UUID, reserves a new
intention, refreshes the original snapshot or silently falls back to a write.

For a returned original verified receipt, caller retention is awaited inside
the original operation before the final child fence. The caller must store that
same receipt under the same operation in its existing importer journal. A
retention error or later cancellation/child retirement can coexist with a
committed native attachment. Status is not an item/batch ACK, a new document
write, peer convergence or permission to publish partial import output.
The callback must not close/drain the owner or launch escaping work.

The original upload wrapper and previous PNG/PDF fixture remain byte-exact.
Schema 2 and sharedWrites=false remain unchanged. This addition supplies
explicit recovery composition; it does not add a product import scheduler,
registry, store, runtime or replacement journal.

## Separate native scenario

Exact new selector:

`NotebookUnifiedNativeHostTests/NotebookNativeAssetRecoveryHostedTests/testAbsentStatusAndFailedRetentionRecoverWithoutFreshAttachment`

The fixture uses the original disposable application, account/backup/Space,
owner, source-v1 document creation and protected fixture files. It then:

1. Calls status for a new operation and requires nil, no callback, no asset and
   unchanged document bytes/version.
2. Performs one real original upload with the same tuple. Its caller retention
   deliberately throws before storing a receipt. This is a **consumer retention
   failure after verified upload**, not an injected lost HTTP reply.
3. Advances actual document text through the original public SDK, requiring a
   newer native version.
4. Recovers using the original pre-upload snapshot and all original inputs.
   The callback retains the original Codable receipt, then retires the child.
   Final method delivery must fail with ownerRevoked while the parent stays live.
5. Requires an already-retired child to refuse recovery before a callback.
6. Attaches a new child to the same original owner/run. Repeated status must
   return the same receipt; listing must contain exactly one attachment.
   Exported bytes, original source/asset receipt files and the later document's
   version/Markdown must remain unchanged.

The callback files are test evidence only, not PRO-02's item/batch journal.
The original native journal supplies real attachment recovery. No service stub,
transport mock, hidden SPI, relaxed CAS or alternate native runtime is used.

## Evidence boundaries and next entry

`Verification/AssetRecovery3f/ORIGINAL-SOURCES.json` records exact producer,
consumer and preserved fixture inputs. The helper bodies reused from the old
fixture stay original; its old receipt remains bound to its old source.

`Verification/AssetRecovery3f/PARSE.json` records Swift 6.4.3 syntax parsing
for the new wrapper and native fixture only. It establishes no module typecheck,
link, native storage/HTTP result or hosted XCTest acceptance.

The new native selector needs a separate host-generation binding and an actual
original installed application graph/native-artifact check, original entitlements
and resource finalization, built-host admission, fresh resource admission, raw
XCTest/xcresult and physical closure. It does not reuse frozen98d or the earlier
managed-assets Host02 acceptance identity. Producer Host12/SDK7 component results
and public API compilation, when available, remain narrower than this Notebook
native scenario.


## Original host-generation binding

The existing prepare-host.py now accepts the explicit asset-recovery fixture.
That fixture alone selects the fixed original producer
3f00685fb75d7b2bee07c2792637ac5c33a227ce and its one selector. The three earlier
fixture bindings retain their original e16 revision and selectors; their prior
generated hosts and frozen98d evidence are unchanged. This Notebook successor
contains the 3f recovery API caller and must be used with its coherent 3f graph,
not compiled against e16.

Run the original generator with Python 3.11 or newer, an exact clean Notebook
checkout, an exact original 3f checkout and TorahInspectorKit at
fc4b0aca347e6ad9f9172231b3f06d0fba184fea:

    python3 -B Packages/NotebookUnifiedNativeHost/Validation/prepare-host.py \
      --notebook-root /absolute/Notebook \
      --notebook-revision EXACT_NOTEBOOK_COMMIT \
      --unified-root /absolute/OriginalUnified3f \
      --torah-root /absolute/OriginalTorahInspectorKit \
      --fixture asset-recovery \
      --output /absolute/new-asset-recovery-host

The output directory must not exist. This generates only the original host,
original entitlements and Info.plist, the exact fixture, original Notebook
resource-finalization support and PBX/scheme bindings. It writes SOURCE_ONLY_NOT_BUILT.
Its paths are explicit; regenerate it on the Apple host using verified original
source roots. Do not rewrite a generated descriptor or claim an e16/73ff installed
marker qualifies 3f. Coherent producer/application/native-artifact checks,
fresh resource admission, real typecheck/build, signatures/resources, native
execution and physical closure remain required. Source preparation itself
does not allocate a native runtime, authenticate an account or publish assets.
