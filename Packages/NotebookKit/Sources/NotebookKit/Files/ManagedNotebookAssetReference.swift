import Foundation
import CryptoKit

public struct ManagedNotebookAssetReference: Identifiable, Equatable, Sendable {
    public var id: String { fileID }
    public let fileID: String
    public let objectID: String
    public let name: String
    public let mime: String
    public let size: Int64
    public let sha256: String

    public init(fileID: String, objectID: String, name: String, mime: String, size: Int64, sha256: String) {
        self.fileID = fileID
        self.objectID = objectID
        self.name = name
        self.mime = mime
        self.size = size
        self.sha256 = sha256
    }

    func validate(objectID expectedID: String) throws {
        guard objectID.utf8.elementsEqual(expectedID.utf8), Self.isDigest(fileID), Self.isDigest(sha256),
              (0...ManagedNotebookAssetUpload.maximumBytes).contains(size),
              !name.isEmpty, name != ".", name != "..", name.utf8.count <= 255,
              !name.contains("/"), !name.contains("\\"),
              name.unicodeScalars.allSatisfy({ !CharacterSet.controlCharacters.contains($0) }),
              mime == mime.lowercased(), mime.utf8.count <= 255,
              mime.split(separator: "/", omittingEmptySubsequences: false).count == 2,
              mime.utf8.allSatisfy({ (0x21...0x7e).contains($0) }), !mime.contains(";") else {
            throw ManagedNotebookAssetFailure.invalidReference
        }
    }

    func validate(bytes: Data, objectID: String) throws {
        try validate(objectID: objectID)
        guard Int64(bytes.count) == size,
              SHA256.hash(data: bytes).map({ String(format: "%02x", $0) }).joined() == sha256 else {
            throw ManagedNotebookAssetFailure.invalidContent
        }
    }

    static func isDigest(_ value: String) -> Bool {
        value.utf8.count == 64 && value.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) }
    }
}

public struct ManagedNotebookAssetPage: Sendable {
    public let assets: [ManagedNotebookAssetReference]
    public let nextCursor: String?

    public init(assets: [ManagedNotebookAssetReference], nextCursor: String?) {
        self.assets = assets
        self.nextCursor = nextCursor
    }

    func validate(objectID: String, after: String?) throws {
        guard assets.count <= 40 else { throw ManagedNotebookAssetFailure.invalidReference }
        var previous = after ?? ""
        for reference in assets {
            try reference.validate(objectID: objectID)
            guard reference.fileID > previous else { throw ManagedNotebookAssetFailure.invalidReference }
            previous = reference.fileID
        }
        guard nextCursor == nil || (assets.count == 40 && nextCursor == previous) else {
            throw ManagedNotebookAssetFailure.invalidReference
        }
    }
}

public struct ManagedNotebookAssetUpload: Sendable {
    public static let maximumBytes: Int64 = 4 * 1024 * 1024
    public let objectID: String
    public let ifVersion: String
    public let mutationID: UUID
    public let fileURL: URL
    public let name: String
    public let mime: String
    public let consent: Bool

    public init(objectID: String, ifVersion: String, mutationID: UUID, fileURL: URL,
                name: String, mime: String, consent: Bool) {
        self.objectID = objectID
        self.ifVersion = ifVersion
        self.mutationID = mutationID
        self.fileURL = fileURL
        self.name = name
        self.mime = mime
        self.consent = consent
    }
}

enum ManagedNotebookAssetFailure: Error {
    case invalidReference, invalidContent
}
