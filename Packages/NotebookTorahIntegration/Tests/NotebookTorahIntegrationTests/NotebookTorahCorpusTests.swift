import Foundation
import PinkhaKit
import PinkhaSharedTorah
import SQLite3
import TorahInspectorCore
import XCTest
@testable import NotebookTorahIntegration

/// The original reader over a library of two books that the test writes. The search index is only its manifests here,
/// so opening it with the engine isn't covered.
@MainActor
final class NotebookTorahCorpusTests: XCTestCase {
    func testTextAndLinksComeFromTheInstalledLibraryAlone() async throws {
        let library = try await LibraryFixture.make()
        defer { library.remove() }
        let (owner, network) = try makeOwner(library.paths)
        let runtime = owner.runtime()

        XCTAssertEqual(runtime.sourceOptions.map(\.id), ["otzaria", "sefaria"])
        let selection = try await runtime.resolveSource("ספר מקור")
        XCTAssertEqual(selection.providerID, "otzaria")
        let document = try await runtime.repository.document(for: selection)
        XCTAssertEqual(document.segments.map(\.text), ["בראשית ברא", "שלום"])
        let links = try await runtime.repository.links(for: selection)
        XCTAssertEqual(links.map(\.workTitle), ["פירוש"])
        XCTAssertEqual(links.map(\.hebrewText), ["פירוש ראשון"])

        let availability = try await owner.corpusAvailability()
        XCTAssertEqual(availability.status, .ready)
        XCTAssertEqual(availability.generation?.databaseReleaseTag, LibraryFixture.release)
        let requests = await network.count
        XCTAssertEqual(requests, 0)
        await owner.invalidateAndDrain()
    }

    /// Library v44's index has schema 3. A kit pin from before d2944ba refuses it, and then nothing opens.
    func testLibraryWithAnotherIndexSchemaIsRefused() async throws {
        let library = try await LibraryFixture.make(indexSchema: 2)
        defer { library.remove() }
        do {
            _ = try await NotebookTorahCorpus.open(library.paths, withSearch: false)
            XCTFail("An index the engine can't open must not be accepted.")
        } catch {
            XCTAssertEqual(error as? NotebookTorahCorpusError, .incompatible)
        }
    }

    func testMissingLibraryIsReportedAndNotLookedUpOnline() async throws {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: root) }
        let (owner, network) = try makeOwner(TorahCorpusPaths(rootURL: root))
        let runtime = owner.runtime()

        XCTAssertEqual(runtime.sourceOptions.map(\.id), ["sefaria", "otzaria"])
        let local = try XCTUnwrap(runtime.sourceOptions.first { $0.id == "otzaria" })
        do {
            _ = try await local.resolve("בראשית")
            XCTFail("There is no library to read.")
        } catch {
            XCTAssertEqual(error.localizedDescription, NotebookTorahCorpusError.notInstalled.localizedDescription)
        }
        let requests = await network.count
        XCTAssertEqual(requests, 0)
        await owner.invalidateAndDrain()
    }

    func testSearchWithoutTheEngineIsNotOffered() async throws {
        let library = try await LibraryFixture.make()
        defer { library.remove() }
        let opened = try await NotebookTorahCorpus.open(library.paths, withSearch: false)
        XCTAssertEqual(opened.registrations.map(\.descriptor.id), ["otzaria"])
        XCTAssertFalse(opened.registrations[0].descriptor.capabilities.contains(.search))
        await opened.retire()
    }

    /// Kept as a cancellation, an opening iOS cut short failed Sefaria as well until the app was started again.
    func testAnInterruptedOpeningIsReportedAndTriedAgain() async throws {
        let library = try await LibraryFixture.make()
        defer { library.remove() }
        let openings = Counter(), network = NetworkWitness()
        let paths = library.paths
        let owner = try NotebookSharedTorahSourceOwner(localRuntime: {
            guard await openings.next() > 1 else {
                return try await NotebookTorahReading.run { throw CancellationError() }
            }
            return try await NotebookTorahCorpus.open(paths, withSearch: false)
        }, transport: network, isCorpusInstalled: { true })
        do {
            _ = try await owner.corpusAvailability()
            XCTFail("The library wasn't opened.")
        } catch {
            XCTAssertEqual(error.localizedDescription, NotebookTorahCorpusError.interrupted.localizedDescription)
        }
        let status = try await owner.sources.prepare()
        XCTAssertEqual(status.providerIDs, ["sefaria"])
        let availability = try await owner.corpusAvailability()
        XCTAssertEqual(availability.status, .ready)
        await owner.invalidateAndDrain()
    }

    func testOnlyAReadCutShortIsInterruptedAndNotOneGivenUp() async {
        do {
            try await NotebookTorahReading.run { throw CancellationError() }
            XCTFail("The read was cut short.")
        } catch {
            XCTAssertEqual(error as? NotebookTorahCorpusError, .interrupted)
        }
        let givenUp = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            try await NotebookTorahReading.run { try Task.checkCancellation(); throw CancellationError() }
        }
        do {
            try await givenUp.value
            XCTFail("The read was given up.")
        } catch {
            XCTAssertTrue(error is CancellationError)
        }
    }

    func testSefariaDoesNotWaitForTheLibraryToOpen() async throws {
        let held = NotebookTorahGate(), network = NetworkWitness()
        let owner = try NotebookSharedTorahSourceOwner(localRuntime: {
            await held.pass()
            throw NotebookTorahCorpusError.notInstalled
        }, transport: network, isCorpusInstalled: { true })
        let runtime = owner.runtime()
        let sefaria = try XCTUnwrap(runtime.sourceOptions.first { $0.id == "sefaria" })
        let verify = try XCTUnwrap(runtime.verifyTransfer)
        let answered = expectation(description: "Sefaria answered")
        let asked = Task { @MainActor in
            _ = try? await sefaria.resolve("Genesis 1:1")
            // Inserting a quotation has its text read again, by the same service.
            _ = try? await verify(.init(providerID: "sefaria", canonicalRef: "Genesis 1:1", hebrewRef: nil, text: "בראשית"))
            answered.fulfill()
        }
        await fulfillment(of: [answered], timeout: 20)
        let requests = await network.count
        XCTAssertGreaterThan(requests, 0)
        let registered = await owner.sources.registry.descriptors()
        XCTAssertEqual(registered.map(\.id), ["sefaria"])
        await held.open()
        await asked.value
        await owner.invalidateAndDrain()
    }

    func testSearchFromTheLibraryNeverReachesSefaria() async throws {
        let library = try await LibraryFixture.make()
        defer { library.remove() }
        let (owner, network) = try makeOwner(library.paths)
        let runtime = owner.runtime()
        let selection = try await runtime.resolveSource("ספר מקור")
        XCTAssertFalse(runtime.searchAllowsNetwork(from: selection))
        XCTAssertTrue(runtime.searchAllowsNetwork(from: .init(providerID: "sefaria", canonicalRef: "Genesis 1")))
        XCTAssertFalse(owner.runtime(allowOnlineSources: false)
            .searchAllowsNetwork(from: .init(providerID: "sefaria", canonicalRef: "Genesis 1")))
        XCTAssertEqual(runtime.searchesDevice, NotebookTorahCorpus.hasSearchEngine)
        let found = try await owner.sources.registry.search(.init(query: "מילים שהוקלדו",
            allowNetwork: runtime.searchAllowsNetwork(from: selection)))
        XCTAssertEqual(found.failures.map(\.error), [.networkDisabled("sefaria")])
        let requests = await network.count
        XCTAssertEqual(requests, 0)
        await owner.invalidateAndDrain()
    }

    private func makeOwner(_ paths: TorahCorpusPaths) throws -> (NotebookSharedTorahSourceOwner, NetworkWitness) {
        let network = NetworkWitness()
        let sources = try PinkhaSharedTorahService(localRuntime: {
            try await NotebookTorahCorpus.open(paths, withSearch: false)
        }, transport: network)
        return (NotebookSharedTorahSourceOwner(sources: sources,
            isCorpusInstalled: { NotebookTorahCorpus.isInstalled(at: paths) }), network)
    }
}

private actor NetworkWitness: TorahHTTPTransport {
    private(set) var count = 0

    func data(for request: URLRequest) async throws -> (Data, HTTPURLResponse) {
        count += 1
        throw URLError(.notConnectedToInternet)
    }
}

private actor Counter {
    private var count = 0

    func next() -> Int {
        count += 1
        return count
    }
}

private struct LibraryFixture {
    static let release = "notebook-fixture"
    let paths: TorahCorpusPaths

    func remove() { try? FileManager.default.removeItem(at: paths.rootURL) }

    static func make(indexSchema: Int = 3) async throws -> LibraryFixture {
        let root = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        let paths = try TorahCorpusPaths(rootURL: root)
        for folder in [paths.zayitIndexURL, paths.lexicalDatabaseURL.deletingLastPathComponent()] {
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        }
        try execute("""
        CREATE TABLE category(id INTEGER PRIMARY KEY,parentId INTEGER,title TEXT,level INTEGER,orderIndex INTEGER);
        INSERT INTO category VALUES(1,NULL,'תורה',0,0);
        CREATE TABLE book(id INTEGER PRIMARY KEY,title TEXT,categoryId INTEGER,orderIndex INTEGER,totalLines INTEGER,
          heShortDesc TEXT,filePath TEXT,fileType TEXT,isBaseBook INTEGER,hasTeamim INTEGER,hasNekudot INTEGER,
          hasTargumConnection INTEGER,hasReferenceConnection INTEGER,hasSourceConnection INTEGER,
          hasCommentaryConnection INTEGER,hasOtherConnection INTEGER);
        INSERT INTO book VALUES(1,'ספר מקור',1,0,2,NULL,'source.txt','txt',1,0,0,0,0,0,1,0);
        INSERT INTO book VALUES(2,'פירוש',1,1,1,NULL,'commentary.txt','txt',0,0,0,0,0,0,1,0);
        CREATE TABLE line(id INTEGER PRIMARY KEY,bookId INTEGER,lineIndex INTEGER,heRef TEXT,content BLOB);
        INSERT INTO line VALUES(10,1,0,'מקור א','בראשית ברא'),(11,1,1,'מקור ב','שלום'),(20,2,0,'פירוש א','פירוש ראשון');
        CREATE TABLE tocText(id INTEGER PRIMARY KEY,text TEXT);
        INSERT INTO tocText VALUES(1,'פתיחה');
        CREATE TABLE tocEntry(id INTEGER PRIMARY KEY,bookId INTEGER,parentId INTEGER,textId INTEGER,level INTEGER,
                              lineId INTEGER,hasChildren INTEGER);
        INSERT INTO tocEntry VALUES(1,1,NULL,1,0,10,0);
        CREATE TABLE connection_type(id INTEGER PRIMARY KEY,name TEXT);
        INSERT INTO connection_type VALUES(1,'COMMENTARY');
        CREATE TABLE link(id INTEGER PRIMARY KEY,sourceLineId INTEGER,targetLineId INTEGER,sourceBookId INTEGER,
                          targetBookId INTEGER,connectionTypeId INTEGER);
        INSERT INTO link VALUES(1,10,20,1,2,1);
        """, in: paths.databaseURL)
        try execute("CREATE TABLE lexical_fixture(id INTEGER PRIMARY KEY);", in: paths.lexicalDatabaseURL)

        let bytes = try Data(contentsOf: paths.databaseURL).count
        let digest = try await TorahCorpusAccess.sha256(paths.databaseURL)
        let archive = String(repeating: "a", count: 64)
        try write(["profileID": "production", "profileVersion": 1, "releaseTag": release,
                   "databaseFileSize": bytes, "digest": "sha256:" + archive], to: paths.databaseManifestURL)
        try write([
            "manifestSchemaVersion": 1, "profileID": "production", "profileVersion": 1,
            "artifactIdentity": "notebook-fixture-index", "component": "zayitIndex",
            "requiredDatabase": ["releaseTag": release, "compressedAssetSHA256": archive,
                                 "canonicalSHA256": digest, "bytes": bytes],
            "engine": ["indexSchemaVersion": indexSchema], "counts": ["documents": 3],
            "stableBookIdentity": ["field": "book.filePath", "fallback": "book:<numeric-id>"],
            "sharedLexicalDatabase": ["sha256": try await TorahCorpusAccess.sha256(paths.lexicalDatabaseURL),
                                      "bytes": try Data(contentsOf: paths.lexicalDatabaseURL).count]
        ], to: paths.zayitManifestURL)
        try write(["schema_version": indexSchema, "database_sha256": digest, "index_documents": 3],
                  to: paths.zayitMetadataURL)
        try write(["schema": [["name": "text"]], "segments": [["segment_id": "fixture"]]],
                  to: paths.zayitIndexURL.appendingPathComponent("meta.json"))
        return LibraryFixture(paths: paths)
    }

    private static func execute(_ sql: String, in file: URL) throws {
        var database: OpaquePointer?
        defer { sqlite3_close(database) }
        guard sqlite3_open(file.path, &database) == SQLITE_OK,
              sqlite3_exec(database, sql, nil, nil, nil) == SQLITE_OK else {
            throw CocoaError(.fileWriteUnknown)
        }
    }

    private static func write(_ object: [String: Any], to file: URL) throws {
        try JSONSerialization.data(withJSONObject: object).write(to: file)
    }
}
