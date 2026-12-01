import Foundation

/// PDF resources carried by a selected Apple Notes WebArchive. This parser
/// never opens resource URLs, decodes archived response objects, or renders HTML.
/// Markdown and image conversion remain the Shortcut's existing responsibilities.
public enum NotesSyncWebArchive {
    public static let maximumArchiveBytes = 32 * 1024 * 1024
    public static let maximumPDFBytes = 16 * 1024 * 1024
    public static let maximumResources = 1024

    public struct PDF: Sendable {
        /// An opaque source reference, used only to rewrite this note's links.
        public let sourceURL: String
        public let resourcePath: String
        public let filename: String
        public let data: Data
    }

    public enum Failure: Error, Equatable, LocalizedError {
        case invalidArchive, archiveTooLarge, tooManyResources, unsupportedSubframes
        case invalidPDF, unsafeResourceURL, duplicateResource

        public var errorDescription: String? {
            switch self {
            case .invalidArchive: return "The selected note's WebArchive is invalid. The batch was not acknowledged."
            case .archiveTooLarge: return "The selected note's WebArchive exceeds 32 MiB. The batch was not acknowledged."
            case .tooManyResources: return "The selected note's WebArchive contains too many resources. The batch was not acknowledged."
            case .unsupportedSubframes: return "Nested WebArchive frames are not supported. The batch was not acknowledged."
            case .invalidPDF: return "A PDF resource is invalid, has a different MIME type, or exceeds 16 MiB. The batch was not acknowledged."
            case .unsafeResourceURL: return "A PDF resource has an unsupported source address. The batch was not acknowledged."
            case .duplicateResource: return "The WebArchive contains ambiguous PDF resource addresses. The batch was not acknowledged."
            }
        }
    }

    /// The observed Notes export stores PDFs in top-level WebSubresources.
    /// Reject nested archives explicitly instead of claiming to preserve them.
    /// Other resource kinds remain outside this PDF extraction contract.
    public static func pdfs(in data: Data) throws -> [PDF] {
        guard data.count <= maximumArchiveBytes else { throw Failure.archiveTooLarge }
        let decoded: Any
        do { decoded = try PropertyListSerialization.propertyList(from: data, options: [], format: nil) }
        catch { throw Failure.invalidArchive }
        guard let archive = decoded as? [String: Any],
              let main = archive["WebMainResource"] as? [String: Any],
              let mime = main["WebResourceMIMEType"] as? String, mime.lowercased() == "text/html",
              let html = main["WebResourceData"] as? Data, html.count <= 8 * 1024 * 1024 else {
            throw Failure.invalidArchive
        }
        if let value = archive["WebSubframeArchives"] {
            guard let frames = value as? [Any] else { throw Failure.invalidArchive }
            guard frames.isEmpty else { throw Failure.unsupportedSubframes }
        }
        let resources: [[String: Any]]
        if let value = archive["WebSubresources"] {
            guard let values = value as? [[String: Any]] else { throw Failure.invalidArchive }
            resources = values
        } else { resources = [] }
        guard resources.count <= maximumResources else { throw Failure.tooManyResources }

        var result: [PDF] = []
        var paths = Set<String>()
        for resource in resources {
            let mime = (resource["WebResourceMIMEType"] as? String)?.lowercased()
            let bytes = resource["WebResourceData"] as? Data
            let source = resource["WebResourceURL"] as? String
            let hasPDFHeader = bytes?.starts(with: Data("%PDF-".utf8)) == true
            let hasPDFName = source.flatMap { URLComponents(string: $0) }?.path.lowercased().hasSuffix(".pdf") == true
            guard mime == "application/pdf" || hasPDFHeader || hasPDFName else { continue }
            guard mime == "application/pdf", let bytes, hasPDFHeader,
                  bytes.count <= maximumPDFBytes, let source else { throw Failure.invalidPDF }
            let path = try localResourcePath(source)
            guard paths.insert(path).inserted else { throw Failure.duplicateResource }
            var name = (path as NSString).lastPathComponent
            if (name as NSString).pathExtension.lowercased() != "pdf" { name += ".pdf" }
            result.append(PDF(sourceURL: source, resourcePath: path, filename: name, data: bytes))
        }
        // Resource enumeration order and archived response metadata cannot change
        // the batch receipt for otherwise identical content.
        return result.sorted { $0.resourcePath < $1.resourcePath }
    }

    private static func localResourcePath(_ source: String) throws -> String {
        let lower = source.lowercased()
        guard !source.isEmpty, source.utf8.count <= 8192,
              !lower.contains("%2f"), !lower.contains("%5c"),
              source.removingPercentEncoding != nil,
              let url = URLComponents(string: source), url.scheme?.lowercased() == "file",
              (url.host ?? "").isEmpty, url.user == nil, url.password == nil, url.port == nil,
              url.query == nil, url.fragment == nil else { throw Failure.unsafeResourceURL }
        let path = url.path.precomposedStringWithCanonicalMapping
        guard path.hasPrefix("/"), !path.hasSuffix("/"), !path.contains("\\"),
              !path.contains("%"), path.unicodeScalars.allSatisfy({ !CharacterSet.controlCharacters.contains($0) }) else {
            throw Failure.unsafeResourceURL
        }
        let components = path.dropFirst().split(separator: "/", omittingEmptySubsequences: false)
        guard !components.isEmpty, components.allSatisfy({ !$0.isEmpty && $0 != "." && $0 != ".." }),
              let last = components.last, last.utf8.count <= 1024 else { throw Failure.unsafeResourceURL }
        return path
    }
}
