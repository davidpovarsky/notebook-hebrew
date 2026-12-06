import Foundation
import Observation

enum NotebookShortcutID: String, Codable, CaseIterable, Hashable {
    case sync, resume

    var name: String {
        switch self {
        case .sync: return "Notebook Notes Sync"
        case .resume: return "Notebook Notes Resume"
        }
    }
}

/// The remote catalog changes installation destinations, never the sync ledger or installed automations.
struct NotebookShortcutCatalog: Codable, Equatable {
    struct Entry: Codable, Equatable {
        var id: NotebookShortcutID
        var name: String
        var version: String
        var iCloudURL: URL?
        var downloadURL: URL
        var sha256: String

        var installURL: URL { iCloudURL ?? downloadURL }
    }

    var schemaVersion: Int
    var bridgeContractVersion: Int
    var minimumAppBuild: Int
    var maximumAppBuild: Int?
    var entries: [Entry]

    static let maximumBytes = 32 * 1024
    static let supportedBridgeContractVersion = 2

    static let bundled = NotebookShortcutCatalog(
        schemaVersion: 1, bridgeContractVersion: supportedBridgeContractVersion,
        minimumAppBuild: 2026120701, maximumAppBuild: nil,
        entries: [
            Entry(id: .sync, name: NotebookShortcutID.sync.name, version: "1.5.2-webarchive-direct-handoff-20261207",
                  iCloudURL: nil,
                  downloadURL: URL(string: "https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/ccc379d4055c6931dea7be896a813925c62a6654/Tools/Shortcuts/Releases/1.5.2-webarchive-direct-handoff-20261207/Notebook%20Notes%20Sync.shortcut")!,
                  sha256: "7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794"),
            Entry(id: .resume, name: NotebookShortcutID.resume.name, version: "1.5.2",
                  iCloudURL: nil,
                  downloadURL: URL(string: "https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/a61b57512bd35696d5483d2ea52b52b970fb7d42/Tools/Shortcuts/Releases/1.5.2/Notebook%20Notes%20Resume.shortcut")!,
                  sha256: "098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d")
        ]
    )

    func entry(for shortcut: NotebookShortcutID) -> Entry {
        // All remote and cached catalogs are validated before becoming visible.
        entries.first { $0.id == shortcut } ?? Self.bundled.entries.first { $0.id == shortcut }!
    }

    static func decode(_ data: Data, appBuild: Int) throws -> Self {
        guard data.count <= maximumBytes else { throw CatalogError.invalid }
        let catalog = try JSONDecoder().decode(Self.self, from: data)
        guard catalog.schemaVersion == 1,
              catalog.bridgeContractVersion == supportedBridgeContractVersion,
              catalog.minimumAppBuild >= bundled.minimumAppBuild,
              catalog.minimumAppBuild <= appBuild,
              catalog.maximumAppBuild.map({ $0 >= catalog.minimumAppBuild && appBuild <= $0 }) ?? true,
              catalog.entries.count == NotebookShortcutID.allCases.count,
              Set(catalog.entries.map(\.id)) == Set(NotebookShortcutID.allCases)
        else { throw CatalogError.invalid }
        for entry in catalog.entries {
            guard entry.name == entry.id.name,
                  !entry.version.isEmpty, entry.version.utf8.count <= 80,
                  isHex(entry.sha256, length: 64),
                  isOwnedDownload(entry.downloadURL, shortcut: entry.id),
                  entry.iCloudURL.map(isICloudShare) ?? true
            else { throw CatalogError.invalid }
        }
        return catalog
    }

    private static func components(_ url: URL) -> URLComponents? {
        guard let value = URLComponents(url: url, resolvingAgainstBaseURL: false),
              value.scheme == "https", value.user == nil, value.password == nil,
              value.port == nil, value.query == nil, value.fragment == nil
        else { return nil }
        return value
    }

    static func isICloudShare(_ url: URL) -> Bool {
        guard let value = components(url),
              value.host == "www.icloud.com" || value.host == "icloud.com"
        else { return false }
        let pieces = value.path.split(separator: "/", omittingEmptySubsequences: false)
        return pieces.count == 3 && pieces[0].isEmpty && pieces[1] == "shortcuts"
            && isHex(String(pieces[2]), length: 32)
            && value.percentEncodedPath == value.path
    }

    static func isOwnedDownload(_ url: URL, shortcut: NotebookShortcutID) -> Bool {
        guard let value = components(url), value.host == "raw.githubusercontent.com" else { return false }
        let pieces = value.path.split(separator: "/", omittingEmptySubsequences: false).map(String.init)
        guard pieces.count == 9, pieces[0].isEmpty,
              pieces[1] == "davidpovarsky", pieces[2] == "notebook-hebrew",
              isHex(pieces[3], length: 40),
              Array(pieces[4...6]) == ["Tools", "Shortcuts", "Releases"],
              !pieces[7].isEmpty,
              pieces[7].allSatisfy({ $0.isASCII && ($0.isLetter || $0.isNumber || $0 == "-" || $0 == ".") }),
              pieces[7] != ".", pieces[7] != "..",
              pieces[8] == shortcut.name + ".shortcut"
        else { return false }
        // Accept the canonical filename escaping only; reject hidden path separators or traversal.
        let canonical = "/" + pieces.map { $0.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed.subtracting(CharacterSet(charactersIn: "/"))) ?? "" }.dropFirst().joined(separator: "/")
        return value.percentEncodedPath == canonical
    }

    private static func isHex(_ text: String, length: Int) -> Bool {
        text.utf8.count == length && text.utf8.allSatisfy {
            (48...57).contains($0) || (65...70).contains($0) || (97...102).contains($0)
        }
    }

    enum CatalogError: Error { case invalid }
}

@MainActor @Observable final class NotebookShortcutDistribution {
    static let shared = NotebookShortcutDistribution()
    static let manifestURL = URL(string: "https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json")!

    private(set) var catalog: NotebookShortcutCatalog
    @ObservationIgnored private let defaults: UserDefaults
    @ObservationIgnored private let appBuild: Int
    @ObservationIgnored private var refreshing = false
    private static let cacheKey = "NotebookShortcutDistribution.lastValid.v3"

    init(defaults: UserDefaults = .standard,
         appBuild: Int = Int(Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? "") ?? 0) {
        self.defaults = defaults
        self.appBuild = appBuild
        if let data = defaults.data(forKey: Self.cacheKey),
           let cached = try? NotebookShortcutCatalog.decode(data, appBuild: appBuild) {
            catalog = cached
        } else {
            catalog = .bundled
        }
    }

    func installURL(for shortcut: NotebookShortcutID) -> URL { catalog.entry(for: shortcut).installURL }
    func downloadURL(for shortcut: NotebookShortcutID) -> URL { catalog.entry(for: shortcut).downloadURL }

    /// Xcode copies the signed release into the main app's resource bundle.
    var bundledSyncFile: URL? {
        Bundle.main.url(forResource: NotebookShortcutID.sync.name, withExtension: "shortcut")
    }

    /// Keep the last compatible catalog on a timeout, outage, bad URL, or incompatible release.
    func refresh() async {
        guard !refreshing else { return }
        refreshing = true
        defer { refreshing = false }
        let configuration = URLSessionConfiguration.ephemeral
        configuration.timeoutIntervalForRequest = 8
        configuration.timeoutIntervalForResource = 8
        configuration.httpShouldSetCookies = false
        let session = URLSession(configuration: configuration, delegate: NoCatalogRedirects(), delegateQueue: nil)
        defer { session.invalidateAndCancel() }
        do {
            var request = URLRequest(url: Self.manifestURL, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8)
            request.setValue("application/json", forHTTPHeaderField: "Accept")
            let (bytes, response) = try await session.bytes(for: request)
            guard let response = response as? HTTPURLResponse, response.statusCode == 200,
                  response.url == Self.manifestURL,
                  response.expectedContentLength <= Int64(NotebookShortcutCatalog.maximumBytes)
            else { return }
            var data = Data()
            for try await byte in bytes {
                try Task.checkCancellation()
                guard data.count < NotebookShortcutCatalog.maximumBytes else { return }
                data.append(byte)
            }
            _ = accept(data)
        } catch {
            // Installation always retains the last valid destinations or the pinned bundled files.
        }
    }

    @discardableResult func accept(_ data: Data) -> Bool {
        guard let valid = try? NotebookShortcutCatalog.decode(data, appBuild: appBuild) else { return false }
        catalog = valid
        defaults.set(data, forKey: Self.cacheKey)
        return true
    }
}

private final class NoCatalogRedirects: NSObject, URLSessionTaskDelegate, @unchecked Sendable {
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}
