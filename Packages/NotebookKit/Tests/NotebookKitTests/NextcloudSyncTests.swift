import XCTest
@testable import NotebookKit

final class NextcloudSyncTests: XCTestCase {
    private var base: URL!
    private var root: URL { base.appendingPathComponent("Notes", isDirectory: true) }
    private var state: URL { base.appendingPathComponent("State/sync.json") }

    override func setUpWithError() throws {
        base = FileManager.default.temporaryDirectory.appendingPathComponent("NextcloudTests-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
    }

    override func tearDownWithError() throws { try FileManager.default.removeItem(at: base) }

    private func put(_ path: String, _ text: String) throws {
        let url = root.appendingPathComponent(path)
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try Data(text.utf8).write(to: url, options: .atomic)
    }

    private func text(_ path: String) throws -> String { try String(contentsOf: root.appendingPathComponent(path), encoding: .utf8) }

    func testFirstImportThenIncrementalRoundTrip() async throws {
        let remote = MemoryNextcloud(["One.md": "one"])
        let engine = NextcloudSyncEngine()
        let first = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(first.downloaded, 1)
        XCTAssertEqual(try text("One.md"), "one")
        try put("One.md", "local edit")
        let second = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(second.uploaded, 1)
        let serverText = await remote.text("One.md")
        XCTAssertEqual(serverText, "local edit")
        await remote.change("One.md", to: "remote edit")
        let third = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(third.downloaded, 1)
        XCTAssertEqual(try text("One.md"), "remote edit")
        let fourth = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(fourth.unchanged, 1)
        XCTAssertEqual(fourth.downloaded + fourth.uploaded, 0)
    }

    func testBothChangedKeepsBothAndDoesNotRepeatConflictCopies() async throws {
        let remote = MemoryNextcloud(["One.md": "original"])
        let engine = NextcloudSyncEngine()
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        try put("One.md", "local edit")
        await remote.change("One.md", to: "server edit")
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        let conflict = try XCTUnwrap(report.conflicts.first)
        XCTAssertEqual(try text("One.md"), "local edit")
        XCTAssertEqual(try text(conflict.copyPath), "server edit")
        let repeated = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(repeated.conflicts, report.conflicts)
        let remoteFiles = await remote.paths()
        XCTAssertEqual(remoteFiles, ["One.md"], "recovery files must never upload as ordinary notes")
        try await engine.resolve(conflict, keeping: .local, remote: remote, localRoot: root, stateURL: state)
        let resolved = await remote.text("One.md")
        XCTAssertEqual(resolved, "local edit")
        XCTAssertEqual(try text(conflict.copyPath), "server edit", "resolution preserves a recovery copy")
    }

    func testInitialNameCollisionNeverOverwritesEitherVersion() async throws {
        try put("One.md", "my existing note")
        let remote = MemoryNextcloud(["One.md": "different remote note"])
        let report = try await NextcloudSyncEngine().synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(report.conflicts.count, 1)
        XCTAssertEqual(try text("One.md"), "my existing note")
        let unchanged = await remote.text("One.md")
        XCTAssertEqual(unchanged, "different remote note")
    }

    func testServerResolutionKeepsLocalRecoveryCopy() async throws {
        try put("One.md", "my existing note")
        let remote = MemoryNextcloud(["One.md": "different remote note"])
        let engine = NextcloudSyncEngine()
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        try await engine.resolve(XCTUnwrap(report.conflicts.first), keeping: .server, remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(try text("One.md"), "different remote note")
        let names = try FileManager.default.contentsOfDirectory(atPath: root.path)
        let contents = try names.map(text)
        XCTAssertTrue(contents.contains("my existing note"))
    }

    func testDeletedItemsAreNeitherDeletedNorResurrected() async throws {
        let remote = MemoryNextcloud(["LocalDelete.md": "one", "ServerDelete.md": "two"])
        let engine = NextcloudSyncEngine()
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        try FileManager.default.removeItem(at: root.appendingPathComponent("LocalDelete.md"))
        await remote.remove("ServerDelete.md")
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(report.missing, 2)
        XCTAssertFalse(FileManager.default.fileExists(atPath: root.appendingPathComponent("LocalDelete.md").path))
        XCTAssertEqual(try text("ServerDelete.md"), "two")
        let paths = await remote.paths()
        XCTAssertEqual(paths, ["LocalDelete.md"])
    }

    func testNestedAttachmentsUploadWithFolders() async throws {
        try put("Projects/One.md", "![](.assets/picture.png)")
        try put("Projects/.assets/picture.png", "image fixture")
        let remote = MemoryNextcloud([:])
        let report = try await NextcloudSyncEngine().synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(report.uploaded, 2)
        let folders = await remote.folders()
        XCTAssertTrue(folders.contains("Projects/.assets"))
    }

    func testInterruptedRunResumesFromCheckpoint() async throws {
        let remote = MemoryNextcloud(["A.md": "first", "B.md": "second"])
        await remote.failReadOnce("B.md")
        let engine = NextcloudSyncEngine()
        do { _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state); XCTFail("expected interruption") }
        catch NextcloudError.http(503) {}
        let manifest = try NextcloudSyncEngine.load(state)
        XCTAssertNotNil(manifest.files["A.md"])
        XCTAssertNil(manifest.files["B.md"])
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(report.unchanged, 1)
        XCTAssertEqual(report.downloaded, 1)
    }

    func testRemoteChangedBetweenListingAndWriteCannotBeClobbered() async throws {
        let remote = MemoryNextcloud(["One.md": "original"])
        let engine = NextcloudSyncEngine()
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        try put("One.md", "local edit")
        await remote.raceNextWrite()
        do { _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state); XCTFail("expected conditional failure") }
        catch NextcloudError.changed {}
        let server = await remote.text("One.md")
        XCTAssertEqual(server, "concurrent server edit")
        XCTAssertEqual(try text("One.md"), "local edit")
    }

    func testLocalEditDuringDownloadBecomesConflict() async throws {
        let remote = MemoryNextcloud(["One.md": "original"])
        let engine = NextcloudSyncEngine()
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        await remote.change("One.md", to: "server edit")
        let local = root.appendingPathComponent("One.md")
        await remote.beforeNextRead { try Data("typed while downloading".utf8).write(to: local, options: .atomic) }
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertEqual(report.conflicts.count, 1)
        XCTAssertEqual(try text("One.md"), "typed while downloading")
        XCTAssertEqual(try text(XCTUnwrap(report.conflicts.first).copyPath), "server edit")
    }

    func testSymlinksCannotReadOrWriteOutsideSelectedFolder() async throws {
        let elsewhere = base.appendingPathComponent("private.txt")
        try Data("private".utf8).write(to: elsewhere)
        try FileManager.default.createSymbolicLink(at: root.appendingPathComponent("alias.md"), withDestinationURL: elsewhere)
        do { _ = try await NextcloudSyncEngine().synchronize(remote: MemoryNextcloud([:]), localRoot: root, stateURL: state); XCTFail("expected symlink refusal") }
        catch NextcloudError.unsafeFile {}
        XCTAssertEqual(try String(contentsOf: elsewhere, encoding: .utf8), "private")
    }

    func testCaseAliasesAreRejectedBeforeMutating() async throws {
        let remote = MemoryNextcloud(["One.md": "one", "one.md": "two"])
        do { _ = try await NextcloudSyncEngine().synchronize(remote: remote, localRoot: root, stateURL: state); XCTFail("expected collision refusal") }
        catch NextcloudError.unsafePath {}
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: root.path), [])
    }

    func testStaleConflictResolutionCannotReplaceNewRemoteEdit() async throws {
        try put("One.md", "local")
        let remote = MemoryNextcloud(["One.md": "remote"])
        let engine = NextcloudSyncEngine()
        let report = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        await remote.change("One.md", to: "remote again")
        do { try await engine.resolve(XCTUnwrap(report.conflicts.first), keeping: .local, remote: remote, localRoot: root, stateURL: state); XCTFail("expected stale conflict") }
        catch NextcloudError.changed {}
        let server = await remote.text("One.md")
        XCTAssertEqual(server, "remote again")
    }

    func testEmptyFoldersSyncWithoutResurrectingDeletedFolders() async throws {
        try FileManager.default.createDirectory(at: root.appendingPathComponent("Local empty"), withIntermediateDirectories: true)
        let remote = MemoryNextcloud([:])
        try await remote.makeDirectory("Remote empty")
        let engine = NextcloudSyncEngine()
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertTrue(FileManager.default.fileExists(atPath: root.appendingPathComponent("Remote empty").path))
        let folders = await remote.folders()
        XCTAssertTrue(folders.contains("Local empty"))
        try FileManager.default.removeItem(at: root.appendingPathComponent("Remote empty"))
        _ = try await engine.synchronize(remote: remote, localRoot: root, stateURL: state)
        XCTAssertFalse(FileManager.default.fileExists(atPath: root.appendingPathComponent("Remote empty").path))
    }
}

private actor MemoryNextcloud: NextcloudRemote {
    private var values: [String: Data]
    private var tags: [String: Int]
    private var directories: Set<String> = [""]
    private var failingRead: String?
    private var race = false
    private var beforeRead: (@Sendable () throws -> Void)?

    init(_ values: [String: String]) {
        self.values = values.mapValues { Data($0.utf8) }
        tags = values.mapValues { _ in 1 }
        for path in values.keys {
            let parts = path.split(separator: "/")
            for n in 1..<parts.count { directories.insert(parts.prefix(n).joined(separator: "/")) }
        }
    }

    func text(_ path: String) -> String? { values[path].flatMap { String(data: $0, encoding: .utf8) } }
    func paths() -> [String] { values.keys.sorted() }
    func folders() -> Set<String> { directories }
    func change(_ path: String, to text: String) { values[path] = Data(text.utf8); tags[path, default: 0] += 1 }
    func remove(_ path: String) { values.removeValue(forKey: path); tags.removeValue(forKey: path) }
    func failReadOnce(_ path: String) { failingRead = path }
    func raceNextWrite() { race = true }
    func beforeNextRead(_ work: @escaping @Sendable () throws -> Void) { beforeRead = work }
    private func tag(_ path: String) -> String { "\"\(tags[path] ?? 0)\"" }
    private func parent(_ path: String) -> String { path.split(separator: "/").dropLast().joined(separator: "/") }

    func list(_ path: String) async throws -> [WebDAVEntry] {
        guard directories.contains(path) else { throw NextcloudError.notFolder }
        let folders = directories.filter { $0 != path && parent($0) == path }.map { WebDAVEntry(path: $0, isDirectory: true) }
        let files = values.keys.filter { parent($0) == path }.map { WebDAVEntry(path: $0, isDirectory: false, etag: tag($0), size: Int64(values[$0]!.count)) }
        return folders + files
    }

    func read(_ path: String, etag: String) async throws -> Data {
        if failingRead == path { failingRead = nil; throw NextcloudError.http(503) }
        if let work = beforeRead { beforeRead = nil; try work() }
        guard etag == tag(path), let data = values[path] else { throw NextcloudError.changed }
        return data
    }

    func write(_ data: Data, path: String, etag: String?) async throws -> String {
        if race { race = false; change(path, to: "concurrent server edit") }
        guard let etag else {
            guard values[path] == nil else { throw NextcloudError.changed }
            values[path] = data
            tags[path] = 1
            return tag(path)
        }
        guard etag == tag(path), values[path] != nil else { throw NextcloudError.changed }
        values[path] = data
        tags[path, default: 0] += 1
        return tag(path)
    }

    func makeDirectory(_ path: String) async throws { directories.insert(path) }
}
