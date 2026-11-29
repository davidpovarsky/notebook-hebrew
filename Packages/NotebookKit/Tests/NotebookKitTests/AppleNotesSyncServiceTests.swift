import XCTest
import Foundation
@testable import NotebookKit

@MainActor
final class AppleNotesSyncServiceTests: XCTestCase {
    func testStagingHoldsConnectionAndPreventsConfigurationSwitch() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-service-test-" + UUID().uuidString)
        let source = root.appendingPathComponent("Export"), a = root.appendingPathComponent("A"), b = root.appendingPathComponent("B")
        for url in [source, a, b] { try fm.createDirectory(at: url, withIntermediateDirectories: true) }
        let suite = "notes-service-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let entered = expectation(description: "Export reader entered staging")
        let proceed = DispatchSemaphore(value: 0)
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: []) { _ in
            entered.fulfill()
            guard proceed.wait(timeout: .now() + 10) == .success else { throw CocoaError(.userCancelled) }
            return .init(notes: [.init(id: "note", title: "Note", markdown: "A content")])
        }
        try service.chooseDestination(a)
        try service.chooseSource(source)
        let sync = Task { try await service.synchronizeExports() }
        await fulfillment(of: [entered], timeout: 10)
        XCTAssertTrue(service.isRunning)
        XCTAssertThrowsError(try service.chooseDestination(b))
        XCTAssertThrowsError(try service.chooseSource(b))
        proceed.signal()
        try await sync.value
        XCTAssertFalse(service.isRunning)
        XCTAssertEqual(service.destinationName, "A")
        XCTAssertEqual(try String(contentsOf: a.appendingPathComponent("Note.md"), encoding: .utf8), "A content")
        XCTAssertTrue(try fm.contentsOfDirectory(atPath: b.path).isEmpty)
    }

    func testReturningToDestinationAndCanonicalAliasesReuseItsCheckpoint() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-service-test-" + UUID().uuidString)
        let a = root.appendingPathComponent("A"), b = root.appendingPathComponent("B")
        for url in [a, b] { try fm.createDirectory(at: url, withIntermediateDirectories: true) }
        let suite = "notes-service-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(a)
        _ = try await service.synchronize(.init(notes: [.init(id: "n", title: "Note", markdown: "one")]))
        try service.chooseDestination(b)
        try service.chooseDestination(a.resolvingSymlinksInPath())
        _ = try await service.synchronize(.init(notes: [.init(id: "n", title: "Note", markdown: "two")]))
        XCTAssertEqual(try fm.contentsOfDirectory(atPath: a.path).filter { $0.hasSuffix(".md") }, ["Note.md"])
        XCTAssertEqual(try String(contentsOf: a.appendingPathComponent("Note.md"), encoding: .utf8), "two")
        XCTAssertThrowsError(try service.chooseSource(a))
        let nested = a.appendingPathComponent("Export")
        try fm.createDirectory(at: nested, withIntermediateDirectories: true)
        XCTAssertThrowsError(try service.chooseSource(nested))
    }
}
