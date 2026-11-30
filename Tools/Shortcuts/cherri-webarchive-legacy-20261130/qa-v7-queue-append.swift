import Foundation
import NotesSyncKit

@main struct QA {
    static func main() async throws {
        let home = FileManager.default.homeDirectoryForCurrentUser
        let dest = home.appendingPathComponent("Downloads/Notebook V7 QA 20261130", isDirectory: true)
        let state = home.appendingPathComponent("Library/Application Support/AppleNotesSync/8214869C-6FCD-43EF-8F66-EC059B1973CF", isDirectory: true)
        let note = dest.appendingPathComponent("Notebook Local QA 20261130/Notebook Local QA 08 — PNG image.md")
        precondition(FileManager.default.fileExists(atPath: note.path))
        precondition(!FileManager.default.fileExists(atPath: state.appendingPathComponent("pending.json").path))
        let engine = NotesSyncEngine(destination: dest, stateFolder: state, normalizer: { text, _, _ in text })
        guard let source = try await engine.sourceID(for: note), source.hasPrefix("created:") else { throw CocoaError(.fileReadCorruptFile) }
        let pending = try await engine.pendingChanges()
        precondition(pending.isEmpty)
        let request = try await engine.enqueue(kind: .append, sourceNoteID: source, title: "Notebook Local QA 08 — PNG image", markdown: "Queued SDK append verification 20261130.\nבדיקת תור הוספה אמיתי.", requestID: "F7F6D522-3E0B-4A24-9A78-418700CBB791")
        print("Queued through compiled NotesSyncKit:", request.id, request.kind.rawValue, source)
    }
}
