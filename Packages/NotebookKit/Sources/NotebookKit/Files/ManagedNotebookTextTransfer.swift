import Foundation
import Darwin
import SwiftUI
import UniformTypeIdentifiers

/// A copy of a user-selected text note. Keeping the original file and the exact
/// paragraph bytes permits a file round trip without reconstructing markup.
struct ManagedNotebookTextTransfer: Sendable {
    enum Failure: Error { case unsupported }
    static let limit = 65_536
    static let extensions = ["md", "markdown", "adoc", "asciidoc"]
    let name: String
    let text: String

    init(name: String, bytes: Data) throws {
        let path = name as NSString
        guard path.lastPathComponent == name, !name.contains("\\"), name.utf8.count <= 512,
              !name.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains),
              Self.extensions.contains(path.pathExtension.lowercased()), bytes.count <= Self.limit,
              !bytes.contains(0), let text = String(bytes: bytes, encoding: .utf8),
              Data(text.utf8) == bytes else { throw Failure.unsupported }
        self.name = name
        self.text = text
    }

    init(snapshot: ManagedNotebookDocumentClient.Snapshot) throws {
        guard let original = snapshot.singleParagraphSource else { throw Failure.unsupported }
        try self.init(name: snapshot.title, bytes: Data(original.utf8))
    }

    static func readSelection(_ url: URL) throws -> Self {
        guard url.isFileURL else { throw Failure.unsupported }
        let granted = url.startAccessingSecurityScopedResource()
        defer { if granted { url.stopAccessingSecurityScopedResource() } }
        let coordinator = NSFileCoordinator(filePresenter: nil)
        var coordinationError: NSError?
        var outcome: Result<Self, Error>?
        coordinator.coordinate(readingItemAt: url, options: [], error: &coordinationError) { file in
            outcome = Result {
                let fd = Darwin.open(file.path, O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK)
                guard fd >= 0 else { throw Failure.unsupported }
                let handle = FileHandle(fileDescriptor: fd, closeOnDealloc: true)
                defer { try? handle.close() }
                var initial = stat()
                guard fstat(fd, &initial) == 0, initial.st_mode & S_IFMT == S_IFREG,
                      (0...Int64(limit)).contains(initial.st_size) else { throw Failure.unsupported }
                var bytes = Data()
                while let chunk = try handle.read(upToCount: min(8192, limit + 1 - bytes.count)), !chunk.isEmpty {
                    bytes.append(chunk)
                    guard bytes.count <= limit else { throw Failure.unsupported }
                }
                var final = stat()
                guard fstat(fd, &final) == 0, initial.st_size == bytes.count, final.st_size == initial.st_size,
                      final.st_mtimespec.tv_sec == initial.st_mtimespec.tv_sec,
                      final.st_mtimespec.tv_nsec == initial.st_mtimespec.tv_nsec else { throw Failure.unsupported }
                return try Self(name: url.lastPathComponent, bytes: bytes)
            }
        }
        if let coordinationError { throw coordinationError }
        guard let outcome else { throw Failure.unsupported }
        return try outcome.get()
    }
}

struct ManagedNotebookTextFile: FileDocument {
    static var readableContentTypes: [UTType] { [.plainText] }
    let bytes: Data
    init(_ transfer: ManagedNotebookTextTransfer) { bytes = Data(transfer.text.utf8) }
    init(configuration: ReadConfiguration) throws {
        guard let source = configuration.file.regularFileContents, source.count <= ManagedNotebookTextTransfer.limit else {
            throw ManagedNotebookTextTransfer.Failure.unsupported
        }
        bytes = source
    }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
        FileWrapper(regularFileWithContents: bytes)
    }
}
