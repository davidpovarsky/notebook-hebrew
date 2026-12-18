import Foundation
import Observation
import SwiftUI
import NotebookKit
import NotebookInlineMiniApps
import HanlinMiniAppCore

/// Adapts the original asynchronous acquisition to Notebook's synchronous native
/// activation factory. The native access, original mounted handle and its input
/// frontier stay together; this object owns no runtime, document or state store.
@MainActor @Observable
final class NotebookTextStudioMountedPresentation {
    typealias OpenInstance = @MainActor (NotebookTextStudioInstanceAccess) async throws
        -> HanlinMiniAppMountedInstance

    private(set) var mounted: HanlinMiniAppMountedInstance?
    private(set) var failure: Error?
    @ObservationIgnored private let access: NotebookTextStudioInstanceAccess
    @ObservationIgnored private let openInstance: OpenInstance
    private var acquisition: Task<Void, Never>?
    @ObservationIgnored private var retired = false

    init(content: NotebookEmbeddedContent, native: NotebookEmbeddedContentAccess,
         openInstance: @escaping OpenInstance) throws {
        try native.requireSnapshot(reference: content.reference, payload: content.payload)
        access = try NotebookTextStudioInstanceAccess(native: native)
        self.openInstance = openInstance
        startAcquisition()
    }

    func presentation() -> NotebookEmbeddedContentPresentation {
        NotebookEmbeddedContentPresentation(
            view: AnyView(NotebookTextStudioMountedView(owner: self)),
            commitPendingChanges: { [self] in try await commitPendingChanges() },
            replaceDocument: { [self] in try replaceDocument($0) },
            revoke: { [self] in revoke() },
            transitionBehavior: .preserve,
            hasPendingChanges: { [self] in hasPendingChanges })
    }

    var hasPendingChanges: Bool {
        !retired && (acquisition != nil || failure != nil || mounted?.hasPendingChanges == true)
    }

    func commitPendingChanges() async throws {
        try requireCurrent()
        // A close/transition cannot acknowledge an acquisition which is still
        // entering its original input frontier.
        if let acquisition { await acquisition.value }
        try requireCurrent()
        if let failure { throw failure }
        guard let mounted else { throw HanlinMiniAppInstanceError.closed }
        try await mounted.commitPendingChanges()
        try requireCurrent()
    }

    func replaceDocument(_ payload: Data) throws {
        try requireCurrent()
        let snapshot = try access.currentSnapshot()
        guard snapshot.payload == payload else {
            throw NotebookEmbeddedContentError.staleRevision
        }
        if let mounted {
            try mounted.replaceSnapshot(snapshot)
            try requireCurrent()
        } else if let failure {
            throw failure
        } else {
            guard acquisition != nil else { throw HanlinMiniAppInstanceError.closed }
            // Nothing has entered a view yet. Acquisition installs the exact
            // current native snapshot before publishing its original handle.
            // This is presentation reconciliation, never an input or save ACK.
        }
    }

    var canRetry: Bool {
        !retired && failure != nil && acquisition == nil && mounted == nil
    }

    func retry() {
        guard canRetry else { return }
        do {
            try requireCurrent()
            failure = nil
            startAcquisition()
        } catch {
            failure = error
        }
    }

    private func startAcquisition() {
        acquisition = Task { @MainActor [weak self] in
            guard let self else { return }
            await self.acquire(using: self.openInstance)
        }
    }

    func revoke() {
        guard !retired else { return }
        retired = true
        acquisition?.cancel()
        mounted?.revoke()
        mounted = nil
    }

    /// An asynchronous owner can also join the already-started acquisition after
    /// retirement. The synchronous native revoke hook still revokes immediately.
    func retireAndDrain() async {
        let pending = acquisition
        revoke()
        await pending?.value
    }

    private func acquire(using openInstance: OpenInstance) async {
        defer { acquisition = nil }
        var opened: HanlinMiniAppMountedInstance?
        do {
            try requireCurrent()
            let instance = try await openInstance(access)
            opened = instance
            try requireCurrent()
            guard instance.identity == access.identity else {
                throw HanlinMiniAppInstanceError.foreignInstance
            }
            // An authoritative native replacement can arrive while catalog or
            // producer acquisition is suspended. No view is exposed until the
            // original producer has adopted the actual current native snapshot.
            try instance.replaceSnapshot(access.currentSnapshot())
            try requireCurrent()
            mounted = instance
            failure = nil
        } catch {
            // The producer may finish after native retirement. Retire that exact
            // returned handle; never attach it to another note or reacquire.
            opened?.revoke()
            if !retired { failure = error }
        }
    }

    private func requireCurrent() throws {
        try Task.checkCancellation()
        guard !retired else { throw HanlinMiniAppInstanceError.closed }
        try access.requireCurrent()
    }

    isolated deinit { revoke() }
}

@MainActor
private struct NotebookTextStudioMountedView: View {
    @Bindable var owner: NotebookTextStudioMountedPresentation

    var body: some View {
        if let mounted = owner.mounted {
            mounted.view
        } else if owner.failure != nil {
            ContentUnavailableView {
                Label(String(localized: "Mini App Unavailable", bundle: .module),
                      systemImage: "exclamationmark.triangle")
            } actions: {
                Button {
                    owner.retry()
                } label: {
                    Label(String(localized: "Retry", bundle: .module), systemImage: "arrow.clockwise")
                        .labelStyle(.iconOnly)
                        .frame(minWidth: 44, minHeight: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityIdentifier("notebook-textstudio-retry")
                .disabled(!owner.canRetry)
            }
        } else {
            ProgressView()
        }
    }
}
