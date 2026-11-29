import Foundation
import CryptoKit

struct NextcloudConflict: Codable, Identifiable, Equatable, Sendable {
    var id: String { path }
    var path: String
    var localHash: String
    var remoteETag: String
    var copyPath: String
}

struct NextcloudSyncReport: Sendable {
    var downloaded = 0
    var uploaded = 0
    var unchanged = 0
    var missing = 0
    var conflicts: [NextcloudConflict] = []
}

struct NextcloudSyncState: Codable, Sendable {
    struct Version: Codable, Sendable {
        var localHash: String
        var etag: String
        var conflict: NextcloudConflict?
    }
    var version = 1
    var files: [String: Version] = [:]
    var directories: Set<String> = []
}

/// Checkpointed, non-destructive two-way sync. A missing item is never interpreted as permission to delete.
/// Each upload is conditional; each download rechecks the local contents inside a coordinated write.
actor NextcloudSyncEngine {
    private var running = false
    enum Resolution: Sendable { case local, server }

    func synchronize(remote: any NextcloudRemote, localRoot: URL, stateURL: URL) async throws -> NextcloudSyncReport {
        guard !running else { throw NextcloudError.busy }
        running = true
        defer { running = false }
        try Self.prepareRoot(localRoot)
        let localRoot = localRoot.resolvingSymlinksInPath().standardizedFileURL
        var state = try Self.load(stateURL)
        let remoteEntries = try await enumerate(remote)
        let tree = try Self.localTree(localRoot)
        let local = tree.files
        try Self.rejectCaseAliases(Array(remoteEntries.keys) + Array(local.keys) + Array(tree.directories))
        for (path, entry) in remoteEntries {
            guard !(entry.isDirectory && local[path] != nil), !(!entry.isDirectory && tree.directories.contains(path)) else { throw NextcloudError.unsafeFile }
        }
        var report = NextcloudSyncReport()

        // Create remote parent folders only for truly new local files. Deleted remote files are left deleted.
        var madeDirectories = Set(remoteEntries.values.filter(\.isDirectory).map(\.path))
        madeDirectories.insert("")
        var unavailable: [String] = []
        let previousDirectories = state.directories
        for directory in madeDirectories.union(tree.directories).filter({ !$0.isEmpty }).sorted(by: {
            let a = $0.split(separator: "/").count, b = $1.split(separator: "/").count
            return a == b ? $0 < $1 : a < b
        }) {
            if unavailable.contains(where: { directory.hasPrefix($0 + "/") }) { continue }
            let hasLocal = tree.directories.contains(directory)
            let hasRemote = madeDirectories.contains(directory)
            if hasLocal && hasRemote { state.directories.insert(directory); continue }
            if previousDirectories.contains(directory) {
                unavailable.append(directory)
                report.missing += 1
                continue
            }
            if !hasLocal { try Self.makeLocalDirectory(directory, under: localRoot) }
            if !hasRemote { try await remote.makeDirectory(directory); madeDirectories.insert(directory) }
            state.directories.insert(directory)
            try Self.save(state, at: stateURL)
        }
        let remoteFiles = remoteEntries.filter { !$0.value.isDirectory }
        for path in Set(local.keys).union(remoteFiles.keys).sorted() {
            try Task.checkCancellation()
            if unavailable.contains(where: { path.hasPrefix($0 + "/") }) { report.missing += 1; continue }
            let current = try local[path].map { try Self.read($0, under: localRoot) }
            let hash = current.map(Self.digest)
            let server = remoteFiles[path]
            let previous = state.files[path]

            guard let server else {
                guard let current else { continue }
                if previous != nil { report.missing += 1; continue }
                let parts = try WebDAVPath.components(path)
                for length in 1..<parts.count {
                    let folder = parts.prefix(length).joined(separator: "/")
                    if madeDirectories.insert(folder).inserted { try await remote.makeDirectory(folder) }
                }
                let tag = try await remote.write(current, path: path, etag: nil)
                // A server may normalize an upload. Only acknowledge the exact bytes verified by GET.
                let stored = try await remote.read(path, etag: tag)
                guard stored == current else { throw NextcloudError.changed }
                state.files[path] = .init(localHash: Self.digest(current), etag: tag)
                report.uploaded += 1
                try Self.save(state, at: stateURL)
                continue
            }
            guard (server.size ?? 0) <= WebDAVClient.maximumFileBytes else { throw NextcloudError.limit }
            let tag = try WebDAVClient.strongETag(server.etag)
            guard let current, let hash else {
                if previous != nil { report.missing += 1; continue }
                let downloaded = try await remote.read(path, etag: tag)
                do { try Self.write(downloaded, path: path, under: localRoot, expectedHash: nil) }
                catch NextcloudError.changed { throw NextcloudError.changed }
                state.files[path] = .init(localHash: Self.digest(downloaded), etag: tag)
                report.downloaded += 1
                try Self.save(state, at: stateURL)
                continue
            }
            if let previous, previous.conflict == nil, previous.localHash == hash, previous.etag == tag {
                report.unchanged += 1
                continue
            }
            if let conflict = previous?.conflict, conflict.localHash == hash, conflict.remoteETag == tag {
                report.conflicts.append(conflict)
                continue
            }
            if let previous, previous.conflict == nil, previous.etag == tag, previous.localHash != hash {
                let written = try await remote.write(current, path: path, etag: tag)
                let stored = try await remote.read(path, etag: written)
                guard stored == current else { throw NextcloudError.changed }
                state.files[path] = .init(localHash: hash, etag: written)
                report.uploaded += 1
                try Self.save(state, at: stateURL)
                continue
            }
            let downloaded = try await remote.read(path, etag: tag)
            let remoteHash = Self.digest(downloaded)
            if remoteHash == hash {
                state.files[path] = .init(localHash: hash, etag: tag)
                report.unchanged += 1
            } else if let previous, previous.conflict == nil, previous.localHash == hash {
                do {
                    try Self.write(downloaded, path: path, under: localRoot, expectedHash: hash)
                    state.files[path] = .init(localHash: remoteHash, etag: tag)
                    report.downloaded += 1
                } catch NextcloudError.changed {
                    let latest = try Self.read(try Self.localURL(path, under: localRoot), under: localRoot)
                    let conflict = try Self.keepConflict(downloaded, path: path, localHash: Self.digest(latest), etag: tag, root: localRoot)
                    state.files[path] = .init(localHash: previous.localHash, etag: previous.etag, conflict: conflict)
                    report.conflicts.append(conflict)
                }
            } else {
                let conflict = try Self.keepConflict(downloaded, path: path, localHash: hash, etag: tag, root: localRoot)
                state.files[path] = .init(localHash: previous?.localHash ?? hash, etag: previous?.etag ?? tag, conflict: conflict)
                report.conflicts.append(conflict)
            }
            try Self.save(state, at: stateURL)
        }
        try Self.save(state, at: stateURL)
        return report
    }

    func resolve(_ conflict: NextcloudConflict, keeping resolution: Resolution, remote: any NextcloudRemote,
                 localRoot: URL, stateURL: URL) async throws {
        guard !running else { throw NextcloudError.busy }
        running = true
        defer { running = false }
        try Self.prepareRoot(localRoot)
        let localRoot = localRoot.resolvingSymlinksInPath().standardizedFileURL
        var state = try Self.load(stateURL)
        guard state.files[conflict.path]?.conflict == conflict else { throw NextcloudError.changed }
        let local = try Self.read(try Self.localURL(conflict.path, under: localRoot), under: localRoot)
        guard Self.digest(local) == conflict.localHash else { throw NextcloudError.changed }
        switch resolution {
        case .local:
            let tag = try await remote.write(local, path: conflict.path, etag: conflict.remoteETag)
            guard try await remote.read(conflict.path, etag: tag) == local else { throw NextcloudError.changed }
            state.files[conflict.path] = .init(localHash: conflict.localHash, etag: tag)
        case .server:
            let data = try await remote.read(conflict.path, etag: conflict.remoteETag)
            // Explicit replacement still leaves a copy of the local version for recovery.
            _ = try Self.keepConflict(local, path: conflict.path, localHash: conflict.localHash, etag: conflict.remoteETag, root: localRoot)
            try Self.write(data, path: conflict.path, under: localRoot, expectedHash: conflict.localHash)
            state.files[conflict.path] = .init(localHash: Self.digest(data), etag: conflict.remoteETag)
        }
        try Self.save(state, at: stateURL)
    }

    private func enumerate(_ remote: any NextcloudRemote) async throws -> [String: WebDAVEntry] {
        var result: [String: WebDAVEntry] = [:]
        var queue = [""]
        var position = 0
        while position < queue.count {
            try Task.checkCancellation()
            let path = queue[position]
            position += 1
            guard try WebDAVPath.components(path).count < 32 else { throw NextcloudError.limit }
            for entry in try await remote.list(path) where !Self.ignored(entry.path) {
                let parts = try WebDAVPath.components(entry.path)
                guard parts.dropLast().joined(separator: "/") == path, !parts.isEmpty,
                      result[entry.path] == nil else { throw NextcloudError.unsafePath }
                result[entry.path] = entry
                guard result.count <= 20_000 else { throw NextcloudError.limit }
                if entry.isDirectory { queue.append(entry.path) }
            }
        }
        return result
    }

    static func digest(_ data: Data) -> String { SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined() }

    private static func ignored(_ path: String) -> Bool {
        path.split(separator: "/").contains { part in
            part == ".git" || part == ".DS_Store" || part == ".Trash" || part.hasPrefix("._") || part.contains(".notebook-nextcloud-conflict-")
        }
    }

    static func rejectCaseAliases(_ paths: [String]) throws {
        var names: [String: String] = [:]
        for path in paths {
            let key = path.precomposedStringWithCanonicalMapping.lowercased()
            if let old = names[key], old != path { throw NextcloudError.unsafePath }
            names[key] = path
        }
    }

    private static func prepareRoot(_ root: URL) throws {
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        let values = try root.resourceValues(forKeys: [.isDirectoryKey, .isSymbolicLinkKey])
        guard values.isDirectory == true, values.isSymbolicLink != true else { throw NextcloudError.unsafeFile }
    }

    static func localURL(_ path: String, under root: URL) throws -> URL {
        let parts = try WebDAVPath.components(path)
        guard !parts.isEmpty else { throw NextcloudError.unsafePath }
        var url = root
        for part in parts {
            url.appendPathComponent(part)
            if let values = try? url.resourceValues(forKeys: [.isSymbolicLinkKey]), values.isSymbolicLink == true { throw NextcloudError.unsafeFile }
        }
        let resolvedRoot = root.resolvingSymlinksInPath().standardizedFileURL.path
        guard url.resolvingSymlinksInPath().standardizedFileURL.path.hasPrefix(resolvedRoot + "/") else { throw NextcloudError.unsafePath }
        return url
    }

    private static func relativePath(_ file: URL, under root: URL) throws -> String {
        if let values = try? file.resourceValues(forKeys: [.isSymbolicLinkKey]), values.isSymbolicLink == true {
            throw NextcloudError.unsafeFile
        }
        // Foundation's enumerator can return /private/var while the input URL uses /var.
        // Compare normalized components, never slice one spelling using the other's length.
        let parent = root.resolvingSymlinksInPath().standardizedFileURL.pathComponents
        let child = file.resolvingSymlinksInPath().standardizedFileURL.pathComponents
        guard child.count > parent.count, Array(child.prefix(parent.count)) == parent else { throw NextcloudError.unsafePath }
        let path = child.dropFirst(parent.count).joined(separator: "/")
        _ = try WebDAVPath.components(path)
        return path
    }

    private static func localTree(_ root: URL) throws -> (files: [String: URL], directories: Set<String>) {
        var error: Error?
        guard let enumerator = FileManager.default.enumerator(at: root, includingPropertiesForKeys: [.isRegularFileKey, .isDirectoryKey, .isSymbolicLinkKey],
            errorHandler: { _, failure in error = failure; return false }) else { throw NextcloudError.unsafeFile }
        var result: [String: URL] = [:]
        var directories = Set<String>()
        for case let file as URL in enumerator {
            let path = try relativePath(file, under: root)
            if ignored(path) { enumerator.skipDescendants(); continue }
            guard try WebDAVPath.components(path).count < 32 else { throw NextcloudError.limit }
            _ = try localURL(path, under: root)
            let values = try file.resourceValues(forKeys: [.isRegularFileKey, .isDirectoryKey, .isSymbolicLinkKey])
            guard values.isSymbolicLink != true else { throw NextcloudError.unsafeFile }
            if values.isRegularFile == true { result[path] = file }
            else if values.isDirectory == true { directories.insert(path) }
            else { throw NextcloudError.unsafeFile }
            guard result.count + directories.count <= 20_000 else { throw NextcloudError.limit }
        }
        if let error { throw error }
        return (result, directories)
    }

    private static func makeLocalDirectory(_ path: String, under root: URL) throws {
        let target = try localURL(path, under: root)
        var coordinationError: NSError?
        var outcome: Result<Void, Error> = .failure(NextcloudError.unsafeFile)
        NSFileCoordinator().coordinate(writingItemAt: target, options: [], error: &coordinationError) { _ in
            outcome = Result {
                _ = try localURL(path, under: root)
                try FileManager.default.createDirectory(at: target, withIntermediateDirectories: true)
            }
        }
        if let coordinationError { throw coordinationError }
        try outcome.get()
    }

    private static func read(_ file: URL, under root: URL) throws -> Data {
        let path = try relativePath(file, under: root)
        _ = try localURL(path, under: root)
        var coordinationError: NSError?
        var outcome: Result<Data, Error> = .failure(NextcloudError.unsafeFile)
        NSFileCoordinator().coordinate(readingItemAt: file, options: [], error: &coordinationError) { url in
            outcome = Result {
                guard try relativePath(url, under: root) == path else { throw NextcloudError.unsafePath }
                _ = try localURL(path, under: root)
                let values = try url.resourceValues(forKeys: [.fileSizeKey, .isRegularFileKey, .isSymbolicLinkKey])
                guard values.isSymbolicLink != true, values.isRegularFile == true else { throw NextcloudError.unsafeFile }
                guard (values.fileSize ?? 0) <= WebDAVClient.maximumFileBytes else { throw NextcloudError.limit }
                return try Data(contentsOf: url)
            }
        }
        if let coordinationError { throw coordinationError }
        return try outcome.get()
    }

    private static func write(_ data: Data, path: String, under root: URL, expectedHash: String?) throws {
        guard data.count <= WebDAVClient.maximumFileBytes else { throw NextcloudError.limit }
        let target = try localURL(path, under: root)
        try FileManager.default.createDirectory(at: target.deletingLastPathComponent(), withIntermediateDirectories: true)
        _ = try localURL(path, under: root)
        var coordinationError: NSError?
        var outcome: Result<Void, Error> = .failure(NextcloudError.unsafeFile)
        NSFileCoordinator().coordinate(writingItemAt: target, options: [], error: &coordinationError) { url in
            outcome = Result {
                guard try relativePath(url, under: root) == path else { throw NextcloudError.unsafePath }
                _ = try localURL(path, under: root)
                if FileManager.default.fileExists(atPath: url.path) {
                    let values = try url.resourceValues(forKeys: [.fileSizeKey, .isRegularFileKey])
                    guard values.isRegularFile == true else { throw NextcloudError.unsafeFile }
                    guard (values.fileSize ?? 0) <= WebDAVClient.maximumFileBytes else { throw NextcloudError.limit }
                    guard let expectedHash, digest(try Data(contentsOf: url)) == expectedHash else { throw NextcloudError.changed }
                } else if expectedHash != nil { throw NextcloudError.changed }
                try data.write(to: url, options: .atomic)
            }
        }
        if let coordinationError { throw coordinationError }
        try outcome.get()
    }

    private static func keepConflict(_ data: Data, path: String, localHash: String, etag: String, root: URL) throws -> NextcloudConflict {
        let original = try localURL(path, under: root)
        let stem = original.deletingPathExtension().lastPathComponent
        let ext = original.pathExtension.isEmpty ? "" : "." + original.pathExtension
        let parts = try WebDAVPath.components(path)
        let parent = parts.dropLast().joined(separator: "/")
        var name = stem + ".notebook-nextcloud-conflict-" + String(digest(data).prefix(10)) + ext
        var relative = (parent.isEmpty ? "" : parent + "/") + name
        var file = try localURL(relative, under: root)
        if FileManager.default.fileExists(atPath: file.path), (try? read(file, under: root)) != data {
            name = stem + ".notebook-nextcloud-conflict-" + UUID().uuidString + ext
            relative = (parent.isEmpty ? "" : parent + "/") + name
            file = try localURL(relative, under: root)
        }
        if !FileManager.default.fileExists(atPath: file.path) { try write(data, path: relative, under: root, expectedHash: nil) }
        return NextcloudConflict(path: path, localHash: localHash, remoteETag: etag, copyPath: relative)
    }

    static func load(_ url: URL) throws -> NextcloudSyncState {
        guard FileManager.default.fileExists(atPath: url.path) else { return NextcloudSyncState() }
        let state = try JSONDecoder().decode(NextcloudSyncState.self, from: Data(contentsOf: url))
        guard state.version == 1 else { throw NextcloudError.invalidResponse }
        return state
    }

    private static func save(_ state: NextcloudSyncState, at url: URL) throws {
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try JSONEncoder().encode(state).write(to: url, options: .atomic)
    }
}
