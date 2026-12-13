# Original native workspace composition for Notebook

This optional iOS consumer turns the existing composition in
`NotebookUnifiedDocuments/SCOPED-OPERATIONS.md` into source that can be built
against the original native workspace. The headless adapter remains unchanged.
The original producer is anytype-swift
`b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599`, contract 0.1.6.

## Host boundary

The caller already owns an authenticated `AnyNativeManagedWorkspace`, selected
account/Space, logical workspace mapping and reference registry. Call
`NotebookNativeManagedEditor.attach` with that owner and the existing registry.
The binding derives its actual scope inside the original cooperative operation;
it does not accept an unverified replacement scope. It returns only after
registering synchronous owner revocation. Mount its original `session` using
the existing Notebook editor view.

The supplied presentation callback must synchronously revoke or unmount the
host's actual editor presentation. All three fences run together: operation
admission, original storage publication and original editor editing authority.
Registration uses weak child references so retained sessions/storage still get
the fence without introducing a native-owner retention cycle.

Every document, queue and reference-registry await stays inside the original
workspace's `performEditorOperation`. The adapter and queue are constructed
over the same borrowed service and protected journal and do not escape.
The default original `hostManaged` queue policy is fixed here. No additional
scheduler, storage copy, journal or native binary is created.

For an ordinary navigation change, resolve the host's existing unsaved/uncertain
state decision, revoke the binding, then cancel and join the real caller tasks
outside any original operation or registered drain. Only then call
`unregisterAfterCallerDrain`. This refuses observable active operations or a
busy session, leaves a failed retirement fenced, and permits an exact retry
after the caller join. It preserves pending input and receipts; it does not
claim an uncertain mutation rolled back. Keep the binding/storage/session as
needed for the existing recovery/handoff workflow. A transient `onDisappear`
is not a completed child teardown.

The original native owner already cancels and joins its operations. The
registered consumer drain intentionally does not wait on those same operations
or request owner close; doing so would deadlock its own drain.

## Source and validation boundary

This package is separate from `NotebookUnifiedDocuments` because
`PinkhaAnyNative` brings the original iOS27/Cxx/full-runtime graph. It uses the
same `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` (or pinned `Vendor/UnifiedDocuments`)
as the existing adapter. No producer manifest, pin, native artifact, enrollment
setting or shared-write flag is changed by this addition.

The two Swift files passed Swift 6.3.3 syntax parsing on Linux; the exact
commands, input hashes and limitations are retained in
`Verification/SourceSyntax-20261213.json`. This is not module/type/native
acceptance. The existing compiler was reused read-only.

New native-host compilation and mounted acceptance are **NOT_RUN** until an
actual Apple receipt records this package with the coherent original producer
closure. The unchanged adapter's historical native21 result is evidence for
its original tested source only; it does not qualify this binding.

Required affected acceptance is: compile the native host on that actual graph;
attach to the existing authenticated owner; mount the original Notebook session;
keep a real registry await and dispatched operation active while parent
revocation fences both storage and UI; verify original cancellation/drain and
receipt recovery; unmount only the child after its caller join. No substitute
workspace, second journal or fake native authority qualifies these checks.

Rich native fields/assets stay in the original object. The existing selected
text-block capability is preserved; this binding does not enable whole-document
Markdown replacement, binary asset ingestion or schema3/shared writes.

## Authored native acceptance

`NotebookNativeManagedEditorHostedTests.testOriginalWorkspaceRevokesMountedEditorAndRetainsCommittedCreationAcrossReopen` uses the original `AnyNativeApplication`, an isolated disposable account/Space, `AnyNativeLibraryRecovery`, protected journals and the verified unified native artifact. It mounts the actual `NotebookEditorView`, retires only its first child, then pauses the original host registration after a real native creation ACK. Parent revocation must remove the mounted UI synchronously; unregister must refuse the still-admitted caller; original drain must await it. The exact pending request and ACK are retained, and reopening the same account reconciles that original creation without another create/edit. Failure preserves the disposable native fixture.

This authored method is **NOT_RUN**. It has no fallback workspace, fixture transport, or compile-time exclusion that can silently report a passing native gate. It is intended for a separately coordinated Apple hosted test phase with the exact original native/source/resource closure.

The updated manifest, host and authored fixture passed Swift 6 language syntax parsing on Linux. `Verification/HostedFixtureSyntax-20261213.json` records the exact current hashes and commands; native compilation/execution remain NOT_RUN.
