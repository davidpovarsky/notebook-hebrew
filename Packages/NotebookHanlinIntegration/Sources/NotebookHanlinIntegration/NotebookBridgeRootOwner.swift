import Foundation
import HanlinExternalBridgeUI
import Observation

/// This generation identifies host configuration, never a conversation, session
/// or grant. Changing account or authority callbacks requires a new generation.
@MainActor
public struct NotebookHanlinBridgeConfiguration {
    public let generation: UUID
    public let makeInstallation: NotebookHanlinWorkspace.MakeBridgeInstallation

    public init(generation: UUID,
                makeInstallation: @escaping NotebookHanlinWorkspace.MakeBridgeInstallation) {
        self.generation = generation
        self.makeInstallation = makeInstallation
    }
}

/// Registration changes only. The authenticated Account owner must retain
/// the original validator and device transport in its installation factory.
/// This check cannot issue a session or grant access to any document.
enum NotebookBridgeRegistrationError: Error {
    case staleConfiguration
    case unavailable
}

enum NotebookBridgeRegistration {
    static func checkReplacement(revision: UUID, expected: UUID, current: UUID?, next: UUID?,
                                 bundleIdentifier: String?, active: Bool) throws {
        guard revision == expected, next == nil || next != current else {
            throw NotebookBridgeRegistrationError.staleConfiguration
        }
        guard next != nil else { return } // Permit teardown even after application failure.
        guard active, let bundleIdentifier,
              bundleIdentifier.utf8.elementsEqual("com.davidpovarsky.NotebookHebrew".utf8) else {
            throw NotebookBridgeRegistrationError.unavailable
        }
    }
}

struct NotebookBridgeMountKey: Hashable {
    let workspace: ObjectIdentifier
    let generation: UUID?
}

struct NotebookBridgeSourceIdentity: Hashable {
    let note: ObjectIdentifier?
    let url: URL?
}

/// A Workspace/configuration replacement is distinct even on two welcome
/// screens whose native note and URL are both nil.
struct NotebookBridgeContextKey: Hashable {
    let mount: NotebookBridgeMountKey
    let source: NotebookBridgeSourceIdentity
}

struct NotebookBridgeVisibility: Hashable {
    let mount: NotebookBridgeMountKey
    let isActive: Bool
}

/// Retains the ORIGINAL P3 scene and its checked native retirement. It issues no
/// sessions and owns no transport. Cancellation of a waiter never cancels the
/// original drain, and a failed drain cannot be cleared by another generation.
@MainActor @Observable
final class NotebookBridgeRootOwner {
    private(set) var scene: HanlinBridgeHostScene
    @ObservationIgnored private let deviceDisplayName: String
    @ObservationIgnored private var requested: NotebookBridgeMountKey?
    @ObservationIgnored private var mounted: NotebookBridgeMountKey?
    @ObservationIgnored private var epoch = UUID()
    @ObservationIgnored private var transition: Task<Void, any Error>?
    @ObservationIgnored private var visibility: NotebookBridgeVisibility?

    init(deviceDisplayName: String) {
        self.deviceDisplayName = deviceDisplayName
        scene = .init(appDisplayName: "Notebook", deviceDisplayName: deviceDisplayName)
    }

    @discardableResult
    func mount(key: NotebookBridgeMountKey,
               makeInstallation: HanlinBridgeHostScene.InstallationFactory?) -> Task<Void, any Error> {
        if requested == key {
            if let transition { return transition }
            if mounted == key { return Task { } }
            // A synchronous duplicate during retire() has no published waiter
            // yet. Refuse it rather than fabricate successful replacement.
            return Task { throw CancellationError() }
        }
        requested = key
        mounted = nil
        let ticket = UUID()
        epoch = ticket
        transition?.cancel()

        // retire() revokes synchronously and may reenter through the original
        // native invalidation callback. Publish no stale task after that callback.
        let retiring = scene.retire()
        guard epoch == ticket, requested == key else {
            return Task {
                try await retiring.value
                throw CancellationError()
            }
        }
        let task = Task { @MainActor in
            try await retiring.value
            try Task.checkCancellation()
            guard self.epoch == ticket, self.requested == key else { throw CancellationError() }
            self.scene = HanlinBridgeHostScene(appDisplayName: "Notebook",
                deviceDisplayName: self.deviceDisplayName, makeInstallation: makeInstallation)
            self.mounted = key
            self.transition = nil
        }
        transition = task
        return task
    }

    func currentScene(matching key: NotebookBridgeMountKey) -> HanlinBridgeHostScene? {
        guard requested == key, mounted == key, transition == nil else { return nil }
        return scene
    }

    func suspend(matching key: NotebookBridgeMountKey) {
        guard let current = currentScene(matching: key) else { return }
        _ = current.suspend()
    }

    /// Called only by the root's synchronous observations of its actual
    /// Environment phase. A stale old-view callback cannot overwrite a new root.
    func recordVisibility(_ value: NotebookBridgeVisibility) {
        guard requested == value.mount else { return }
        visibility = value
        // Invalidate an already-entered visible transition before it can resume
        // from P3's suspension task. Chrome still owns normal phase resumption.
        if !value.isActive { suspend(matching: value.mount) }
    }

    /// A delayed source completion uses the current original phase witness,
    /// never the SwiftUI value captured before that source operation awaited.
    func restoreAvailability(matching key: NotebookBridgeMountKey,
                             scene original: HanlinBridgeHostScene) async {
        guard !Task.isCancelled, currentScene(matching: key) === original,
              let observed = visibility, observed.mount == key else { return }
        await original.setAvailability(observed.isActive ? .visible : .background)
        guard !Task.isCancelled, currentScene(matching: key) === original else { return }
    }

    /// A disappearing stale SwiftUI value must not retire a newer Workspace.
    @discardableResult
    func retire(matching key: NotebookBridgeMountKey) -> Task<Void, any Error>? {
        guard requested == key else { return nil }
        epoch = UUID()
        requested = nil
        mounted = nil
        if visibility?.mount == key { visibility = nil }
        transition?.cancel()
        transition = nil
        // Keep the same scene until its original checked task succeeds. This
        // request is not a receipt; a later mount must await that retained task.
        return scene.retire()
    }
}
