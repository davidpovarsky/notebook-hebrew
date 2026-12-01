import Foundation

/// User input retained for review. These values are not native documents and
/// contain no credential, endpoint, lease or permission to issue a mutation.
public struct ManagedNotebookRecoveredDraft: Codable, Sendable, Equatable {
    public let objectID: String
    public let title: String
    public let blockID: String
    public let text: String
    public let baseVersion: String
    public let mayHaveBeenSubmitted: Bool

    public init(objectID: String, title: String, blockID: String, text: String,
                baseVersion: String, mayHaveBeenSubmitted: Bool = false) {
        self.objectID = objectID; self.title = title; self.blockID = blockID
        self.text = text; self.baseVersion = baseVersion
        self.mayHaveBeenSubmitted = mayHaveBeenSubmitted
    }

    public static func == (a: Self, b: Self) -> Bool {
        a.objectID.utf8.elementsEqual(b.objectID.utf8) && a.title.utf8.elementsEqual(b.title.utf8)
            && a.blockID.utf8.elementsEqual(b.blockID.utf8) && a.text.utf8.elementsEqual(b.text.utf8)
            && a.baseVersion.utf8.elementsEqual(b.baseVersion.utf8)
            && a.mayHaveBeenSubmitted == b.mayHaveBeenSubmitted
    }
}

public struct ManagedNotebookRecovery: Codable, Sendable, Equatable {
    public let accountID: String
    public let spaceID: String
    public let draft: ManagedNotebookRecoveredDraft?
    public let creation: ManagedNotebookWorkspaceOperations.Creation?
    public let creationWasSubmitted: Bool

    public init(accountID: String, spaceID: String, draft: ManagedNotebookRecoveredDraft?,
                creation: ManagedNotebookWorkspaceOperations.Creation?, creationWasSubmitted: Bool) {
        self.accountID = accountID; self.spaceID = spaceID
        self.draft = draft; self.creation = creation
        self.creationWasSubmitted = creationWasSubmitted
    }

    public func markingCreationSubmitted() -> Self {
        .init(accountID: accountID, spaceID: spaceID, draft: draft, creation: creation,
              creationWasSubmitted: creation != nil)
    }

    public static func == (a: Self, b: Self) -> Bool {
        guard a.accountID.utf8.elementsEqual(b.accountID.utf8),
              a.spaceID.utf8.elementsEqual(b.spaceID.utf8), a.draft == b.draft,
              a.creationWasSubmitted == b.creationWasSubmitted else { return false }
        switch (a.creation, b.creation) {
        case (nil, nil): return true
        case (.some(let left), .some(let right)):
            return left.id == right.id && left.title.utf8.elementsEqual(right.title.utf8)
                && left.initialParagraph.utf8.elementsEqual(right.initialParagraph.utf8)
        default: return false
        }
    }
}
