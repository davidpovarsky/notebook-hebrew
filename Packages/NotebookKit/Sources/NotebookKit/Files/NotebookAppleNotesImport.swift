import Foundation
import NotesSyncKit

/// The existing Notebook export reader and converter, available to embedding hosts.
///
/// This facade does not start synchronization or access Apple's Notes database.
/// Hosts retain responsibility for authorized export-file access and use the same
/// NotesSyncKit engine to reserve batches, commit them and obtain durable ACKs.
public enum NotebookAppleNotesImport {
    /// Reads an already-authorized legacy export folder using Notebook's importer.
    ///
    /// The existing reader applies its before/after export-fingerprint checks,
    /// retains supported attachments and returns `completeInventory == false`.
    /// The caller must keep access to the source available for the synchronous read.
    public static func readExport(at source: URL) throws -> NotesSyncEngine.Snapshot {
        try AppleNotesSyncExports.read(source)
    }

    /// Converts exactly the files belonging to an existing reserved batch.
    ///
    /// Obtain `items` from `NotesSyncEngine.claimedItems(for:)` for this same
    /// `prepared` envelope. The original converter enforces the batch/file/asset
    /// limits and opaque export-name binding. Conversion does not commit or ACK;
    /// pass the returned notes to the engine's matching commit operation.
    public static func convertBatch(
        _ prepared: NotesSyncBatchEnvelope,
        items: [NotesSyncManifestItem],
        files: [NotesSyncEngine.ExportFile]
    ) throws -> [NotesSyncEngine.Note] {
        try AppleNotesSyncEngine.batchNotes(prepared, items: items, files: files)
    }
}
