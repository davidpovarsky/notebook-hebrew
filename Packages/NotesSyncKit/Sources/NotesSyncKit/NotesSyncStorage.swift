import Foundation
import Darwin

public struct NotesSyncAssetReference: Sendable {
    public var path: String
    public var isPicture: Bool
    public init(path: String, isPicture: Bool) { self.path = path; self.isPicture = isPicture }
}

/// Hosts supply their existing rich-text converter. This package owns identities, storage and recovery.
public typealias NotesSyncContentNormalizer = @Sendable (String, String, [String: NotesSyncAssetReference]) throws -> String

enum NotesSyncDurableFile {
    static func write(_ data: Data, to url: URL) throws {
        try data.write(to: url, options: .atomic)
        let descriptor = Darwin.open(url.path, O_RDONLY | O_NOFOLLOW)
        guard descriptor >= 0 else { throw CocoaError(.fileWriteUnknown) }
        defer { Darwin.close(descriptor) }
        guard Darwin.fsync(descriptor) == 0 else { throw CocoaError(.fileWriteUnknown) }
        let directory = Darwin.open(url.deletingLastPathComponent().path, O_RDONLY)
        guard directory >= 0 else { throw CocoaError(.fileWriteUnknown) }
        defer { Darwin.close(directory) }
        guard Darwin.fsync(directory) == 0 || errno == EINVAL else { throw CocoaError(.fileWriteUnknown) }
    }
}
