import Foundation

private enum EditorProbeFailure: Error {
    case assertion(String), unexpectedRoute, injectedReadFailure, pauseTimeout
}

private actor EditorFixture {
    enum Pause: Equatable { case rendering, afterPatch }

    struct Document {
        var text: String
        var version = 1
        var paragraphAvailable = true
        var title: String
    }

    private var documents: [String: Document] = [
        "doc-a": .init(text: "שלום **עולם**", title: "מסמך א"),
        "doc-b": .init(text: "Second document", title: "Document B")
    ]
    private var requestedPause: Pause?
    private var paused = false
    private var continuation: CheckedContinuation<Void, Never>?
    private var revoked = false
    private var failNext = false
    private var invalidReceipt = false
    private(set) var writes = 0

    func validate() throws {
        if revoked { throw ManagedNotebookDocumentClient.Failure.wrongSession }
    }

    func revoke() { revoked = true }
    func failNextRead() { failNext = true }
    func useInvalidReceipt() { invalidReceipt = true }
    func pauseNext(_ point: Pause) { requestedPause = point }

    func waitUntilPaused() async throws {
        for _ in 0..<5_000 {
            if paused { return }
            try await Task.sleep(for: .milliseconds(1))
        }
        throw EditorProbeFailure.pauseTimeout
    }

    func resume() {
        let pending = continuation
        continuation = nil
        paused = false
        pending?.resume()
    }

    func changeRemote(_ text: String, objectID: String = "doc-a") {
        documents[objectID]!.text = text
        documents[objectID]!.version += 1
    }

    func removeEditableParagraph() {
        documents["doc-a"]!.paragraphAvailable = false
        documents["doc-a"]!.version += 1
    }

    private func waitIfRequested(_ point: Pause) async {
        guard requestedPause == point else { return }
        requestedPause = nil
        paused = true
        await withCheckedContinuation { continuation = $0 }
    }

    private func data(_ value: [String: Any]) throws -> Data {
        try JSONSerialization.data(withJSONObject: value)
    }

    func request(_ request: ManagedNotebookDocumentClient.Request) async throws -> Data {
        if failNext {
            failNext = false
            throw EditorProbeFailure.injectedReadFailure
        }
        let path = request.path
        let space = ["v1", "spaces", "space"]
        if path == ["v1", "pinkha", "capabilities"] {
            return try data(["contract": "pinkha-torah-native-v1",
                             "managedPlaintextDocuments": 1, "currentWriterObjectCreate": 1])
        }
        if path.count == 6 && Array(path.prefix(5)) == space + ["pinkha", "managed-documents"] {
            guard documents[path[5]] != nil else { throw EditorProbeFailure.unexpectedRoute }
            return try data(["spaceId": "space", "objectId": path[5], "managedPlaintext": true])
        }
        if path.count == 5 && Array(path.prefix(4)) == space + ["objects"] {
            guard let document = documents[path[4]] else { throw EditorProbeFailure.unexpectedRoute }
            return try data(["objectId": path[4], "record": ["id": path[4], "spaceId": "space",
                "any": ["type": "page", "name": document.title]]])
        }
        if path == space + ["query"], request.method == "POST",
           let body = request.body,
           let query = try JSONSerialization.jsonObject(with: body) as? [String: Any],
           let objectID = query["objectId"] as? String, let document = documents[objectID] {
            let records: [[String: Any]] = [
                ["id": "paragraph", "type": document.paragraphAvailable ? "paragraph" : "file",
                 "text": document.text, "nav": ["parentId": "", "pos": "a"]],
                ["id": "rich", "type": "file", "nav": ["parentId": "", "pos": "b"]],
                ["id": "nested", "type": "paragraph", "text": "Nested",
                 "nav": ["parentId": "rich", "pos": "a"]]
            ]
            return try data(["records": records, "total": records.count, "hasNext": false])
        }
        if path.count == 8, Array(path.prefix(4)) == space + ["objects"],
           Array(path.suffix(3)) == ["editor", "editor_blocks", "markdown"],
           let document = documents[path[4]] {
            let result = try data(["content": document.text, "version": "native-\(document.version)"])
            await waitIfRequested(.rendering)
            return result
        }
        if path.count == 9, Array(path.prefix(4)) == space + ["objects"],
           Array(path.suffix(4)) == ["editor", "editor_blocks", "blocks", "paragraph"],
           request.method == "PATCH", var document = documents[path[4]],
           let body = request.body,
           let patch = try JSONSerialization.jsonObject(with: body) as? [String: Any],
           patch["ifVersion"] as? String == "native-\(document.version)",
           patch["ifStartedAt"] as? String == "engine-1",
           let text = (patch["set"] as? [String: String])?["text"] {
            writes += 1
            document.text = text
            document.version += 1
            documents[path[4]] = document
            let result = try data(["recordIds": ["paragraph"], "versionId": "commit-\(writes)",
                "engineStartedAt": "engine-1",
                "editorVersion": invalidReceipt ? "unverified-version" : "native-\(document.version)"])
            await waitIfRequested(.afterPatch)
            return result
        }
        throw EditorProbeFailure.unexpectedRoute
    }
}

@main
private struct ManagedNotebookEditorAcceptance {
    @MainActor
    static func main() async throws {
        var passed = 0
        @MainActor func require(_ condition: @autoclosure () -> Bool, _ message: String) throws {
            if !condition() { throw EditorProbeFailure.assertion(message) }
        }
        @MainActor func make(_ fixture: EditorFixture) throws -> ManagedNotebookDocumentController {
            let client = try ManagedNotebookDocumentClient(
                scope: .init(accountID: "account", spaceID: "space", engineStartedAt: "engine-1", generation: UUID()),
                validateLease: { try await fixture.validate() },
                transport: { try await fixture.request($0) })
            return .init(client: client, objectID: "doc-a")
        }
        @MainActor func report(_ name: String) {
            passed += 1
            print("PASS \(name)")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            try require(controller.phase == .ready, "initial load")
            try require(controller.snapshot?.markdown == "שלום **עולם**", "Unicode read")
            try require(controller.editableBlocks.count == 1, "only top-level paragraph")
            try require(!controller.beginEditing(blockID: "rich"), "rich block refused")
            try require(!controller.beginEditing(blockID: "nested"), "nested paragraph refused")
            try require(controller.beginEditing(blockID: "paragraph"), "paragraph enabled")
            report("loaded Unicode document exposes only existing top-level paragraph")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("עברית ו-English **updated**")
            let accepted = await controller.save()
            let writes = await fixture.writes
            try require(accepted && controller.phase == .ready && controller.draft == nil, "verified save state")
            try require(controller.snapshot?.markdown == "עברית ו-English **updated**" && writes == 1, "one verified write")
            report("save clears draft only after verified Unicode readback")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("My retained draft")
            await fixture.changeRemote("Someone else's paragraph")
            let accepted = await controller.save()
            try require(!accepted && controller.phase == .conflict(.changedDocument), "stale conflict")
            try require(controller.draft?.text == "My retained draft", "stale draft retained")
            let before = await fixture.writes
            try require(before == 0, "no stale PATCH")
            await controller.reload(.keepDraft)
            try require(controller.phase == .conflict(.reviewLatest), "explicit review required")
            try require(controller.latestParagraphText == "Someone else's paragraph" && !controller.canSave, "latest visible before rebase")
            _ = await controller.save()
            let afterReload = await fixture.writes
            try require(afterReload == 0, "reload did not write")
            try require(controller.continueWithRetainedDraft() && controller.canSave, "user chooses retained draft")
            let saved = await controller.save()
            let total = await fixture.writes
            try require(saved && total == 1, "only explicit later save writes")
            report("conflict retains draft and requires read plus explicit review before a new write")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Possibly committed")
            await fixture.useInvalidReceipt()
            _ = await controller.save()
            try require(controller.phase == .conflict(.unverifiedWrite), "uncertain ACK")
            try require(controller.draft?.text == "Possibly committed" && !controller.canSave, "uncertain draft retained")
            _ = await controller.save()
            let writes = await fixture.writes
            try require(writes == 1, "uncertain write not retried")
            await controller.reload(.keepDraft)
            try require(controller.phase == .conflict(.reviewLatest), "readback does not automatically discard")
            _ = controller.continueWithRetainedDraft()
            try require(controller.draft?.text == "Possibly committed" && !controller.canSave, "matching remote text needs no duplicate write")
            report("unverified ACK retains draft and no automatic or duplicate write occurs")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await fixture.pauseNext(.rendering)
            let oldRead = Task { @MainActor in await controller.loadInitial() }
            try await fixture.waitUntilPaused()
            let changed = await controller.openDocument("doc-b")
            try require(changed && controller.snapshot?.objectID == "doc-b", "new document loaded")
            await fixture.resume()
            await oldRead.value
            try require(controller.objectID == "doc-b" && controller.snapshot?.markdown == "Second document", "late old read ignored")
            report("document switch rejects delayed old response")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await fixture.pauseNext(.rendering)
            let oldRead = Task { @MainActor in await controller.loadInitial() }
            try await fixture.waitUntilPaused()
            controller.invalidateSession()
            await fixture.revoke()
            await fixture.resume()
            await oldRead.value
            try require(controller.phase == .unavailable(.sessionInvalidated) && controller.snapshot == nil, "invalidated read ignored")
            try require(!controller.canReload && !controller.beginEditing(blockID: "paragraph"), "session cannot resume")
            report("session invalidation rejects delayed read and disables editing")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Draft during invalidation")
            await fixture.pauseNext(.afterPatch)
            let saving = Task { @MainActor in await controller.save() }
            try await fixture.waitUntilPaused()
            controller.invalidateSession()
            await fixture.revoke()
            await fixture.resume()
            let accepted = await saving.value
            let writes = await fixture.writes
            try require(!accepted && writes == 1, "dispatched write not reported current")
            try require(controller.phase == .unavailable(.sessionInvalidated), "old completion cannot reactivate")
            try require(controller.draft?.text == "Draft during invalidation" && !controller.canSave, "draft retained while disabled")
            report("invalidated in-flight write cannot clear draft or reactivate old session")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Single submitted write")
            await fixture.pauseNext(.afterPatch)
            let saving = Task { @MainActor in await controller.save() }
            try await fixture.waitUntilPaused()
            let repeated = await controller.save()
            let navigated = await controller.openDocument("doc-b", discardingDraft: true)
            try require(!repeated && !navigated && controller.phase == .saving, "pending write gates actions")
            await fixture.resume()
            let accepted = await saving.value
            let writes = await fixture.writes
            try require(accepted && writes == 1, "one pending save")
            report("repeated save and navigation are blocked while a write is pending")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Keep through failed reload")
            await fixture.failNextRead()
            await controller.reload(.keepDraft)
            try require(controller.phase == .unavailable(.temporarilyUnavailable), "failed reload unavailable")
            try require(controller.draft?.text == "Keep through failed reload" && !controller.canSave, "failed reload retains draft")
            controller.discardDraft()
            try require(controller.draft == nil && controller.phase == .unavailable(.temporarilyUnavailable), "discard is not successful read evidence")
            try require(!controller.beginEditing(blockID: "paragraph"), "stale snapshot not re-enabled")
            report("failed reload retains draft and discard cannot revive an unavailable snapshot")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            let oversized = String(repeating: "א", count: 32_769)
            controller.updateDraft(oversized)
            try require(controller.draftExceedsLimit && !controller.canSave, "UTF-8 quota")
            _ = await controller.save()
            let writes = await fixture.writes
            try require(controller.draft?.text == oversized && writes == 0, "oversized input preserved without write")
            report("UTF-8 paragraph limit disables save without truncating draft")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Keep even if block changes type")
            await fixture.removeEditableParagraph()
            await controller.reload(.keepDraft)
            try require(controller.phase == .conflict(.paragraphUnavailable), "unsupported replacement block")
            try require(controller.draft?.text == "Keep even if block changes type", "lost-block draft retained")
            try require(!controller.continueWithRetainedDraft() && !controller.canSave, "cannot rewrite rich block")
            report("removed or changed paragraph keeps draft without overwriting another block type")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Unsaved navigation draft")
            let refused = await controller.openDocument("doc-b")
            try require(!refused && controller.objectID == "doc-a" && controller.draft?.text == "Unsaved navigation draft", "dirty navigation choice")
            let accepted = await controller.openDocument("doc-b", discardingDraft: true)
            try require(accepted && controller.objectID == "doc-b" && controller.draft == nil, "explicit discard navigation")
            report("dirty document switch requires explicit discard choice")
        }

        do {
            let fixture = EditorFixture(), controller = try make(fixture)
            await controller.loadInitial()
            _ = controller.beginEditing(blockID: "paragraph")
            controller.updateDraft("Lease revoked draft")
            await fixture.revoke()
            _ = await controller.save()
            let writes = await fixture.writes
            try require(controller.phase == .unavailable(.sessionInvalidated) && writes == 0, "revoked lease")
            try require(controller.draft?.text == "Lease revoked draft" && !controller.canSave, "revoked draft retained")
            report("client lease revocation disables controller before any write")
        }

        print("RESULT \(passed) PASS, 0 FAIL — fixture controller acceptance; no native runtime/app E2E claim")
    }
}
