#if os(iOS)
import CryptoKit
import Darwin
import Foundation

extension FileOperations {
    static func undoPlace(for url: URL, in root: URL) -> URL? {
        let folder = root.appendingPathComponent(UUID().uuidString, isDirectory: true)
        guard (try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)) != nil else { return nil }
        return folder.appendingPathComponent(url.lastPathComponent)
    }
}

struct AutomaticNoteStore: Sendable {
    static let shared = AutomaticNoteStore(root: URL.applicationSupportDirectory.appending(path: "Deleted.noindex"))

    private struct Origin: Codable {
        let path: String
        let paperDigest: Data?
    }

    private let root: URL
    private let previous: [URL]
    private let metadata = ".origin.json"

    init(root: URL) {
        self.root = root
        // Snapshot before the first move, even if it races the launch survey. This run's Undo stays usable.
        previous = (try? FileManager.default.contentsOfDirectory(at: root, includingPropertiesForKeys: nil)) ?? []
    }

    func take(_ url: URL, expecting expected: EmptyNoteRemoval.Expected) -> URL? {
        guard let place = FileOperations.undoPlace(for: url, in: root) else { return nil }
        let folder = place.deletingLastPathComponent()
        let digest: Data?
        switch expected {
        case .text: digest = nil
        case .paper(let data): digest = Data(SHA256.hash(data: data))
        }
        do {
            let origin = Origin(path: url.path, paperDigest: digest)
            try JSONEncoder().encode(origin).write(to: folder.appendingPathComponent(metadata), options: .atomic)
            if EmptyNoteRemoval.moveExclusively(url, to: place) { return place }
        } catch { /* Leave the original where it is if its return path cannot be saved. */ }
        removeEmptyEntry(for: place)
        return nil
    }

    func removeEmptyEntry(for place: URL) {
        let folder = place.deletingLastPathComponent()
        guard folder.deletingLastPathComponent().path == root.path, UUID(uuidString: folder.lastPathComponent) != nil else { return }
        unlink(folder.appendingPathComponent(metadata).path)
        rmdir(folder.path)
    }

    func recover(localFolder: URL?, unavailable: [URL] = []) -> Set<URL> {
        var restored = Set<URL>()
        for folder in previous where UUID(uuidString: folder.lastPathComponent) != nil {
            var info = stat()
            guard lstat(folder.path, &info) == 0, info.st_mode & S_IFMT == S_IFDIR,
                  let entries = try? FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil) else { continue }
            let record = folder.appendingPathComponent(metadata)
            let files = entries.filter { $0.lastPathComponent != metadata }
            if files.isEmpty { removeEmptyEntry(for: record); continue }
            guard files.count == 1, let file = files.first,
                  lstat(file.path, &info) == 0, info.st_mode & S_IFMT == S_IFREG, info.st_nlink == 1,
                  let bytes = try? Data(contentsOf: file) else { continue }

            // Older entries have no record. Their PDFs cannot be proved blank.
            let origin = try? JSONDecoder().decode(Origin.self, from: Data(contentsOf: record))
            let blank: Bool
            switch FileKind(url: file, isDirectory: false) {
            case .note: blank = EmptyNoteRemoval.Expected.text.accepts(bytes)
            case .pdf: blank = origin?.paperDigest == Data(SHA256.hash(data: bytes))
            default: blank = false
            }
            if blank {
                guard EmptyNoteRemoval.Version(info: info, bytes: bytes).matches(file), unlink(file.path) == 0 else { continue }
            } else {
                let original = origin.map { URL(fileURLWithPath: Workspace.rerooted($0.path)).deletingLastPathComponent() }
                guard let target = restore(file, original: original, localFolder: localFolder, unavailable: unavailable) else { continue }
                restored.insert(target)
            }
            removeEmptyEntry(for: file)
        }
        return restored
    }

    private func restore(_ file: URL, original: URL?, localFolder: URL?, unavailable: [URL]) -> URL? {
        if let original {
            // A provider can report a missing child while the whole location is offline.
            guard !unavailable.contains(where: { FileNode.isSameOrInside(original, $0) }) else { return nil }
            var info = stat()
            if lstat(original.path, &info) == 0 {
                if info.st_mode & S_IFMT == S_IFDIR, putBack(file, in: original) { return original }
            } else if errno != ENOENT && errno != ENOTDIR {
                return nil
            }
        }
        guard let localFolder, putBack(file, in: localFolder) else { return nil }
        return localFolder
    }

    private func putBack(_ file: URL, in folder: URL) -> Bool {
        let base = file.deletingPathExtension().lastPathComponent
        var number = 1
        while true {
            let name = number == 1 ? file.lastPathComponent : "\(base) \(number).\(file.pathExtension)"
            let target = folder.appendingPathComponent(name)
            if !FileOperations.exists(target) {
                if EmptyNoteRemoval.moveExclusively(file, to: target) { return true }
                if errno != EEXIST { return false }
            }
            number += 1
        }
    }
}

extension Workspace {
    func recoverAutomaticNotesAtLaunch() {
        whenSurveyed { [weak self] in
            Task { await self?.recoverAutomaticNotes() }
        }
    }

    func recoverAutomaticNotes(from store: AutomaticNoteStore? = nil) async {
        // The first location, the Inbox and the user's default can all be shared.
        let local = locations.contains { Location.isFolder($0.url, Self.onDeviceFolder) } ? Self.onDeviceFolder : nil
        let unavailable = locations.filter { isUnreadable($0) }.flatMap { $0.folders.map(\.url) }
        let restored = await Task.detached(priority: .utility) {
            (store ?? .shared).recover(localFolder: local, unavailable: unavailable)
        }.value
        if !restored.isEmpty { readAgain(Array(restored)) }
    }
}
#endif
