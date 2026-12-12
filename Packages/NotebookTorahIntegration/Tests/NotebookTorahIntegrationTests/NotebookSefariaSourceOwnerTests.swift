import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
import PinkhaKit
import TorahInspectorCore
import XCTest
@testable import NotebookTorahIntegration

/// Exercises the original provider and registry. Only HTTP delivery is stopped
/// at the original transport boundary; no replacement provider is registered.
@MainActor
final class NotebookSefariaSourceOwnerTests: XCTestCase {
    func testOriginalSefariaSearchRegistrationIsLazyAndRetires() async throws {
        let transport = SefariaReadWitness()
        let owner = try NotebookSefariaSourceOwner(transport: transport)
        do {
            let runtime = owner.runtime()
            let registry = try XCTUnwrap(runtime.repository.sourceRegistry)
            XCTAssertTrue(runtime.sourceSearchAllowsNetwork)
            XCTAssertNotNil(runtime.verifyTransfer)
            XCTAssertNil(runtime.authorizeInsertion)
            XCTAssertNil(runtime.corpus)
            try runtime.validateHost()
            let before = await registry.descriptors()
            let readsBefore = await transport.requests
            XCTAssertTrue(before.isEmpty)
            XCTAssertTrue(readsBefore.isEmpty)

            do {
                _ = try await runtime.resolveSource("Genesis 1:1")
                XCTFail("The original source read must reach the refusing HTTP witness.")
            } catch TorahError.network(let message) {
                XCTAssertEqual(message, SefariaReadWitness.refusal)
            }

            let registered = await registry.descriptors()
            XCTAssertEqual(registered.map(\.id), ["sefaria"])
            let sefaria = try XCTUnwrap(registered.first)
            XCTAssertEqual(sefaria.connectivity, .online)
            XCTAssertTrue(sefaria.capabilities.contains(.search))
            let reads = await transport.requests
            XCTAssertEqual(reads.count, 1)
            XCTAssertEqual(reads.first?.url.host, "www.sefaria.org")
            XCTAssertEqual(reads.first?.method, "GET")

            // Dispatch the newly exposed capability through the ORIGINAL
            // registry/provider, stopping only at its real HTTP boundary.
            let search = try await registry.search(.init(query: "בראשית",
                providerIDs: ["sefaria"], limitPerProvider: 5,
                allowNetwork: runtime.sourceSearchAllowsNetwork))
            XCTAssertEqual(search.searchedProviderIDs, ["sefaria"])
            XCTAssertEqual(search.failures, [
                .init(providerID: "sefaria", error: .providerFailure("sefaria")),
            ])
            XCTAssertTrue(search.hits.isEmpty)
            XCTAssertTrue(search.nextCursors.isEmpty)
            let searchReads = await transport.requests
            XCTAssertEqual(searchReads.count, 2)
            XCTAssertEqual(searchReads.last?.url.host, "www.sefaria.org")
            XCTAssertEqual(searchReads.last?.url.path, "/api/search-wrapper")
            XCTAssertEqual(searchReads.last?.method, "POST")

            await owner.invalidateAndDrainRegistration()
            let remaining = await registry.descriptors()
            XCTAssertTrue(remaining.isEmpty)
            XCTAssertThrowsError(try runtime.validateHost()) {
                XCTAssertEqual($0 as? NotebookTorahFailure, .unavailable)
            }
        } catch {
            await owner.invalidateAndDrainRegistration()
            throw error
        }
    }

    func testRetiredSefariaOwnerCannotRegisterOrBeginLookup() async throws {
        let transport = SefariaReadWitness()
        let owner = try NotebookSefariaSourceOwner(transport: transport)
        do {
            let runtime = owner.runtime()
            let registry = try XCTUnwrap(runtime.repository.sourceRegistry)
            await owner.invalidateAndDrainRegistration()
            do {
                _ = try await runtime.resolveSource("Genesis 1:1")
                XCTFail("A retired source must not register or issue a lookup.")
            } catch {
                XCTAssertEqual(error as? NotebookTorahFailure, .unavailable)
            }
            let remaining = await registry.descriptors()
            let reads = await transport.requests
            XCTAssertTrue(remaining.isEmpty)
            XCTAssertTrue(reads.isEmpty)
        } catch {
            await owner.invalidateAndDrainRegistration()
            throw error
        }
    }
}

private actor SefariaReadWitness: TorahHTTPTransport {
    static let refusal = "Stopped at the original Sefaria HTTP boundary."
    struct Request: Sendable {
        let url: URL
        let method: String?
    }
    private(set) var requests: [Request] = []

    func data(for request: URLRequest) async throws -> (Data, HTTPURLResponse) {
        if let url = request.url {
            requests.append(Request(url: url, method: request.httpMethod))
        }
        throw TorahError.network(Self.refusal)
    }
}
