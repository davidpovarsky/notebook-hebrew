import Darwin
import Foundation

enum EmptyNoteRemoval {
    enum Expected: Sendable {
        case text
        case paper(Data)

        func accepts(_ data: Data) -> Bool {
            switch self {
            case .text: NoteDocument.decode(data)?.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty == true
            case .paper(let original): !original.isEmpty && data == original
            }
        }
    }

    struct ProviderState {
        let ubiquitous: Bool
        let status: URLUbiquitousItemDownloadingStatus?
        let conflicts: Bool?

        static func localValues(_ url: URL) -> Self? {
            // A URL retained by the browser can still have yesterday's resource values cached.
            guard let values = try? URL(fileURLWithPath: url.path).resourceValues(forKeys: [
                .isRegularFileKey, .isUbiquitousItemKey, .ubiquitousItemDownloadingStatusKey, .ubiquitousItemHasUnresolvedConflictsKey
            ]), values.isRegularFile == true else { return nil }
            // Local files can omit every ubiquity key, including isUbiquitousItem.
            let cloud = values.isUbiquitousItem == true || values.ubiquitousItemDownloadingStatus != nil
            return Self(ubiquitous: cloud, status: values.ubiquitousItemDownloadingStatus,
                        conflicts: values.ubiquitousItemHasUnresolvedConflicts)
        }

        var safe: Bool {
            if ubiquitous { return status == .current && conflicts == false }
            return status == nil && conflicts != true
        }
    }

    private struct Version {
        let info: stat
        let bytes: Data

        func matches(_ url: URL) -> Bool {
            var now = stat()
            return lstat(url.path, &now) == 0 && now.st_dev == info.st_dev && now.st_ino == info.st_ino
                && now.st_nlink == 1 && now.st_size == info.st_size && now.st_mtimespec.tv_sec == info.st_mtimespec.tv_sec
                && now.st_mtimespec.tv_nsec == info.st_mtimespec.tv_nsec && (try? Data(contentsOf: url)) == bytes
        }
    }

    static func vacant(_ url: URL) -> Bool {
        var info = stat()
        return lstat(url.path, &info) != 0 && errno == ENOENT
    }

    typealias Move = @Sendable (URL) -> (done: Bool, place: URL?)
    @TaskLocal static var move: Move = { FileOperations.moveToTrash($0) }

    static func trash(_ url: URL, expecting expected: Expected = .text,
                      sendToTrash: Move = move, provider: (URL) -> ProviderState? = ProviderState.localValues) -> (done: Bool, place: URL?) {
        let kept: (Bool, URL?) = (false, nil)
        guard provider(url)?.safe == true else { return kept }
        let fd = open(url.path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK)
        guard fd >= 0 else { return kept }
        // Pin the inode through the move. Another writer can replace the name even under coordination.
        let file = FileHandle(fileDescriptor: fd, closeOnDealloc: true)
        defer { try? file.close() }
        var original = stat()
        guard fstat(fd, &original) == 0, original.st_mode & S_IFMT == S_IFREG, original.st_nlink == 1,
              let bytes = try? file.readToEnd() ?? Data(), expected.accepts(bytes) else { return kept }
        let version = Version(info: original, bytes: bytes)
        guard provider(url)?.safe == true, version.matches(url) else { return kept }

        // Recently Deleted coordinates its own move on iOS. Never nest it inside a coordinated write.
        var result = sendToTrash(url)
        #if os(iOS)
        if !result.done {
            guard provider(url)?.safe == true, version.matches(url),
                  let place = FileOperations.undoPlace(for: url, automatic: true),
                  moveExclusively(url, to: place) else { return kept }
            result = (true, place)
        }
        #endif
        guard result.done, let place = result.place else { return kept }
        guard version.matches(place) else {
            // If someone has already taken the name, leave the other version recoverable where it is.
            _ = moveExclusively(place, to: url)
            return kept
        }
        return vacant(url) ? result : kept
    }

    private static func moveExclusively(_ from: URL, to: URL) -> Bool {
        renamex_np(from.path, to.path, UInt32(RENAME_EXCL)) == 0
    }
}

#if os(iOS)
extension FileOperations {
    // A still-open descriptor can write even after verification. Only explicitly deleted files
    // belong in the temporary branch which emptyDeleted clears at launch.
    static func undoPlace(for url: URL, automatic: Bool) -> URL? {
        let root = automatic ? URL.applicationSupportDirectory.appending(path: "Deleted.noindex") : deletedFolder
        let folder = root.appendingPathComponent(UUID().uuidString, isDirectory: true)
        guard (try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)) != nil else { return nil }
        return folder.appendingPathComponent(url.lastPathComponent)
    }
}
#endif

extension Workspace {
    func trashIfStillEmpty(_ url: URL, expecting expected: EmptyNoteRemoval.Expected = .text) async -> (done: Bool, place: URL?) {
        guard !NoteDocument.documents(atOrInside: url).contains(where: { !$0.isClosed }) else { return (false, nil) }
        do { try await prepareEmbeddedContentFileMutation(atOrInside: url) }
        catch { reportEmbeddedContentFailure(error); return (false, nil) }
        defer { finishEmbeddedContentFileMutation() }
        await NoteDocument.save(atOrInside: url)
        await PDFDrawingSession.save(atOrInside: url)
        guard currentURL.map({ FileNode.samePath($0, url) }) != true,
              !NoteDocument.documents(atOrInside: url).contains(where: { !$0.isClosed || $0.hasUnsavedChanges }) else {
            return (false, nil)
        }
        let move = EmptyNoteRemoval.move
        let result = await Task.detached(priority: .userInitiated) {
            EmptyNoteRemoval.trash(url, expecting: expected, sendToTrash: move)
        }.value
        guard result.done, EmptyNoteRemoval.vacant(url) else {
            readAgain([url.deletingLastPathComponent()])
            return (false, nil)
        }
        if case .text = expected { thrownAway(url) }
        return result
    }
}
