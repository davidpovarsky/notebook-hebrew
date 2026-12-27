#if os(iOS) && canImport(AI_Hanlin)
import Foundation
import HanlinAgentCore
import HanlinHostContracts
import HanlinPlatformContracts
import PinkhaKit
import SwiftData
import SwiftUI
import TorahInspectorCore
import UIKit
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration
@testable import NotebookKit
@testable import TorahInspectorUI
import NotebookTorahIntegration

/// Requires the real Notebook Application host, its registered context,
/// configured model readiness and original services. This fixture creates no
/// Application, principal, model provider, credential or second container.
/// Provider calls use the original Sefaria registration; only HTTP delivery is
/// stopped at its original transport boundary. No network request is issued.
@MainActor
final class NotebookHanlinTorahContributionTests: XCTestCase {
    private enum FixtureError: Error { case timeout, changedStore, missingFactory }
    private static let noteText = "Original Notebook Torah source\n"
    private var fixtures: [Fixture] = []
    private var preferences: [(String, Any?)] = []

    @MainActor
    private final class Fixture {
        let application: HanlinApplicationContext
        let transport = NotebookTorahToolHTTPWitness()
        let torahHost = NotebookWorkspaceTorahHost()
        let renderer = NotebookHanlinRendererHost()
        var owner: NotebookSefariaSourceOwner?
        var scopes: NotebookHanlinServiceScopes?
        var record: ChatRecords?
        var folder: URL?
        var noteURL: URL?
        var workspace: Workspace?
        var nativeWindow: UIWindow?
        var conversationWindow: UIWindow?
        var previousKeyWindow: UIWindow?
        var binding: NotebookWorkspaceEditBinding?
        var kitLifetime: TorahInspectorAIContextLifetime?
        var source: NotebookHanlinSourceScope?
        var installation: NotebookHanlinInstallation?
        var identity: HanlinHostSession?
        var originalHost: HanlinAppHostIntegration?
        var originalServices: HanlinApplicationHostServices?
        var services: HanlinApplicationHostServices?
        var session: HanlinAgentSession?
        var originalCatalog: HanlinHostCatalog?
        var originalHostClosed = false
        var invalidationCallbacks = 0
        var factoryEntries = 0
        var operations: [Task<HanlinHostExecutionResult, Error>] = []

        init(application: HanlinApplicationContext) { self.application = application }

        func dispatch(_ alias: String, arguments: String) async throws -> HanlinHostExecutionResult {
            let session = try XCTUnwrap(session)
            let identity = try XCTUnwrap(identity)
            let host = try XCTUnwrap(originalHost)
            let catalog = try await host.catalog(for: identity.context)
            return try await session.dispatcher.dispatch(alias: alias,
                argumentsJSON: arguments, providerCallID: UUID().uuidString,
                runID: UUID(), step: 1, session: identity, catalog: catalog,
                expectedRevision: nil, limits: .init())
        }

        /// Joins the actual original dispatcher before retiring the registration
        /// and removing only the row/files made by this fixture. The source
        /// owner's registration join is not labelled an HTTP drain.
        func close() async throws {
            await transport.releaseSearch()
            for task in operations { task.cancel() }
            for task in operations { _ = await task.result }
            operations.removeAll()
            try await session?.invalidateAndDrain()
            originalHostClosed = true
            kitLifetime?.retire()
            try await renderer.retireAndDrain()
            if let installation { try await installation.retire().value }
            await owner?.invalidateAndDrainRegistration()
            await workspace?.linksFollowed()
            conversationWindow?.isHidden = true
            conversationWindow?.rootViewController = nil
            nativeWindow?.isHidden = true
            nativeWindow?.rootViewController = nil
            workspace?.note?.close()
            await NoteDocument.allWritten()
            if let record {
                let context = application.modelContainer.mainContext
                guard !context.hasChanges else { throw FixtureError.changedStore }
                context.delete(record)
                try context.save()
                self.record = nil
            }
            if let folder { try FileManager.default.removeItem(at: folder) }
            if previousKeyWindow?.windowScene?.activationState == .foregroundActive {
                previousKeyWindow?.makeKeyAndVisible()
            }
        }
    }

    override func setUp() async throws {
        try await until {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        preferences = ["recents", "lastOpened", "favorites"].map {
            ($0, UserDefaults.standard.object(forKey: $0))
        }
    }

    override func tearDown() async throws {
        var failure: (any Error)?
        for fixture in fixtures.reversed() {
            do { try await fixture.close() }
            catch { failure = failure ?? error }
        }
        fixtures.removeAll()
        for (key, value) in preferences {
            if let value { UserDefaults.standard.set(value, forKey: key) }
            else { UserDefaults.standard.removeObject(forKey: key) }
        }
        preferences.removeAll()
        if let failure { throw failure }
    }

    private func until(_ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let deadline = Date().addingTimeInterval(10)
        while !condition() {
            guard Date() < deadline else {
                XCTFail("The original native host did not reach the required state", file: file, line: line)
                throw FixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    private func fixture(allowNetwork: Bool = true) async throws -> Fixture {
        let application = try XCTUnwrap(HanlinApplicationContextRegistry.soleContext(),
            "Use the real Notebook Application; never create another context/store")
        _ = try XCTUnwrap(application.configuration.hostServices,
            "The original Application host-services factory is required")
        guard !application.modelContainer.mainContext.hasChanges else {
            throw FixtureError.changedStore
        }
        let f = Fixture(application: application)
        fixtures.append(f)
        // The real original creation policy must be ready. This does not
        // install a fixture model, token or endpoint to bypass that prerequisite.
        let conversationID = try application.createConversation(title: "Notebook Torah contribution fixture")
        f.record = try application.record(conversationID)
        let owner = try NotebookSefariaSourceOwner(transport: f.transport)
        f.owner = owner
        let originalRuntime = owner.runtime()
        do {
            _ = try await originalRuntime.resolveSource("Genesis 1:1")
            XCTFail("The original lookup must stop at the HTTP witness")
        } catch TorahError.network(let message) {
            XCTAssertEqual(message, NotebookTorahToolHTTPWitness.refusal)
        }
        let registry = try XCTUnwrap(originalRuntime.repository.sourceRegistry)
        let registered = await registry.descriptors()
        XCTAssertEqual(registered.map(\.id), ["sefaria"])
        XCTAssertTrue(try XCTUnwrap(registered.first).capabilities.contains(.search))
        let runtime = NotebookWorkspaceTorahRuntime(repository: originalRuntime.repository,
            configuration: originalRuntime.configuration,
            onlineSourceName: originalRuntime.onlineSourceName,
            resolveSource: originalRuntime.resolveSource,
            validateHost: originalRuntime.validateHost,
            sourceOptions: originalRuntime.sourceOptions,
            verifyTransfer: originalRuntime.verifyTransfer,
            sourceSearchAllowsNetwork: allowNetwork)
        f.torahHost.install(runtime)

        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        f.previousKeyWindow = scene.windows.first { $0.isKeyWindow }
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("NotebookTorahTools-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        f.folder = folder
        let noteURL = folder.appendingPathComponent("Source.md")
        f.noteURL = noteURL
        try Self.noteText.write(to: noteURL, atomically: true, encoding: .utf8)
        let workspace = Workspace()
        f.workspace = workspace
        workspace.open(noteURL)
        let nativeWindow = UIWindow(windowScene: scene)
        f.nativeWindow = nativeWindow
        nativeWindow.frame = scene.coordinateSpace.bounds
        let nativeController = UIViewController()
        nativeController.view = workspace.editor.view
        nativeWindow.rootViewController = nativeController
        nativeWindow.makeKeyAndVisible()
        nativeWindow.layoutIfNeeded()
        try await until {
            nativeWindow.isKeyWindow && !nativeWindow.isHidden &&
                nativeWindow.windowScene === scene && workspace.note?.isLoaded == true &&
                !workspace.editor.isWaitingForText
        }
        XCTAssertTrue(workspace.editor.textView.becomeFirstResponder())
        workspace.editor.textView.selectedRange = NSRange(location: 0, length: 8)
        let binding = try workspace.captureNativeSelection()
        f.binding = binding
        XCTAssertEqual(binding.selection.selectedText, "Original")
        let policy = try NotebookHanlinApplicationPolicy(bundleIdentifier: Bundle.main.bundleIdentifier)
        let scopes = NotebookHanlinServiceScopes(policy: policy,
            currentBundleIdentifier: { Bundle.main.bundleIdentifier })
        f.scopes = scopes
        try scopes.bind(application)
        try scopes.bindTorahHost(f.torahHost)
        try await f.renderer.install { [weak f] source in
            guard let f else { throw FixtureError.missingFactory }
            f.factoryEntries += 1
            guard f.factoryEntries == 1 else { throw FixtureError.missingFactory }
            f.source = source
            try source.validate()
            let installation = try scopes.installation(for: source, conversationID: conversationID)
            f.installation = installation
            return installation
        }
        let capability = try XCTUnwrap(f.renderer.capability(for: binding))
        let kitLifetime = TorahInspectorAIContextLifetime(
            sourceIsCurrent: { (try? binding.validate()) != nil },
            onRetired: capability.onContextRetired)
        f.kitLifetime = kitLifetime
        // The original Kit/native host fixture supplies a live source context.
        // It does not claim that the refusing HTTP witness loaded a real page.
        let inspector = TorahInspectorAIContext(focus: .init(
            selection: .init(providerID: "sefaria", canonicalRef: "Genesis 1:1"),
            displayRef: "Genesis 1:1"), repository: runtime.repository, lifetime: kitLifetime)
        let sceneID = UUID()
        let conversationWindow = UIWindow(windowScene: scene)
        f.conversationWindow = conversationWindow
        conversationWindow.frame = scene.coordinateSpace.bounds
        let controller = UIHostingController(rootView: AnyView(
            capability.content(context: inspector).notebookHanlinExecutionScene(sceneID)))
        conversationWindow.rootViewController = controller
        controller.loadViewIfNeeded()
        conversationWindow.makeKeyAndVisible()
        conversationWindow.layoutIfNeeded()
        try await until { f.source != nil && f.installation?.lifetime.isBound == true }
        let source = try XCTUnwrap(f.source)
        let installation = try XCTUnwrap(f.installation)
        try source.validate()
        try installation.validate()
        XCTAssertEqual(source.executionSceneID, sceneID)
        XCTAssertTrue(source.inspector.repository === runtime.repository)
        XCTAssertTrue(controller.view.window === conversationWindow)

        let namespace = try application.configuration.namespace(conversationID: conversationID, temporary: false)
        let identity = HanlinHostSession(conversationID: conversationID,
            context: .init(namespace: namespace, sceneID: sceneID, generation: UUID()))
        f.identity = identity
        let record = try XCTUnwrap(f.record)
        let store = HanlinAppConversationStore(context: application.modelContainer.mainContext,
            conversation: record, namespace: namespace,
            conversationID: conversationID, temporary: false)
        let originalHost = HanlinAppHostIntegration(identity: identity, store: store,
            isCurrent: { [weak f] in f?.originalHostClosed == false })
        f.originalHost = originalHost
        let original = HanlinApplicationHostServices(host: originalHost,
            capabilities: originalHost, interactions: originalHost,
            onSessionInvalidated: { [weak f] _ in f?.invalidationCallbacks += 1 })
            .bindingOriginalDisplayedSource(HanlinWorkspaceLifetimeBinding(installation.lifetime), for: identity)
        f.originalServices = original
        f.originalCatalog = try await originalHost.catalog(for: identity.context)
        let services = try await scopes.services(for: identity, original: original)
        f.services = services
        let session = HanlinAgentSession(identity: identity, host: services.host, store: store,
            capabilities: services.capabilities, interactions: services.interactions)
        originalHost.splitSession = session
        session.onSessionInvalidated = { services.onSessionInvalidated?($0) }
        f.session = session
        return f
    }

    private func completedJSON(_ result: HanlinHostExecutionResult) throws -> [String: Any] {
        guard case .completed(let content) = result.result.outcome else {
            XCTFail("The original read must return its provider result")
            throw FixtureError.missingFactory
        }
        let text = try XCTUnwrap(content.compactMap { item -> String? in
            if case .text(let value) = item { return value }
            return nil
        }.first)
        return try XCTUnwrap(JSONSerialization.jsonObject(with: Data(text.utf8)) as? [String: Any])
    }

    func testOriginalServicesAndCatalogKeepTheirActualOwners() async throws {
        let f = try await fixture()
        let services = try XCTUnwrap(f.services)
        let identity = try XCTUnwrap(f.identity)
        let host = try XCTUnwrap(f.originalHost)
        XCTAssertTrue(services.host as AnyObject === host)
        XCTAssertTrue(services.capabilities as? HanlinAppHostIntegration === host)
        XCTAssertTrue(services.interactions as? HanlinAppHostIntegration === host)
        XCTAssertTrue(try services.originalDisplayedLifetime(for: identity) === f.installation?.lifetime)
        let catalog = try await host.catalog(for: identity.context)
        let original = try XCTUnwrap(f.originalCatalog)
        XCTAssertEqual(catalog.tools.count, original.tools.count + 5)
        for tool in try NotebookAction.declarations() {
            let live = try XCTUnwrap(catalog.tools.first { $0.route.alias == tool.route.alias })
            XCTAssertEqual(live.route, tool.route)
            XCTAssertEqual(live.writeGuarantee, tool.writeGuarantee)
        }
        for (before, after) in zip(original.tools, catalog.tools) {
            XCTAssertEqual(before.route.alias, after.route.alias)
            XCTAssertEqual(before.route.logicalToolID, after.route.logicalToolID)
            XCTAssertEqual(before.route.descriptorRevision, after.route.descriptorRevision)
            XCTAssertEqual(before.descriptor, after.descriptor)
            XCTAssertEqual(before.writeGuarantee, after.writeGuarantee)
            XCTAssertEqual(before.originalInputSchemaJSON, after.originalInputSchemaJSON)
        }
        let added = catalog.tools.filter { $0.route.logicalToolID.providerInstanceID.rawValue == "torah.shared" }
        XCTAssertEqual(Set(added.map(\.route.alias)), ["torah_get_section", "torah_search_text", "torah_cite"])
        XCTAssertTrue(added.allSatisfy { $0.writeGuarantee == .readOnly })
        XCTAssertFalse(catalog.tools.contains { $0.route.alias == "torah_insert_quote" })
        let requests = await f.transport.requests
        XCTAssertEqual(requests.count, 1, "Catalog installation must not issue another HTTP request")
        services.onSessionInvalidated?(identity)
        XCTAssertEqual(f.invalidationCallbacks, 1)
        XCTAssertEqual(f.workspace?.editor.text, Self.noteText)
    }

    func testSearchUsesOriginalDispatcherAndSefariaTransport() async throws {
        let f = try await fixture()
        let result = try await f.dispatch("torah_search_text",
            arguments: #"{"query":"בראשית","providerIDs":["sefaria"],"limitPerProvider":5}"#)
        XCTAssertEqual(result.effectState, .confirmedNoEffect)
        let body = try completedJSON(result)
        XCTAssertEqual(body["searchedProviderIDs"] as? [String], ["sefaria"])
        let failures = try XCTUnwrap(body["failures"] as? [[String: String]])
        XCTAssertEqual(failures, [["providerID": "sefaria", "code": "provider_failure"]])
        let requests = await f.transport.requests
        XCTAssertEqual(requests.count, 2)
        XCTAssertEqual(requests.last?.method, "POST")
        XCTAssertEqual(requests.last?.url.host, "www.sefaria.org")
        XCTAssertEqual(requests.last?.url.path, "/api/search-wrapper")
        XCTAssertEqual(f.workspace?.editor.text, Self.noteText)
    }

    func testOriginalNetworkPolicyCannotBeBroadenedByTheContribution() async throws {
        let f = try await fixture(allowNetwork: false)
        let before = await f.transport.requests.count
        let result = try await f.dispatch("torah_search_text",
            arguments: #"{"query":"בראשית","providerIDs":["sefaria"]}"#)
        let body = try completedJSON(result)
        XCTAssertEqual(body["searchedProviderIDs"] as? [String], [])
        XCTAssertEqual(body["failures"] as? [[String: String]],
            [["providerID": "sefaria", "code": "network_disabled"]])
        let after = await f.transport.requests.count
        XCTAssertEqual(after, before)
        XCTAssertEqual(result.effectState, .confirmedNoEffect)
    }

    func testOnlyTheDisplayedOriginalProviderIsAdmitted() async throws {
        let f = try await fixture()
        let before = await f.transport.requests.count
        let result = try await f.dispatch("torah_search_text",
            arguments: #"{"query":"בראשית","providerIDs":["otzaria"]}"#)
        guard case .failed(let failure) = result.result.outcome else {
            return XCTFail("A different provider must not inherit the displayed source's access")
        }
        XCTAssertEqual(failure.code, .permissionDenied)
        XCTAssertEqual(result.effectState, .notDispatched)
        let after = await f.transport.requests.count
        XCTAssertEqual(after, before)
    }

    func testOriginalDuplicateContributionIsAnExplicitRefusal() async throws {
        let f = try await fixture()
        let identity = try XCTUnwrap(f.identity)
        let original = try XCTUnwrap(f.originalServices)
        let scopes = try XCTUnwrap(f.scopes)
        let before = await f.transport.requests.count
        do {
            _ = try await scopes.services(for: identity, original: original)
            XCTFail("The production factory must not swallow the original duplicate refusal")
        } catch HanlinHostError.duplicateAlias {}
        let after = await f.transport.requests.count
        XCTAssertEqual(after, before)
        let source = try XCTUnwrap(f.source)
        let installation = try XCTUnwrap(f.installation)
        let candidate = try NotebookHanlinTorahContribution(source: source, torahHost: f.torahHost,
            session: identity, validateRegistration: { try installation.validate() })
        let existing = try await XCTUnwrap(f.originalHost).catalog(for: identity.context)
        do {
            _ = try await candidate.tools(for: identity.context, alongside: existing.tools)
            XCTFail("Existing read/search names must not be replaced or silently renamed")
        } catch HanlinHostError.duplicateAlias {}
    }

    func testRuntimeReplacementClosesTheCapturedSourceBeforeAnotherRead() async throws {
        let f = try await fixture()
        let before = await f.transport.requests.count
        let replacement = try XCTUnwrap(f.owner).runtime()
        f.torahHost.install(replacement)
        let identity = try XCTUnwrap(f.identity)
        do {
            _ = try await XCTUnwrap(f.originalHost).catalog(for: identity.context)
            XCTFail("A replacement runtime must not inherit the previous source capability")
        } catch HanlinHostError.staleContext {}
        let after = await f.transport.requests.count
        XCTAssertEqual(after, before)
        XCTAssertEqual(f.workspace?.editor.text, Self.noteText)
    }

    func testKitRetirementWhileOriginalSearchWaitsSuppressesPublication() async throws {
        let f = try await fixture()
        await f.transport.holdNextSearch()
        let work = Task { @MainActor in
            try await f.dispatch("torah_search_text",
                arguments: #"{"query":"בראשית","providerIDs":["sefaria"]}"#)
        }
        f.operations.append(work)
        let deadline = Date().addingTimeInterval(10)
        while !(await f.transport.searchIsWaiting) {
            guard Date() < deadline else { throw FixtureError.timeout }
            try await Task.sleep(for: .milliseconds(20))
        }
        f.kitLifetime?.retire()
        await f.transport.releaseSearch()
        switch await work.result {
        case .success(let result):
            if case .completed = result.result.outcome {
                XCTFail("Retired Inspector work must not publish a successful read")
            }
            XCTAssertNotEqual(result.effectState, .confirmedCommitted)
        case .failure(let error):
            guard error is CancellationError || (error as? HanlinHostError) == .staleContext ||
                    (error as? HanlinHostError) == .cancelled else { throw error }
        }
        let requests = await f.transport.requests
        XCTAssertEqual(requests.count, 2)
        XCTAssertEqual(requests.last?.method, "POST")
        XCTAssertEqual(f.workspace?.editor.text, Self.noteText)
    }
}

private actor NotebookTorahToolHTTPWitness: TorahHTTPTransport {
    static let refusal = "Stopped at the original Sefaria HTTP boundary."
    struct Request: Sendable {
        let url: URL
        let method: String?
    }
    private(set) var requests: [Request] = []
    private(set) var searchIsWaiting = false
    private var holdSearch = false
    private var continuation: CheckedContinuation<Void, Never>?

    func holdNextSearch() { holdSearch = true }

    func releaseSearch() {
        holdSearch = false
        let waiting = continuation
        continuation = nil
        searchIsWaiting = false
        waiting?.resume()
    }

    func data(for request: URLRequest) async throws -> (Data, HTTPURLResponse) {
        if let url = request.url {
            requests.append(.init(url: url, method: request.httpMethod))
        }
        if holdSearch && request.httpMethod == "POST" {
            searchIsWaiting = true
            await withCheckedContinuation { continuation = $0 }
        }
        try Task.checkCancellation()
        throw TorahError.network(Self.refusal)
    }
}
#endif
