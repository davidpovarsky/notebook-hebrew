import Foundation
import XCTest
@testable import NotebookKit

private actor ManagedRichFixture {
    enum Malformation: CaseIterable, Equatable, Sendable {
        case duplicateID, invalidStyle, invalidText, emptyType, emptyPosition
        case unsafeID, foreignOwner, oversizedText, partial
    }
    enum ExternalChange: CaseIterable, Sendable { case style, metadata }
    private var version = 1
    private var records: [[String: Any]]
    private var metadata: [String: Any] = ["tag": "מקור", "unknown": ["keep": true]]
    private var patches: [Data] = []
    private var lastQuery = Data()
    private var corruptAfterWrite = false
    private let partial: Bool

    init(malformed: Malformation? = nil, singleParagraph: Bool = false) {
        func block(_ id: String, _ type: String, _ text: String?, parent: String = "",
                   position: String, style: [String: Any] = [:]) -> [String: Any] {
            var value: [String: Any] = [
                "id": id, "type": type, "nav": ["parentId": parent, "pos": position, "futureOrder": 17],
                "style": style.merging(["vendorStyle": ["accent": "כחול"]]) { old, _ in old },
                "vendor": ["keep": ["א", "e\u{301}"], "large": Int64.max],
                "_objectId": "rich-doc",
                "_ver": ["id": "create-v", "text": "old-text-v"],
                "_addSeq": 1, "_applySeq": 1,
                "_traces": ["old-text-v": ["prior-edit"]]
            ]
            if let text { value["text"] = text }
            return value
        }
        var values = [
            block("heading", "heading", "כותרת **עברית**", position: "a", style: ["level": 2]),
            block("paragraph", "paragraph", "שלום English", position: "b"),
            block("list", "list_item", "פריט", position: "c", style: ["ordered": true, "number": 3]),
            block("child", "paragraph", "פסקה פנימית", parent: "list", position: "a"),
            block("check", "check_list_item", "משימה", position: "d", style: ["checked": true]),
            block("quote", "quote", "ציטוט", position: "e"),
            block("code", "code", "let greeting = \"שלום\"", position: "f", style: ["lang": "swift"]),
            block("table", "table", "| שם | ערך |\n| --- | --- |\n| שלום | 7 |", position: "g"),
            block("opaque", "future_widget", "טקסט עתידי", position: "h"),
            block("opaque-child", "paragraph", "שייך לבלוק אטום", parent: "opaque", position: "a"),
            block("image", "image", "![תמונה](file:///unowned/image.png)", position: "i"),
            block("orphan", "paragraph", "ללא הורה", parent: "missing", position: "a"),
            block("cycle-a", "paragraph", "cycle", parent: "cycle-b", position: "a"),
            block("cycle-b", "paragraph", "cycle", parent: "cycle-a", position: "a")
        ]
        values[8]["future"] = ["array": [true, NSNull(), ["address": "https://example.invalid/opaque"]]]
        switch malformed {
        case .duplicateID: values[1]["id"] = "heading"
        case .invalidStyle: values[0]["style"] = "not an object"
        case .invalidText: values[0]["text"] = ["not": "text"]
        case .emptyType: values[0]["type"] = ""
        case .emptyPosition: values[0]["nav"] = ["parentId": "", "pos": ""]
        case .unsafeID: values[0]["id"] = "../foreign"
        case .foreignOwner: values[0]["_objectId"] = "different-doc"
        case .oversizedText: values[0]["text"] = String(repeating: "א", count: 32_769)
        case .partial, nil: break
        }
        records = singleParagraph ? [values[1]] : values
        partial = malformed == .partial
    }

    func queryBytes() -> Data { lastQuery }
    func patchBodies() -> [Data] { patches }
    func injectReadbackCorruption() { corruptAfterWrite = true }

    /// Deliberately leave the rendering version unchanged: retained raw
    /// metadata and style must detect this inconsistent/stale projection too.
    func change(_ change: ExternalChange) {
        switch change {
        case .style:
            var style = records[0]["style"] as! [String: Any]
            style["vendorStyle"] = ["accent": "אדום"]
            records[0]["style"] = style
        case .metadata:
            metadata["unknown"] = ["keep": false]
        }
    }

    func request(_ request: ManagedNotebookDocumentClient.Request) throws -> Data {
        let space = ["v1", "spaces", "space"]
        let object = space + ["objects", "rich-doc"]
        let path = request.path
        let value: [String: Any]
        if request.method == "GET", path == ["v1", "pinkha", "capabilities"] {
            value = ["contract": "pinkha-torah-native-v1", "managedPlaintextDocuments": 1, "currentWriterObjectCreate": 1]
        } else if request.method == "GET", path == space + ["pinkha", "managed-documents", "rich-doc"] {
            value = ["spaceId": "space", "objectId": "rich-doc", "managedPlaintext": true]
        } else if request.method == "GET", path == object {
            value = ["objectId": "rich-doc", "record": [
                "id": "rich-doc", "spaceId": "space", "any": ["type": "page", "name": "מסמך עשיר"],
                "metadata": metadata
            ]]
        } else if request.method == "GET", path == object + ["editor", "editor_blocks", "markdown"] {
            func text(_ id: String) -> String {
                records.first { $0["id"] as? String == id }?["text"] as? String ?? ""
            }
            let content = [
                "## \(text("heading"))", text("paragraph"),
                "3. \(text("list"))\n   \(text("child"))", "- [x] \(text("check"))",
                "> \(text("quote"))", "~~~swift\n\(text("code"))\n~~~",
                text("table"), text("opaque"), text("image")
            ].joined(separator: "\n\n") + "\n"
            value = ["content": content, "version": "native-\(version)"]
        } else if request.method == "POST", path == space + ["query"] {
            let bytes = try Self.data(["records": records, "total": records.count, "hasNext": partial])
            lastQuery = bytes
            return bytes
        } else if request.method == "PATCH", path.count == 9,
                  Array(path.dropLast()) == object + ["editor", "editor_blocks", "blocks"],
                  let body = request.body,
                  let payload = try JSONSerialization.jsonObject(with: body) as? [String: Any],
                  Set(payload.keys) == Set(["set", "unset", "ifVersion", "ifStartedAt"]),
                  let set = payload["set"] as? [String: String], Set(set.keys) == Set(["text"]),
                  let text = set["text"], text.utf8.count <= 65_536,
                  let unset = payload["unset"] as? [String], unset.isEmpty,
                  payload["ifVersion"] as? String == "native-\(version)",
                  payload["ifStartedAt"] as? String == "engine",
                  let id = path.last, let index = records.firstIndex(where: { $0["id"] as? String == id }) {
            patches.append(body)
            records[index]["text"] = text
            version += 1
            records[index]["_ver"] = ["id": "create-v", "text": "write-\(version)"]
            records[index]["_addSeq"] = version
            records[index]["_applySeq"] = version
            records[index].removeValue(forKey: "_traces")
            if corruptAfterWrite {
                records[8]["future"] = ["unexpected": "replacement"]
            }
            value = ["recordIds": [id], "versionId": "write-\(version)",
                     "engineStartedAt": "engine", "editorVersion": "native-\(version)"]
        } else {
            throw NSError(domain: "ManagedRichFixture", code: 1)
        }
        return try Self.data(value)
    }

    private static func data(_ value: [String: Any]) throws -> Data {
        try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys])
    }
}

@MainActor
final class ManagedNotebookRichDocumentTests: XCTestCase {
    typealias Client = ManagedNotebookDocumentClient

    private func makeClient(_ fixture: ManagedRichFixture) throws -> Client {
        try Client(scope: .init(accountID: "account", spaceID: "space",
                               engineStartedAt: "engine", generation: UUID()),
                   validateLease: {}, transport: { try await fixture.request($0) })
    }

    func testSignedLogicalIdentityRequiresCanonicalUUIDMatchingRootAndFingerprint() async throws {
        let scope = Client.Scope(accountID: "account", spaceID: "space", engineStartedAt: "run", generation: UUID())
        let id = "76b28af3-0b78-4bc8-94dc-b6dd30672346"
        let value = ["contract": "pinkha-managed-document-creation-v2", "objectId": "rich-doc",
                     "logicalId": id, "fingerprint": String(repeating: "a", count: 64)]
        let examples = [value, value.merging(["objectId": "other"]) { _, new in new },
                        value.merging(["logicalId": id.uppercased()]) { _, new in new },
                        value.merging(["logicalId": "00000000-0000-0000-0000-000000000000"]) { _, new in new },
                        value.merging(["fingerprint": "invalid"]) { _, new in new },
                        value.merging(["contract": "unknown"]) { _, new in new }]
        for (index, object) in examples.enumerated() {
            let bytes = try JSONEncoder().encode(object)
            let client = try Client(scope: scope, validateLease: {}, transport: { req in
                XCTAssertEqual(req.method, "GET")
                XCTAssertEqual(req.path, ["v1", "spaces", "space", "pinkha", "managed-documents", "rich-doc", "identity"])
                XCTAssertNil(req.body)
                return bytes
            })
            do {
                let result = try await client.logicalID(for: "rich-doc")
                XCTAssertEqual(index, 0)
                XCTAssertEqual(result.uuidString.lowercased(), id)
            } catch {
                XCTAssertNotEqual(index, 0)
                XCTAssertEqual(error as? Client.Failure, .invalidIdentity)
            }
        }
    }

    func testAsciiDocSourceRoundTripsThroughSingleParagraphCAS() async throws {
        let fixture = ManagedRichFixture(singleParagraph: true)
        let client = try makeClient(fixture)
        let before = try await client.read(objectID: "rich-doc")
        let source = "= מסמך משותף\n\n[cols=\"1,1\"]\n|===\n|שם |Value\n|שלום |7\n|===\n"
        let after = try await client.replaceText(in: before, blockID: "paragraph", text: source)
        XCTAssertEqual(after.singleParagraphSource, source)
        let reopened = try await client.read(objectID: "rich-doc")
        XCTAssertTrue(reopened.singleParagraphSource?.utf8.elementsEqual(source.utf8) == true)
        let requests = await fixture.patchBodies()
        XCTAssertEqual(requests.count, 1)
    }

    func testMixedProjectionRetainsNativeFieldsAndOpaqueSubtrees() async throws {
        let fixture = ManagedRichFixture(), client = try makeClient(fixture)
        let snapshot = try await client.read(objectID: "rich-doc")
        XCTAssertEqual(snapshot.title, "מסמך עשיר")
        XCTAssertEqual(snapshot.blocks.count, 14)
        XCTAssertNil(snapshot.singleParagraphSource)
        XCTAssertEqual(snapshot.editableTextBlocks.map(\.id),
                       ["heading", "paragraph", "list", "child", "check", "quote", "code", "table"])
        let table = try XCTUnwrap(snapshot.blocks.first { $0.id == "table" })
        XCTAssertEqual(table.textKind, .table)
        XCTAssertEqual(table.native["nav"]?["futureOrder"], .integer(17))
        XCTAssertEqual(table.native["vendor"]?["large"], .integer(Int64.max))
        XCTAssertEqual(table.native["style"]?["vendorStyle"]?["accent"]?.string, "כחול")
        let opaque = try XCTUnwrap(snapshot.blocks.first { $0.id == "opaque" })
        XCTAssertNotNil(opaque.native["future"]?["array"])
        XCTAssertEqual(snapshot.nativeRecord["metadata"]?["unknown"]?["keep"], .bool(true))
        let bytes = await fixture.queryBytes()
        XCTAssertEqual(snapshot.rawBlockQuery, bytes)
        XCTAssertTrue(String(decoding: bytes, as: UTF8.self).contains("9223372036854775807"))
    }

    func testExistingTypedTextPatchesPreserveEveryOtherField() async throws {
        let fixture = ManagedRichFixture(), client = try makeClient(fixture)
        var snapshot = try await client.read(objectID: "rich-doc")
        let originalOpaque = snapshot.blocks.first { $0.id == "opaque" }?.native
        for id in ["heading", "paragraph", "list", "child", "check", "quote", "code", "table"] {
            let before = try XCTUnwrap(snapshot.blocks.first { $0.id == id })
            let text = id == "table" ? "| עברית | English |\n| --- | --- |\n| שָׁלוֹם | **kept** |"
                : id == "code" ? "let message = \"שלום\" // **literal**" : "עברית **edited** \(id)"
            snapshot = try await client.replaceText(in: snapshot, blockID: id, text: text)
            let after = try XCTUnwrap(snapshot.blocks.first { $0.id == id })
            XCTAssertTrue(after.text?.utf8.elementsEqual(text.utf8) == true)
            XCTAssertEqual(after.type, before.type)
            XCTAssertEqual(after.native["style"], before.native["style"])
            XCTAssertEqual(after.native["nav"], before.native["nav"])
            XCTAssertEqual(after.native["vendor"], before.native["vendor"])
            XCTAssertEqual(after.native["_objectId"], before.native["_objectId"])
            XCTAssertEqual(after.native["_ver"]?["id"]?.string, "create-v")
            XCTAssertNotEqual(after.native["_ver"]?["text"], before.native["_ver"]?["text"])
            XCTAssertNotEqual(after.native["_addSeq"], before.native["_addSeq"])
            XCTAssertNotEqual(after.native["_applySeq"], before.native["_applySeq"])
            XCTAssertNil(after.native["_traces"])
            XCTAssertEqual(snapshot.blocks.first { $0.id == "opaque" }?.native, originalOpaque)
        }
        let bodies = await fixture.patchBodies()
        XCTAssertEqual(bodies.count, 8)
        for body in bodies {
            let payload = try XCTUnwrap(JSONSerialization.jsonObject(with: body) as? [String: Any])
            XCTAssertEqual(Set(payload.keys), Set(["set", "unset", "ifVersion", "ifStartedAt"]))
            XCTAssertEqual(Set((payload["set"] as? [String: String] ?? [:]).keys), Set(["text"]))
            XCTAssertEqual(payload["unset"] as? [String], [])
        }
    }

    func testStyleAndMetadataChangesConflictBeforeDispatch() async throws {
        for change in ManagedRichFixture.ExternalChange.allCases {
            let fixture = ManagedRichFixture(), client = try makeClient(fixture)
            let controller = ManagedNotebookDocumentController(client: client, objectID: "rich-doc")
            await controller.loadInitial()
            XCTAssertTrue(controller.beginEditing(blockID: "table"))
            let draft = "| חדש | נשמר |\n| --- | --- |\n| א | ב |"
            controller.updateDraft(draft)
            await fixture.change(change)
            let saved = await controller.save()
            XCTAssertFalse(saved)
            XCTAssertEqual(controller.phase, .conflict(.changedDocument))
            XCTAssertEqual(controller.draft?.text, draft)
            let bodies = await fixture.patchBodies()
            XCTAssertTrue(bodies.isEmpty)
            await controller.reload(.keepDraft)
            XCTAssertEqual(controller.phase, .conflict(.reviewLatest))
            XCTAssertEqual(controller.draft?.text, draft)
            XCTAssertFalse(controller.canSave)
        }
    }

    func testUnexpectedPostWriteChangeRetainsDraftWithoutRetry() async throws {
        let fixture = ManagedRichFixture(), client = try makeClient(fixture)
        let controller = ManagedNotebookDocumentController(client: client, objectID: "rich-doc")
        await controller.loadInitial()
        XCTAssertTrue(controller.beginEditing(blockID: "table"))
        let draft = "| טיוטה | נשמרת |\n| --- | --- |\n| א | ב |"
        controller.updateDraft(draft)
        await fixture.injectReadbackCorruption()
        let saved = await controller.save()
        XCTAssertFalse(saved)
        XCTAssertEqual(controller.phase, .conflict(.unverifiedWrite))
        XCTAssertEqual(controller.draft?.text, draft)
        let second = await controller.save()
        XCTAssertFalse(second)
        let bodies = await fixture.patchBodies()
        XCTAssertEqual(bodies.count, 1)
    }

    func testMalformedAndPartialNativeRowsAreRefused() async throws {
        for shape in ManagedRichFixture.Malformation.allCases {
            let client = try makeClient(ManagedRichFixture(malformed: shape))
            do {
                _ = try await client.read(objectID: "rich-doc")
                XCTFail("Accepted malformed shape \(shape)")
            } catch {
                XCTAssertEqual(error as? Client.Failure, .incompleteDocument)
            }
        }
    }

    func testUnsupportedAndLegacyOperationsCannotBroadenWrites() async throws {
        let fixture = ManagedRichFixture(), client = try makeClient(fixture)
        let snapshot = try await client.read(objectID: "rich-doc")
        for id in ["opaque", "opaque-child", "image", "orphan", "cycle-a", "missing"] {
            do {
                _ = try await client.replaceText(in: snapshot, blockID: id, text: "must not write")
                XCTFail("Edited unsupported block \(id)")
            } catch { XCTAssertEqual(error as? Client.Failure, .unsupportedBlock) }
        }
        do {
            _ = try await client.replaceParagraph(in: snapshot, blockID: "table", inlineMarkdown: "not a paragraph")
            XCTFail("Legacy paragraph API broadened")
        } catch { XCTAssertEqual(error as? Client.Failure, .unsupportedBlock) }
        do {
            _ = try await client.replaceParagraph(in: snapshot, blockID: "child", inlineMarkdown: "nested")
            XCTFail("Legacy paragraph API admitted a nested block")
        } catch { XCTAssertEqual(error as? Client.Failure, .unsupportedBlock) }
        do {
            _ = try await client.replaceText(in: snapshot, blockID: "table", text: String(repeating: "א", count: 32_769))
            XCTFail("Oversized table text admitted")
        } catch { XCTAssertEqual(error as? Client.Failure, .unsupportedBlock) }
        let bodies = await fixture.patchBodies()
        XCTAssertTrue(bodies.isEmpty)
    }
}
