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
    let deviceID: String
    private let session: String
    private var context: HanlinHostContext?
    private var lease: (value: String, client: String, refreshAt: Date)?

    init?() {
        let store = ITorahAccountStore.shared
        store.reloadFromSharedKeychain()
        guard let active = store.activeSession, let device = active.deviceID, !device.isEmpty,
              !active.account.subject.isEmpty, !active.sessionToken.isEmpty,
              active.sessionToken.rangeOfCharacter(from: .controlCharacters) == nil else { return nil }
        subject = active.account.subject
        deviceID = device
        session = active.sessionToken
    }

    func bind(_ context: HanlinHostContext) {
        self.context = context
        lease = nil
    }

    func invalidate() {
        context = nil
        lease = nil
    }

    func current(_ expected: HanlinHostContext) -> Bool {
        guard context == expected, UIApplication.shared.applicationState == .active,
              UIApplication.shared.isProtectedDataAvailable,
              Bundle.main.bundleIdentifier == expected.namespace.app else { return false }
        let store = ITorahAccountStore.shared
        store.reloadFromSharedKeychain()
        guard let active = store.activeSession else { return false }
        return active.account.subject.utf8.elementsEqual(subject.utf8)
            && active.deviceID?.utf8.elementsEqual(deviceID.utf8) == true
            && active.sessionToken.utf8.elementsEqual(session.utf8)
    }

    func accessToken(for resource: URL) async throws -> String {
        guard resource == Self.origin.appendingPathComponent("mcp"), let context,
              current(context) else { throw HanlinHostError.denied }
        if let lease, lease.refreshAt > .now { return lease.value }
        let ns = context.namespace
        let endpoint = Self.origin.appendingPathComponent("api/auth/native-host")
        var request = URLRequest(url: endpoint)
        request.httpMethod = "POST"
        request.setValue("Bearer " + session, forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: [
            "service": "notebook", "app_id": ns.app, "device_id": deviceID,
            "scene_id": context.sceneID.uuidString.lowercased(),
            "generation": context.generation.uuidString.lowercased(),
            "namespace": ["app": ns.app, "account": ns.account, "workspace": ns.workspace, "space": ns.space]
        ] as [String: Any])
        let configuration = URLSessionConfiguration.ephemeral
        configuration.httpCookieStorage = nil
        configuration.urlCredentialStorage = nil
        configuration.urlCache = nil
        let transport = URLSession(configuration: configuration, delegate: NotebookNoRedirect(), delegateQueue: nil)
        defer { transport.invalidateAndCancel() }
        let (data, response) = try await transport.data(for: request)
        guard current(context), let http = response as? HTTPURLResponse, http.url == endpoint,
              http.statusCode == 200, http.mimeType == "application/json", data.count <= 32768 else {
            throw HanlinHostError.denied
        }
        struct Grant: Decodable {
            let access_token: String
            let client_id: String
            let expires_in: Int
        }
        let grant = try JSONDecoder().decode(Grant.self, from: data)
        guard grant.expires_in > 0, !grant.access_token.isEmpty, !grant.client_id.isEmpty,
              grant.access_token.rangeOfCharacter(from: .controlCharacters) == nil else { throw HanlinHostError.denied }
        lease = (grant.access_token, grant.client_id, .now.addingTimeInterval(Double(grant.expires_in - 30)))
        return grant.access_token
    }

    func revoke() async throws {
        guard let context, let lease, current(context) else {
            invalidate()
            throw HanlinHostError.denied
        }
        invalidate()
        try await ITorahAccountStore.shared.revokeAuthorizedClient(lease.client)
    }
}

private final class NotebookNoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse, newRequest request: URLRequest,
                    completionHandler: @escaping @Sendable (URLRequest?) -> Void) {
        completionHandler(nil)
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
