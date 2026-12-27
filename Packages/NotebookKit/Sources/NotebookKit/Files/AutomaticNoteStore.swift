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

    func recover(defaultFolder: URL?, inbox: URL?) {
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
                guard let target = destination(original: original, defaultFolder: defaultFolder, inbox: inbox) else { continue }
                let name = FileOperations.uniqueURL(in: target, name: file.deletingPathExtension().lastPathComponent,
                                                    extension: file.pathExtension)
                guard EmptyNoteRemoval.moveExclusively(file, to: name) else { continue }
            }
            removeEmptyEntry(for: file)
        }
    }

    private func destination(original: URL?, defaultFolder: URL?, inbox: URL?) -> URL? {
        // An inaccessible folder may come back next launch. Only a missing one needs a new destination.
        for folder in [original, defaultFolder, inbox].compactMap({ $0 }) {
            var directory: ObjCBool = false
            if FileManager.default.fileExists(atPath: folder.path, isDirectory: &directory) {
                if directory.boolValue { return folder }
            } else if !EmptyNoteRemoval.vacant(folder) {
                return nil
            }
        }
        guard let inbox, (try? FileManager.default.createDirectory(at: inbox, withIntermediateDirectories: false)) != nil else { return nil }
        return inbox
    }
}

extension Workspace {
    func recoverAutomaticNotesAtLaunch() {
        whenSurveyed { [weak self] in
            guard let self else { return }
            let folder = defaultFolder, inbox = inboxFolder
            Task.detached(priority: .utility) {
                AutomaticNoteStore.shared.recover(defaultFolder: folder, inbox: inbox)
                FileOperations.emptyDeleted()
            }
        }
    }
}
#endif
