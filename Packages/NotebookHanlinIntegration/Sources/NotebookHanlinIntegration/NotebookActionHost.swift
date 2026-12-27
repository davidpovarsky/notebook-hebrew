#if os(iOS)
import Foundation
import HanlinAgentCore
import HanlinHostContracts
import HanlinPlatformContracts
import NotebookKit
import UIKit

enum NotebookAction: String, CaseIterable {
    case read = "read_current_note"
    case create = "create_note"

    static func declarations() throws -> [HanlinHostTool] { try allCases.map { try $0.tool() } }

    func tool() throws -> HanlinHostTool {
        let id = try HanlinLogicalToolID(providerInstanceID: .init(validating: "notebook.host"),
                                         localToolID: .init(validating: rawValue))
        let revision = try HanlinDescriptorRevision(1)
        let data = Data((self == .read
            ? #"{"type":"object","properties":{},"additionalProperties":false}"#
            : #"{"type":"object","properties":{"text":{"type":"string"}},"required":["text"],"additionalProperties":false}"#).utf8)
        let schema = try HanlinJSONSchemaDocument.decodeCanonicalJSON(data, defaultDialect: .draft2020_12)
        let name = self == .read ? "Read Current Note" : "Create Note"
        let description = self == .read ? "Read the text of the open note." : "Create a note in the default folder."
        return try .init(route: .init(alias: rawValue, logicalToolID: id, descriptorRevision: revision),
            descriptor: .init(logicalID: id, descriptorRevision: revision, owner: .system,
                title: .init(["en": name, "he": self == .read ? "קריאת הפתק הפתוח" : "יצירת פתק"]),
                summary: .init(["en": description]), inputSchema: schema,
                risk: self == .read ? .sensitiveRead : .write, presentation: .init()),
            writeGuarantee: self == .read ? .readOnly : .independentObjectCreation,
            originalInputSchemaJSON: data)
    }

    static func matching(_ invocation: HanlinHostInvocation) -> Self? {
        guard let action = Self(rawValue: invocation.request.aliasUsed), let tool = try? action.tool(),
              invocation.request.logicalToolID == tool.route.logicalToolID,
              invocation.request.descriptorRevision == tool.route.descriptorRevision,
              invocation.writeGuarantee == tool.writeGuarantee, invocation.expectedRevision == nil else { return nil }
        return action
    }
}

/// The only native note action dispatcher. Displayed Navon conversations keep their
/// own SDK session checks. Shortcuts never inherit an external agent's session.
@MainActor
public final class NotebookActionHost: HanlinHostIntegration {
    public static let shared = NotebookActionHost(read: {
        guard UIApplication.shared.isProtectedDataAvailable, let note = Workspace.shared.note,
              note.pending == nil else { throw HanlinHostError.invalidContext }
        return note.text
    }, create: { text, authorize in
        try await QuickCapture.createNote(text, authorizeCreation: authorize)
    })

    public nonisolated let apiVersion = HanlinAPIVersion(major: 1, minor: 0)
    lazy var dispatcher = HanlinHostDispatcher(host: self)
    typealias Authorization = @MainActor () -> Bool
    typealias Create = @MainActor (String, @escaping Authorization) async throws -> Void
    private let read: @MainActor () throws -> String
    private let create: Create
    private var local: [HanlinHostSession: Authorization] = [:]
    private var localErrors: [HanlinHostSession: Error] = [:]
    private var running: Set<HanlinToolInvocationID> = []
    var external: (session: HanlinHostSession, authorized: Authorization)?

    init(read: @escaping @MainActor () throws -> String, create: @escaping Create) {
        self.read = read
        self.create = create
    }

    static func session(conversation: UUID = UUID()) throws -> HanlinHostSession {
        let namespace = try HanlinConversationNamespace(app: "com.davidpovarsky.NotebookHebrew",
            account: "local-native-library", workspace: "native-notebook", space: "library")
        return .init(conversationID: conversation,
                     context: .init(namespace: namespace, sceneID: UUID(), generation: UUID()))
    }

    public func readCurrentNote() async throws -> String {
        try await invoke(.read, json: "{}")
    }

    public func createNote(_ text: String) async throws {
        let data = try JSONEncoder().encode(["text": text])
        _ = try await invoke(.create, json: String(decoding: data, as: UTF8.self))
    }

    private func invoke(_ action: NotebookAction, json: String) async throws -> String {
        let result = try await dispatch(action, json: json, authorized: { true })
        guard case let .completed(parts) = result.result.outcome,
              case let .text(value)? = parts.first else { throw HanlinHostError.denied }
        return value
    }

    func dispatch(_ action: NotebookAction, json: String,
                  authorized: @escaping Authorization) async throws -> HanlinHostExecutionResult {
        let session = try Self.session()
        local[session] = authorized
        defer {
            local[session] = nil
            localErrors[session] = nil
        }
        let catalog = try await catalog(for: session.context)
        let result = try await dispatcher.dispatch(alias: action.rawValue, argumentsJSON: json,
            providerCallID: UUID().uuidString, runID: UUID(), step: 0,
            session: session, catalog: catalog, limits: .init())
        if let error = localErrors[session] { throw error }
        return result
    }

    private func valid(_ session: HanlinHostSession) -> Bool {
        if let authorized = local[session] { return authorized() }
        return external?.session == session && external?.authorized() == true
    }

    public func context(for session: HanlinHostSession) async throws -> HanlinHostContext {
        guard valid(session) else { throw HanlinHostError.staleContext }
        return session.context
    }

    public func catalog(for context: HanlinHostContext) async throws -> HanlinHostCatalog {
        let session = local.keys.first { $0.context == context } ?? external?.session
        guard let session, context == session.context, valid(session) else { throw HanlinHostError.staleContext }
        return .init(revision: .init(1), context: context, tools: try NotebookAction.declarations())
    }

    public func execute(_ invocation: HanlinHostInvocation,
                        progress: @escaping HanlinHostProgressHandler) async throws -> HanlinHostExecutionResult {
        let request = invocation.request
        guard await dispatcher.isReserved(invocation), let action = NotebookAction.matching(invocation),
              case let .object(args) = request.arguments else { throw HanlinHostError.invalidArguments }
        try Task.checkCancellation()
        guard running.insert(request.id).inserted else { throw HanlinHostError.duplicateInvocation }
        defer { running.remove(request.id) }
        let authorized: Authorization = { [weak self] in
            guard let self, running.contains(request.id),
                  request.deadline.map({ $0 > .now }) ?? true else { return false }
            return valid(invocation.session)
        }
        guard authorized() else { throw HanlinHostError.staleContext }
        let value: String
        switch action {
        case .read:
            guard args.isEmpty else { throw HanlinHostError.invalidArguments }
            value = try read()
        case .create:
            guard args.count == 1, case let .string(text)? = args["text"] else {
                throw HanlinHostError.invalidArguments
            }
            do { try await create(text, authorized) }
            catch {
                // Keep the existing localized Quick Capture errors on device only.
                if local[invocation.session] != nil { localErrors[invocation.session] = error }
                throw error
            }
            value = "created"
        }
        return .init(result: .init(invocationID: request.id, logicalToolID: request.logicalToolID,
            outcome: .completed([.text(value)]), completedAt: .now),
            effectState: action == .create ? .confirmedCommitted : .confirmedNoEffect,
            context: invocation.session.context,
            reconciliationReference: action == .create ? request.id.rawValue : nil)
    }

    public func cancel(_ invocation: HanlinToolInvocationID) async { running.remove(invocation) }
    public func open(_ destination: HanlinHostDestination) async throws -> HanlinHostNavigationResult {
        throw HanlinHostError.denied
    }
}
#endif
