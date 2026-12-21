#if os(macOS) || os(iOS)
import Foundation
import XCTest
import HanlinPresentationKit
import NotebookInlineMiniApps
@testable import NotebookMiniAppsHost

/// These exercise the real app supplier with an observed native dispatch port.
/// The original real-window ownership cohort remains separate and unchanged.
@MainActor
final class NotebookMiniAppWebLinkTests: XCTestCase {
    private enum FixtureError: Error, Equatable { case stale, dispatchFailed }

    private func action(url: String?, type: String = "open_url",
                        name: String = "action") -> PresentationAction {
        let identity = PresentationMessageIdentity(appID: "notebook",
            conversationID: UUID(), messageID: UUID())
        var params: [String: PresentationValue] = [:]
        if let url { params["url"] = .string(url) }
        return PresentationAction(identity: identity, partID: "web-link",
            name: name, parameters: ["event": .object([
                "type": .string(type), "params": .object(params),
            ])])
    }

    func testOriginalWebURLDispatchPreservesAddressAndValidatesBeforeEffect() async throws {
        var order: [String] = []
        var addresses: [String] = []
        let factory = NotebookMiniAppsHost.webLinkActions(dispatch: { url in
            order.append("dispatch")
            addresses.append(url.absoluteString)
        })
        let handler = try factory { order.append("validate") }
        let urls = [
            "https://example.com/search?q=%D7%A9%D7%9C%D7%95%D7%9D#part",
            "HTTP://example.com/a?b=%2F#section",
        ]
        for url in urls {
            let event = action(url: url)
            let result = try await handler(event.identity, event)
            XCTAssertEqual(result, .null, "Only native dispatch is acknowledged")
        }
        XCTAssertEqual(addresses, urls)
        XCTAssertEqual(order, ["validate", "dispatch", "validate", "dispatch"])
    }

    func testRelativeOpaqueMissingAndOtherSchemeURLsCannotDispatch() async throws {
        var validations = 0
        var effects = 0
        let factory = NotebookMiniAppsHost.webLinkActions(dispatch: { _ in effects += 1 })
        let handler = try factory { validations += 1 }
        let urls: [String?] = [
            nil, "", "/relative", "http:relative", "https:",
            "https:///missing-host", "file:///tmp/private.md",
            "javascript:alert(1)", "mailto:person@example.com",
            "notebook://open/private", "ftp://example.com/file",
        ]
        for url in urls {
            let event = action(url: url)
            do {
                _ = try await handler(event.identity, event)
                XCTFail("An unsupported address must not acquire a web dispatch")
            } catch {
                XCTAssertEqual(error as? NotebookInlineMiniAppError, .actionNotAuthorized)
            }
        }
        XCTAssertEqual(validations, 0)
        XCTAssertEqual(effects, 0)
    }

    func testOtherOriginalEventsAndSavedActionIDsDoNotGrantWebDispatch() async throws {
        var effects = 0
        let factory = NotebookMiniAppsHost.webLinkActions(dispatch: { _ in effects += 1 })
        let handler = try factory {}
        let identity = PresentationMessageIdentity(appID: "notebook",
            conversationID: UUID(), messageID: UUID())
        let savedAction = PresentationAction(identity: identity, partID: "saved-action",
            name: "action", parameters: ["event": .object([
                "type": .string("continue_conversation"),
                "params": .object(["context": .object([
                    "hanlinDocumentAction": .string("open_url"),
                ]), "url": .string("https://example.com")]),
            ])])
        let events = [
            action(url: "https://example.com", type: "submit"),
            action(url: "https://example.com", name: "tool"),
            savedAction,
        ]
        for event in events {
            do {
                _ = try await handler(event.identity, event)
                XCTFail("Only the original open_url event is implemented")
            } catch {
                XCTAssertEqual(error as? NotebookInlineMiniAppError, .actionNotAuthorized)
            }
        }
        XCTAssertEqual(effects, 0)
    }

    func testEachInvocationRevalidatesAndAStaleContextHasNoEffect() async throws {
        var isCurrent = true
        var validations = 0
        var effects = 0
        let factory = NotebookMiniAppsHost.webLinkActions(dispatch: { _ in effects += 1 })
        let handler = try factory {
            validations += 1
            guard isCurrent else { throw FixtureError.stale }
        }
        let event = action(url: "https://example.com")
        let result = try await handler(event.identity, event)
        XCTAssertEqual(result, .null)
        isCurrent = false
        do {
            _ = try await handler(event.identity, event)
            XCTFail("A prior valid invocation cannot authorize a later stale one")
        } catch {
            XCTAssertEqual(error as? FixtureError, .stale)
        }
        XCTAssertEqual(validations, 2)
        XCTAssertEqual(effects, 1)
    }

    func testDispatchFailureIsPreserved() async throws {
        var validations = 0
        let factory = NotebookMiniAppsHost.webLinkActions(dispatch: { _ in
            throw FixtureError.dispatchFailed
        })
        let handler = try factory { validations += 1 }
        let event = action(url: "https://example.com")
        do {
            _ = try await handler(event.identity, event)
            XCTFail("A failed native dispatch must not return an acknowledgement")
        } catch {
            XCTAssertEqual(error as? FixtureError, .dispatchFailed)
        }
        XCTAssertEqual(validations, 1)
    }
}
#endif
