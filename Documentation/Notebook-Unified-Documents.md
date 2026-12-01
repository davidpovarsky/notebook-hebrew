# Notebook editor over Unified Documents

This optional Swift package connects Notebook's **original** native editor to the original
`ManagedDocumentsAdapter` in `Modules/UnifiedDocumentsSDK`. It is a consumer boundary,
not a document store, native runtime, alternate file format or synchronization engine.

Package/product/module: `NotebookUnifiedDocuments`.
Public storage adapter: `NotebookUnifiedEditorStorage`.
Editor/view/session: the existing `NotebookKit` product.
Platforms: macOS 27 and iOS 27, matching the current original NotebookKit platform requirement.
The shared document SDK alone has lower platform requirements; this package does not lower
the existing editor's requirement.

## Source ownership and dependency

Build with an explicit verified checkout of the original shared repository:

```sh
export NOTEBOOK_UNIFIED_DOCUMENTS_ROOT=/absolute/path/to/verified/anytype-swift
swift test --package-path Packages/NotebookUnifiedDocuments \
  --scratch-path /absolute/path/to/owned/scratch \
  --jobs 2 --force-resolved-versions --filter NotebookUnifiedEditorStorageTests
```

The manifest requires `Modules/UnifiedDocumentsSDK/Package.swift` at that path. Its
original sibling dependencies remain in the same checkout. There is no downloaded
substitute module, copied SDK implementation or engine build in this package.

Original provider compiled in the consumer run: `7a678a10ca6afa3b384d804ad9ab2c9a5cff7c7d` (0.1.1).
Recommended integration provider: `c526fd1154cda126d0022ce0da8706716d43b16e` (0.1.2).
Its native queue already retains the exact original request before dispatch and exposes
public reconciliation. The consumer uses that existing path; no new native API, body
journal or request serializer is required. Production uses public original APIs only.
Contract0.1.1 exposes actual public snapshot/projection/capability/result constructors.
The main external fixtures use normal `import UnifiedDocumentsSDK`. Only
`QueuedSDKFixture.swift` uses `@testable` for the original queued-entry value, whose
fixture initializer is still internal. No mirror SDK values are defined.

Owner source and verification receipts on Mac:
`/Users/m1/builds/pro02-unified-documents-sdk-20261201/source-public-api-receipt.json`
and `sdk-public-api-011-tests-result.json`. The consumer verified all 482 pinned
provider files before compiling; it does not mutate the provider source or cache.
For future builds, stage the original pinned commit in a build-owned immutable directory.
Do not consume a source directory while its owner is updating it.

## Mounting the existing editor

The host keeps its current native service, account/Space scope and logical-ID registry.
It passes the already-open service to `ManagedDocumentsAdapter`; this package never
opens or closes a native session. The following function uses the public original
types and accepts the host's existing reference lookup/registration functions:

```swift
import Foundation
import NotebookKit
import NotebookUnifiedDocuments
import UnifiedDocumentsSDK

@MainActor
func makeSharedEditor(
    store: ManagedDocumentsAdapter,
    queue: ManagedDocumentsOfflineQueue,
    logicalID: UUID,
    blockID: String,
    resolve: @escaping NotebookUnifiedEditorStorage.ReferenceResolver,
    register: @escaping NotebookUnifiedEditorStorage.ReferenceRegistration
) async throws -> (NotebookUnifiedEditorStorage, NotebookEditorSession) {
    let storage = NotebookUnifiedEditorStorage(
        store: store,
        queue: queue,
        queueDrainPolicy: .drainOwnedQueue,
        resolveReference: resolve,
        registerReference: register,
        selection: .block(blockID)
    )
    let session = NotebookEditorSession(
        storage: storage,
        configuration: .init(toolbarCommands: [.bold, .italic, .checklist, .table])
    )
    try await session.open(
        documentID: NotebookUnifiedEditorStorage.documentID(for: logicalID)
    )
    return (storage, session)
}
```

Place `NotebookEditorView(session: session)` in the Otzaria, Pinkha or other host's window,
pane or screen. Keep the session alive as its view moves. Each simultaneously mounted
native editor has its own session and storage adapter. The renderer, TextKit editing,
format commands, undo, links, appearance and text direction remain Notebook's originals.

The reference resolver takes the stable logical UUID and returns the host's registered
`UnifiedDocumentReference`. The adapter verifies the supplied scope and logical UUID;
the original provider then revalidates the signed native root when reading.
Use `documentID(for:)` to obtain the canonical lowercase UUID string required by the
editor. A native object ID, file URL, SQLite row number or list position is never a
replacement logical document identity.

## Original queue and scheduler ownership

The adapter requires the already-open original `ManagedDocumentsOfflineQueue`, attached
to the host's existing protected `AnyStructuralIntentJournal`. It creates no queue or
journal of its own. The shared queue also protects against a competing structural edit.

`queueDrainPolicy` defaults to `.hostManaged`: the host's existing scheduler owns
draining; the editor enqueues one exact intention and observes its authoritative outcome
on a later explicit save/retry. `.drainOwnedQueue` explicitly permits this consumer to
call the original queue's whole-queue drain once on demand. That drain can process other
captured documents in the same queue. Use this choice only when the host owns that queue
and its drain policy. Neither mode starts a polling/synchronization loop.

Editable admission requires the provider's real text, opaque preservation, durable queue
and uncertain-write-reconciliation capabilities. A legacy engine without authored text
reconciliation is viewable read-only. A retained attempted legacy PATCH is not settled
from matching text or a fabricated typed receipt.

## Projection and capability rules

| Host selection | Display | Editable content |
| --- | --- | --- |
| `.singleTextBlock` | One existing supported block when it is the only block | That block's exact source |
| `.block(nativeBlockID)` | The selected supported block, including in a larger native document | That block's exact source |
| `.readOnlyDocument` | Original full native Markdown read projection | None |
| Unsupported, unknown-only or unselected multi-block document | Original full native Markdown read projection | None |

The supported-block decision comes from `UnifiedDocumentSnapshot.editableTextBlocks`.
Children of unsupported native blocks remain opaque. The adapter never selects a block
by list position, turns an unknown block into a paragraph or submits a full-document
Markdown replacement.

Editable projections use the original `editorProjection(in:blockID:)`. The resulting
`opaqueState` goes through the editor byte-for-byte; this consumer does not decode it.
Saving calls the original `prepareTextEdit(from:source:operationID:)`, so the original
owner restores the captured snapshot, generation, scope and CAS token. All unknown
metadata, styles, attachment records, Hanlin fields and other blocks remain with that owner.

The editor advertises only `.editSource` for this adapter. Title and body are not split
into two writes that could leave a partial result. Native title/metadata/lifecycle actions
remain available through the original shared SDK under their own typed transactions.
A host can expose those as separate explicit actions and reload the editor afterward.

The host supplies its established source syntax. `.asciidoc` preserves the exact
source of an existing native paragraph, with Notebook's original source editor; it is
not an AsciiDoc-to-native-block conversion. Creation rejects a different requested syntax
and rejects nonempty opaque creation context rather than discarding unsupported data.

The optional asset-base resolver returns an already authorized local materialization.
This adapter does not grant `.importAttachments`, write files behind native asset CAS,
or convert PDF/image/file content into text. Use the original shared asset operations
and refresh the projection. Existing assets and unsupported rich blocks remain native.

## Creation identity and host registration

Keep one `NotebookEditorCreateRequest` for the entire creation attempt, including recovery:

```swift
let request = NotebookEditorCreateRequest(title: "מסמך חדש", source: "תוכן התחלתי")
try await session.create(request)
// For a retry, reuse request itself, including request.operationID.
```

The native `UnifiedDocumentCreationIntent.logicalID` is exactly `request.operationID`.
For an unsaved original editor draft, set its reserved document ID to
`NotebookUnifiedEditorStorage.documentID(for: operationID)`. The additive
`NotebookEditorCreateRequest.reservedDocumentID` must be nil for legacy callers or exactly
that canonical lowercase UUID. A different reservation is refused before native dispatch;
this adapter never creates another logical identity and waits for the editor to reject it.
The immutable retry check includes the reservation. Hosts with independent reserved-ID and
operation-ID semantics need their original provider to support that distinction.
The original native managed creation v2 journal owns duplicate prevention and recovery.

After the original provider returns a `.historicalCreation` receipt bound to that UUID,
the adapter validates its actual native reference and current snapshot, then calls the
host's `registerReference` function. That function updates the host's **existing**
registry; this package creates no sidecar registry. If registration fails after native
commit, the same request remains pending. A typed permission/unsupported error from that
post-write callback is wrapped as unresolved creation, preserving the original native ACK.
Revoked creation capability on a later retry likewise cannot retract an earlier possible
commit or release its original operation. A different creation or document replacement
is refused until that original request is recovered.

Replaying a historical creation can return later content edited by another application.
The adapter opens that original identity and current content; it does not overwrite it
with the initial seed. A newly created single block is selected by its returned native
ID, independent of a previously selected document's block ID. An explicit
`.readOnlyDocument` policy remains read-only after creation.

## Save, receipt and recovery behavior

A save retains the exact original operation UUID, projection and CAS baseline. The
adapter dispatches one original `UnifiedTextEdit`. It changes no native JSON itself.

The editor adopts a new baseline only when all of the following hold:

- The authored acknowledgement belongs to the original operation and complete native
  document reference.
- It supplies a nonempty native mutation identifier and original receipt bytes.
- A current snapshot belongs to that same reference and has a changed, nonempty native
  version.
- The selected projection has exactly the requested UTF-8 source and unchanged title.
- The original provider marks the receipt as `.historicalMutation` or
  `.nativeReadbackVerified`. Readback-verified receipts must name the same current
  editor version.

`lastAcknowledgement` retains the provider's actual strength. No local receipt is
promoted to remote-peer convergence. A `.nativeAccepted` result with unverified current
state, absent snapshot, malformed receipt, changed identity, normalized readback or unsupported
projection remains unresolved. A historical receipt followed by an actual newer source/title
is reported separately as `.committedButAdvanced(operationID:currentRevision:)`; it is never
called a no-write conflict.

A definitive native CAS refusal on the **first** dispatch maps to
`NotebookEditorStorageError.conflict`; no write committed and the local draft remains.
A generic failure after dispatch preserves the operation. Replacement, cancellation
of its remote effect, or minting another operation is not inferred from a timeout.

Recovery uses the original queue and its exact retained request. An attempted entry is
reconciled without replay; a captured, never-attempted entry may resume its first dispatch
under the original owner's rules. A terminal `nativeAccepted` entry is reconciled through
the original `reconcileNativeMutation(in:operationID:originalNativeRequest:)`, using its
stored request bytes unchanged. The original owner validates/encodes those bytes; this is
not a claim that the transport preserves original JSON wire spelling.

### A committed save followed by another writer

`lastAcknowledgement` retains the authored proof and `latestObservedSnapshot` retains the
separately read current native state. The original operation stays pending while the host
presents the difference and the user's reconciliation choice. The host then calls:

```swift
try storage.resolveCommittedSave(in: session, draftPolicy: .keepLocalDraft)
// Or an explicit user decision to discard the local draft:
// try storage.resolveCommittedSave(in: session, draftPolicy: .adoptCurrent)
```

The helper validates the original operation/reference and synchronously resolves both
the adapter and the original editor on the main actor. It rolls the adapter back if the
session rejects scope, operation or lifecycle. There is no await/write in this action,
and the distinct `committedSaveResolved` event observes coherent resolved state.

Keeping the draft is the default: source, title and selection stay local, and the real
current projection becomes their baseline. A different draft remains dirty. Only a
later explicit save creates a new operation against that current native CAS.
Adopting current explicitly discards the draft. Neither action retries the committed
operation, automatically rebases text or mistakes a historical change ID for current CAS.
If the selected block itself disappeared/is now unsupported, automatic resolution remains
refused; the host preserves the retained draft and lets the user choose a different view.

### Reopening after app/session loss

Before editable admission, load inspects the injected original queue. A document with a
captured or attempted intention remains visible read-only, and `retainedNativeEdits`
exposes the original journal's operation, source, block, captured version and raw responses.
No new body journal is created.

Use `recoverQueuedEdit(operationID:)` for that original identity. It calls the original
queue/owner directly, never `prepareTextEdit` on a freshly loaded projection under an old
UUID. `lastRecoveredNativeEdit` preserves the original retained draft, and
`latestObservedSnapshot`/the returned native acknowledgement expose actual current proof.
The host explicitly reloads the document after recovery and presents the retained draft
when it differs from current content. It must not silently restore that draft into native
storage. Terminal conflicts remain native journal evidence for an explicit host decision.
A cancelled-before-attempt UUID is terminal; it is never re-enqueued as a new intention.

The initial provider's `create` validation raises `invalidInput` before dispatch.
Only that first-attempt typed input refusal clears a pending create. Identity/readback/
registration failures after native creation remain pending.

## Events, rich content and existing Notebook storage

Use the existing `NotebookEditorSession.onEvent` callbacks for edited, saved, cancelled,
selection, document and embedded-content events. A host can examine `currentSnapshot`
for its native block selector or original rich supplementary views, and
`lastAcknowledgement` for truthful save status.

Interactive Hanlin content uses the original optional bridge/picker integration owned
by the PRO-01 integration lane and the existing `NotebookEditorEmbeddedContentHost`.
Pass the exact document, projection and instance identities. No MiniApps runtime is
implemented here.

The legacy Notebook `NoteDocument`, its Diff3 merge behavior, history and autosave
remain on their original path. This optional package does not migrate files, replace
legacy storage semantics or pretend a local file save is native shared CAS.
PRO-03 controls opt-in mounting, three-application acceptance and rollout.

## Focused acceptance

The consumer fixtures construct the original SDK's public value types and inject
transport/receipt failures through an internal closure seam. They are not native
persistence or ACL evidence. Cases cover exact opaque state, field-specific forwarding,
unknown-only/read-only views, lost-ACK recovery without redispatch, definitive conflict,
bad receipt rejection, creation identity/registration recovery, scope mismatch, exact
AsciiDoc source, atomic committed/current resolution with a subsequent new CAS/operation,
and cold-start recovery of the exact original queue identity. Thirteen focused consumer
cases passed on the Scaleway Mac against original provider 0.1.1, exit 0. The source-bound
validation receipt records the full commands, toolchain, source manifests and raw evidence.

Native SDK tests, signed native receipt tests, the accepted 10,000-note writer/readback,
and original editor tests belong to their existing owners and are reused where unchanged.
This package does not rerun those tests or build a second native engine.
A final validation record must separate package compilation/consumer fixtures from the
mounted original host and physical iPad/background acceptance.


## Exact qualification and provider follow-up

Consumer source `2e0fb24a9487139c5832a2b2d9a920d0bfdb2067`, combined Notebook source
`e1377cc254eec70c45231b28285c4273b6268164`, and original provider
`7a678a10ca6afa3b384d804ad9ab2c9a5cff7c7d` passed all 13 consumer cases on 2026-12-01.
The full resolve/build/test run took 183.7339 seconds; the selected test execution took
1.839 seconds. The original resolved dependency revisions were verified unchanged before
testing and are retained in this package's `Package.resolved`.

The provider owner staged `c526fd1154cda126d0022ce0da8706716d43b16e` (0.1.2) at
16:15:27 UTC, after the consumer completed at 16:13:45.812985 UTC. Post-run verification
caught the changed provider files; the receipt preserves this chronology, the original
pre-build manifest and the new 483-file provider manifest. Adapter and Notebook source
files remained exact. The consumer's 13-test result is not relabelled as a 0.1.2 run.

The consumed production delta adds exact bound native mutation/history routes and changes
the contract version constant. No consumer public API shape, manifest or dependency graph
changed. The provider's own incremental compile and two route-admission tests plus one
external-public-API test passed at 16:16:50 UTC. Reuse that targeted qualification alongside
the consumer's 13 checks; no duplicate engine build or consumer rerun was performed.

Raw evidence and a closed archive are retained with matching SHA-256 on Mac and Google.
The encrypted remote copy was not attempted while the shared Drive client's quota was
failing. No local source or evidence was deleted. See the companion validation JSON for
exact paths and hashes. The native app's UIKit build is qualified separately; this optional
shared-provider package still requires mounting with the original host/runtime under PRO-03.

## Reserved creation follow-up: exact source and result

Consumer component `9ef8ecf55c7296f18d94526de4dc331cc6baa91f`, combined source
`6a900a5a18a868c7bcea7e81aef930c9bf0617b5`, and an owned immutable snapshot of original
provider `c526fd1154cda126d0022ce0da8706716d43b16e` passed the one additional reserved-ID
case. SwiftPM used two jobs and the accepted lockfile; compile/test took 163.1016 seconds
and test execution 1.276 seconds. Before and after, 413 combined Notebook files and 483
original provider files matched their source manifests.

The case drives the actual original editor session through unsaved first Save and tests
the original public provider types with injected transport/registry failures. It proves
predispatch refusal for unsupported reservations, immutable retry identity, and preservation
of an uncertain native create after capability loss or a typed post-ACK registration error.
It does not prove a production host's ledger, ACL or cross-app convergence.

There are now 14 distinct consumer cases across their recorded sources. The prior 13 remain
at provider 7a678a1/0.1.1; only the new case ran at c526fd1/0.1.2. The companion JSON records
the exact command, raw hashes and source checks. Its evidence archive also preserves the
separate original-editor title failure and targeted correction; no full baseline rerun or
native engine rebuild occurred.

For selected text before any persisted document, use the original
[unsaved draft lifecycle](Notebook-Editor-Draft-Lifecycle-20261201.md). Hosts still provide
their original journal, logical-ID registry and durable recovery persistence. The current
Unified provider edits one supported selected text block and renders unsupported projections
read-only; independent reserved IDs are explicitly refused before creation.
