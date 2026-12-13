# Original scoped rich operations in the Notebook consumer

This source adds the missing Notebook connection to
`ManagedDocumentsAdapter.withNativeRichDocument` from anytype-swift
`74af11991e595e39188e835d03ab8c62fec77bf7`. It does not change the producer,
product dependency pins, root e16 composition, source-v1 format or shared-write
configuration.

`NotebookNativeManagedEditor.withOriginalRichDocument(in:_:)` retains one
original Store for an awaited editor scope. A second rich scope on this same
child is refused as busy until the first scope has returned through the original
Store revoke/drain. Separate child editors keep separate admission. The existing
workspace operation counter and native owner remain responsible for actual
in-flight work and caller drain.

The public `NotebookNativeRichDocument` facade exposes only the original
`readRich`, `prepareRich` (capture and retained-ID forms), `commitRich`,
`richStatus` and `retainedRichInput` methods. The original Store stays private.
Each method checks the Notebook child before admitting an original operation and
after its result. The original actor still owns its busy guard, runtime/ACL
checks, journal reservation, native capture, prepare, commit and reconciliation.
There is no replacement DTO, journal, native protocol or import parser.

## Lifetime and original outcomes

The host keeps the scope body suspended while its real rich-editor work is
active and cancels/joins that caller before ordinary editor unregistration.
A revoked child cannot enter another facade operation, even while the parent
workspace remains live. A facade retained after the body returns/throws has no
Store and refuses later calls. The original SDK revokes and drains the Store
before the Notebook rich-scope slot becomes available again.

An operation already admitted before child revocation may finish a native
effect. Original captured requests/proposals/native observations remain in the
existing protected journal before the later child-delivery fence. A thrown
cancellation or owner error is not rollback and does not permit a new mutation
identity. Reopen/recovery must use the original retained operation ID and request;
no comparison window, epoch or CAS is refreshed silently.

The caller must not close/drain its workspace from the awaited body or create
unjoined work. No automatic epoch activation, implicit commit, item/batch ACK,
sync transaction or whole-document rich import is implemented by this boundary.
Production authentication and existing document mapping must be connected by
their original owner/provider. Shared writes remain disabled in the product.

## Required acceptance

Use the original authenticated `AnyNativeApplication` / managed workspace,
actual signed reference and protected structural journal. The original hosted
consumer fixture setup in `NotebookNativeManagedAssetsHostedTests.swift`
provides the existing account/Space/application lifetime pattern; it does not
qualify rich writer capabilities or create a rich epoch.

1. Compile the actual production consumer module against the complete selected
   original producer cohort. Include `PublicAPICompile.swift` explicitly in that
   original host's compile inputs, without `@testable` or a stub module.
2. On an original runtime that advertises qualified rich mutation, open one
   consumer rich scope, obtain a real original rich window and prepare a closed
   original request. Observe its retained original input, explicitly commit the
   same operation, then read original status. Compare exact original request,
   operation ID, epoch/window and native observations in the protected journal.
   This is native operation acceptance, not a batch/global synchronization ACK.
3. Suspend the first real operation using the existing controlled lifetime
   boundary, then attempt an overlapping rich operation on that same Store.
   The original actor must refuse overlap. Opening a second consumer rich scope
   on the same editor must be busy; a separate editor must retain its own scope.
4. Retire the child while its parent remains current. New facade calls must
   refuse before entering the original operation; an already admitted native
   outcome must remain in the original journal even if delivery is refused.
   Caller drain must precede unregister; no task or Store escapes acceptance.
5. Retain the facade across normal return and across a thrown body, then verify
   all later calls refuse and a fresh rich scope can enter only after original
   revoke/drain. Cancellation/auth/owner loss must propagate through the original
   service without a replacement capture or new operation identity.
6. Wrong document/scope, absent rich services, and unqualified mutation must
   refuse before the body is called or the journal reserves an intent. Preserve
   source bytes, existing journal bytes and the live parent in each refusal.

## Current evidence boundary

This is a source candidate. Syntax parsing on the existing Linux Swift toolchain
does not type-check Apple modules. Apple production-module/public-API compilation,
the six acceptance groups above, native engine/storage/Notebook UI and application
integration are still NOT_RUN for this change.

The separate frozen Rich12 source74af/control1d820 Apple job49178616699 was
admitted to an isolated machine but refused original memory admission before
Swift resolve/build/test. Its full refusal and physical return are preserved in
Notebook evidence3a58f6646fd2d99c38b5c8eccc34f92907cb839f. It neither tested nor
qualified this new consumer source. No resource threshold or old test was changed.
