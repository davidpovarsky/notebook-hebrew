import Foundation
#if os(Linux)
import Glibc
#endif

/// Experimental adapter for a *trusted, already authorized* shared folder.
/// Files stay in Notebook's native format; there is no new database or sync engine.
/// This is not a replacement for Any's native document store or its ACLs.
public struct SharedDocumentFolder: Sendable {
    public enum Failure: Error, Equatable {
        case invalidFolder, invalidName, unsupportedFormat, notRegularFile
        case alreadyExists, missing, staleRevision, notUTF8, tooLarge, coordinationFailed
    }

    public struct Snapshot: Equatable, Sendable {
        public let name: String
        public let bytes: Data
    }

    public let root: URL
    private static let maxBytes = 8 * 1024 * 1024
    private static let formats: Set<String> = ["md", "markdown", "adoc", "asciidoc"]

    public init(authorizedFolder: URL) throws {
        let root = authorizedFolder.standardizedFileURL
        guard root.isFileURL, try Self.type(at: root) == .typeDirectory else {
            throw Failure.invalidFolder
        }
        self.root = root
    }

    public func read(_ name: String) throws -> Snapshot {
        let url = try checkedURL(name)
        return try coordinated(url, write: false) { resolved in
            Snapshot(name: name, bytes: try Self.readBytes(resolved))
        }
    }

    /// Refuses an existing file, including an empty file or a symbolic link.
    public func create(_ name: String, bytes: Data) throws -> Snapshot {
        let url = try checkedURL(name)
        try Self.validate(bytes)
        return try coordinated(url, write: true) { resolved in
            guard try Self.type(at: resolved) == nil else { throw Failure.alreadyExists }
            try bytes.write(to: resolved, options: .atomic)
            return Snapshot(name: name, bytes: try Self.readBytes(resolved))
        }
    }

    /// Compare-and-swap on exact original UTF-8 bytes. An unknown or concurrently
    /// changed version is never silently replaced. The snapshot is not an auth token.
    public func replace(_ previous: Snapshot, with bytes: Data) throws -> Snapshot {
        let url = try checkedURL(previous.name)
        try Self.validate(bytes)
        return try coordinated(url, write: true) { resolved in
            guard try Self.readBytes(resolved) == previous.bytes else { throw Failure.staleRevision }
            try bytes.write(to: resolved, options: .atomic)
            return Snapshot(name: previous.name, bytes: try Self.readBytes(resolved))
        }
    }

    private func checkedURL(_ name: String) throws -> URL {
        guard !name.isEmpty, name.utf8.count <= 240, !name.hasPrefix("."),
              !name.contains("/"), !name.contains("\\"), !name.contains("\u{0}") else { throw Failure.invalidName }
        let file = root.appendingPathComponent(name, isDirectory: false)
        guard Self.formats.contains(file.pathExtension.lowercased()) else { throw Failure.unsupportedFormat }
        return file
    }

    private static func type(at url: URL) throws -> FileAttributeType? {
        do { return try FileManager.default.attributesOfItem(atPath: url.path)[.type] as? FileAttributeType }
        catch let e as NSError where e.domain == NSCocoaErrorDomain && (e.code == NSFileNoSuchFileError || e.code == NSFileReadNoSuchFileError) { return nil }
    }

    private static func validate(_ bytes: Data) throws {
        guard bytes.count <= maxBytes else { throw Failure.tooLarge }
        guard String(data: bytes, encoding: .utf8) != nil else { throw Failure.notUTF8 }
    }

    private static func readBytes(_ url: URL) throws -> Data {
        guard let kind = try type(at: url) else { throw Failure.missing }
        guard kind == .typeRegular else { throw Failure.notRegularFile }
        let attrs = try FileManager.default.attributesOfItem(atPath: url.path)
        guard let size = attrs[.size] as? NSNumber, size.int64Value <= Int64(maxBytes) else { throw Failure.tooLarge }
        let bytes = try Data(contentsOf: url)
        try validate(bytes)
        return bytes
    }

    private func coordinated<T>(_ url: URL, write: Bool, _ body: (URL) throws -> T) throws -> T {
        #if os(Linux)
        // Linux-only proof harness: separate processes share a cooperating lock.
        // Apple uses the same file coordination mechanism as Notebook itself.
        let fd = open(root.appendingPathComponent(".itorah-managed.lock").path, O_RDWR | O_CREAT | O_NOFOLLOW, 0o600)
        guard fd >= 0 else { throw Failure.coordinationFailed }
        defer { _ = close(fd) }
        guard flock(fd, write ? LOCK_EX : LOCK_SH) == 0 else { throw Failure.coordinationFailed }
        defer { _ = flock(fd, LOCK_UN) }
        return try body(url)
        #else
        let coordinator = NSFileCoordinator(filePresenter: nil)
        var coordinationError: NSError?
        var result: Result<T, Error>?
        if write {
            coordinator.coordinate(writingItemAt: url, options: [], error: &coordinationError) { resolved in
                result = Result { try body(resolved) }
            }
        } else {
            coordinator.coordinate(readingItemAt: url, options: [], error: &coordinationError) { resolved in
                result = Result { try body(resolved) }
            }
        }
        if let coordinationError { throw coordinationError }
        guard let result else { throw Failure.coordinationFailed }
        return try result.get()
        #endif
    }
}
