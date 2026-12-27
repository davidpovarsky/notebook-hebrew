import Foundation
import XCTest
#if os(macOS)
import AppKit
#else
import UIKit
#endif
import NotesSyncKit
import NotesRichImport
@testable import NotebookKit

final class RichNotesImportTests: XCTestCase {
    private func archive(text: String = "שלום") throws -> Data {
        try archive(
            html: "<p dir='rtl' style='color:#ff0000;font-size:31px'>\(text)</p><p><img src='file:///image.png'></p>",
            url: "file:///image.png", mime: "image/png", bytes: Data([137, 80, 78, 71, 1, 2, 3])
        )
    }

    private func archive(
        html: String,
        url: String,
        mime: String,
        bytes: Data
    ) throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource":["WebResourceMIMEType":"text/html","WebResourceURL":"file:///qa.html",
                "WebResourceData":Data(html.utf8)],
            "WebSubresources":[["WebResourceURL":url,"WebResourceMIMEType":mime,"WebResourceData":bytes]]
        ],format:.binary,options:0)
    }

    @MainActor func testNativeInlineRendering() throws {
        var style=RichMarkdownStyle(); style.fontSize=31; style.foreground="ff0000"; style.direction="rtl"; style.background="d9264826"
        let raw=style.wrap("שלום")
        #if os(macOS)
        let shown=InlineRenderer.render(raw,font:.systemFont(ofSize:17),color:.labelColor)
        #else
        let shown=InlineRenderer.render(raw,font:.systemFont(ofSize:17),color:.label)
        #endif
        XCTAssertEqual(shown.string,"שלום")
        XCTAssertEqual((shown.attribute(.font,at:0,effectiveRange:nil) as? NSFont)?.pointSize,31)
        #if os(macOS)
        XCTAssertEqual((shown.attribute(.foregroundColor,at:0,effectiveRange:nil) as? NSColor)?.usingColorSpace(.deviceRGB)?.redComponent,1)
        #else
        XCTAssertEqual((shown.attribute(.foregroundColor,at:0,effectiveRange:nil) as? NSColor)?.rgba.red,1)
        #endif
        XCTAssertNotNil(shown.attribute(.backgroundColor,at:0,effectiveRange:nil))
        XCTAssertEqual((shown.attribute(.paragraphStyle,at:0,effectiveRange:nil) as? NSParagraphStyle)?.baseWritingDirection,.rightToLeft)
    }

    func testArchiveFirstUpgradesCompletedLegacyIdentityWithoutDuplication() async throws {
        let root=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes=root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at:notes,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:root) }
        let engine=AppleNotesSyncEngine(destination:notes,stateFolder:root.appendingPathComponent("State"))
        let manifest=[NotesSyncManifestItem(sourceID:"same-note",title:"QA",createdAt:"2026-12-01T01:00:00Z")]
        let first=try await engine.prepareBatch(.init(manifest:manifest),batchSize:100)
        let legacy=try XCTUnwrap(first.selectedEntries.first?.exportBasename)
        let ack=try await engine.commitBatch(first,files:[.init(name:legacy+".md",data:Data("QA\nold text".utf8))])
        XCTAssertEqual(ack.checkpoint.cursor,1)
        let next=try await engine.prepareBatch(.init(manifest:manifest,checkpoint:ack.checkpoint,captureFormat:"webarchive-v1"),batchSize:100)
        XCTAssertNotEqual(next.sessionID,first.sessionID)
        XCTAssertEqual(next.captureFormat,"webarchive-v1")
        let base=try XCTUnwrap(next.selectedEntries.first?.exportBasename)
        let data=try archive()
        let files=[AppleNotesSyncEngine.ExportFile(name:base+".rich.webarchive",data:data)]
        var forged=next; forged.captureFormat=nil
        do { _=try await engine.commitBatch(forged,files:files); XCTFail("format mismatch was accepted") } catch {}
        let committed=try await engine.commitBatch(next,files:files)
        XCTAssertEqual(committed.checkpoint.cursor,1)
        let note=notes.appendingPathComponent("QA.md")
        XCTAssertTrue(try String(contentsOf:note,encoding:.utf8).contains("שלום"))
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath:notes.path).filter{$0.hasSuffix(".md")},["QA.md"])
        let assets=try FileManager.default.contentsOfDirectory(at:notes.appendingPathComponent(".assets/apple-notes"),includingPropertiesForKeys:nil)
        XCTAssertTrue(assets.contains{(try? Data(contentsOf:$0))==data})
        let replay=try await engine.commitBatch(next,files:files)
        XCTAssertEqual(replay.checkpoint,committed.checkpoint)
    }

    func testManualArchiveImportRetainsSource() throws {
        let root=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes=root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at:notes,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:root) }
        let input=root.appendingPathComponent("QA.webarchive")
        let data=try archive(); try data.write(to:input)
        let result=AppleNotesImport.run([input],into:notes)
        XCTAssertEqual(result.notes,1)
        XCTAssertTrue(result.problems.isEmpty)
        XCTAssertTrue(try String(contentsOf:notes.appendingPathComponent("QA.md"),encoding:.utf8).contains("שלום"))
        let urls=FileManager.default.enumerator(at:notes,includingPropertiesForKeys:nil)!.allObjects.compactMap{$0 as? URL}
        XCTAssertTrue(urls.contains{(try? Data(contentsOf:$0))==data})
    }

    func testManualArchiveImportLinksOpaqueAttachmentAndRetainsSource() throws {
        let manager = FileManager.default
        let root = manager.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes = root.appendingPathComponent("Notes", isDirectory: true)
        try manager.createDirectory(at: notes, withIntermediateDirectories: true)
        defer { try? manager.removeItem(at: root) }

        let bytes = Data([0, 1, 2, 127, 128, 255])
        let resource = "file:///readings.bin"
        let data = try archive(
            html: "<p>See <a href='\(resource)'>Readings</a></p>",
            url: resource, mime: "application/octet-stream", bytes: bytes
        )
        let input = root.appendingPathComponent("QA.webarchive")
        try data.write(to: input)
        let result = AppleNotesImport.run([input], into: notes)
        XCTAssertEqual(result.notes, 1)
        XCTAssertTrue(result.problems.isEmpty)

        let files = try manager.contentsOfDirectory(at: notes, includingPropertiesForKeys: nil)
        let documents = files.filter { $0.pathExtension == "md" }
        XCTAssertEqual(documents.count, 1)
        let note = try XCTUnwrap(documents.first)
        let markdown = try String(contentsOf: note, encoding: .utf8)
        // An orphan resource appended as a generic attachment must not satisfy the original link.
        let pattern = try NSRegularExpression(pattern: #"\[Readings\]\(<?([^)\s>]+)>?\)"#)
        let match = try XCTUnwrap(pattern.firstMatch(in: markdown, range: NSRange(markdown.startIndex..., in: markdown)))
        let address = (markdown as NSString).substring(with: match.range(at: 1))
        let relative = try XCTUnwrap(URL(string: address))
        XCTAssertNil(relative.scheme)
        XCTAssertFalse(address.hasPrefix("/"))
        let target = try XCTUnwrap(URL(string: address, relativeTo: note)?.absoluteURL)
        let assets = notes.appendingPathComponent(".assets", isDirectory: true)
        let stored = try manager.contentsOfDirectory(at: assets, includingPropertiesForKeys: nil)
        let attachment = try XCTUnwrap(stored.first {
            $0.resolvingSymlinksInPath().path == target.resolvingSymlinksInPath().path
        })
        XCTAssertEqual(try Data(contentsOf: attachment), bytes)
        let source = try XCTUnwrap(stored.first { $0.pathExtension == "webarchive" })
        XCTAssertEqual(try Data(contentsOf: source), data)
    }

    @MainActor
    func testRichSyncPreservesSavedLocalEditAndReplaysOneConflict() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes = root.appendingPathComponent("Notes")
        let state = root.appendingPathComponent("State")
        let suite = "rich-conflict-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        try fm.createDirectory(at: notes, withIntermediateDirectories: true)
        @MainActor func openService() -> AppleNotesSyncService {
            AppleNotesSyncService(defaults: defaults, stateRoot: state,
                                  bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        }
        let service = openService()
        try service.chooseDestination(notes)
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        @MainActor func prepare(_ modified: String, data: Data) async throws -> (String, AppleNotesSyncEngine.ExportFile) {
            let item = NotesSyncManifestItem(sourceID: "rich-conflict", title: "QA",
                                            createdAt: "2026-12-01T01:00:00Z", modifiedAt: modified)
            let manifest = String(decoding: try JSONEncoder().encode([item]), as: UTF8.self)
            let request = try JSONSerialization.data(withJSONObject: [
                "schemaVersion": 2, "manifestJSON": manifest, "captureFormat": "webarchive-v1"
            ])
            let payload = try await service.prepareBatchSync(payload: String(decoding: request, as: UTF8.self))
            let batch = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(payload.utf8))
            XCTAssertEqual(batch.selectedEntries.count, 1)
            let entry = try XCTUnwrap(batch.selectedEntries.first)
            return (payload, .init(name: entry.exportBasename + ".rich.webarchive", data: data))
        }

        let base = try archive(text: "BaseVersion")
        let (first, initial) = try await prepare("2026-12-01T01:01:00Z", data: base)
        let created = try await service.commitBatchSync(payload: first, files: [initial])
        XCTAssertEqual(try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(created.utf8)).receipt?.created, 1)
        let original = notes.appendingPathComponent("QA.md")
        let document = NoteDocument(url: original, history: nil)
        defer { document.close() }
        XCTAssertTrue(document.isLoaded)
        XCTAssertTrue(document.text.contains("BaseVersion"))
        let edited = document.text + "\nLocalVersion\n"
        document.update(text: edited)
        document.saveNow()
        await document.saved()
        XCTAssertFalse(document.hasUnsavedChanges)
        XCTAssertEqual(try Data(contentsOf: original), Data(edited.utf8))

        let incoming = try archive(text: "IncomingVersion")
        let (second, revised) = try await prepare("2026-12-01T01:02:00Z", data: incoming)
        let committed = try await service.commitBatchSync(payload: second, files: [revised])
        let ack = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(committed.utf8))
        XCTAssertEqual(ack.receipt?.conflicts, 1)
        XCTAssertEqual(ack.checkpoint.cursor, 1)
        let claim = try decoder.decode(NotesSyncBatchEnvelope.self, from: Data(second.utf8))
        let batchID = try XCTUnwrap(claim.batchID)
        XCTAssertEqual(ack.checkpoint.receiptID, batchID)

        func readVersions() throws -> [String: Data] {
            let names = try fm.contentsOfDirectory(atPath: notes.path).filter { $0.hasSuffix(".md") }
            XCTAssertEqual(names.count, 2)
            return try Dictionary(uniqueKeysWithValues: names.map {
                ($0, try Data(contentsOf: notes.appendingPathComponent($0)))
            })
        }
        let versions = try readVersions()
        XCTAssertEqual(versions[original.lastPathComponent], Data(edited.utf8))
        let copy = try XCTUnwrap(versions.first { $0.key != original.lastPathComponent })
        let remote = String(decoding: copy.value, as: UTF8.self)
        XCTAssertTrue(remote.contains("IncomingVersion"))
        XCTAssertFalse(remote.contains("LocalVersion"))
        let assets = notes.appendingPathComponent(".assets/apple-notes")
        let archives = try fm.contentsOfDirectory(at: assets, includingPropertiesForKeys: nil)
            .filter { $0.pathExtension == "webarchive" }.map { try Data(contentsOf: $0) }
        XCTAssertTrue(archives.contains(base))
        XCTAssertTrue(archives.contains(incoming))

        let reopened = openService()
        let checkpoint = try await reopened.batchCheckpointJSON()
        XCTAssertEqual(try decoder.decode(NotesSyncCheckpoint.self, from: Data(checkpoint.utf8)), ack.checkpoint)
        let replay = try await reopened.commitBatchSync(payload: second, files: [revised])
        XCTAssertEqual(replay, committed)
        XCTAssertEqual(try readVersions(), versions)
    }

    func testPartialLegacySessionRestartsSafelyWithFencedRichStart() async throws {
        let root=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let notes=root.appendingPathComponent("Notes")
        try FileManager.default.createDirectory(at:notes,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:root) }
        let engine=AppleNotesSyncEngine(destination:notes,stateFolder:root.appendingPathComponent("State"))
        let manifest=(0..<3).map{NotesSyncManifestItem(sourceID:"note-\($0)",title:"QA \($0)",createdAt:"2026-12-01T01:00:0\($0)Z")}
        let old=try await engine.prepareBatch(.init(manifest:manifest),batchSize:1)
        let base=try XCTUnwrap(old.selectedEntries.first?.exportBasename)
        let ack=try await engine.commitBatch(old,files:[.init(name:base+".md",data:Data("Old".utf8))])
        XCTAssertEqual(ack.checkpoint.cursor,1)
        let start=NotesSyncStartRequest(destinationID:"destination",requestID:UUID().uuidString,expiresAtUnix:Date().timeIntervalSince1970+60)
        let rich=try await engine.prepareBatch(.init(manifest:manifest,checkpoint:ack.checkpoint,captureFormat:"webarchive-v1",start:start),batchSize:8)
        XCTAssertNotEqual(rich.sessionID,old.sessionID)
        XCTAssertEqual(rich.selectedEntries.count,3)
        let data=try archive()
        let files=rich.selectedEntries.map{AppleNotesSyncEngine.ExportFile(name:$0.exportBasename+".rich.webarchive",data:data)}
        let result=try await engine.commitBatch(rich,files:files)
        XCTAssertEqual(result.checkpoint.cursor,3)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath:notes.path).filter{$0.hasSuffix(".md")}.count,3)
        let duplicate=try await engine.prepareBatch(.init(manifest:manifest,checkpoint:result.checkpoint,captureFormat:"webarchive-v1",start:start),batchSize:8)
        XCTAssertEqual(duplicate.nextAction,"finish")
        XCTAssertTrue(duplicate.selectedEntries.isEmpty)
    }

    @MainActor func testRichTableKeepsFirstRowUnstyledAsHeader() throws {
        let result=try NotesRichArchive.convertHTML("<table><tr><td>א</td><td>ב</td></tr><tr><td>ג</td><td>ד</td></tr></table>")
        let document=MarkdownParser.parse(result.markdown)
        let block=try XCTUnwrap(document.blocks.first)
        guard case .table(let alignments)=block.kind else { return XCTFail("table not recognized") }
        let model=TableModel(text:result.markdown as NSString,lines:Array(document.lines[block.lines]),alignments:alignments)
        XCTAssertFalse(model.hasHeader)
        XCTAssertEqual(model.rows.map{$0.map(\.string)},[["א","ב"],["ג","ד"]])
    }

}
