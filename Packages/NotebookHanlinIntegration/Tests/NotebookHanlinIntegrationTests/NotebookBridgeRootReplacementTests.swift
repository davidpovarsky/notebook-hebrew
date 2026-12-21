import Foundation
import HanlinAgentCore
import HanlinExternalBridge
import HanlinExternalBridgeUI
import HanlinHostContracts
import HanlinPlatformContracts
import Testing
@testable import NotebookHanlinIntegration

/// The actual Notebook owner and original P3 scene/client, stopped before
/// network authorization. No model, credential, live session or document grant.
@Suite(.timeLimit(.minutes(1))) @MainActor
struct NotebookBridgeRootReplacementTests {
    @Test func staleCallbackCannotTearDownApplicationRegistration() throws {
        let owner = NotebookHanlinApplication.shared
        let revision = owner.bridgeRegistrationRevision
        #expect(throws: NotebookBridgeRegistrationError.staleConfiguration) {
            try owner.replaceExternalBridge(nil, replacing: UUID())
        }
        #expect(owner.bridgeRegistrationRevision == revision)
    }

    @Test func registrationRequiresOriginalHostAndCurrentConfiguration() throws {
        let first = UUID(), second = UUID(), revision = UUID()
        let app = "com.davidpovarsky.NotebookHebrew"
        #expect(throws: NotebookBridgeRegistrationError.self) {
            try NotebookBridgeRegistration.checkReplacement(
                revision: revision, expected: UUID(), current: nil, next: first, bundleIdentifier: app, active: true)
        }
        try NotebookBridgeRegistration.checkReplacement(
            revision: revision, expected: revision, current: nil, next: first, bundleIdentifier: app, active: true)
        try NotebookBridgeRegistration.checkReplacement(
            revision: revision, expected: revision, current: first, next: second, bundleIdentifier: app, active: true)
        try NotebookBridgeRegistration.checkReplacement(
            revision: revision, expected: revision, current: second, next: nil, bundleIdentifier: nil, active: false)
        #expect(throws: NotebookBridgeRegistrationError.self) {
            try NotebookBridgeRegistration.checkReplacement(
                revision: revision, expected: UUID(), current: second, next: nil, bundleIdentifier: app, active: true)
        }
        #expect(throws: NotebookBridgeRegistrationError.self) {
            try NotebookBridgeRegistration.checkReplacement(
                revision: revision, expected: revision, current: first, next: first, bundleIdentifier: app, active: true)
        }
        #expect(throws: NotebookBridgeRegistrationError.self) {
            try NotebookBridgeRegistration.checkReplacement(
                revision: revision, expected: revision, current: nil, next: first, bundleIdentifier: app + ".dev", active: true)
        }
        #expect(throws: NotebookBridgeRegistrationError.self) {
            try NotebookBridgeRegistration.checkReplacement(
                revision: revision, expected: revision, current: nil, next: first, bundleIdentifier: app, active: false)
        }
    }

    @Test func emptySourceWorkspaceReplacementWaitsForOriginalDrain() async throws {
        let firstWorkspace = NotebookBridgeWorkspaceToken(), secondWorkspace = NotebookBridgeWorkspaceToken()
        let generation = UUID()
        let firstKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(firstWorkspace), generation: generation)
        let secondKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(secondWorkspace), generation: generation)
        let emptySource = NotebookBridgeSourceIdentity(note: nil, url: nil)
        #expect(NotebookBridgeContextKey(mount: firstKey, source: emptySource)
                != NotebookBridgeContextKey(mount: secondKey, source: emptySource))
        let owner = NotebookBridgeRootOwner(deviceDisplayName: "Notebook fixture")
        let state = NotebookBridgeNativeState(), gate = NotebookBridgeDrainGate()
        state.gate = gate
        let fixture = try makeNotebookBridgeInstallation(state)
        try await owner.mount(key: firstKey, makeInstallation: { fixture.installation }).value
        try await rejectNotebookBridgeConnection(owner.scene)
        let original = owner.scene
        let before = state.invalidations
        var requested: [ObjectIdentifier] = []
        let replacement = owner.mount(key: secondKey, makeInstallation: {
            requested.append(ObjectIdentifier(secondWorkspace))
            throw HanlinExternalBridgeError.denied
        })
        #expect(state.invalidations == before + 1)
        #expect(original.settingsActions.connect == nil)
        await gate.waitUntilEntered()
        #expect(owner.scene === original && owner.currentScene(matching: secondKey) == nil)
        #expect(requested.isEmpty && state.drains == 1)
        await gate.release()
        try await replacement.value
        let successor = owner.scene
        #expect(successor !== original && owner.currentScene(matching: secondKey) === successor)
        #expect(successor.settingsActions.connect != nil && requested.isEmpty)
        #expect(owner.retire(matching: firstKey) == nil)
        #expect(owner.scene === successor && successor.settingsActions.connect != nil)
        try await rejectNotebookBridgeConnection(successor)
        #expect(requested == [ObjectIdentifier(secondWorkspace)])
        #expect(await fixture.credentials.accessCalls == 0)
        let retirement = try #require(owner.retire(matching: secondKey))
        try await retirement.value
    }

    @Test func failedDrainRemainsAcrossConfigurationGenerations() async throws {
        let workspace = NotebookBridgeWorkspaceToken()
        let initial = NotebookBridgeMountKey(workspace: ObjectIdentifier(workspace), generation: UUID())
        let next = NotebookBridgeMountKey(workspace: ObjectIdentifier(workspace), generation: UUID())
        let later = NotebookBridgeMountKey(workspace: ObjectIdentifier(workspace), generation: UUID())
        let emptySource = NotebookBridgeSourceIdentity(note: nil, url: nil)
        #expect(NotebookBridgeContextKey(mount: initial, source: emptySource)
                != NotebookBridgeContextKey(mount: next, source: emptySource))
        let owner = NotebookBridgeRootOwner(deviceDisplayName: "Notebook fixture")
        let state = NotebookBridgeNativeState()
        state.failDrain = true
        let fixture = try makeNotebookBridgeInstallation(state)
        try await owner.mount(key: initial, makeInstallation: { fixture.installation }).value
        try await rejectNotebookBridgeConnection(owner.scene)
        let original = owner.scene
        var issued = 0
        let factory: HanlinBridgeHostScene.InstallationFactory = {
            issued += 1
            throw HanlinExternalBridgeError.denied
        }
        await expectNotebookDrainFailure(owner.mount(key: next, makeInstallation: factory))
        await expectNotebookDrainFailure(owner.mount(key: next, makeInstallation: factory))
        await expectNotebookDrainFailure(owner.mount(key: later, makeInstallation: factory))
        #expect(owner.scene === original && original.lastCleanupError != nil)
        #expect(owner.currentScene(matching: later) == nil && original.settingsActions.connect == nil)
        #expect(issued == 0 && state.drains == 1)
        #expect(await fixture.credentials.accessCalls == 0)
    }

    @Test func obsoleteCompletionAndDisappearanceCannotReplaceLatestWorkspace() async throws {
        let first = NotebookBridgeWorkspaceToken(), abandoned = NotebookBridgeWorkspaceToken()
        let latest = NotebookBridgeWorkspaceToken(), generation = UUID()
        let firstKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(first), generation: generation)
        let abandonedKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(abandoned), generation: generation)
        let latestKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(latest), generation: generation)
        let owner = NotebookBridgeRootOwner(deviceDisplayName: "Notebook fixture")
        let state = NotebookBridgeNativeState(), gate = NotebookBridgeDrainGate()
        state.gate = gate
        let fixture = try makeNotebookBridgeInstallation(state)
        try await owner.mount(key: firstKey, makeInstallation: { fixture.installation }).value
        try await rejectNotebookBridgeConnection(owner.scene)
        let original = owner.scene
        var abandonedCalls = 0, latestCalls = 0
        let obsolete = owner.mount(key: abandonedKey, makeInstallation: {
            abandonedCalls += 1
            throw HanlinExternalBridgeError.denied
        })
        await gate.waitUntilEntered()
        let disappearance = try #require(owner.retire(matching: abandonedKey))
        let successor = owner.mount(key: latestKey, makeInstallation: {
            latestCalls += 1
            throw HanlinExternalBridgeError.denied
        })
        #expect(owner.scene === original && owner.currentScene(matching: latestKey) == nil)
        await gate.release()
        try await disappearance.value
        try await successor.value
        switch await obsolete.result {
        case .success: Issue.record("Obsolete Notebook replacement reported successful publication")
        case .failure(let error): #expect(error is CancellationError)
        }
        #expect(owner.scene !== original && owner.currentScene(matching: latestKey) === owner.scene)
        #expect(owner.retire(matching: abandonedKey) == nil)
        try await rejectNotebookBridgeConnection(owner.scene)
        #expect(abandonedCalls == 0 && latestCalls == 1 && state.drains == 1)
        #expect(await fixture.credentials.accessCalls == 0)
        let retirement = try #require(owner.retire(matching: latestKey))
        try await retirement.value
    }

    @Test func delayedSourceCompletionUsesCurrentBackgroundWitness() async throws {
        let workspace = NotebookBridgeWorkspaceToken(), oldWorkspace = NotebookBridgeWorkspaceToken()
        let key = NotebookBridgeMountKey(workspace: ObjectIdentifier(workspace), generation: UUID())
        let staleKey = NotebookBridgeMountKey(workspace: ObjectIdentifier(oldWorkspace), generation: UUID())
        let owner = NotebookBridgeRootOwner(deviceDisplayName: "Notebook fixture")
        var factoryCalls = 0
        try await owner.mount(key: key, makeInstallation: {
            factoryCalls += 1
            throw HanlinExternalBridgeError.denied
        }).value
        let scene = owner.scene
        owner.recordVisibility(.init(mount: key, isActive: true))
        await scene.setAvailability(.visible)
        let gate = NotebookBridgeDrainGate()
        let sourceCompletion = Task { @MainActor in
            await gate.pause()
            await owner.restoreAvailability(matching: key, scene: scene)
        }
        await gate.waitUntilEntered()
        // Observation must revoke immediately, before chrome's asynchronous
        // phase task or the held source completion gets another turn.
        owner.recordVisibility(.init(mount: key, isActive: false))
        let beforeChrome = try #require(scene.settingsActions.connect)
        do { try await beforeChrome(); Issue.record("Inactive observation left the original scene callable") }
        catch { #expect(error as? HanlinExternalBridgeError == .offline) }
        #expect(factoryCalls == 0)
        await scene.setAvailability(.background)
        // A late callback from an older SwiftUI value has no witness authority.
        owner.recordVisibility(.init(mount: staleKey, isActive: true))
        await gate.release()
        await sourceCompletion.value
        let connect = try #require(scene.settingsActions.connect)
        do { try await connect(); Issue.record("A delayed source completion reactivated a background root") }
        catch { #expect(error as? HanlinExternalBridgeError == .offline) }
        #expect(factoryCalls == 0 && !scene.isConfigured)
        let retirement = try #require(owner.retire(matching: key))
        try await retirement.value
    }
}

@MainActor private final class NotebookBridgeWorkspaceToken { }

@MainActor private final class NotebookBridgeNativeState {
    var invalidations = 0
    var drains = 0
    var failDrain = false
    var gate: NotebookBridgeDrainGate?
}

@MainActor private func rejectNotebookBridgeConnection(_ scene: HanlinBridgeHostScene) async throws {
    await scene.setAvailability(.visible)
    let connect = try #require(scene.settingsActions.connect)
    do { try await connect(); Issue.record("Fixture unexpectedly issued external authority") }
    catch { #expect(error as? HanlinExternalBridgeError == .denied) }
}

@MainActor private func expectNotebookDrainFailure(_ task: Task<Void, any Error>) async {
    switch await task.result {
    case .success: Issue.record("A failed original drain admitted a replacement Notebook owner")
    case .failure(let error): #expect(error as? HanlinBridgeHostRetirementError == .nativeDrainFailed)
    }
}

@MainActor private func makeNotebookBridgeInstallation(_ state: NotebookBridgeNativeState) throws -> (
    installation: HanlinBridgeHostInstallation, credentials: NotebookBridgeNoNetworkCredentials
) {
    let host = NotebookBridgeUnusedHost()
    let dispatcher = HanlinHostDispatcher(host: host)
    let bridge = HanlinExternalHostBridge(host: host, dispatcher: dispatcher)
    let credentials = NotebookBridgeNoNetworkCredentials()
    let transport = try HanlinBridgeHTTPTransport(
        gatewayURL: #require(URL(string: "https://notebook-bridge-boundary.invalid")), credentials: credentials)
    let device = try HanlinBridgeDeviceIdentity(deviceID: UUID().uuidString,
        deviceName: "Notebook fixture", appName: "Notebook")
    let client = HanlinExternalBridgeClient(bridge: bridge, transport: transport, device: device)
    let installation = HanlinBridgeHostInstallation(client: client,
        sessionProvider: { throw HanlinExternalBridgeError.denied }, validateHost: { },
        invalidateExternalAuthority: { state.invalidations += 1 },
        drainExternalAuthority: {
            state.drains += 1
            if let gate = state.gate { await gate.pause() }
            if state.failDrain { throw HanlinExternalBridgeError.denied }
        },
        authorizeConnection: { throw HanlinExternalBridgeError.denied })
    return (installation, credentials)
}

/// The original dispatcher/client are exercised without issuing a native session
/// or allowing transport authorization. This is a lifetime boundary fixture.
private actor NotebookBridgeUnusedHost: HanlinHostIntegration {
    nonisolated let apiVersion = HanlinAPIVersion(major: 1, minor: 0)
    func context(for session: HanlinHostSession) async throws -> HanlinHostContext { throw HanlinHostError.staleContext }
    func catalog(for context: HanlinHostContext) async throws -> HanlinHostCatalog { throw HanlinHostError.staleContext }
    func execute(_ invocation: HanlinHostInvocation, progress: @escaping HanlinHostProgressHandler)
        async throws -> HanlinHostExecutionResult { throw HanlinHostError.staleContext }
    func cancel(_ invocation: HanlinToolInvocationID) async { }
    func open(_ destination: HanlinHostDestination) async throws -> HanlinHostNavigationResult {
        throw HanlinHostError.staleContext
    }
}

private actor NotebookBridgeNoNetworkCredentials: HanlinBridgeCredentialProvider {
    private(set) var accessCalls = 0
    func accessToken(for resource: URL) throws -> String {
        accessCalls += 1
        throw HanlinExternalBridgeError.unauthenticated
    }
    func revoke() { }
}

private actor NotebookBridgeDrainGate {
    private var entered = false
    private var released = false
    private var entryWaiters: [CheckedContinuation<Void, Never>] = []
    private var releaseWaiter: CheckedContinuation<Void, Never>?
    func pause() async {
        entered = true
        for waiter in entryWaiters { waiter.resume() }
        entryWaiters.removeAll()
        guard !released else { return }
        await withCheckedContinuation { releaseWaiter = $0 }
    }
    func waitUntilEntered() async {
        guard !entered else { return }
        await withCheckedContinuation { entryWaiters.append($0) }
    }
    func release() {
        released = true
        releaseWaiter?.resume()
        releaseWaiter = nil
    }
}
