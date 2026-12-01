# Reuse Notebook's Apple Notes export importer

`NotebookAppleNotesImport` exposes Notebook's existing export reader and converter
through the `NotebookKit` product. Otzaria, Pinkha and other embedding hosts can
use these operations with the public `NotesSyncKit` types and their existing
engine. The facade adds no parser, document store, synchronization loop or native
Notes access.

## Public API

```swift
import NotebookKit
import NotesSyncKit

let snapshot = try NotebookAppleNotesImport.readExport(at: exportFolder)
// NotesSyncEngine.Snapshot

let notes = try NotebookAppleNotesImport.convertBatch(
    prepared, items: reservedItems, files: files
)
// [NotesSyncEngine.Note]
```

The methods are synchronous. Call them from the host's existing bounded import
work, while the host's authorized export and asset access remains available.
They do not request permissions, create persistent bookmarks or authorize another
application to access a user's Notes. The folder reader uses the original
temporary staging and cleanup behavior.

## Reserved batches and a shared destination

Use the same engine instance and persisted reservation that selected the batch.
Read only the files emitted for that reservation by the authorized Shortcut.
Their opaque filenames must remain unchanged.

```swift
func commitReservedExport(
    _ prepared: NotesSyncBatchEnvelope,
    files: [NotesSyncEngine.ExportFile],
    engine: NotesSyncEngine,
    destination: any NotesSyncExternalDestination
) async throws -> NotesSyncBatchEnvelope {
    let items = try await engine.claimedItems(for: prepared)
    let notes = try NotebookAppleNotesImport.convertBatch(
        prepared, items: items, files: files
    )
    return try await engine.commitExternalBatch(
        prepared, notes: notes, using: destination
    )
}
```

The host creates this engine with the existing external destination binding and
its established NotesSyncKit state folder. The destination is the original
document authority's adapter. A host must not treat conversion success as a
durable write or ACK. Only the returned verified commit envelope advances the
checkpoint. After an uncertain native attempt, use the original
`recoverExternalBatch(_:using:)` path; retain the operation identity and do not
create another import engine or reset the reservation.

The converter delegates directly to `AppleNotesSyncEngine.batchNotes`. It keeps
the existing limits: at most 100 reserved notes, 10,000 supplied files, 128 MiB
total supplied bytes, 8 MiB Markdown per note and 64 MiB attachments per note.
It also preserves file-name binding, rejection of unused/unsafe files,
attachment aliases, duplicate-name handling and the original WebArchive PDF
extraction. Failures propagate from that implementation unchanged. Supply
metadata from `claimedItems(for:)`, not a reconstructed list with guessed
identities or titles. A conversion failure does not cancel or finish the
reservation; the host retains the existing engine control/recovery flow.

This facade does not implement the native source-binding provider. Full shared
Apple Notes synchronization still requires the document authority's atomic
source namespace/ID binding, CAS, attachment persistence and durable operation
recovery contract described by `NotesSyncExternalDestination`.

## Legacy export folders

`readExport(at:)` delegates directly to `AppleNotesSyncExports.read`. It keeps
the existing folder fingerprint checks, path checks, attachment handling and
legacy identity rules. The returned snapshot has `completeInventory == false`:
a folder may contain an earlier export and cannot authoritatively report source
deletions. Do not promote these legacy identities to verified native Apple Notes
IDs or feed the snapshot into a separately invented shared import path.

The reserved-batch method above is the entry point for the external destination
seam. Legacy folder snapshots remain compatible with Notebook's existing local
import path and do not imply an external snapshot-commit API.

## Verification and ownership

Implementation base: `718d21f2127c0b2e561f807f2ffed81f202e3ca8`.
The change consists of this documentation and a public, two-method facade.
It does not change the existing converter, folder reader, access levels,
NotesSyncKit implementation or local persistence bytes.

Existing parser/attachment tests remain the evidence for their unchanged
implementation; no duplicate parser test suite is introduced. The native
acceptance owner compiles the combined final source once in the existing
isolated Apple build workspace. Record that exact source SHA and native result
in the integration acceptance receipt; this document alone is not a compile,
mounted-host, physical-device or full shared-sync PASS.
