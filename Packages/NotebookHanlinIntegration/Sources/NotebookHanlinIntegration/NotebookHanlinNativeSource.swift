#if canImport(AI_Hanlin)
import Foundation
import NotebookKit

/// Opaque navigation metadata for the ORIGINAL Hanlin conversation row.
/// A bookmark does not authorize a read/write or become a Unified Documents ID.
/// Every use still starts from the live, user-selected native Notebook binding.
struct NotebookHanlinNativeSource: Codable, Sendable {
    private static let currentVersion = 1
    static let maximumEncodedBytes = 65_536
    private static let resourceKeys: Set<URLResourceKey> = [
        .documentIdentifierKey, .volumeUUIDStringKey, .fileResourceIdentifierKey,
    ]

    let version: Int
    let kind: String
    let documentIdentifier: Int
    let volumeUUIDString: String
    let lastKnownFileURL: URL
    let bookmark: Data

    struct Match: Sendable {
        /// Persist only through the original conversation association's
        /// expected-data comparison and original save. Never replace blindly.
        let renewal: NotebookHanlinNativeSource?
    }

    private init(fileURL: URL, identity: FileIdentity, bookmark: Data) {
        version = Self.currentVersion
        kind = "notebook.native-note"
        documentIdentifier = identity.document
        volumeUUIDString = identity.volume
        lastKnownFileURL = fileURL
        self.bookmark = bookmark
    }

    static func decode(_ data: Data) throws -> Self {
        guard !data.isEmpty, data.count <= maximumEncodedBytes else {
            throw NotebookHanlinProductionError.invalidSourceAssociation
        }
        let source = try JSONDecoder().decode(Self.self, from: data)
        guard source.version == currentVersion, source.kind == "notebook.native-note",
              source.lastKnownFileURL.isFileURL, !source.bookmark.isEmpty,
              !source.volumeUUIDString.isEmpty, source.volumeUUIDString.utf8.count <= 128 else {
            throw NotebookHanlinProductionError.invalidSourceAssociation
        }
        return source
    }

    func encoded() throws -> Data {
        let data = try JSONEncoder().encode(self)
        guard data.count <= Self.maximumEncodedBytes else {
            throw NotebookHanlinProductionError.invalidSourceAssociation
        }
        return data
    }

    @MainActor
    static func capture(_ binding: NotebookWorkspaceEditBinding) throws -> Self {
        try binding.validate()
        let url = binding.selection.fileURL
        Self.askForDocumentIdentifier(url)
        let before = try FileIdentity(url)
        // This row stores navigation only. Ordinary bookmarks otherwise include
        // an implicit ephemeral scope; exclude it explicitly.
        let bookmark = try url.bookmarkData(options: .withoutImplicitSecurityScope,
            includingResourceValuesForKeys: resourceKeys, relativeTo: nil)
        try binding.validate()
        guard before.matchesLiveFile(try FileIdentity(url)) else {
            throw NotebookHanlinProductionError.unavailableSourceIdentity
        }
        let result = Self(fileURL: url, identity: before, bookmark: bookmark)
        _ = try result.encoded()
        return result
    }

    /// The file system numbers only the files it was asked to track, and a plain note is not one of them: without this
    /// the chat was refused in every ordinary note. The flag leaves the note's text and dates as they are, and the
    /// number stays through safe saves, renames and moves. A volume that has no such numbers still ends as unavailable.
    static func askForDocumentIdentifier(_ url: URL) {
        var url = url
        url.removeAllCachedResourceValues()
        guard (try? url.resourceValues(forKeys: [.documentIdentifierKey]))?.documentIdentifier == nil else { return }
        var status = stat()
        guard lstat(url.path, &status) == 0, status.st_mode & S_IFMT == S_IFREG else { return }
        _ = chflags(url.path, status.st_flags | UInt32(UF_TRACKED))
    }

    /// The persistent native document identifier survives the original
    /// safe-save/restart path and is scoped to its real volume UUID.
    /// A missing native identifier is unavailable, never a URL-derived UUID.
    /// Live file identifiers are only an additional race/alias check.
    @MainActor
    func match(_ binding: NotebookWorkspaceEditBinding) throws -> Match? {
        try binding.validate()
        let current = try FileIdentity(binding.selection.fileURL)
        guard identifies(current) else { return nil }

        var stale = false
        let original = try URL(resolvingBookmarkData: bookmark,
            options: [.withoutUI, .withoutMounting], relativeTo: nil,
            bookmarkDataIsStale: &stale)
        let resolved = try FileIdentity(original)
        guard identifies(resolved), current.matchesLiveFile(resolved) else {
            // The stored bookmark no longer identifies this document. Preserve
            // the original association/history instead of replacing either.
            throw NotebookHanlinProductionError.invalidSourceAssociation
        }
        try binding.validate()
        guard current.matchesLiveFile(try FileIdentity(binding.selection.fileURL)) else {
            throw NotebookHanlinProductionError.unavailableSourceIdentity
        }

        let needsRenewal = stale || !lastKnownLocationMatches(binding.selection.fileURL)
        let renewal = needsRenewal ? try Self.capture(binding) : nil
        if let renewal {
            guard renewal.documentIdentifier == documentIdentifier,
                  renewal.volumeUUIDString.utf8.elementsEqual(volumeUUIDString.utf8) else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
        }
        return Match(renewal: renewal)
    }

    func identifiesSameDocument(as other: Self) -> Bool {
        documentIdentifier == other.documentIdentifier
            && volumeUUIDString.utf8.elementsEqual(other.volumeUUIDString.utf8)
    }

    func lastKnownLocationMatches(_ fileURL: URL) -> Bool {
        lastKnownFileURL.absoluteString.utf8.elementsEqual(fileURL.absoluteString.utf8)
    }

    private func identifies(_ identity: FileIdentity) -> Bool {
        documentIdentifier == identity.document
            && volumeUUIDString.utf8.elementsEqual(identity.volume.utf8)
    }

    private struct FileIdentity {
        let document: Int
        let volume: String
        let liveFile: NSObject

        init(_ original: URL) throws {
            guard original.isFileURL else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
            var url = original
            url.removeAllCachedResourceValues()
            let values = try url.resourceValues(forKeys: NotebookHanlinNativeSource.resourceKeys)
            guard let document = values.documentIdentifier,
                  let volume = values.volumeUUIDString, !volume.isEmpty,
                  let liveFile = values.fileResourceIdentifier as? NSObject else {
                throw NotebookHanlinProductionError.unavailableSourceIdentity
            }
            self.document = document
            self.volume = volume
            self.liveFile = liveFile
        }

        func matchesLiveFile(_ other: Self) -> Bool {
            document == other.document && volume.utf8.elementsEqual(other.volume.utf8)
                && liveFile.isEqual(other.liveFile)
        }
    }
}
#endif
