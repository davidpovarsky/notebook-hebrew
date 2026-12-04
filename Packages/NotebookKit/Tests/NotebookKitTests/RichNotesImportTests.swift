import Foundation
import XCTest
import AppKit
import NotesSyncKit
import NotesRichImport
@testable import NotebookKit

final class RichNotesImportTests: XCTestCase {
    private func archive() throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource":["WebResourceMIMEType":"text/html","WebResourceURL":"file:///qa.html",
                "WebResourceData":Data("<p dir='rtl' style='color:#ff0000;font-size:31px'>שלום</p><p><img src='file:///image.png'></p>".utf8)],
            "WebSubresources":[["WebResourceURL":"file:///image.png","WebResourceMIMEType":"image/png","WebResourceData":Data([137,80,78,71,1,2,3])]]
        ],format:.binary,options:0)
    }

    @MainActor func testNativeInlineRendering() throws {
        var style=RichMarkdownStyle(); style.fontSize=31; style.foreground="ff0000"; style.direction="rtl"; style.background="d9264826"
        let raw=style.wrap("שלום")
        let shown=InlineRenderer.render(raw,font:.systemFont(ofSize:17),color:.labelColor)
        XCTAssertEqual(shown.string,"שלום")
        XCTAssertEqual((shown.attribute(.font,at:0,effectiveRange:nil) as? NSFont)?.pointSize,31)
        XCTAssertEqual((shown.attribute(.foregroundColor,at:0,effectiveRange:nil) as? NSColor)?.usingColorSpace(.deviceRGB)?.redComponent,1)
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
}
