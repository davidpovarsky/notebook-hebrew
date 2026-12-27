#if os(iOS) && canImport(AI_Hanlin)
import CryptoKit
import Foundation
import SwiftData
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration

/// Chats people already have were written by the component of revision 161bf2c1. The component has no versioned schema
/// or migration plan, so a newer one opens them only by SwiftData's inferred migration, and only in the same folder.
@MainActor
final class NotebookHanlinStoredChatsTests: XCTestCase {
    func testChatsOfTheFormerComponentOpenWhole() throws {
        let policy = try NotebookHanlinApplicationPolicy(bundleIdentifier: "notebook.tests." + UUID().uuidString)
        let folder = try formerFolder(of: policy)
        defer { try? FileManager.default.removeItem(at: folder) }
        let long = UUID(), pinned = UUID(), question = UUID(), answer = UUID(), group = UUID()
        let start = Date(timeIntervalSince1970: 1_700_000_000)

        do {
            let old = try ModelContainer(for: Former.schema, configurations: ModelConfiguration(
                schema: Former.schema, url: folder.appending(path: "Chat.store"), cloudKitDatabase: .none))
            // The copies below stand for the former tables only while their names are the same.
            XCTAssertEqual(Set(Former.schema.entitiesByName.keys), ["ChatRecords", "ChatMessages"])
            let first = Former.ChatRecords(id: long, name: "שיחה על פתק", lastEdited: start)
            first.input = "טיוטה"
            first.canvas = CanvasData(title: "דף", content: "תוכן", type: "markdown")
            first.hostSourceAssociationData = Data("note".utf8)
            let asked = Former.ChatMessages(id: question, role: "user", text: "מה כתוב כאן?", groupID: group, timestamp: start)
            asked.documents = ["file:///note.md"]
            asked.images = Data([1, 2, 3])
            let said = Former.ChatMessages(id: answer, role: "assistant", text: "תשובה", groupID: group,
                                           timestamp: start.addingTimeInterval(1))
            said.reasoning = "מחשבה"
            said.agentRunJSON = "{}"
            said.codeBlockData = [CodeBlock(codeType: "swift", code: "let a = 1")]
            first.messages = [asked, said]
            let second = Former.ChatRecords(id: pinned, name: nil, lastEdited: start)
            second.isPinned = true
            second.messages = [Former.ChatMessages(id: UUID(), role: "user", text: "קצרה", groupID: UUID(), timestamp: start)]
            old.mainContext.insert(first)
            old.mainContext.insert(second)
            try old.mainContext.save()
        }

        // Twice: the second time reads what the migration itself wrote.
        for _ in 0..<2 {
            let store = try policy.configuration { _, original in original }.makeModelContainer()
            let context = store.mainContext
            XCTAssertEqual(try context.fetchCount(FetchDescriptor<ChatRecords>()), 2)
            XCTAssertEqual(try context.fetchCount(FetchDescriptor<ChatMessages>()), 3)
            // The lists filter by fields the former store did not have.
            let listed = try context.fetch(FetchDescriptor<ChatRecords>(predicate: ChatRecords.listed))
            XCTAssertEqual(Set(listed.compactMap(\.id)), [long, pinned])

            let first = try XCTUnwrap(listed.first { $0.id == long })
            XCTAssertEqual(first.name, "שיחה על פתק")
            XCTAssertEqual(first.input, "טיוטה")
            XCTAssertEqual(first.lastEdited, start)
            XCTAssertEqual(first.canvas?.content, "תוכן")
            XCTAssertEqual(first.hostSourceAssociationData, Data("note".utf8))
            XCTAssertFalse(first.requiresUnlock)
            let messages = (first.messages ?? []).sorted { $0.timestamp < $1.timestamp }
            XCTAssertEqual(messages.map(\.id), [question, answer])
            XCTAssertEqual(messages.map(\.text), ["מה כתוב כאן?", "תשובה"])
            XCTAssertEqual(messages.map(\.groupID), [group, group])
            XCTAssertEqual(messages.first?.documents, ["file:///note.md"])
            XCTAssertEqual(messages.first?.images, Data([1, 2, 3]))
            XCTAssertEqual(messages.last?.reasoning, "מחשבה")
            XCTAssertEqual(messages.last?.agentRunJSON, "{}")
            XCTAssertEqual(messages.last?.codeBlockData?.first?.code, "let a = 1")

            let second = try XCTUnwrap(listed.first { $0.id == pinned })
            XCTAssertNil(second.name)
            XCTAssertTrue(second.isPinned)
            XCTAssertEqual(second.messages?.map(\.text), ["קצרה"])
            try context.save()
        }
    }

    /// Written out here on purpose: if the component changes how it names this folder, the old chats are still on the
    /// device but the app opens an empty store.
    private func formerFolder(of policy: NotebookHanlinApplicationPolicy) throws -> URL {
        let identity = try JSONEncoder().encode(
            [policy.appIdentifier, policy.accountIdentifier, policy.workspaceIdentifier])
        let name = SHA256.hash(data: identity).map { String(format: "%02x", $0) }.joined()
        let folder = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                                 appropriateFor: nil, create: true)
            .appending(path: "HanlinSDK/" + name, directoryHint: .isDirectory)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        return folder
    }
}

/// The stored fields of the two chat tables in revision 161bf2c1. A record of the past: never update it with the component.
private enum Former {
    static var schema: Schema { Schema([ChatRecords.self, ChatMessages.self]) }

    @Model
    final class ChatRecords {
        var capabilityDraftData: Data? = nil
        var agentCreationDraftData: Data? = nil
        var presentationAssignmentData: Data? = nil
        var hostSourceAssociationData: Data? = nil
        var id: UUID? = UUID()
        @Attribute(.spotlight) var name: String?
        var type: String?
        var infoDescription: String?
        var lastEdited: Date = Date()
        var isPinned: Bool = false
        var metadataWasManuallyEdited: Bool = false
        var icon: String?
        var color: String?
        var input: String? = ""
        var useModel: Int? = -1
        var selectedModelID: UUID? = nil
        var temperature: Double = -999
        var topP: Double = -999
        var maxTokens: Int = 0
        var maxMessagesNum: Int = 20
        var systemMessage: String? = ""
        var useSystemMessage: Bool = true
        var canvas: CanvasData? = nil
        var agentSDKRecordData: Data? = nil
        var agentChildSDKRecordsData: Data? = nil
        var agentChildStorageGeneration: UUID? = nil
        @Relationship(deleteRule: .cascade) var messages: [ChatMessages]?

        init(id: UUID, name: String?, lastEdited: Date) {
            self.id = id
            self.name = name
            self.type = "chat"
            self.lastEdited = lastEdited
        }
    }

    @Model
    final class ChatMessages {
        var capabilityAttachmentsData: Data? = nil
        var quoteAttachmentsData: Data? = nil
        var presentationSnapshotData: Data? = nil
        var modelFinishReason: String? = nil
        var id: UUID = UUID()
        var role: String? = "system"
        var text: String? = nil
        var translatedText: String? = nil
        var images: Data? = nil
        var images_text: String? = nil
        var reasoning: String? = nil
        var reasoningTime: String? = nil
        var reasoningExpanded: Bool? = false
        var toolContent: String? = nil
        var toolName: String? = nil
        var toolContentExpanded: Bool? = false
        var documents: [String]? = nil
        var document_text: String? = nil
        var resources: [Resource]? = nil
        var searchEngine: String? = nil
        var promptUse: [PromptCard]? = nil
        var locationsInfo: [Location]? = nil
        var routeInfoData: Data? = nil
        var mailMessageData: Data? = nil
        var events: [EventItem]? = nil
        var htmlContent: String? = nil
        var healthData: [HealthData]? = nil
        var codeBlockData: [CodeBlock]? = nil
        var knowledgeCard: [KnowledgeCard]? = nil
        var nativeUIBlocksJSON: String? = nil
        var agentRunJSON: String? = nil
        var audioData: Data?
        var audioExpanded: Bool? = false
        var showCanvas: Bool? = false
        var modelName: String? = nil
        var modelDisplayName: String? = nil
        var groupID: UUID = UUID()
        var timestamp: Date = Date()
        @Relationship(inverse: \ChatRecords.messages) var record: ChatRecords?

        init(id: UUID, role: String, text: String, groupID: UUID, timestamp: Date) {
            self.id = id
            self.role = role
            self.text = text
            self.groupID = groupID
            self.timestamp = timestamp
        }
    }
}
#endif
