# NotebookUnifiedDocuments

Embed Notebook's original native editor over the shared document authority used by Pinkha
and Otzaria. The package supplies `NotebookUnifiedEditorStorage`; it reuses
`NotebookKit.NotebookEditorSession` and `NotebookEditorView`, the original
`UnifiedDocumentsSDK.ManagedDocumentsAdapter`, and the host's original durable queue.

## Pinned original source

The application defaults to its original `Vendor/UnifiedDocuments` Git submodule
at `01d017f4f27d1444b94668748ac264ab52953311`, which adds the shared board
modules to the `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` it had before. Explicit verified
`NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` checkouts continue to take precedence.
The default does not activate shared writes or replace the original operation
lifetime/enrollment contract. Native proof remains source-bound.

## Scoped managed-workspace recovery — 2026-12-09

For a borrowed original AnyNativeManagedWorkspace, use the new public scoped
initializer and NotebookUnifiedOperationProvider. Each SDK and async registry
operation must finish within the original owner's operation slot. Read
[SCOPED-OPERATIONS.md](SCOPED-OPERATIONS.md) for exact b849 source/API composition,
cancellation/revocation behavior, dependency ownership and NOT_RUN gates.
No production route or native acceptance is introduced by this source recovery.

## Exact sources and platform requirements

| Component | Source |
| --- | --- |
| Consumer implementation qualified by 13 tests | `2e0fb24a9487139c5832a2b2d9a920d0bfdb2067` in notebook-hebrew |
| NotebookKit/NotesSyncKit used in that native compilation | `e1377cc254eec70c45231b28285c4273b6268164` in notebook-hebrew |
| Original provider compiled in that run | `7a678a10ca6afa3b384d804ad9ab2c9a5cff7c7d`, contract 0.1.1, in anytype-swift |
| Reserved creation follow-up, one additional case | `9ef8ecf55c7296f18d94526de4dc331cc6baa91f` in notebook-hebrew |
| Combined source used by that follow-up | `6a900a5a18a868c7bcea7e81aef930c9bf0617b5` with owned immutable original provider c526fd1/0.1.2 |
| Historical provider recommendation for that cohort | `c526fd1154cda126d0022ce0da8706716d43b16e`, contract 0.1.2, in anytype-swift |

Swift tools 6.0; macOS 27 and iOS 27, matching the original NotebookKit floor. The shared
provider's lower platform floor does not lower the editor's requirement.

The 0.1.2 update admits exact bound native mutation/history routes. Its owner qualified
the changed route guards and public constructor surface separately. The consumer's
13-test result remains attributed to 0.1.1. No public API shape or dependency graph
changed; the consumer checks were reused, not rerun or relabelled.

## Configure the original dependency

Check out the exact original provider commit in a source directory owned by the build.
Do not share a mutable source directory with an active producer.

```sh
export NOTEBOOK_UNIFIED_DOCUMENTS_ROOT=/absolute/path/to/verified/anytype-swift
xcrun swift test --package-path Packages/NotebookUnifiedDocuments \
  --scratch-path /absolute/path/to/owned/scratch \
  --jobs 2 --force-resolved-versions --filter NotebookUnifiedEditorStorageTests
```

The path must contain `Modules/UnifiedDocumentsSDK/Package.swift` and its original sibling
modules. Add this local package's `NotebookUnifiedDocuments` product to the host.
Its checked-in `Package.resolved` is the exact dependency graph from the qualified run.
For Xcode integration, supply the same environment variable when resolving the package.
This consumer does not download a substitute engine, copy SDK source, or open another
native runtime.

## Mount and identify a document

The raw adapter/queue example below is for directly host-owned lifetimes only.
Do not retain facades returned from a scoped managed-workspace callback; use the
scoped initializer described above for that owner.

Pass the already-open native adapter, the same host-owned
`ManagedDocumentsOfflineQueue`, and the host's existing logical-ID registry functions:

```swift
let storage = NotebookUnifiedEditorStorage(
    store: nativeStore,
    queue: nativeQueue,
    queueDrainPolicy: .hostManaged,
    resolveReference: resolveExistingReference,
    registerReference: registerCreatedReference,
    selection: .block(existingNativeBlockID)
)
let session = NotebookEditorSession(storage: storage)
try await session.open(
    documentID: NotebookUnifiedEditorStorage.documentID(for: logicalID)
)
// Retain session and storage; mount NotebookEditorView(session: session).
```

These operations run on the main actor. Each mounted editor gets its own session.
The logical UUID is stable across applications; native object/block IDs remain the
original provider's scoped identities. A file URL is not a logical document ID.

The adapter edits one supported native block through the original opaque projection.
Unknown blocks, fields, attachments and metadata remain with their original owner.
Unsupported or unselected multi-block documents are readable with no source-write
capability. Whole-document Markdown replacement is never submitted.
The host supplies its established Markdown/AsciiDoc classification. Asset ingestion,
title/metadata transactions and original Hanlin views use their existing native APIs;
this adapter advertises source editing only.

## Creation and queue ownership

Retain one `NotebookEditorCreateRequest` across all retries. Its `operationID` becomes the
native creation's logical UUID. The native managed creation journal owns idempotency. For an
unsaved original editor draft, reserve `documentID(for: request.operationID)`. A nonnil
`reservedDocumentID` must match that exact lowercase UUID; different independent IDs are
refused before dispatch. This is an explicit limit of the original native creation contract.
After creation, `registerReference` records the actual reference in the host's existing
registry. A registration failure retains the same pending creation; do not generate a
new UUID or seed later content again.

`.hostManaged` is the default drain policy: the original scheduler dispatches enqueued
work and a later explicit save/retry observes its outcome. `.drainOwnedQueue` permits one
original whole-queue drain on demand, including other captured documents. Choose it
only when the host owns that queue and authorizes its full drain policy.
There is no additional synchronization loop or body journal.

Captured work may resume its first dispatch. Attempted work reconciles its original
operation and retained native request without replay. On cold start, pending edits
make the document read-only until the host recovers the original queue entry with
`recoverQueuedEdit(operationID:)`. Retained native draft data remains available.

If the provider proves a save committed but a later writer advanced the document,
present the actual current content and local draft. Then explicitly call
`storage.resolveCommittedSave(in: session, draftPolicy: .keepLocalDraft)`, or
`.adoptCurrent` for a deliberate discard. Both states resolve atomically on the main
actor, without a write. A later explicit save uses a new UUID and actual current CAS.

## Current recovery qualification

All 21 distinct consumer controls passed together at assembled Notebook 74a7d49 with original provider b849 on 9 December 2026: 14 affected original regressions and 7 scoped-operation controls. The generated seven-pin lock is committed as 8946369. The raw wrapper diagnostic, exact native result, independent source rehash and encrypted archive/fresh-restore receipts are retained in [the native gate report](NativeGate-20261209.md). Actual original-host mounting, native drain and full-app acceptance remain open.

## Historical qualification and remaining integration gates

Thirteen native consumer tests passed, using the original SDK value types and an
internal transport-failure seam. They cover opaque preservation, precise block edits,
read-only admission, malformed receipts, lost acknowledgements, creation identity,
cold-start recovery and atomic committed/current resolution. Main fixtures import the
public original SDK; one queued-entry fixture uses its internal test initializer.

These fixtures do not establish live native persistence, ACL enforcement, three-app
convergence or physical iPad/background acceptance. Reuse the original provider's
native receipt/journal evidence and complete those host-level gates under PRO-03.
The original Notebook file path remains unchanged and reversible; this package does
not migrate legacy files.

See [the integration guide](../../Documentation/Notebook-Unified-Documents.md) and
[the source-bound validation receipt](../../Documentation/Notebook-Unified-Documents-Validation-20261201.json)
for exact commands, raw log hashes, provider delta qualification and evidence locations.

## Reserved creation follow-up qualification

One additional case passed at combined source 6a900a5 with an owned immutable original
provider c526fd1 (contract 0.1.2). It exercises the original editor's unsaved first-Save
path, rejects unsupported reserved IDs before dispatch, preserves exact retry identity,
and retains unknown creation after capability revocation or typed post-ACK registration
failure. Compilation/test took 163.1016 seconds; the case took 1.276 seconds.

The total is 14 distinct consumer checks across the stated sources. The earlier 13 remain
at 7a678a1/0.1.1; they were not rerun or relabelled. All 413 combined Notebook files and
483 provider files matched before and after this follow-up. This qualification uses actual
public provider types with injected transport/registry failures, not a second native runtime
or proof of live host durability. The companion validation receipt includes the raw command,
logs, source manifests and SHA-256.
