#if os(iOS) && canImport(AI_Hanlin)
import Foundation
import HanlinHostContracts
import SwiftData
import SwiftUI
import TorahInspectorCore
import UIKit
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration
@testable import NotebookKit
@testable import TorahInspectorUI

/// These cases require the ORIGINAL Application native host, its registered
/// context and configured host-services factory. The old Session15/Workspace
/// host does not supply that contract. No context, principal or runtime is made
/// by this fixture. The provider, model and shared-writer gates remain separate.
@MainActor
final class NotebookHanlinDisplayedLifetimeTests: XCTestCase {
    private enum FixtureError: Error { case timeout, unexpectedSuccessor, serviceDrain }
    private var fixtures: [Fixture] = []

    @MainActor
    private final class Signal {
        private(set) var fired = false
        private var waiters: [CheckedContinuation<Void, Never>] = []
        func wait() async {
            if fired { return }
            await withCheckedContinuation { waiters.append($0) }
        }
        func fire() {
            fired = true
            let pending = waiters
            waiters.removeAll()
            for waiter in pending { waiter.resume() }
        }
    }

    @MainActor
    private final class CoverState: ObservableObject {
        @Published var presented = false
        var contentAppearances = 0
        var contentDisappearances = 0
        var coverAppearances = 0
        var coverDisappearances = 0
    }

    @MainActor
    private final class SceneState: ObservableObject {
        @Published var id: UUID
        @Published var suppliesIdentity = true
        init(id: UUID) { self.id = id }
    }

    @MainActor
    private struct CoverHarness: View {
        let content: AnyView
        @ObservedObject var state: CoverState
        @ObservedObject var scene: SceneState

        @ViewBuilder
        private var sceneContent: some View {
            if scene.suppliesIdentity {
                content.notebookHanlinExecutionScene(scene.id)
            } else { content }
        }

        var body: some View {
            sceneContent
                .onAppear { state.contentAppearances += 1 }
                .onDisappear { state.contentDisappearances += 1 }
                .fullScreenCover(isPresented: $state.presented) {
                    Color.clear
                        .accessibilityIdentifier("notebook-hanlin-transient-cover")
                        .onAppear { state.coverAppearances += 1 }
                        .onDisappear { state.coverDisappearances += 1 }
                }
        }
    }

    @MainActor
    private final class Fixture {
        let application: HanlinApplicationContext
        let record: ChatRecords
        let workspace: Workspace
        let folder: URL
        let noteURL: URL
        let nativeWindow: UIWindow
        let previousKeyWindow: UIWindow?
        let scene: UIWindowScene
        let executionSceneID: UUID
        let executionScene: SceneState
        var binding: NotebookWorkspaceEditBinding!
        let host: NotebookHanlinRendererHost
        let cover = CoverState()
        var kitLifetime: TorahInspectorAIContextLifetime!
        var inspector: TorahInspectorAIContext!
        var capability: TorahInspectorAICapability!
        var lifetime: HanlinConversationLifetime!
        var installation: NotebookHanlinInstallation!
        var conversationWindow: UIWindow?
        var conversationHost: UIHostingController<CoverHarness>?
        var factoryEntries = 0
        var suppliedSceneIDs: [UUID] = []
        var issuedScope: NotebookHanlinSourceScope?
        var servicesCurrent = true
        var serviceRevocations = 0
        var serviceDrains = 0
        var expectedDrainFailure = false
        var rowInserted = false
        var rowRemoved = false
        var gates: [Signal] = []
        var serviceDrain: (@MainActor () async throws -> Void)?
        var onServiceRevoke: (@MainActor () -> Void)?

        init(application: HanlinApplicationContext, record: ChatRecords,
             workspace: Workspace, folder: URL, noteURL: URL,
             nativeWindow: UIWindow, previousKeyWindow: UIWindow?,
             scene: UIWindowScene, host: NotebookHanlinRendererHost, executionSceneID: UUID?) {
            self.application = application
            self.record = record
            self.workspace = workspace
            self.folder = folder
            self.noteURL = noteURL
            self.nativeWindow = nativeWindow
            self.previousKeyWindow = previousKeyWindow
            self.scene = scene
            self.host = host
            let executionSceneID = executionSceneID ?? UUID()
            self.executionSceneID = executionSceneID
            self.executionScene = SceneState(id: executionSceneID)
        }

        func signal() -> Signal {
            let value = Signal()
            gates.append(value)
            return value
        }

        func makeInstallation() throws -> NotebookHanlinInstallation {
            try .init(lifetime: lifetime,
                validateOriginalScope: { [weak self] in
                    guard let self, servicesCurrent else { throw HanlinHostError.staleContext }
                    try binding.validate()
                    try inspector.validate()
                },
                revokeOriginalScope: { [weak self] in
                    guard let self else { return }
                    servicesCurrent = false
                    serviceRevocations += 1
                    onServiceRevoke?()
                },
                drainOriginalScope: { [weak self] in
                    guard let self else { throw HanlinHostError.staleContext }
                    serviceDrains += 1
                    try await serviceDrain?()
                })
        }

        func mountConversation(in retainedWindow: UIWindow? = nil,
                               suppliesScene: Bool = true, sceneID: UUID? = nil) {
            executionScene.suppliesIdentity = suppliesScene
            executionScene.id = sceneID ?? executionSceneID
            let window = retainedWindow ?? UIWindow(windowScene: scene)
            guard window.windowScene === scene else {
                XCTFail("The replacement must use its actual original window scene")
                return
            }
            window.frame = scene.coordinateSpace.bounds
            let controller = UIHostingController(rootView: CoverHarness(
                content: capability.content(context: inspector), state: cover, scene: executionScene))
            conversationWindow = window
            conversationHost = controller
            window.rootViewController = controller
            controller.loadViewIfNeeded()
            window.makeKeyAndVisible()
            window.layoutIfNeeded()
        }
    }

    override func setUp() async throws {
        try await until {
            UIApplication.shared.applicationState == .active &&
            UIApplication.shared.connectedScenes.contains {
                ($0 as? UIWindowScene)?.activationState == .foregroundActive
            }
        }
    }

    override func tearDown() async throws {
        for fixture in fixtures.reversed() {
            for gate in fixture.gates { gate.fire() }
            fixture.kitLifetime?.retire()
            do { try await fixture.host.retireAndDrain() }
            catch {
                if !fixture.expectedDrainFailure { XCTFail("Unexpected original host drain failure: \(error)") }
            }
            if let installation = fixture.installation {
                do { try await installation.retire().value }
                catch {
                    if !fixture.expectedDrainFailure { XCTFail("Unexpected installation drain failure: \(error)") }
                }
            }
            fixture.conversationWindow?.isHidden = true
            fixture.conversationWindow?.rootViewController = nil
            fixture.nativeWindow.isHidden = true
            fixture.nativeWindow.rootViewController = nil
            fixture.workspace.note?.close()
            await NoteDocument.allWritten()
            if fixture.rowInserted && !fixture.rowRemoved {
                fixture.application.modelContainer.mainContext.delete(fixture.record)
                do { try fixture.application.modelContainer.mainContext.save() }
                catch { XCTFail("Could not remove the fixture's original row: \(error)") }
            }
            do { try FileManager.default.removeItem(at: fixture.folder) }
            catch { XCTFail("Could not remove the fixture's original source: \(error)") }
            if fixture.previousKeyWindow?.windowScene?.activationState == .foregroundActive {
                fixture.previousKeyWindow?.makeKeyAndVisible()
            }
            fixture.onServiceRevoke = nil
            fixture.serviceDrain = nil
        }
        fixtures.removeAll()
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

    private func fixture(
        host: NotebookHanlinRendererHost? = nil, executionSceneID: UUID? = nil,
        factory: (@MainActor (Fixture, NotebookHanlinSourceScope) async throws -> NotebookHanlinInstallation)? = nil
    ) async throws -> Fixture {
        let application = try XCTUnwrap(HanlinApplicationContextRegistry.soleContext(),
            "Run in the original Application host; do not manufacture a second context")
        _ = try XCTUnwrap(application.configuration.hostServices,
            "The original native fixture must supply its real host-services factory")
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
        let previous = scene.windows.first { $0.isKeyWindow }
        let folder = FileManager.default.temporaryDirectory
            .appendingPathComponent("NotebookHanlinLifetime-" + UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        var retainedForCleanup = false
        defer {
            if !retainedForCleanup { try? FileManager.default.removeItem(at: folder) }
        }
        let noteURL = folder.appendingPathComponent("Source.md")
        try "Original Notebook source\n".write(to: noteURL, atomically: true, encoding: .utf8)
        let workspace = Workspace()
        workspace.open(noteURL)
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        let native = UIViewController()
        native.view = workspace.editor.view
        window.rootViewController = native
        let record = ChatRecords(id: UUID(), name: "Notebook displayed lifetime", type: "chat")
        let value = Fixture(application: application, record: record, workspace: workspace,
            folder: folder, noteURL: noteURL, nativeWindow: window, previousKeyWindow: previous,
            scene: scene, host: host ?? NotebookHanlinRendererHost(), executionSceneID: executionSceneID)
        fixtures.append(value)
        retainedForCleanup = true
        application.modelContainer.mainContext.insert(record)
        value.rowInserted = true
        try application.modelContainer.mainContext.save()
        window.makeKeyAndVisible()
        window.layoutIfNeeded()
        try await until {
            window.isKeyWindow && !window.isHidden && window.windowScene === scene &&
            scene.activationState == .foregroundActive &&
            workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText
        }
        XCTAssertTrue(workspace.editor.textView.becomeFirstResponder())
        workspace.editor.textView.selectedRange = NSRange(location: 0, length: 8)
        let binding = try workspace.captureNativeSelection()
        value.binding = binding
        XCTAssertEqual(binding.selection.selectedText, "Original")
        if host == nil {
            try await value.host.install { scope in
                value.factoryEntries += 1
                value.suppliedSceneIDs.append(scope.executionSceneID)
                value.issuedScope = scope
                try scope.validate()
                if let factory { return try await factory(value, scope) }
                return try XCTUnwrap(value.installation)
            }
        }
        value.capability = try XCTUnwrap(value.host.capability(for: binding))
        // This uses the original Kit context and its actual retirement callback.
        // It isolates the consumer child from the Kit AISurface's separate
        // onDisappear-is-terminal policy; it is not a Kit full-screen acceptance.
        value.kitLifetime = TorahInspectorAIContextLifetime(sourceIsCurrent: {
            (try? binding.validate()) != nil
        }, onRetired: value.capability.onContextRetired)
        value.inspector = TorahInspectorAIContext(focus: .init(
            selection: .init(providerID: "fixture", canonicalRef: "Genesis 1:1"),
            displayRef: "Genesis 1:1"),
            repository: TorahInspectorRepository(textFetcher: { _, _ in throw TorahError.noText }),
            lifetime: value.kitLifetime)
        let inspector = try XCTUnwrap(value.inspector)
        value.lifetime = try HanlinConversationLifetime(context: application,
            conversationID: XCTUnwrap(record.id), executionSceneID: value.executionSceneID,
            validateFinalWriteAuthority: {
                // Only the captured native source remains admissible at final
                // flush. The original SDK still checks its canonical record,
                // account/store authority and captured mutation/CAS scope.
                try binding.validate()
            },
            validateSource: {
                try binding.validate()
                try inspector.validate()
            })
        value.installation = try value.makeInstallation()
        return value
    }

    /// One real Application/renderer owns two original records and actual
    /// native bindings. The router selects only the fixture's captured binding.
    private func fixturePair(sameExecutionScene: Bool = false) async throws -> (Fixture, Fixture) {
        let host = NotebookHanlinRendererHost()
        var owners: [ObjectIdentifier: Fixture] = [:]
        try await host.install { scope in
            guard let owner = owners[ObjectIdentifier(scope.binding)],
                  owner.inspector.id == scope.inspector.id else {
                throw FixtureError.unexpectedSuccessor
            }
            owner.factoryEntries += 1
            owner.suppliedSceneIDs.append(scope.executionSceneID)
            owner.issuedScope = scope
            try scope.validate()
            return try XCTUnwrap(owner.installation)
        }
        let first = try await fixture(host: host)
        owners[ObjectIdentifier(first.binding)] = first
        let second = try await fixture(host: host,
            executionSceneID: sameExecutionScene ? first.executionSceneID : nil)
        owners[ObjectIdentifier(second.binding)] = second
        XCTAssertTrue(first.application === second.application)
        XCTAssertTrue(first.host === second.host)
        XCTAssertNotEqual(first.record.id, second.record.id)
        return (first, second)
    }

    func testOneSuppliedLifetimeCannotBeClaimedByTwoInstallationsBeforeMount() async throws {
        let f = try await fixture()
        let second = try f.makeInstallation()
        XCTAssertTrue(f.installation.context === f.application)
        XCTAssertTrue(f.installation.lifetime === f.lifetime)
        XCTAssertEqual(f.installation.conversationID, f.record.id)
        try f.installation.claim()
        XCTAssertThrowsError(try second.claim()) {
            guard case NotebookHanlinEmbeddingError.alreadyOwned = $0 else {
                return XCTFail("A duplicate handle must fail before ownership: \($0)")
            }
        }
        XCTAssertFalse(f.lifetime.isBound)
        XCTAssertFalse(f.lifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 0)
        try f.installation.validate()
    }

    func testRealConversationChildCoverPreservesOwnerUntilKitRetires() async throws {
        let f = try await fixture()
        f.mountConversation()
        try await until { f.lifetime.isBound && f.cover.contentAppearances == 1 }
        try f.lifetime.validateMountedSource()
        let retainedLifetime = try XCTUnwrap(f.lifetime)
        f.cover.presented = true
        try await until { f.cover.coverAppearances == 1 && f.cover.contentDisappearances == 1 }
        XCTAssertFalse(retainedLifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 0)
        try f.binding.validate()
        try f.inspector.validate()
        f.cover.presented = false
        try await until { f.cover.coverDisappearances == 1 && f.cover.contentAppearances == 2 }
        XCTAssertTrue(f.lifetime === retainedLifetime)
        XCTAssertEqual(f.factoryEntries, 1)
        try retainedLifetime.validateMountedSource()
        XCTAssertTrue(f.conversationHost?.view.window === f.conversationWindow)
        f.kitLifetime.retire()
        XCTAssertTrue(retainedLifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 1)
        XCTAssertThrowsError(try retainedLifetime.validateMountedSource())
        try await f.host.retireAndDrain()
        XCTAssertEqual(f.serviceDrains, 1)
        XCTAssertEqual(try String(contentsOf: f.noteURL, encoding: .utf8), "Original Notebook source\n")
        XCTAssertEqual(try f.application.conversation(f.installation.conversationID).id, f.record.id)
    }

    func testFactoryReplacementWaitsForExactDisplayedOwnerAndHostServices() async throws {
        let f = try await fixture()
        f.mountConversation()
        try await until { f.lifetime.isBound }
        let entered = f.signal(), release = f.signal()
        defer { release.fire() }
        f.serviceDrain = { entered.fire(); await release.wait() }
        var published = false
        let replacement = Task { @MainActor in
            try await f.host.install { _ in throw FixtureError.unexpectedSuccessor }
            published = true
        }
        try await until { entered.fired }
        XCTAssertTrue(f.lifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 1)
        XCTAssertFalse(published)
        XCTAssertNil(f.host.capability(for: f.binding))
        release.fire()
        try await replacement.value
        XCTAssertTrue(published)
        XCTAssertEqual(f.serviceDrains, 1)
        XCTAssertNotNil(f.host.capability(for: f.binding))
        XCTAssertEqual(f.factoryEntries, 1)
    }

    func testTerminalJoinRetainsOriginalFailureAndStillDrainsTaskAndServices() async throws {
        let f = try await fixture()
        try f.installation.claim()
        let owner = HanlinAppAgentSessionOwner()
        try f.lifetime.bind(owner: owner, sourceID: f.executionSceneID, record: f.record,
            modelContext: f.application.modelContainer.mainContext, sceneID: f.executionSceneID,
            validate: { try f.binding.validate(); try f.inspector.validate() },
            retire: { { throw HanlinHostError.unresolvedWrite } })
        f.expectedDrainFailure = true
        let taskEntered = f.signal(), taskRelease = f.signal()
        let servicesEntered = f.signal(), servicesRelease = f.signal()
        defer { taskRelease.fire(); servicesRelease.fire() }
        let token = UUID()
        var taskFinished = false
        let original = Task { @MainActor in
            await HanlinConversationLifetime.withOriginalExecution(lifetime: f.lifetime) {
                defer { f.lifetime.originalTaskFinished(token) }
                taskEntered.fire()
                await taskRelease.wait()
                taskFinished = true
            }
        }
        try f.lifetime.retainOriginalTask(original, id: token, owner: owner, sourceID: f.executionSceneID)
        try await until { taskEntered.fired }
        f.serviceDrain = {
            servicesEntered.fire()
            await servicesRelease.wait()
            throw FixtureError.serviceDrain
        }
        var reentrant: Task<Void, any Error>?
        f.onServiceRevoke = { reentrant = f.installation.retire() }
        let retirement = f.installation.retire()
        XCTAssertTrue(original.isCancelled)
        XCTAssertTrue(f.lifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 1)
        XCTAssertFalse(taskFinished)
        XCTAssertFalse(servicesEntered.fired)
        taskRelease.fire()
        try await until { servicesEntered.fired }
        XCTAssertTrue(taskFinished)
        var returned = false
        let waiter = Task { @MainActor in
            do { try await retirement.value; XCTFail("The original write failure was lost") }
            catch { XCTAssertEqual(error as? HanlinHostError, .unresolvedWrite) }
            returned = true
        }
        await Task.yield()
        XCTAssertFalse(returned)
        servicesRelease.fire()
        await waiter.value
        do { try await XCTUnwrap(reentrant).value; XCTFail("A reentrant join lost the same failure") }
        catch { XCTAssertEqual(error as? HanlinHostError, .unresolvedWrite) }
        XCTAssertEqual(f.serviceDrains, 1)
        XCTAssertEqual(f.serviceRevocations, 1)
    }

    func testLateFactoryCompletionAfterKitRetirementDrainsWithoutMounting() async throws {
        let factoryEntered = Signal(), factoryRelease = Signal()
        defer { factoryRelease.fire() }
        let f = try await fixture { value, _ in
            factoryEntered.fire()
            await factoryRelease.wait() // The actual preparation tail survives cancellation.
            return try XCTUnwrap(value.installation)
        }
        f.gates.append(factoryRelease)
        f.mountConversation()
        try await until { factoryEntered.fired }
        XCTAssertFalse(f.lifetime.isBound)
        f.kitLifetime.retire()
        var returned = false
        let joining = Task { @MainActor in
            try await f.host.retireAndDrain()
            returned = true
        }
        await Task.yield()
        XCTAssertFalse(returned)
        factoryRelease.fire()
        try await joining.value
        XCTAssertTrue(returned)
        XCTAssertTrue(f.lifetime.isInvalidated)
        XCTAssertFalse(f.lifetime.isBound)
        XCTAssertEqual(f.serviceRevocations, 1)
        XCTAssertEqual(f.serviceDrains, 1)
        XCTAssertEqual(f.factoryEntries, 1)
    }

    func testRetiredNativeBindingRemainsDeniedBySuppliedLifetimeAndInstallation() async throws {
        let f = try await fixture()
        try f.installation.claim()
        try f.installation.validate()
        f.binding.invalidate()
        XCTAssertThrowsError(try f.lifetime.validateSource())
        XCTAssertThrowsError(try f.installation.validate())
        XCTAssertEqual(try String(contentsOf: f.noteURL, encoding: .utf8), "Original Notebook source\n")
    }

    func testDeletedCanonicalConversationCannotBeReplacedByItsIdentifier() async throws {
        let f = try await fixture()
        try f.installation.claim()
        let context = f.application.modelContainer.mainContext
        let id = try XCTUnwrap(f.record.id)
        context.delete(f.record)
        f.rowRemoved = true
        try context.save()
        let replacement = ChatRecords(id: id, name: "Different original row", type: "chat")
        context.insert(replacement)
        try context.save()
        defer { context.delete(replacement); try? context.save() }
        try f.binding.validate()
        XCTAssertThrowsError(try f.lifetime.validateSource())
        XCTAssertThrowsError(try f.installation.validate())
    }

    func testFactoryWaitsForRealSceneAndBindsSameOriginalExecutionIdentity() async throws {
        let f = try await fixture { value, scope in
            XCTAssertEqual(scope.executionSceneID, value.executionSceneID)
            XCTAssertNotEqual(scope.executionSceneID, value.binding.selection.id)
            try scope.validate()
            return try XCTUnwrap(value.installation)
        }
        f.mountConversation(suppliesScene: false)
        try await until { f.cover.contentAppearances == 1 }
        XCTAssertEqual(f.factoryEntries, 0)
        XCTAssertFalse(f.lifetime.isBound)
        XCTAssertFalse(f.lifetime.isInvalidated)
        f.executionScene.suppliesIdentity = true
        try await until { f.lifetime.isBound }
        XCTAssertEqual(f.suppliedSceneIDs, [f.executionSceneID])
        XCTAssertEqual(f.factoryEntries, 1)
        XCTAssertEqual(f.lifetime.executionSceneID, f.executionSceneID)
        XCTAssertTrue(f.conversationHost?.view.window === f.conversationWindow)
        try f.lifetime.validateMountedSource()
        try f.binding.validate()
        XCTAssertEqual(f.serviceRevocations, 0)
    }

    func testSuppliedLifetimeForAnotherSceneIsDrainedWithoutMounting() async throws {
        let f = try await fixture()
        let actualRootScene = UUID()
        XCTAssertNotEqual(actualRootScene, f.executionSceneID)
        f.mountConversation(sceneID: actualRootScene)
        try await until { f.serviceDrains == 1 }
        XCTAssertEqual(f.suppliedSceneIDs, [actualRootScene])
        XCTAssertEqual(f.factoryEntries, 1)
        XCTAssertTrue(f.lifetime.isInvalidated)
        XCTAssertFalse(f.lifetime.isBound)
        XCTAssertEqual(f.serviceRevocations, 1)
        try await f.host.retireAndDrain()
        XCTAssertEqual(f.serviceDrains, 1)
        try f.binding.validate()
        XCTAssertEqual(try f.application.conversation(f.installation.conversationID).id, f.record.id)
    }

    func testMountedSceneReplacementRetiresOnlyTheOriginalDisplayedOwner() async throws {
        let f = try await fixture()
        f.mountConversation()
        try await until { f.lifetime.isBound }
        let original = try XCTUnwrap(f.lifetime)
        f.executionScene.id = UUID()
        try await until { original.isInvalidated && f.serviceDrains == 1 }
        XCTAssertTrue(f.lifetime === original)
        XCTAssertEqual(f.suppliedSceneIDs, [f.executionSceneID])
        XCTAssertEqual(f.factoryEntries, 1)
        XCTAssertEqual(f.serviceRevocations, 1)
        XCTAssertThrowsError(try original.validateMountedSource())
        try await f.host.retireAndDrain()
        XCTAssertEqual(f.serviceDrains, 1)
        try f.binding.validate()
        XCTAssertEqual(try String(contentsOf: f.noteURL, encoding: .utf8), "Original Notebook source\n")
    }

    func testSceneReplacementDuringFactoryWaitDrainsWithoutAdoptingItsCompletion() async throws {
        let entered = Signal(), release = Signal()
        var issuedScope: NotebookHanlinSourceScope?
        defer { release.fire() }
        let f = try await fixture { value, scope in
            issuedScope = scope
            entered.fire()
            await release.wait()
            return try XCTUnwrap(value.installation)
        }
        f.gates.append(release)
        f.mountConversation()
        try await until { entered.fired }
        let oldScene = f.executionSceneID
        let capturedScope = try XCTUnwrap(issuedScope)
        try capturedScope.validate()
        f.executionScene.id = UUID()
        // Observe the actual captured supplier validator closing before its
        // original suspended operation is released; no timing assumption.
        try await until { (try? capturedScope.validate()) == nil }
        release.fire()
        try await until { f.serviceDrains == 1 }
        XCTAssertEqual(f.suppliedSceneIDs, [oldScene])
        XCTAssertEqual(f.factoryEntries, 1)
        XCTAssertFalse(f.lifetime.isBound)
        XCTAssertTrue(f.lifetime.isInvalidated)
        XCTAssertEqual(f.serviceRevocations, 1)
        try await f.host.retireAndDrain()
        XCTAssertEqual(f.serviceDrains, 1)
        try f.binding.validate()
    }

    func testDifferentWindowsKeepTheirOriginalConversationOwnersIndependent() async throws {
        let (first, second) = try await fixturePair()
        XCTAssertNotEqual(first.executionSceneID, second.executionSceneID)
        first.mountConversation()
        try await until { first.lifetime.isBound }
        second.mountConversation()
        try await until { second.lifetime.isBound }
        XCTAssertFalse(first.lifetime.isInvalidated)
        XCTAssertFalse(second.lifetime.isInvalidated)
        XCTAssertEqual(first.serviceRevocations, 0)
        XCTAssertEqual(second.serviceRevocations, 0)
        XCTAssertFalse(first.conversationWindow === second.conversationWindow)
        XCTAssertTrue(first.conversationHost?.view.window === first.conversationWindow)
        XCTAssertTrue(second.conversationHost?.view.window === second.conversationWindow)
        try first.lifetime.validateMountedSource()
        try second.lifetime.validateMountedSource()
        first.kitLifetime.retire()
        try await until { first.serviceDrains == 1 }
        XCTAssertEqual(first.serviceRevocations, 1)
        XCTAssertEqual(second.serviceRevocations, 0)
        XCTAssertEqual(second.serviceDrains, 0)
        XCTAssertEqual(first.factoryEntries, 1)
        XCTAssertEqual(second.factoryEntries, 1)
        try second.lifetime.validateMountedSource()
        try XCTUnwrap(second.issuedScope).validate()
        XCTAssertTrue(second.conversationHost?.view.window === second.conversationWindow)
    }

    func testAnotherWindowCanPrepareWhileAnOriginalRetirementIsBlocked() async throws {
        let (first, second) = try await fixturePair()
        first.mountConversation()
        try await until { first.lifetime.isBound }
        let entered = first.signal(), release = first.signal()
        var completed = false
        defer { release.fire() }
        first.serviceDrain = { entered.fire(); await release.wait(); completed = true }
        first.kitLifetime.retire()
        try await until { entered.fired }
        second.mountConversation()
        try await until { second.lifetime.isBound }
        XCTAssertFalse(release.fired)
        XCTAssertFalse(completed)
        XCTAssertEqual(second.factoryEntries, 1)
        XCTAssertEqual(second.serviceRevocations, 0)
        try second.lifetime.validateMountedSource()
        release.fire()
        try await until { completed }
        try second.lifetime.validateMountedSource()
    }

    func testUnrelatedFailedPreparationDoesNotPoisonAWindowButGlobalJoinRetainsIt() async throws {
        let (first, second) = try await fixturePair()
        first.expectedDrainFailure = true
        second.expectedDrainFailure = true // They share the same global retirement barrier.
        first.serviceDrain = { throw FixtureError.serviceDrain }
        first.mountConversation(sceneID: UUID()) // Refuse its genuinely wrong-scene lifetime.
        try await until {
            guard let scope = first.issuedScope else { return false }
            return (try? scope.validate()) == nil
        }
        XCTAssertEqual(first.serviceDrains, 1)
        XCTAssertTrue(first.lifetime.isInvalidated)
        XCTAssertFalse(first.lifetime.isBound)
        try first.binding.validate()
        try first.inspector.validate()
        second.mountConversation()
        try await until { second.lifetime.isBound }
        XCTAssertEqual(second.factoryEntries, 1)
        XCTAssertEqual(second.serviceRevocations, 0)
        try second.lifetime.validateMountedSource()
        do {
            try await first.host.retireAndDrain()
            XCTFail("The original failed preparation's write/service error was lost")
        } catch {
            guard case FixtureError.serviceDrain = error else {
                return XCTFail("Unexpected retained original error: \(error)")
            }
        }
        XCTAssertTrue(second.lifetime.isInvalidated)
        XCTAssertEqual(second.serviceRevocations, 1)
        XCTAssertEqual(second.serviceDrains, 1)
    }

    func testSameWindowReplacementStillWaitsForItsOriginalRetirement() async throws {
        let (first, second) = try await fixturePair(sameExecutionScene: true)
        first.mountConversation()
        try await until { first.lifetime.isBound }
        let originalWindow = try XCTUnwrap(first.conversationWindow)
        let entered = first.signal(), release = first.signal()
        var completed = false
        defer { release.fire() }
        first.serviceDrain = { entered.fire(); await release.wait(); completed = true }
        second.mountConversation(in: originalWindow)
        try await until { entered.fired }
        XCTAssertTrue(first.lifetime.isInvalidated)
        XCTAssertEqual(first.serviceRevocations, 1)
        XCTAssertFalse(second.lifetime.isBound)
        XCTAssertEqual(second.factoryEntries, 0)
        XCTAssertFalse(completed)
        XCTAssertTrue(second.conversationWindow === originalWindow)
        release.fire()
        try await until { completed && second.lifetime.isBound }
        XCTAssertEqual(first.serviceDrains, 1)
        XCTAssertEqual(second.factoryEntries, 1)
        XCTAssertEqual(second.serviceRevocations, 0)
        XCTAssertEqual(first.executionSceneID, second.executionSceneID)
        try second.lifetime.validateMountedSource()
        try second.binding.validate()
    }
}
#endif
