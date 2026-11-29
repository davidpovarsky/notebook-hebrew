import XCTest
@testable import NotebookKit

final class WebDAVClientTests: XCTestCase {
    func testHTTPSAndAccountValidation() throws {
        let valid = NextcloudConnection(server: "https://cloud.example.com/nextcloud", account: "david", folder: "Notes/עברית")
        XCTAssertEqual(try valid.rootURL().path, "/nextcloud/remote.php/dav/files/david/Notes/עברית")
        for server in ["http://cloud.example.com", "https://name:secret@cloud.example.com", "https://cloud.example.com/?token=secret", "https://cloud.example.com/%2e%2e"] {
            XCTAssertThrowsError(try NextcloudConnection(server: server, account: "david", folder: "Notes").rootURL())
        }
        XCTAssertThrowsError(try NextcloudConnection(server: "https://cloud.example.com", account: "../admin", folder: "Notes").rootURL())
    }

    func testDAVHrefCannotEscapeCollectionOrOrigin() throws {
        let root = URL(string: "https://cloud.example.com/remote.php/dav/files/u/Notes/")!
        XCTAssertEqual(try WebDAVPath.relative("/remote.php/dav/files/u/Notes/hello%20world.md", to: root, requested: root), "hello world.md")
        for href in ["https://attacker.example/remote.php/dav/files/u/Notes/a.md", "//attacker.example/a.md", "../secret.md", "%2e%2e/secret.md", "..%2fsecret.md", "/remote.php/dav/files/u/NotesExtra/a.md", "/remote.php/dav/files/u/Notes/%5csecret.md", "/remote.php/dav/files/u/Notes/a.md?x=1"] {
            XCTAssertThrowsError(try WebDAVPath.relative(href, to: root, requested: root), href)
        }
    }

    func testOnlyStrongETagsAreAccepted() throws {
        XCTAssertEqual(try WebDAVClient.strongETag("\"abc\""), "\"abc\"")
        for tag in [nil, "W/\"weak\"", "*", "unquoted", "\"a b\"", "\"a\",\"b\"", "\"a\r\nb\""] as [String?] { XCTAssertThrowsError(try WebDAVClient.strongETag(tag)) }
    }

    func testPROPFINDUsesOnlySuccessfulDAVProperties() throws {
        let xml = """
        <?xml version="1.0"?><d:multistatus xmlns:d="DAV:">
        <d:response><d:href>/root/</d:href><d:propstat><d:prop><d:resourcetype><d:collection/></d:resourcetype></d:prop><d:status>HTTP/1.1 200 OK</d:status></d:propstat></d:response>
        <d:response><d:href>/root/a.md</d:href><d:propstat><d:prop><d:getetag>"good"</d:getetag><d:getcontentlength>9</d:getcontentlength></d:prop><d:status>HTTP/1.1 200 OK</d:status></d:propstat><d:propstat><d:prop><d:getetag>"bad"</d:getetag></d:prop><d:status>HTTP/1.1 404 Not Found</d:status></d:propstat></d:response>
        </d:multistatus>
        """
        let records = try WebDAVListing.parse(Data(xml.utf8))
        XCTAssertEqual(records.count, 2)
        XCTAssertTrue(records[0].collection)
        XCTAssertEqual(records[1].etag, "\"good\"")
        XCTAssertEqual(records[1].size, 9)
        XCTAssertThrowsError(try WebDAVListing.parse(Data(xml.replacingOccurrences(of: "DAV:", with: "https://attacker.example").utf8)))
        XCTAssertThrowsError(try WebDAVListing.parse(Data("<!DOCTYPE a [<!ENTITY x SYSTEM 'file:///private'>]><d:multistatus xmlns:d='DAV:'/>".utf8)))
    }

    func testConditionalGETAndPUTHeadersAndPreconditionFailure() async throws {
        let spy = DAVProtocolState()
        DAVProtocolSpy.state = spy
        defer { DAVProtocolSpy.state = nil }
        let configuration = URLSessionConfiguration.ephemeral
        configuration.protocolClasses = [DAVProtocolSpy.self]
        let session = URLSession(configuration: configuration)
        defer { session.invalidateAndCancel() }
        let connection = NextcloudConnection(server: "https://cloud.example.com", account: "u", folder: "Notes")
        let client = try WebDAVClient(connection: connection, password: "test-app-password", session: session)
        spy.respond = { request in
            if request.httpMethod == "GET" { return (200, ["ETag": "\"one\""], Data("one".utf8)) }
            return (201, ["ETag": "\"two\""], Data())
        }
        _ = try await client.read("a.md", etag: "\"one\"")
        _ = try await client.write(Data("two".utf8), path: "a.md", etag: "\"one\"")
        _ = try await client.write(Data("new".utf8), path: "new.md", etag: nil)
        let requests = spy.requests
        XCTAssertEqual(requests[0].value(forHTTPHeaderField: "If-Match"), "\"one\"")
        XCTAssertEqual(requests[1].value(forHTTPHeaderField: "If-Match"), "\"one\"")
        XCTAssertEqual(requests[2].value(forHTTPHeaderField: "If-None-Match"), "*")
        XCTAssertTrue(requests.allSatisfy { $0.url?.host == "cloud.example.com" && $0.url?.scheme == "https" })
        spy.respond = { _ in (412, [:], Data()) }
        do { _ = try await client.write(Data(), path: "a.md", etag: "\"one\""); XCTFail("expected 412") }
        catch NextcloudError.changed {}
    }

    func testOversizedResponseIsStoppedBeforeReadingBody() async throws {
        let spy = DAVProtocolState()
        DAVProtocolSpy.state = spy
        defer { DAVProtocolSpy.state = nil }
        let configuration = URLSessionConfiguration.ephemeral
        configuration.protocolClasses = [DAVProtocolSpy.self]
        let session = URLSession(configuration: configuration)
        defer { session.invalidateAndCancel() }
        let client = try WebDAVClient(connection: .init(server: "https://cloud.example.com", account: "u", folder: "Notes"), password: "test-app-password", session: session)
        spy.respond = { _ in (200, ["Content-Length": String(WebDAVClient.maximumFileBytes + 1)], Data()) }
        do { _ = try await client.read("large.bin", etag: "\"one\""); XCTFail("expected size refusal") }
        catch NextcloudError.limit {}
    }
}

private final class DAVProtocolState: @unchecked Sendable {
    private let lock = NSLock()
    private var stored: [URLRequest] = []
    var respond: ((URLRequest) -> (Int, [String: String], Data))!
    var requests: [URLRequest] { lock.lock(); defer { lock.unlock() }; return stored }
    func receive(_ request: URLRequest) -> (Int, [String: String], Data) {
        lock.lock(); stored.append(request); let callback = respond; lock.unlock()
        return callback!(request)
    }
}

private final class DAVProtocolSpy: URLProtocol, @unchecked Sendable {
    static var state: DAVProtocolState?
    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func startLoading() {
        guard let state = Self.state else { client?.urlProtocol(self, didFailWithError: URLError(.unknown)); return }
        let (status, headers, data) = state.receive(request)
        let response = HTTPURLResponse(url: request.url!, statusCode: status, httpVersion: "HTTP/1.1", headerFields: headers)!
        client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: data)
        client?.urlProtocolDidFinishLoading(self)
    }
    override func stopLoading() {}
}
