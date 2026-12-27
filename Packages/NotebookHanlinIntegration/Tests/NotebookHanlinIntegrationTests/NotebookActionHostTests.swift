#if os(iOS)
import Foundation
import HanlinAgentCore
import HanlinHostContracts
import XCTest
@testable import NotebookHanlinIntegration

@MainActor
final class NotebookActionHostTests: XCTestCase {
    private final class Note {
        var text = "original"
        var writes = 0
        var allowed = true
    }

    func testDispatcherSharesNativeActionsAndRechecksDeviceScope() async throws {
        let note = Note()
        let host = NotebookActionHost(read: { note.text }, create: { text, authorize in
            guard authorize() else { throw HanlinHostError.denied }
            note.writes += 1
            note.text = text
        })
        try await host.createNote("מחברת")
        let session = try NotebookActionHost.session()
        host.external = (session, { note.allowed })
        let catalog = try await host.catalog(for: session.context)
        XCTAssertEqual(catalog.tools.map(\.route.alias), ["read_current_note", "create_note"])
        XCTAssertEqual(catalog.tools.map(\.writeGuarantee), [.readOnly, .independentObjectCreation])
        let read = try await host.dispatcher.dispatch(alias: "read_current_note", argumentsJSON: "{}",
            providerCallID: "one", runID: UUID(), step: 0, session: session, catalog: catalog, limits: .init())
        XCTAssertEqual(read.result.outcome, .completed([.text("מחברת")]))
        let run = UUID()
        for _ in 0..<2 {
            let write = try await host.dispatcher.dispatch(alias: "create_note", argumentsJSON: #"{"text":"updated"}"#,
                providerCallID: "two", runID: run, step: 1, session: session, catalog: catalog, limits: .init())
            XCTAssertEqual(write.effectState, .confirmedCommitted)
        }
        XCTAssertEqual(note.writes, 2, "Retry of one request must not duplicate the note")
        let readBack = try await host.readCurrentNote()
        XCTAssertEqual(readBack, "updated")
        note.allowed = false
        do {
            _ = try await host.dispatcher.dispatch(alias: "create_note", argumentsJSON: #"{"text":"revoked"}"#,
                providerCallID: "three", runID: UUID(), step: 0, session: session, catalog: catalog, limits: .init())
            XCTFail("A revoked session retained write access")
        } catch HanlinHostError.staleContext {}
        XCTAssertEqual(note.text, "updated")
        host.external = nil
        do {
            _ = try await host.catalog(for: session.context)
            XCTFail("A retired session retained catalog access")
        } catch HanlinHostError.staleContext {}
    }

    func testNoCallerSelectedAccountAndNoWriteAfterAuthorityChanges() async throws {
        let note = Note()
        let host = NotebookActionHost(read: { note.text }, create: { text, authorize in
            note.allowed = false // Simulate a lock or account switch while waiting for the native file queue.
            guard authorize() else { throw HanlinHostError.staleContext }
            note.writes += 1
            note.text = text
        })
        let malformed = try await host.dispatch(.create, json: #"{"text":"x","account":"other"}"#, authorized: { true })
        guard case .failed = malformed.result.outcome else { return XCTFail("Unexpected fields accepted") }
        XCTAssertTrue(note.allowed)
        let session = try NotebookActionHost.session()
        host.external = (session, { note.allowed })
        let catalog = try await host.catalog(for: session.context)
        do {
            _ = try await host.dispatcher.dispatch(alias: "create_note", argumentsJSON: #"{"text":"cancelled"}"#,
                providerCallID: "create", runID: UUID(), step: 0, session: session, catalog: catalog, limits: .init())
            XCTFail("Source retired during capture")
        } catch HanlinHostError.staleContext {}
        XCTAssertEqual(note.writes, 0)
    }
}
#endif
