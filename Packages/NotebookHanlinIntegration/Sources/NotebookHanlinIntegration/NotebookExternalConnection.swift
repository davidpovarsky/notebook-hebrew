#if os(iOS)
import Foundation
import HanlinExternalBridge
import HanlinHostContracts
import UIKit
import iTorahAccountKit

/// AccountKit remains the source of the active identity. An enrollment is for
/// one subject, device, application and library. Never follow an account switch.
@MainActor
final class NotebookAccountCredentials: HanlinBridgeCredentialProvider {
    static let origin = URL(string: "https://mcp.itorah.pp.ua")!
    private let subject: String
    private let accountDeviceID: String
    private var credentials: ITorahEnrolledHost!
    var deviceID: String { credentials.deviceID }
    private let session: String
    private var context: HanlinHostContext?

    init?() {
        let store = ITorahAccountStore.shared
        store.reloadFromSharedKeychain()
        guard let active = store.activeSession, let device = active.deviceID, !device.isEmpty,
              !active.account.subject.isEmpty, !active.sessionToken.isEmpty,
              active.sessionToken.rangeOfCharacter(from: .controlCharacters) == nil else { return nil }
        subject = active.account.subject
        accountDeviceID = device
        session = active.sessionToken
        guard let bundle = Bundle.main.bundleIdentifier else { return nil }
        credentials = try? ITorahEnrolledHost(service: "notebook", appID: bundle, profile: subject) { [weak self] in
            guard let self else { throw HanlinHostError.denied }
            try self.validateAccount()
            return self.session
        }
        guard credentials != nil else { return nil }
    }

    func bind(_ context: HanlinHostContext) {
        self.context = context
        let ns = context.namespace
        credentials.bind(app: ns.app, account: ns.account, workspace: ns.workspace, space: ns.space,
                         scene: context.sceneID, generation: context.generation)
    }

    func invalidate() {
        context = nil
        credentials.invalidate()
    }

    func current(_ expected: HanlinHostContext) -> Bool {
        guard context == expected, UIApplication.shared.applicationState == .active,
              UIApplication.shared.isProtectedDataAvailable,
              Bundle.main.bundleIdentifier == expected.namespace.app else { return false }
        return (try? validateAccount()) != nil
    }

    private func validateAccount() throws {
        let store = ITorahAccountStore.shared
        store.reloadFromSharedKeychain()
        guard UIApplication.shared.applicationState == .active, UIApplication.shared.isProtectedDataAvailable,
              let active = store.activeSession, active.account.subject.utf8.elementsEqual(subject.utf8),
              active.deviceID?.utf8.elementsEqual(accountDeviceID.utf8) == true,
              active.sessionToken.utf8.elementsEqual(session.utf8) else { throw HanlinHostError.denied }
    }

    func accessToken(for resource: URL) async throws -> String {
        guard resource == Self.origin.appendingPathComponent("mcp"), let context,
              current(context) else { throw HanlinHostError.denied }
        let token = try await credentials.accessToken(for: resource)
        guard current(context) else { throw HanlinHostError.denied }
        return token
    }

    func revoke() async throws {
        guard let context, current(context) else {
            invalidate()
            throw HanlinHostError.denied
        }
        self.context = nil
        try await credentials.revoke()
    }
}

@MainActor
final class NotebookExternalConnection {
    private let host = NotebookActionHost.shared
    private let conversation = UUID()
    private var client: HanlinExternalBridgeClient?
    private var account: NotebookAccountCredentials?
    private var observations: [NSObjectProtocol] = []

    func start() {
        guard observations.isEmpty else { return }
        let events = [UIApplication.didBecomeActiveNotification, UIApplication.willResignActiveNotification,
                      UIApplication.protectedDataWillBecomeUnavailableNotification,
                      UIApplication.protectedDataDidBecomeAvailableNotification]
        for event in events {
            observations.append(NotificationCenter.default.addObserver(forName: event, object: nil, queue: .main) {
                [weak self] _ in
                MainActor.assumeIsolated {
                    if event == UIApplication.willResignActiveNotification ||
                       event == UIApplication.protectedDataWillBecomeUnavailableNotification {
                        self?.suspend()
                    } else {
                        self?.resume()
                    }
                }
            })
        }
        resume()
    }

    func stop() {
        for token in observations { NotificationCenter.default.removeObserver(token) }
        observations.removeAll()
        suspend()
    }

    private func suspend() {
        host.external = nil
        account?.invalidate()
        account = nil
        guard let client else { return }
        self.client = nil
        Task { try? await client.disconnect(revokeCredentials: false) }
    }

    private func resume() {
        guard client == nil, UIApplication.shared.applicationState == .active,
              UIApplication.shared.isProtectedDataAvailable,
              Bundle.main.bundleIdentifier == "com.davidpovarsky.NotebookHebrew",
              let account = NotebookAccountCredentials(),
              let transport = try? HanlinBridgeHTTPTransport(gatewayURL: NotebookAccountCredentials.origin,
                                                              credentials: account),
              let device = try? HanlinBridgeDeviceIdentity(deviceID: account.deviceID,
                                                           deviceName: UIDevice.current.model, appName: "מחברת")
        else { return }
        let bridge = HanlinExternalHostBridge(host: host, dispatcher: host.dispatcher)
        let client = HanlinExternalBridgeClient(bridge: bridge, transport: transport, device: device)
        self.client = client
        self.account = account
        Task { [weak self] in
            await client.setAvailability(.visible)
            guard self?.client === client else { return }
            await client.start { [weak self, weak account] in
                guard let self, let account else { throw HanlinHostError.staleContext }
                return try await self.activation(for: account)
            }
        }
    }

    private func activation(for credentials: NotebookAccountCredentials) throws -> HanlinExternalActivation {
        guard credentials === account else { throw HanlinHostError.staleContext }
        let session = try NotebookActionHost.session(conversation: conversation)
        credentials.bind(session.context)
        guard credentials.current(session.context) else { throw HanlinHostError.staleContext }
        host.external = (session, { credentials.current(session.context) })
        // The device advertises its capabilities. Gateway checks the live agent's
        // read/write scope separately on every list and invocation.
        return .init(session: session, access: .init(session: session,
            allowedAliases: Set(NotebookAction.allCases.map(\.rawValue)), allowsWrites: true, expiresAt: .distantFuture))
    }
}
#endif
