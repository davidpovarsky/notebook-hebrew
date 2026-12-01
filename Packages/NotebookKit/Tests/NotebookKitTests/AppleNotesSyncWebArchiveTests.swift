import XCTest
import Foundation
import NotesSyncKit
@testable import NotebookKit

final class AppleNotesSyncWebArchiveTests: XCTestCase {
    private let capturedSHA = "c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f"

    private func fixture() throws -> (URL, AppleNotesSyncEngine) {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent("notes-pdf-test-" + UUID().uuidString)
        let notes = root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at: notes, withIntermediateDirectories: true)
        addTeardownBlock { try? FileManager.default.removeItem(at: root) }
        return (notes, AppleNotesSyncEngine(destination: notes, stateFolder: root.appendingPathComponent("State")))
    }

    /// Both packages use the same captured synthetic bytes; do not substitute
    /// the original input PDF, which Notes transformed before WebArchive export.
    private func capturedArchive() throws -> Data {
        let packages = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
        let url = packages.appendingPathComponent("NotesSyncKit/Tests/NotesSyncKitTests/Fixtures/Captured-Exact-PDF-Note.webarchive")
        let data = try Data(contentsOf: url)
        XCTAssertEqual(AppleNotesSyncEngine.hash(data), "d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58")
        return data
    }

    private func item(_ id: String = "pdf-source", title: String = "PDF QA") -> NotesSyncManifestItem {
        .init(sourceID: id, title: title, createdAt: "2026-12-01T01:00:00Z")
    }

    private func archive(_ resources: [[String: Any]]) throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource": ["WebResourceMIMEType": "text/html", "WebResourceData": Data("<p>QA</p>".utf8)],
            "WebSubresources": resources
        ], format: .binary, options: 0)
    }

    private func resource(_ url: String, bytes: Data = Data("%PDF-1.7\nsynthetic\n%%EOF".utf8)) -> [String: Any] {
        ["WebResourceURL": url, "WebResourceMIMEType": "application/pdf", "WebResourceData": bytes]
    }

    private func exports(_ base: String, archive: Data, markdown: String = "PDF QA\n\n![PDF](file:///Notebook-PDF-WebArchive-QA-20261201.pdf)") -> [AppleNotesSyncEngine.ExportFile] {
        [.init(name: base + ".md", data: Data(markdown.utf8)),
         .init(name: base + ".webarchive", data: archive)]
    }

    func testCapturedPDFCommitsByteIdenticallyAndReplaysWithoutDuplication() async throws {
        let (notes, engine) = try fixture()
        let manifest = [item()]
        let prepared = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 100)
        let base = try XCTUnwrap(prepared.selectedEntries.first?.exportBasename)
        let files = exports(base, archive: try capturedArchive())
        let committed = try await engine.commitBatch(prepared, files: files)
        XCTAssertEqual(committed.checkpoint.cursor, 1)
        XCTAssertEqual(committed.receipt?.created, 1)
        let saved = notes.appendingPathComponent("PDF QA.md")
        let text = try String(contentsOf: saved, encoding: .utf8)
        XCTAssertTrue(text.contains(".assets/apple-notes/"))
        XCTAssertTrue(text.contains(".pdf)"))
        XCTAssertFalse(text.contains("file:///"))
        // sourceID(for:) returns the unique creation-date token used by the
        // outgoing Notes bridge; the durable ledger retains the native identity.
        let appendToken = try await engine.sourceID(for: saved)
        XCTAssertEqual(appendToken, "created:2026-12-01T01:00:00Z")
        let stateURL = notes.deletingLastPathComponent().appendingPathComponent("State/state.json")
        let state = try JSONDecoder().decode(AppleNotesSyncEngine.State.self, from: Data(contentsOf: stateURL))
        XCTAssertEqual(Set(state.entries.keys), Set([manifest[0].identity]))
        XCTAssertEqual(state.entries[manifest[0].identity]?.path, "PDF QA.md")
        let assetFolder = notes.appendingPathComponent(".assets/apple-notes")
        let assets = try FileManager.default.contentsOfDirectory(at: assetFolder, includingPropertiesForKeys: nil)
        XCTAssertEqual(assets.count, 1)
        let data = try Data(contentsOf: XCTUnwrap(assets.first))
        XCTAssertEqual(data.count, 4502)
        XCTAssertEqual(AppleNotesSyncEngine.hash(data), capturedSHA)

        let replay = try await engine.commitBatch(prepared, files: files)
        XCTAssertEqual(replay.checkpoint, committed.checkpoint)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: assetFolder.path).count, 1)
        XCTAssertEqual(try String(contentsOf: saved, encoding: .utf8), text)
    }

    func testPDFAndLegacyImageStayWithTheirReservedSourceIdentities() async throws {
        let (_, engine) = try fixture()
        let manifest = [item("pdf"), item("image", title: "Image QA")]
        let prepared = try await engine.prepareBatch(.init(manifest: manifest), batchSize: 100)
        let selected = prepared.selectedEntries.map { manifest[$0.index - 1] }
        var files: [AppleNotesSyncEngine.ExportFile] = []
        let png = Data([0x89, 0x50, 0x4e, 0x47, 1, 2, 3, 4])
        for entry in prepared.selectedEntries {
            let source = manifest[entry.index - 1]
            if source.sourceID == "pdf" {
                files += exports(entry.exportBasename, archive: try capturedArchive())
            } else {
                files.append(.init(name: entry.exportBasename + ".md", data: Data("Image QA\n\n![Image](image.png)".utf8)))
                files.append(.init(name: entry.exportBasename + "^1-image.png", data: png))
            }
        }
        let values = try AppleNotesSyncEngine.batchNotes(prepared, items: selected, files: files)
        let pdf = try XCTUnwrap(values.first { $0.id == manifest[0].identity })
        let image = try XCTUnwrap(values.first { $0.id == manifest[1].identity })
        XCTAssertEqual(pdf.assets.count, 1)
        XCTAssertEqual(pdf.assets.map { AppleNotesSyncEngine.hash($0.data) }, [capturedSHA])
        XCTAssertEqual(image.assets.map(\.data), [png])
        XCTAssertTrue(image.markdown.contains(".png)"))
        XCTAssertFalse(image.markdown.contains(".pdf"))
    }

    func testMalformedCompanionDoesNotWriteNotesOrAdvanceACK() async throws {
        let (notes, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: [item()]), batchSize: 100)
        let base = try XCTUnwrap(prepared.selectedEntries.first?.exportBasename)
        do {
            _ = try await engine.commitBatch(prepared, files: exports(base, archive: Data("invalid plist".utf8)))
            XCTFail("A malformed companion was acknowledged.")
        } catch let error as NotesSyncWebArchive.Failure {
            XCTAssertEqual(error, .invalidArchive)
        }
        let checkpoint = try await engine.currentCheckpoint()
        let progress = try await engine.batchProgress()
        XCTAssertEqual(checkpoint?.cursor, 0)
        XCTAssertEqual(progress?.committedCount, 0)
        XCTAssertEqual(progress?.status, .retryableFailure)
        XCTAssertTrue(try FileManager.default.contentsOfDirectory(atPath: notes.path).isEmpty)
    }

    func testUnsafePDFAddressAndForeignCompanionFailBeforeCommit() async throws {
        let (notes, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: [item()]), batchSize: 100)
        let base = try XCTUnwrap(prepared.selectedEntries.first?.exportBasename)
        let malicious = try archive([resource("file:///../outside.pdf")])
        XCTAssertThrowsError(try AppleNotesSyncEngine.batchNotes(prepared, items: [item()],
            files: exports(base, archive: malicious))) {
            XCTAssertEqual($0 as? NotesSyncWebArchive.Failure, .unsafeResourceURL)
        }
        let foreign: [AppleNotesSyncEngine.ExportFile] = [
            .init(name: base + ".md", data: Data("QA".utf8)),
            .init(name: "nsync-unreserved.webarchive", data: try capturedArchive())
        ]
        XCTAssertThrowsError(try AppleNotesSyncEngine.batchNotes(prepared, items: [item()], files: foreign))
        XCTAssertTrue(try FileManager.default.contentsOfDirectory(atPath: notes.path).isEmpty)
    }

    func testUnlinkedPDFHasSafeLocalPathAndDuplicateNamesAreNotGuessed() async throws {
        let (_, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: [item()]), batchSize: 100)
        let base = try XCTUnwrap(prepared.selectedEntries.first?.exportBasename)
        let data = try archive([
            resource("file:///first/Report%20%5BQA%5D.pdf"),
            resource("file:///second/Report%20%5BQA%5D.pdf")
        ])
        let files = exports(base, archive: data, markdown: "PDF QA\n\n[Ambiguous](Report%20%5BQA%5D.pdf)")
        let note = try XCTUnwrap(AppleNotesSyncEngine.batchNotes(prepared, items: [item()], files: files).first)
        XCTAssertEqual(note.assets.count, 2)
        XCTAssertEqual(Set(note.assets.map(\.path)).count, 2)
        XCTAssertTrue(note.markdown.contains("[Ambiguous](Report%20%5BQA%5D.pdf)"))
        for asset in note.assets {
            XCTAssertTrue(note.markdown.contains("(" + asset.path + ")"))
            XCTAssertTrue(asset.path.hasSuffix(".pdf"))
            XCTAssertFalse(asset.path.contains(" "))
            XCTAssertFalse(asset.path.contains("["))
            XCTAssertFalse(asset.path.contains("]"))
            XCTAssertFalse(asset.path.contains(".."))
        }
    }

    func testCompanionResourceOrderingDoesNotChangeBatchContent() async throws {
        let (_, engine) = try fixture()
        let prepared = try await engine.prepareBatch(.init(manifest: [item()]), batchSize: 100)
        let base = try XCTUnwrap(prepared.selectedEntries.first?.exportBasename)
        let resources = [resource("file:///b.pdf"), resource("file:///a.pdf")]
        let first = try AppleNotesSyncEngine.batchNotes(prepared, items: [item()],
            files: exports(base, archive: archive(resources), markdown: "PDF QA\n\nBody"))
        let second = try AppleNotesSyncEngine.batchNotes(prepared, items: [item()],
            files: exports(base, archive: archive(Array(resources.reversed())), markdown: "PDF QA\n\nBody"))
        XCTAssertEqual(first.first?.assets.map(\.path), second.first?.assets.map(\.path))
        XCTAssertEqual(first.first?.markdown, second.first?.markdown)
    }
}
