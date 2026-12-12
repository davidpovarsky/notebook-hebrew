import Foundation
import SwiftData
import UIKit
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration

/// Runs inside the original Notebook.app through TEST_HOST. The app must have
/// already constructed its sole configured Context before these cases begin.
/// No fixture Context, model container, provider, model, conversation or runtime
/// is created. This cohort qualifies host ownership and prepared-read lifetime;
/// it does not qualify model readiness, onAdmission or provider request counts.
@MainActor
final class NotebookHanlinConfiguredApplicationTests: XCTestCase {
    private enum FixtureError: Error { case wrongHost }

    private func originalHost() throws
        -> (owner: NotebookHanlinApplication, context: HanlinApplicationContext) {
        let host = Bundle.main
        guard host.bundleURL.lastPathComponent == "Notebook.app",
              host.executableURL?.lastPathComponent == "Notebook",
              host.bundleIdentifier != Bundle(for: Self.self).bundleIdentifier else {
            XCTFail("Run this bundle inside the original Notebook.app, not a standalone package or UI-test process.")
            throw FixtureError.wrongHost
        }
        // Both reads are noncreating. An unrelated registered Context cannot
        // cause this fixture to initialize Notebook's lazy application owner.
        let owner = try XCTUnwrap(NotebookHanlinApplication.initializedApplication,
            "The actual NotebookApp must already have initialized its application owner.")
        let context = try XCTUnwrap(HanlinApplicationContextRegistry.soleContext(),
            "The actual NotebookApp must already have registered its configured Context.")
        return (owner, context)
    }

    func testHostedBootstrapReturnsTheAppOwnedContextAndOriginalContainer() async throws {
        let original = try originalHost()
        let container = original.context.modelContainer
        let mainContext = container.mainContext
        let prepared = try await original.owner.preparedApplicationContext()

        XCTAssertTrue(prepared === original.context)
        XCTAssertTrue(prepared.modelContainer === container)
        XCTAssertTrue(prepared.modelContainer.mainContext === mainContext)
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === prepared)
        XCTAssertTrue(HanlinApplicationContextRegistry.context(for: container) === prepared)
        XCTAssertEqual(prepared.configuration.appIdentifier, Bundle.main.bundleIdentifier)
        XCTAssertEqual(prepared.configuration.accountIdentifier, "local-native-library")
        XCTAssertEqual(prepared.configuration.workspaceIdentifier, "native-notebook")
        XCTAssertNotNil(prepared.configuration.hostServices)
        XCTAssertNotNil(prepared.configuration.toolPreparation,
            "The genuine e293 application configuration supplies its original Torah preparation.")
    }

    func testConcurrentPreparedReadsKeepOneOwnerAndDoNotCreateConversations() async throws {
        let original = try originalHost()
        let prepared = try await original.owner.preparedApplicationContext()
        XCTAssertTrue(prepared === original.context)
        let before = try prepared.conversations()
        let container = prepared.modelContainer

        let first = Task { @MainActor in
            try await original.owner.preparedApplicationContext()
        }
        let second = Task { @MainActor in
            try await original.owner.preparedApplicationContext()
        }
        // Join both owned callers before propagating either failure. Their
        // cancellation never owns the application's retained startup task.
        let firstResult = await first.result
        let secondResult = await second.result
        let firstContext = try firstResult.get()
        let secondContext = try secondResult.get()

        XCTAssertTrue(firstContext === prepared)
        XCTAssertTrue(secondContext === prepared)
        XCTAssertTrue(firstContext.modelContainer === container)
        XCTAssertTrue(secondContext.modelContainer === container)
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === prepared)
        XCTAssertEqual(try prepared.conversations(), before)
    }

    func testCancelledPreparedReadDoesNotRetireTheSharedApplication() async throws {
        let original = try originalHost()
        let prepared = try await original.owner.preparedApplicationContext()
        XCTAssertTrue(prepared === original.context)
        let before = try prepared.conversations()
        let container = prepared.modelContainer

        // Exercise a genuinely cancelled caller after the original application
        // is prepared. This is not an artificial suspended-bootstrap frontier.
        let cancelled = Task<HanlinApplicationContext, Error> { @MainActor in
            withUnsafeCurrentTask { $0?.cancel() }
            return try await original.owner.preparedApplicationContext()
        }
        switch await cancelled.result {
        case .success:
            XCTFail("A cancelled caller must not receive the configured Context.")
        case .failure(let error):
            XCTAssertTrue(error is CancellationError, "Expected cancellation, received \(error)")
        }

        let after = try await original.owner.preparedApplicationContext()
        XCTAssertTrue(after === prepared)
        XCTAssertTrue(after.modelContainer === container)
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === prepared)
        XCTAssertEqual(try after.conversations(), before)
        // No global retire/reset or row deletion is fixture cleanup: the
        // original app continues to own its Context and all existing history.
    }
}
