import Foundation

/// Long-press previews read only a bounded amount of locally available note data.
enum ContextNotePreviewPolicy {
    static let byteLimit = 64 * 1024
    static let characterLimit = 6000

    static func prefix(_ text: String) -> String {
        guard let end = text.index(text.startIndex, offsetBy: characterLimit, limitedBy: text.endIndex),
              end < text.endIndex else { return text }
        let head = text[..<end]
        if let newline = head.lastIndex(of: "\n"), head.distance(from: head.startIndex, to: newline) >= characterLimit * 3 / 4 {
            return String(head[...newline])
        }
        return String(head)
    }

    static func read(_ url: URL) throws -> String {
        guard url.isFileURL, try isLocalRegularFile(url) else { throw CocoaError(.fileReadNoSuchFile) }
        let handle = try FileHandle(forReadingFrom: url)
        defer { try? handle.close() }
        let data = try handle.read(upToCount: byteLimit + 1) ?? Data()
        let bytes = Data(data.prefix(byteLimit))
        // A bounded read can end inside a UTF-8 scalar.
        if data.count > byteLimit {
            for removed in 0...3 {
                if let text = String(data: Data(bytes.dropLast(removed)), encoding: .utf8) { return prefix(text) }
            }
        }
        guard let text = NoteDocument.decode(bytes) else { throw CocoaError(.fileReadInapplicableStringEncoding) }
        return prefix(text)
    }

    private static func isLocalRegularFile(_ url: URL) throws -> Bool {
        var url = url
        url.removeAllCachedResourceValues()
        let values = try url.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey, .isUbiquitousItemKey, .ubiquitousItemDownloadingStatusKey])
        return values.isRegularFile == true && values.isSymbolicLink != true &&
            (values.isUbiquitousItem != true || values.ubiquitousItemDownloadingStatus == .current)
    }

    /// Only small local raster images within the permitted folder; no remote content,
    /// embedded notes, other files or symlink escapes.
    static func localImage(_ url: URL, in folder: URL?) -> URL? {
        guard let folder, url.isFileURL else { return nil }
        let root = folder.resolvingSymlinksInPath().standardizedFileURL
        let file = url.resolvingSymlinksInPath().standardizedFileURL
        let extensions = ["png", "jpg", "jpeg", "gif", "heic", "heif", "webp", "tiff", "tif", "bmp"]
        guard file.path.hasPrefix(root.path + "/"), extensions.contains(file.pathExtension.lowercased()),
              (try? isLocalRegularFile(file)) == true,
              let size = try? file.resourceValues(forKeys: [.fileSizeKey]).fileSize,
              size <= 20 * 1024 * 1024 else { return nil }
        return file
    }
}
