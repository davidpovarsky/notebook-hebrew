import XCTest
@testable import NotebookKit

final class NotebookShortcutDistributionTests: XCTestCase {
    private let appBuild = 2026120701

    private func encoded(_ change: (inout NotebookShortcutCatalog) -> Void = { _ in }) throws -> Data {
        var catalog = NotebookShortcutCatalog.bundled
        change(&catalog)
        return try JSONEncoder().encode(catalog)
    }

    func testBundledSignedDestinationsMatchManifestContract() throws {
        let catalog = try NotebookShortcutCatalog.decode(encoded(), appBuild: appBuild)
        XCTAssertEqual(catalog.entries.count, 2)
        let sync = catalog.entry(for: .sync)
        XCTAssertEqual(sync.installURL, sync.downloadURL)
        XCTAssertEqual(sync.version, "1.5.2-webarchive-direct-handoff-20261207")
        XCTAssertEqual(sync.sha256, "7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794")
        XCTAssertTrue(sync.downloadURL.path.contains("/ccc379d4055c6931dea7be896a813925c62a6654/"))
        XCTAssertEqual(catalog.entry(for: .resume).name, "Notebook Notes Resume")
        XCTAssertTrue(NotebookShortcutCatalog.isOwnedDownload(catalog.entry(for: .resume).downloadURL, shortcut: .resume))
        XCTAssertFalse(NotebookShortcutCatalog.isOwnedDownload(catalog.entry(for: .resume).downloadURL, shortcut: .sync))
    }

    func testOnlyExactHTTPSICloudSharesAreAccepted() throws {
        let share = "https://www.icloud.com/shortcuts/0123456789abcdef0123456789abcdef"
        XCTAssertTrue(NotebookShortcutCatalog.isICloudShare(URL(string: share)!))
        let unsafe = [
            share.replacingOccurrences(of: "https:", with: "http:"),
            share.replacingOccurrences(of: "www.icloud.com", with: "www.icloud.com.evil.example"),
            share.replacingOccurrences(of: "www.icloud.com", with: "user@www.icloud.com"),
            share.replacingOccurrences(of: "www.icloud.com", with: "www.icloud.com:443"),
            share + "?redirect=https://example.com", share + "#fragment", share + "/",
            share.replacingOccurrences(of: "/shortcuts/", with: "/shortcuts%2f"),
            share.replacingOccurrences(of: "0123456789abcdef0123456789abcdef", with: "not-a-share")
        ]
        for value in unsafe {
            XCTAssertFalse(NotebookShortcutCatalog.isICloudShare(URL(string: value)!), value)
        }
        let catalog = try NotebookShortcutCatalog.decode(encoded {
            $0.entries[0].iCloudURL = URL(string: share)!
        }, appBuild: appBuild)
        XCTAssertEqual(catalog.entry(for: .sync).installURL.absoluteString, share)
    }

    func testDownloadMustBelongToPinnedSignedReleaseFile() {
        let download = NotebookShortcutCatalog.bundled.entry(for: .sync).downloadURL
        let url = download.absoluteString
        let revision = download.pathComponents[3]
        let unsafe = [
            url.replacingOccurrences(of: "https:", with: "http:"),
            url.replacingOccurrences(of: "davidpovarsky/", with: "another-owner/"),
            url.replacingOccurrences(of: revision, with: "main"),
            url.replacingOccurrences(of: "Releases/", with: "Releases/../"),
            url.replacingOccurrences(of: ".shortcut", with: ".unsigned.shortcut"),
            url.replacingOccurrences(of: "Notebook%20Notes%20Sync", with: "Notebook%2520Notes%2520Sync"),
            url + "?download=1", url + "#fragment"
        ]
        for value in unsafe {
            XCTAssertFalse(NotebookShortcutCatalog.isOwnedDownload(URL(string: value)!, shortcut: .sync), value)
        }
    }

    func testRejectsIncompatibleBuildSchemaAndBridgeContract() throws {
        let mutations: [(inout NotebookShortcutCatalog) -> Void] = [
            { $0.schemaVersion = 2 },
            { $0.bridgeContractVersion = 3 },
            { $0.minimumAppBuild = 2026120702 },
            { $0.maximumAppBuild = 2026120301 },
            { $0.minimumAppBuild = 0 }
        ]
        for mutate in mutations {
            XCTAssertThrowsError(try NotebookShortcutCatalog.decode(encoded(mutate), appBuild: appBuild))
        }
    }

    func testOlderNativeV3CatalogCannotOverrideDirectHandoffBuild() throws {
        XCTAssertThrowsError(try NotebookShortcutCatalog.decode(encoded {
            $0.minimumAppBuild = 2026120606
        }, appBuild: appBuild))
    }

    func testRejectsIncompleteOrMismatchedEntries() throws {
        let mutations: [(inout NotebookShortcutCatalog) -> Void] = [
            { $0.entries.removeLast() },
            { $0.entries[1] = $0.entries[0] },
            { $0.entries[0].name = "An unrelated shortcut" },
            { $0.entries[0].sha256 = "not-a-sha256" },
            { $0.entries[0].iCloudURL = URL(string: "https://example.com/install") },
            { $0.entries[0].version = "" }
        ]
        for mutate in mutations {
            XCTAssertThrowsError(try NotebookShortcutCatalog.decode(encoded(mutate), appBuild: appBuild))
        }
    }

    func testRejectsOversizedManifestBeforeDecoding() {
        XCTAssertThrowsError(try NotebookShortcutCatalog.decode(
            Data(repeating: 32, count: NotebookShortcutCatalog.maximumBytes + 1), appBuild: appBuild))
    }

    @MainActor func testLastValidCatalogSurvivesRejectedUpdatesAndRelaunch() throws {
        let suite = "NotebookShortcutDistributionTests." + UUID().uuidString
        let defaults = UserDefaults(suiteName: suite)!
        defer { defaults.removePersistentDomain(forName: suite) }
        let service = NotebookShortcutDistribution(defaults: defaults, appBuild: appBuild)
        let data = try encoded { $0.entries[0].version = "compatible-updated-shortcut" }
        XCTAssertTrue(service.accept(data))
        let accepted = service.catalog
        XCTAssertFalse(service.accept(Data("invalid json".utf8)))
        XCTAssertFalse(service.accept(try encoded { $0.minimumAppBuild = 2026120702 }))
        XCTAssertEqual(service.catalog, accepted)
        let restored = NotebookShortcutDistribution(defaults: defaults, appBuild: appBuild)
        XCTAssertEqual(restored.catalog, accepted)
        let incompatibleApp = NotebookShortcutDistribution(defaults: defaults, appBuild: 1)
        XCTAssertEqual(incompatibleApp.catalog, .bundled)
    }

    @MainActor func testUpgradeDoesNotUseThePreNotificationCatalogCache() throws {
        let suite = "NotebookShortcutUpgradeTests." + UUID().uuidString
        let defaults = UserDefaults(suiteName: suite)!
        defer { defaults.removePersistentDomain(forName: suite) }
        let previous = try encoded { $0.entries[0].version = "1.5.2-webarchive-20261204" }
        defaults.set(previous, forKey: "NotebookShortcutDistribution.lastValid.v2")

        let service = NotebookShortcutDistribution(defaults: defaults, appBuild: 2026120701)

        XCTAssertEqual(service.catalog, .bundled)
    }

    @MainActor func testCompatibleRollbackDoesNotRequireNewAppBinary() throws {
        let suite = "NotebookShortcutRollbackTests." + UUID().uuidString
        let defaults = UserDefaults(suiteName: suite)!
        defer { defaults.removePersistentDomain(forName: suite) }
        let service = NotebookShortcutDistribution(defaults: defaults, appBuild: appBuild)
        XCTAssertTrue(service.accept(try encoded { $0.entries[0].version = "next-compatible-release" }))
        XCTAssertTrue(service.accept(try encoded()))
        XCTAssertEqual(service.catalog, .bundled)
    }
}
