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

    func testCopyStagingKeepsDestinationAndSelectedContents() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-copy-test-" + UUID().uuidString)
        let a = root.appendingPathComponent("A"), b = root.appendingPathComponent("B")
        for url in [a, b] { try fm.createDirectory(at: url, withIntermediateDirectories: true) }
        let selected = root.appendingPathComponent("Selected.md")
        try "Selected body".write(to: selected, atomically: true, encoding: .utf8)
        let suite = "notes-copy-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let entered = expectation(description: "Selected note reader entered staging")
        let proceed = DispatchSemaphore(value: 0)
        defer { proceed.signal() }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [], readMarkdown: { url in
                entered.fulfill()
                guard proceed.wait(timeout: .now() + 10) == .success else { throw CocoaError(.userCancelled) }
                return try String(contentsOf: url, encoding: .utf8)
            })
        try service.chooseDestination(a)
        let copy = Task { try await service.enqueueCopy(of: selected, title: "Selected title", requestID: UUID().uuidString) }
        await fulfillment(of: [entered], timeout: 10)
        XCTAssertTrue(service.isRunning)
        XCTAssertThrowsError(try service.chooseDestination(b))
        proceed.signal()
        try await copy.value
        XCTAssertFalse(service.isRunning)
        let pending = try await service.pending()
        XCTAssertEqual(pending.count, 1)
        XCTAssertEqual(pending.first?.title, "Selected title")
        XCTAssertEqual(pending.first?.markdown, "Selected body")
        try service.chooseDestination(b)
        let otherPending = try await service.pending()
        XCTAssertTrue(otherPending.isEmpty)
    }

    func testAppendResolvesSelectedDocumentInCurrentDestination() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-append-test-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let suite = "notes-append-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        _ = try await service.synchronize(.init(notes: [
            .init(id: "first", title: "First", markdown: "First body", legacyCreatedAt: "2026-11-30T12:00:00.000Z"),
            .init(id: "second", title: "Second", markdown: "Second body", legacyCreatedAt: "2026-11-30T12:01:00.000Z")
        ]))
        let first = destination.appendingPathComponent("First.md")
        let second = destination.appendingPathComponent("Second.md")
        let previouslyDisplayedSource = try await service.sourceID(for: first)
        let selectedSource = try await service.sourceID(for: second)
        XCTAssertNotNil(selectedSource)
        XCTAssertNotEqual(previouslyDisplayedSource, selectedSource)
        try await service.enqueueAppend(to: second, title: "Second", markdown: "Append to second", requestID: UUID().uuidString)
        let pending = try await service.pending()
        XCTAssertEqual(pending.count, 1)
        XCTAssertEqual(pending.first?.sourceNoteID, selectedSource)
        XCTAssertEqual(pending.first?.title, "Second")
        XCTAssertEqual(pending.first?.markdown, "Append to second")
        XCTAssertFalse(service.isRunning)
    }

    func testAppendRejectsUnmanagedSelectionAndReleasesBusyState() async throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("notes-unmanaged-test-" + UUID().uuidString)
        let destination = root.appendingPathComponent("Notes")
        try fm.createDirectory(at: destination, withIntermediateDirectories: true)
        let selected = root.appendingPathComponent("Unmanaged.md")
        try "Keep this body".write(to: selected, atomically: true, encoding: .utf8)
        let suite = "notes-unmanaged-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite); try? fm.removeItem(at: root) }
        let service = AppleNotesSyncService(defaults: defaults, stateRoot: root.appendingPathComponent("State"),
            bookmarkCreationOptions: [], bookmarkResolutionOptions: [])
        try service.chooseDestination(destination)
        do {
            try await service.enqueueAppend(to: selected, title: "Unmanaged", markdown: "Must not queue", requestID: UUID().uuidString)
            XCTFail("An unmanaged selection must never append to a previously displayed source")
        } catch AppleNotesSyncEngine.Failure.invalid { }
        XCTAssertFalse(service.isRunning)
        let pending = try await service.pending()
        XCTAssertTrue(pending.isEmpty)
        XCTAssertEqual(try String(contentsOf: selected, encoding: .utf8), "Keep this body")
    }
}
