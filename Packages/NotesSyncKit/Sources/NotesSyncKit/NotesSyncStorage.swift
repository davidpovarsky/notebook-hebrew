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
    // The two ledgers can start independently. Remember each first durable write so losing
    // one file cannot make a previously used destination look new. Adopt older files on read.
    static func readCheckpoint(at url: URL) throws -> Data? {
        let data: Data
        do { data = try Data(contentsOf: url) }
        catch CocoaError.fileReadNoSuchFile {
            guard !FileManager.default.fileExists(atPath: url.appendingPathExtension("initialized").path) else {
                throw NotesSyncBatchError.invalidCheckpoint
            }
            return nil
        }
        try markInitialized(url)
        return data
    }

    static func writeCheckpoint(_ data: Data, to url: URL) throws {
        try write(data, to: url)
        try markInitialized(url)
    }

    private static func markInitialized(_ url: URL) throws {
        let marker = url.appendingPathExtension("initialized")
        if !FileManager.default.fileExists(atPath: marker.path) { try write(Data([1]), to: marker) }
    }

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
