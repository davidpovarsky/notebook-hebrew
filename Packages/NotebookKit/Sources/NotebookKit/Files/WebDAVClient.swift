import Foundation
#if canImport(FoundationXML)
import FoundationXML
#endif

/// Only the selected HTTPS collection is reachable. Credentials never follow redirects.
struct NextcloudConnection: Codable, Equatable, Identifiable, Sendable {
    var id = UUID()
    var server: String
    var account: String
    var folder: String
    var syncOnOpen = true

    func rootURL() throws -> URL {
        guard let components = URLComponents(string: server.trimmingCharacters(in: .whitespacesAndNewlines)),
              components.scheme?.lowercased() == "https", let host = components.host, !host.isEmpty,
              components.user == nil, components.password == nil, components.query == nil, components.fragment == nil,
              let serverURL = components.url, !account.isEmpty, !account.contains(":"),
              !account.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) else { throw NextcloudError.configuration }
        _ = try WebDAVPath.components(components.percentEncodedPath, percentEncoded: true)
        _ = try WebDAVPath.components(account)
        guard !account.contains("/"), !account.contains("\\") else { throw NextcloudError.configuration }
        var root = serverURL.appendingPathComponent("remote.php/dav/files", isDirectory: true)
            .appendingPathComponent(account, isDirectory: true)
        for part in try WebDAVPath.components(folder) { root.appendPathComponent(part, isDirectory: true) }
        return root
    }
}

enum NextcloudError: LocalizedError, Equatable {
    case configuration, unsafePath, unsafeFile, invalidResponse, notFolder, missingETag, changed, busy, missingPassword
    case http(Int), limit

    var errorDescription: String? {
        switch self {
        case .configuration: return String(localized: "Enter an HTTPS Nextcloud server, your account ID and a folder.", bundle: .module)
        case .unsafePath: return String(localized: "The server returned a path outside the selected folder.", bundle: .module)
        case .unsafeFile: return String(localized: "A linked file or folder cannot be synchronized safely.", bundle: .module)
        case .invalidResponse: return String(localized: "The server did not return a complete WebDAV response.", bundle: .module)
        case .notFolder: return String(localized: "Choose an existing folder on your Nextcloud server.", bundle: .module)
        case .missingETag: return String(localized: "This server did not provide a version identifier needed for safe synchronization.", bundle: .module)
        case .changed: return String(localized: "The file changed during synchronization. Both versions have been kept; try again.", bundle: .module)
        case .busy: return String(localized: "Synchronization is already running.", bundle: .module)
        case .missingPassword: return String(localized: "Enter a Nextcloud app password to connect.", bundle: .module)
        case .http(let code) where code == 401 || code == 403:
            return String(localized: "Nextcloud refused access. Check the account ID, app password and folder permissions.", bundle: .module)
        case .http(let code): return String(localized: "Nextcloud returned error \(code). Try again when the server is available.", bundle: .module)
        case .limit: return String(localized: "This folder exceeds the synchronization limit. Choose a smaller folder; individual files must be under 64 MB.", bundle: .module)
        }
    }
}

enum WebDAVPath {
    static func components(_ path: String, percentEncoded: Bool = false) throws -> [String] {
        try path.split(separator: "/", omittingEmptySubsequences: true).map { raw in
            guard let component = percentEncoded ? String(raw).removingPercentEncoding : String(raw),
                  !component.isEmpty, component != ".", component != "..", !component.contains("/"), !component.contains("\\"),
                  !component.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) else { throw NextcloudError.unsafePath }
            return component
        }
    }

    static func relative(_ href: String, to root: URL, requested: URL) throws -> String {
        guard let hrefParts = URLComponents(string: href), hrefParts.query == nil, hrefParts.fragment == nil,
              hrefParts.user == nil, hrefParts.password == nil else { throw NextcloudError.unsafePath }
        _ = try components(hrefParts.percentEncodedPath, percentEncoded: true)
        guard let url = URL(string: href, relativeTo: requested)?.absoluteURL,
              url.scheme?.lowercased() == root.scheme?.lowercased(), url.host?.lowercased() == root.host?.lowercased(),
              (url.port ?? 443) == (root.port ?? 443),
              let parts = URLComponents(url: url, resolvingAgainstBaseURL: true),
              let base = URLComponents(url: root, resolvingAgainstBaseURL: true) else { throw NextcloudError.unsafePath }
        let found = try components(parts.percentEncodedPath, percentEncoded: true)
        let prefix = try components(base.percentEncodedPath, percentEncoded: true)
        guard found.count >= prefix.count, Array(found.prefix(prefix.count)) == prefix else { throw NextcloudError.unsafePath }
        return found.dropFirst(prefix.count).joined(separator: "/")
    }
}

struct WebDAVEntry: Equatable, Sendable {
    var path: String
    var isDirectory: Bool
    var etag: String?
    var size: Int64?
}

protocol NextcloudRemote: Sendable {
    func list(_ path: String) async throws -> [WebDAVEntry]
    func read(_ path: String, etag: String) async throws -> Data
    func write(_ data: Data, path: String, etag: String?) async throws -> String
    func makeDirectory(_ path: String) async throws
}

/// Immutable client; ephemeral cookies/cache and strict redirection prevent credential disclosure.
final class WebDAVClient: NextcloudRemote, @unchecked Sendable {
    static let maximumFileBytes = 64 * 1024 * 1024
    let root: URL
    private let authorization: String
    private let session: URLSession

    init(connection: NextcloudConnection, password: String, session: URLSession? = nil) throws {
        root = try connection.rootURL()
        guard !password.isEmpty else { throw NextcloudError.missingPassword }
        authorization = "Basic " + Data((connection.account + ":" + password).utf8).base64EncodedString()
        if let session { self.session = session } else {
            let configuration = URLSessionConfiguration.ephemeral
            configuration.httpShouldSetCookies = false
            configuration.urlCredentialStorage = nil
            configuration.urlCache = nil
            configuration.timeoutIntervalForRequest = 45
            configuration.timeoutIntervalForResource = 180
            self.session = URLSession(configuration: configuration, delegate: WebDAVNoRedirect(), delegateQueue: nil)
        }
    }

    func url(_ path: String, directory: Bool = false) throws -> URL {
        let parts = try WebDAVPath.components(path)
        var url = root
        for (index, part) in parts.enumerated() { url.appendPathComponent(part, isDirectory: index < parts.count - 1 || directory) }
        return url
    }

    static func strongETag(_ value: String?) throws -> String {
        guard let value, value.hasPrefix("\""), value.hasSuffix("\""), value.count >= 2,
              !value.dropFirst().dropLast().unicodeScalars.contains(where: { $0.value <= 0x20 || $0.value == 0x22 || $0.value == 0x7f }) else { throw NextcloudError.missingETag }
        return value
    }

    private func request(_ method: String, path: String, directory: Bool = false, body: Data? = nil,
                         headers: [String: String] = [:], accepted: Set<Int>) async throws -> (Data, HTTPURLResponse) {
        try Task.checkCancellation()
        let target = try url(path, directory: directory)
        var request = URLRequest(url: target)
        request.httpMethod = method
        request.httpBody = body
        request.setValue(authorization, forHTTPHeaderField: "Authorization")
        request.setValue("Notebook/Nextcloud", forHTTPHeaderField: "User-Agent")
        headers.forEach { request.setValue($0.value, forHTTPHeaderField: $0.key) }
        let (bytes, response) = try await session.bytes(for: request)
        defer { bytes.task.cancel() }
        guard let http = response as? HTTPURLResponse, http.url?.host == root.host,
              http.url?.scheme == root.scheme, http.url?.port == root.port else { throw NextcloudError.invalidResponse }
        if http.statusCode == 412 { throw NextcloudError.changed }
        guard accepted.contains(http.statusCode) else { throw NextcloudError.http(http.statusCode) }
        let limit = method == "PROPFIND" ? 4 * 1024 * 1024 : Self.maximumFileBytes
        guard http.expectedContentLength <= Int64(limit) else { throw NextcloudError.limit }
        var data = Data()
        if http.expectedContentLength > 0 { data.reserveCapacity(Int(http.expectedContentLength)) }
        for try await byte in bytes {
            guard data.count < limit else { throw NextcloudError.limit }
            data.append(byte)
        }
        return (data, http)
    }

    func list(_ path: String) async throws -> [WebDAVEntry] {
        let body = Data("<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:resourcetype/><d:getetag/><d:getcontentlength/></d:prop></d:propfind>".utf8)
        let (data, _) = try await request("PROPFIND", path: path, directory: true, body: body,
                                         headers: ["Depth": "1", "Content-Type": "application/xml; charset=utf-8"], accepted: [207])
        let parsed = try WebDAVListing.parse(data)
        let requested = try url(path, directory: true)
        let canonical = try WebDAVPath.components(path).joined(separator: "/")
        var entries: [WebDAVEntry] = []
        var seen = Set<String>()
        var foundRoot = false
        for record in parsed {
            let relative = try WebDAVPath.relative(record.href, to: root, requested: requested)
            guard seen.insert(relative).inserted else { throw NextcloudError.invalidResponse }
            if relative == canonical {
                guard record.collection else { throw NextcloudError.notFolder }
                foundRoot = true
                continue
            }
            let parent = try WebDAVPath.components(relative).dropLast().joined(separator: "/")
            guard parent == canonical else { throw NextcloudError.unsafePath }
            entries.append(WebDAVEntry(path: relative, isDirectory: record.collection, etag: record.etag, size: record.size))
        }
        guard foundRoot else { throw NextcloudError.invalidResponse }
        return entries
    }

    func read(_ path: String, etag: String) async throws -> Data {
        let (data, _) = try await request("GET", path: path, headers: ["If-Match": try Self.strongETag(etag)], accepted: [200])
        return data
    }

    func write(_ data: Data, path: String, etag: String?) async throws -> String {
        guard data.count <= Self.maximumFileBytes else { throw NextcloudError.limit }
        let precondition = try etag.map { ["If-Match": try Self.strongETag($0)] } ?? ["If-None-Match": "*"]
        let (_, response) = try await request("PUT", path: path, body: data, headers: precondition, accepted: [200, 201, 204])
        if let supplied = response.value(forHTTPHeaderField: "ETag"), let valid = try? Self.strongETag(supplied) { return valid }
        // Servers may omit PUT's ETag. Read the current one, never pretend a version exists.
        let parent = try WebDAVPath.components(path).dropLast().joined(separator: "/")
        let entries = try await list(parent)
        return try Self.strongETag(entries.first { $0.path == path }?.etag)
    }

    func makeDirectory(_ path: String) async throws {
        do { _ = try await request("MKCOL", path: path, directory: true, accepted: [201]) }
        catch NextcloudError.http(405) {
            // MKCOL also says 405 for an existing file. A valid collection listing must succeed.
            _ = try await list(path)
        }
    }
}

private final class WebDAVNoRedirect: NSObject, URLSessionTaskDelegate, @unchecked Sendable {
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) { completionHandler(nil) }
}

/// Parse only successful DAV propstat blocks. Unknown namespaces and partial listings fail closed.
final class WebDAVListing: NSObject, XMLParserDelegate {
    struct Record { var href = ""; var collection = false; var etag: String?; var size: Int64? }
    private var records: [Record] = []
    private var record = Record()
    private var properties = Record()
    private var stack: [String] = []
    private var text = ""
    private var status = ""
    private var inPropstat = false
    private var hasProperties = false
    private var validRoot = false
    private var failure: Error?

    static func parse(_ data: Data) throws -> [Record] {
        guard let source = String(data: data, encoding: .utf8),
              source.range(of: "<!DOCTYPE", options: .caseInsensitive) == nil,
              source.range(of: "<!ENTITY", options: .caseInsensitive) == nil else { throw NextcloudError.invalidResponse }
        let parser = XMLParser(data: data)
        let delegate = WebDAVListing()
        parser.shouldProcessNamespaces = true
        parser.shouldResolveExternalEntities = false
        parser.delegate = delegate
        guard parser.parse(), delegate.validRoot, delegate.failure == nil else { throw delegate.failure ?? NextcloudError.invalidResponse }
        return delegate.records
    }

    func parser(_ parser: XMLParser, didStartElement elementName: String, namespaceURI: String?, qualifiedName qName: String?, attributes: [String: String]) {
        let name = namespaceURI == "DAV:" ? elementName : "unknown"
        stack.append(name)
        text = ""
        if stack.count == 1 { validRoot = name == "multistatus" }
        if name == "response" { record = Record(); hasProperties = false }
        if name == "propstat" { properties = Record(); status = ""; inPropstat = true }
        if name == "collection", inPropstat, stack.contains("resourcetype") { properties.collection = true }
    }

    func parser(_ parser: XMLParser, foundCharacters string: String) { text += string }

    func parser(_ parser: XMLParser, didEndElement elementName: String, namespaceURI: String?, qualifiedName qName: String?) {
        let name = namespaceURI == "DAV:" ? elementName : "unknown"
        let value = text.trimmingCharacters(in: .whitespacesAndNewlines)
        if name == "href", !inPropstat { record.href = value }
        if name == "status", inPropstat { status = value }
        if name == "getetag", inPropstat { properties.etag = value }
        if name == "getcontentlength", inPropstat { properties.size = Int64(value) }
        if name == "propstat" {
            let fields = status.split(separator: " ")
            if fields.count >= 2, fields[1] == "200" {
                record.collection = record.collection || properties.collection
                record.etag = properties.etag ?? record.etag
                record.size = properties.size ?? record.size
                hasProperties = true
            }
            inPropstat = false
        }
        if name == "response" {
            if hasProperties && !record.href.isEmpty { records.append(record) } else { failure = NextcloudError.invalidResponse }
            if records.count > 20_000 { failure = NextcloudError.limit; parser.abortParsing() }
        }
        _ = stack.popLast()
        text = ""
    }

    func parser(_ parser: XMLParser, resolveExternalEntityName name: String, systemID: String?) -> Data? { nil }
}
