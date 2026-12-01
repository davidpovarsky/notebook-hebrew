import Foundation
import CryptoKit
#if canImport(Darwin)
import Darwin
#endif

/// A local-input owner, never a native document database or dispatch journal.
/// It stores only recoverable user drafts under the existing runtime directory.
public actor ManagedNotebookDraftStore {
    public enum Failure: Error, Equatable, Sendable {
        case unavailable, invalidRecord, capacityExceeded, staleOwner, staleRevision
    }

    public struct Scope: Codable, Equatable, Sendable {
        public let namespaceID: String
        public let accountID: String
        public let spaceID: String
    }

    public struct Claim: Sendable {
        public let scope: Scope
        public let ownerID: UUID
        public let revision: UInt64
        public let recovery: ManagedNotebookWorkspaceController.Recovery?
        fileprivate let name: String
    }

    private struct Record: Codable {
        let format: Int
        let scope: Scope
        let revision: UInt64
        let recovery: ManagedNotebookWorkspaceController.Recovery?
    }
    private struct Ownership {
        let id: UUID
        var highestRevision: UInt64
        var latestRequest: Data?
        var diskBytes: Data?
        var lastPublishAttempt: Data?
    }

    private let namespaceID: String
    private let files: ManagedNotebookDraftFiles
    private var owners: [String: Ownership] = [:]
    private static let maximumTextBytes = 262_144

    public static func open(runtimeDirectory: URL, namespace: String) async throws -> ManagedNotebookDraftStore {
        try await Task.detached {
            try ManagedNotebookDraftStore(runtimeDirectory: runtimeDirectory, namespace: namespace)
        }.value
    }

    #if DEBUG
    /// Failure injection only; all real path/protection/locking checks remain.
    public static func openForTesting(runtimeDirectory: URL, namespace: String,
        afterPublish: @escaping @Sendable () throws -> Void) async throws -> ManagedNotebookDraftStore {
        try await Task.detached {
            try ManagedNotebookDraftStore(runtimeDirectory: runtimeDirectory, namespace: namespace,
                                          afterPublish: afterPublish)
        }.value
    }
    #endif

    private init(runtimeDirectory: URL, namespace: String,
                 afterPublish: (@Sendable () throws -> Void)? = nil) throws {
        guard !namespace.isEmpty, namespace.utf8.count <= 8_192 else { throw Failure.invalidRecord }
        namespaceID = Self.digest(Data(namespace.utf8))
        files = try ManagedNotebookDraftFiles(parent: runtimeDirectory, afterPublish: afterPublish)
    }

    /// Only the already-authenticated app owner supplies these exact IDs.
    /// Claim metadata itself grants no native or credential authority.
    public func claim(accountID: String, spaceID: String) throws -> Claim {
        guard Self.validID(accountID), Self.validID(spaceID) else { throw Failure.invalidRecord }
        let scope = Scope(namespaceID: namespaceID, accountID: accountID, spaceID: spaceID)
        let name = Self.digest(try Self.encode(scope)) + ".json"
        guard owners[name] == nil else { throw Failure.staleOwner }
        guard owners.count < 128 else { throw Failure.capacityExceeded }
        let bytes = try files.read(name)
        let record: Record?
        if let bytes {
            let decoded = try JSONDecoder().decode(Record.self, from: bytes)
            guard decoded.format == 1, decoded.scope == scope,
                  try Self.encode(decoded) == bytes else { throw Failure.invalidRecord }
            try Self.validate(decoded.recovery, scope: scope)
            try files.confirmDurability(name)
            record = decoded
        } else {
            record = nil
        }
        let id = UUID(), revision = record?.revision ?? 0
        owners[name] = .init(id: id, highestRevision: revision, latestRequest: bytes, diskBytes: bytes, lastPublishAttempt: bytes)
        return .init(scope: scope, ownerID: id, revision: revision, recovery: record?.recovery, name: name)
    }

    /// Strict revision admission precedes file I/O. A delayed older save/clear
    /// cannot overwrite a newer request, even when the newer write failed.
    /// An identical retry of the highest revision can confirm an uncertain
    /// local publish; it never grants permission to retry a native mutation.
    @discardableResult
    public func save(_ recovery: ManagedNotebookWorkspaceController.Recovery?,
                     revision: UInt64, claim: Claim) throws -> Bool {
        guard var owner = owners[claim.name], owner.id == claim.ownerID,
              claim.scope.namespaceID == namespaceID else { throw Failure.staleOwner }
        try Self.validate(recovery, scope: claim.scope)
        guard revision > claim.revision, revision >= owner.highestRevision else { throw Failure.staleRevision }
        let bytes = try Self.encode(Record(format: 1, scope: claim.scope, revision: revision, recovery: recovery))
        guard bytes.count <= ManagedNotebookDraftFiles.maximumRecordBytes else { throw Failure.capacityExceeded }
        if revision == owner.highestRevision, let previous = owner.latestRequest,
           previous != bytes { throw Failure.staleRevision }
        owner.highestRevision = revision
        owner.latestRequest = bytes
        owners[claim.name] = owner
        // A previous rename may have succeeded before its sync failed. Only
        // the exact last publish attempted by this owner may be adopted as the
        // observed base; observation is not a durability receipt. Keep this
        // separately from newer requests that fail before publication.
        let observed = try files.read(claim.name)
        if observed != owner.diskBytes {
            guard let previous = owner.lastPublishAttempt, observed == previous else {
                throw Failure.invalidRecord
            }
            owner.diskBytes = observed
        }
        owner.lastPublishAttempt = bytes
        owners[claim.name] = owner
        try files.publish(name: claim.name, bytes: bytes, expected: owner.diskBytes)
        guard var current = owners[claim.name], current.id == claim.ownerID else { throw Failure.staleOwner }
        current.diskBytes = bytes
        owners[claim.name] = current
        return true
    }

    /// Release only after the caller's local-save worker has drained. It does
    /// not delete a draft, consume a creation intent or stop a native engine.
    public func release(_ claim: Claim) {
        guard owners[claim.name]?.id == claim.ownerID else { return }
        owners.removeValue(forKey: claim.name)
    }

    private static func validate(_ recovery: ManagedNotebookWorkspaceController.Recovery?, scope: Scope) throws {
        guard let recovery else { return } // A durable tombstone, not unlink.
        guard recovery.accountID.utf8.elementsEqual(scope.accountID.utf8),
              recovery.spaceID.utf8.elementsEqual(scope.spaceID.utf8),
              recovery.draft != nil || recovery.creation != nil,
              recovery.creation != nil || !recovery.creationWasSubmitted else { throw Failure.invalidRecord }
        if let draft = recovery.draft {
            guard validID(draft.objectID), validID(draft.blockID),
                  !draft.baseVersion.isEmpty, draft.baseVersion.utf8.count <= 1_024,
                  draft.title.utf8.count <= 65_536,
                  draft.text.utf8.count <= maximumTextBytes else { throw Failure.capacityExceeded }
        }
        if let creation = recovery.creation {
            // Invalid/oversized-for-native user input can still be recovered.
            // It remains subject to the ordinary 512-byte/64-KiB dispatch gate.
            guard creation.title.utf8.count <= 65_536,
                  creation.initialParagraph.utf8.count <= maximumTextBytes else { throw Failure.capacityExceeded }
        }
    }

    private static func validID(_ value: String) -> Bool {
        !value.isEmpty && value.utf8.count <= 1_024
            && value.utf8.allSatisfy { $0 >= 0x21 && $0 <= 0x7e }
    }
    private static func digest(_ bytes: Data) -> String {
        SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
    }
    private static func encode<T: Encodable>(_ value: T) throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
        return try encoder.encode(value)
    }
}

/// Same protected-path policy used by the existing native caller-intent files:
/// exclusive ownership, private mode, no links, bounded data and synced atomic
/// publication. Every operation is confined to the store actor.
private final class ManagedNotebookDraftFiles {
    typealias Failure = ManagedNotebookDraftStore.Failure
    static let maximumRecordBytes = 2 * 1_024 * 1_024
    private static let maximumTotalBytes = 16 * 1_024 * 1_024
    private static let maximumRecords = 128
    private static let maximumPendingFiles = 32
    private let afterPublish: (@Sendable () throws -> Void)?

    #if canImport(Darwin)
    private let directory: URL
    private let directoryFD: Int32
    private let lockFD: Int32
    #endif

    init(parent: URL, afterPublish: (@Sendable () throws -> Void)?) throws {
        self.afterPublish = afterPublish
        #if canImport(Darwin)
        guard parent.isFileURL, parent.query == nil, parent.fragment == nil,
              parent.path.hasPrefix("/"), !parent.path.utf8.contains(0) else { throw Failure.unavailable }
        let physical = parent.resolvingSymlinksInPath().standardizedFileURL
        let parentFD = Darwin.open(physical.path, O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
        guard parentFD >= 0 else { throw Failure.unavailable }
        defer { Darwin.close(parentFD) }
        try Self.requireDirectory(parentFD, privateMode: false)
        let component = "NotebookLocalDraftsV1"
        let created = mkdirat(parentFD, component, mode_t(0o700)) == 0
        guard created || errno == EEXIST else { throw Failure.unavailable }
        let folder = physical.appendingPathComponent(component, isDirectory: true)
        let directoryFD = openat(parentFD, component, O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
        guard directoryFD >= 0 else { throw Failure.unavailable }
        var retained = false
        defer { if !retained { Darwin.close(directoryFD) } }
        try Self.requireDirectory(directoryFD, privateMode: true)
        if created { try Self.protect(folder) }
        try Self.requireProtection(folder)
        try Self.requireNamed(folder, descriptor: directoryFD, directory: true)
        let lockFD = openat(directoryFD, "owner.lock", O_RDWR | O_CREAT | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, mode_t(0o600))
        guard lockFD >= 0 else { throw Failure.unavailable }
        do {
            _ = try Self.requireFile(lockFD, allowEmpty: true)
            guard flock(lockFD, LOCK_EX | LOCK_NB) == 0 else { throw Failure.staleOwner }
            try Self.protect(folder.appendingPathComponent("owner.lock"))
            try Self.requireNamed(folder.appendingPathComponent("owner.lock"), descriptor: lockFD, directory: false)
            guard fsync(lockFD) == 0, fsync(directoryFD) == 0, fsync(parentFD) == 0 else {
                throw Failure.unavailable
            }
        } catch { Darwin.close(lockFD); throw error }
        self.directory = folder
        self.directoryFD = directoryFD
        self.lockFD = lockFD
        retained = true
        #else
        throw Failure.unavailable
        #endif
    }

    deinit {
        #if canImport(Darwin)
        Darwin.close(lockFD)
        Darwin.close(directoryFD)
        #endif
    }

    func read(_ name: String) throws -> Data? {
        #if canImport(Darwin)
        try requireOwner()
        guard Self.validName(name) else { throw Failure.invalidRecord }
        let fd = openat(directoryFD, name, O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK)
        if fd < 0 {
            if errno == ENOENT { return nil }
            throw Failure.unavailable
        }
        defer { Darwin.close(fd) }
        let before = try Self.requireFile(fd)
        let url = directory.appendingPathComponent(name)
        try Self.requireProtection(url)
        var bytes = Data(count: Int(before.st_size))
        try bytes.withUnsafeMutableBytes { buffer in
            guard let base = buffer.baseAddress else { throw Failure.invalidRecord }
            var offset = 0
            while offset < buffer.count {
                let count = Darwin.read(fd, base.advanced(by: offset), buffer.count - offset)
                if count < 0 && errno == EINTR { continue }
                guard count > 0 else { throw Failure.invalidRecord }
                offset += count
            }
            var extra: UInt8 = 0
            guard Darwin.read(fd, &extra, 1) == 0 else { throw Failure.invalidRecord }
        }
        let after = try Self.requireFile(fd)
        guard Self.sameFile(before, after) else { throw Failure.invalidRecord }
        try Self.requireNamed(url, descriptor: fd, directory: false)
        return bytes
        #else
        throw Failure.unavailable
        #endif
    }

    func publish(name: String, bytes: Data, expected: Data?) throws {
        #if canImport(Darwin)
        try requireOwner()
        guard Self.validName(name), !bytes.isEmpty, bytes.count <= Self.maximumRecordBytes else {
            throw Failure.capacityExceeded
        }
        let current = try read(name)
        if current == bytes {
            try confirmDurability(name)
            return
        }
        guard current == expected else { throw Failure.invalidRecord }
        try requireCapacity(replacing: name, newBytes: bytes.count)
        let temporary = ".pending-" + UUID().uuidString.lowercased() + ".tmp"
        let fd = openat(directoryFD, temporary, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, mode_t(0o600))
        guard fd >= 0 else { throw Failure.unavailable }
        var published = false
        defer {
            if !published,
               (try? Self.requireNamed(directory.appendingPathComponent(temporary), descriptor: fd, directory: false)) != nil {
                _ = unlinkat(directoryFD, temporary, 0)
            }
            Darwin.close(fd)
        }
        try Self.protect(directory.appendingPathComponent(temporary))
        _ = try Self.requireFile(fd, allowEmpty: true)
        try bytes.withUnsafeBytes { buffer in
            guard let base = buffer.baseAddress else { throw Failure.unavailable }
            var offset = 0
            while offset < buffer.count {
                let count = Darwin.write(fd, base.advanced(by: offset), buffer.count - offset)
                if count < 0 && errno == EINTR { continue }
                guard count > 0 else { throw Failure.unavailable }
                offset += count
            }
        }
        try Self.synchronize(fd)
        try requireOwner()
        try Self.requireNamed(directory.appendingPathComponent(temporary), descriptor: fd, directory: false)
        guard try read(name) == expected else { throw Failure.invalidRecord }
        // Both names are relative to the held, verified private directory. The
        // exclusive lock owns replacement; a crash sees the old or new file.
        guard renameat(directoryFD, temporary, directoryFD, name) == 0 else { throw Failure.unavailable }
        published = true
        try afterPublish?()
        guard fsync(directoryFD) == 0 else { throw Failure.unavailable }
        try Self.synchronize(fd)
        try Self.requireNamed(directory.appendingPathComponent(name), descriptor: fd, directory: false)
        guard try read(name) == bytes else { throw Failure.invalidRecord }
        #else
        throw Failure.unavailable
        #endif
    }

    #if canImport(Darwin)
    func confirmDurability(_ name: String) throws {
        let fd = openat(directoryFD, name, O_RDWR | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK)
        guard fd >= 0 else { throw Failure.unavailable }
        defer { Darwin.close(fd) }
        _ = try Self.requireFile(fd)
        try Self.requireProtection(directory.appendingPathComponent(name))
        try Self.requireNamed(directory.appendingPathComponent(name), descriptor: fd, directory: false)
        try Self.synchronize(fd)
        guard fsync(directoryFD) == 0 else { throw Failure.unavailable }
    }

    private func requireOwner() throws {
        try Self.requireDirectory(directoryFD, privateMode: true)
        try Self.requireNamed(directory, descriptor: directoryFD, directory: true)
        try Self.requireProtection(directory)
        _ = try Self.requireFile(lockFD, allowEmpty: true)
        try Self.requireProtection(directory.appendingPathComponent("owner.lock"))
        try Self.requireNamed(directory.appendingPathComponent("owner.lock"), descriptor: lockFD, directory: false)
    }

    private func requireCapacity(replacing name: String, newBytes: Int) throws {
        let duplicate = dup(directoryFD)
        guard duplicate >= 0 else { throw Failure.unavailable }
        guard let stream = fdopendir(duplicate) else { Darwin.close(duplicate); throw Failure.unavailable }
        defer { closedir(stream) }
        rewinddir(stream)
        var records = 0, pending = 0, total = newBytes, replacingExisting = false
        while true {
            errno = 0
            guard let entry = readdir(stream) else {
                guard errno == 0 else { throw Failure.unavailable }
                break
            }
            let candidate = withUnsafePointer(to: entry.pointee.d_name) { pointer in
                pointer.withMemoryRebound(to: CChar.self, capacity: MemoryLayout.size(ofValue: entry.pointee.d_name)) {
                    String(cString: $0)
                }
            }
            if [".", "..", "owner.lock"].contains(candidate) { continue }
            if Self.validName(candidate) { records += 1 }
            else if candidate.hasPrefix(".pending-"), candidate.hasSuffix(".tmp"),
                    UUID(uuidString: String(candidate.dropFirst(9).dropLast(4))) != nil {
                // A crash may leave an unpublished temporary file. Preserve it
                // without treating it as a saved draft or a native request.
                pending += 1
            } else { throw Failure.invalidRecord }
            let fd = openat(directoryFD, candidate, O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK)
            guard fd >= 0 else { throw Failure.unavailable }
            let metadata: stat
            do { metadata = try Self.requireFile(fd, allowEmpty: candidate.hasPrefix(".pending-")) }
            catch { Darwin.close(fd); throw error }
            Darwin.close(fd)
            try Self.requireProtection(directory.appendingPathComponent(candidate))
            if candidate == name { replacingExisting = true } else { total += Int(metadata.st_size) }
            guard records <= Self.maximumRecords, pending <= Self.maximumPendingFiles,
                  total <= Self.maximumTotalBytes else { throw Failure.capacityExceeded }
        }
        guard records + (replacingExisting ? 0 : 1) <= Self.maximumRecords else { throw Failure.capacityExceeded }
    }

    private static func validName(_ name: String) -> Bool {
        name.utf8.count == 69 && name.hasSuffix(".json")
            && name.dropLast(5).utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) }
    }
    private static func requireDirectory(_ fd: Int32, privateMode: Bool) throws {
        var value = stat()
        guard fstat(fd, &value) == 0, value.st_uid == geteuid(), value.st_mode & S_IFMT == S_IFDIR,
              !privateMode || value.st_mode & 0o777 == 0o700 else { throw Failure.unavailable }
    }
    @discardableResult
    private static func requireFile(_ fd: Int32, allowEmpty: Bool = false) throws -> stat {
        var value = stat()
        guard fstat(fd, &value) == 0, value.st_uid == geteuid(), value.st_nlink == 1,
              value.st_mode & S_IFMT == S_IFREG, value.st_mode & 0o777 == 0o600,
              value.st_size >= (allowEmpty ? 0 : 1), value.st_size <= maximumRecordBytes else {
            throw Failure.invalidRecord
        }
        return value
    }
    private static func requireNamed(_ url: URL, descriptor: Int32, directory: Bool) throws {
        var held = stat(), named = stat()
        guard fstat(descriptor, &held) == 0, lstat(url.path, &named) == 0,
              sameFile(held, named), named.st_mode & S_IFMT == (directory ? S_IFDIR : S_IFREG),
              url.standardizedFileURL == url.resolvingSymlinksInPath().standardizedFileURL else {
            throw Failure.unavailable
        }
    }
    private static func sameFile(_ a: stat, _ b: stat) -> Bool {
        a.st_dev == b.st_dev && a.st_ino == b.st_ino && a.st_uid == b.st_uid
            && a.st_gid == b.st_gid && a.st_mode == b.st_mode && a.st_nlink == b.st_nlink
            && a.st_size == b.st_size
            && a.st_mtimespec.tv_sec == b.st_mtimespec.tv_sec && a.st_mtimespec.tv_nsec == b.st_mtimespec.tv_nsec
            && a.st_ctimespec.tv_sec == b.st_ctimespec.tv_sec && a.st_ctimespec.tv_nsec == b.st_ctimespec.tv_nsec
    }
    private static func protect(_ url: URL) throws {
        #if os(iOS)
        try FileManager.default.setAttributes([.protectionKey: FileProtectionType.completeUntilFirstUserAuthentication],
                                             ofItemAtPath: url.path)
        #endif
        var mutable = url
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try mutable.setResourceValues(values)
        try requireProtection(url)
    }
    private static func requireProtection(_ url: URL) throws {
        let resources = try url.resourceValues(forKeys: [.isExcludedFromBackupKey])
        guard resources.isExcludedFromBackup == true else { throw Failure.unavailable }
        #if os(iOS)
        let attributes = try FileManager.default.attributesOfItem(atPath: url.path)
        #if targetEnvironment(simulator)
        if attributes[.protectionKey] == nil { return }
        #endif
        let raw = (attributes[.protectionKey] as? FileProtectionType)?.rawValue ?? attributes[.protectionKey] as? String
        guard raw == FileProtectionType.completeUntilFirstUserAuthentication.rawValue else { throw Failure.unavailable }
        #endif
    }
    private static func synchronize(_ fd: Int32) throws {
        guard fsync(fd) == 0, fcntl(fd, F_FULLFSYNC) == 0 else { throw Failure.unavailable }
    }
    #endif
}
