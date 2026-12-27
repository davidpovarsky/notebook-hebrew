#if os(iOS) && canImport(AI_Hanlin)
import Foundation
import HanlinMiniAppCore
import HanlinMiniAppsUI
import SwiftData
import SwiftUI
import UIKit
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration

/// Requires the genuine Notebook Application and its sole configured context.
/// Does not install a model/provider, create a conversation, or launch MiniApps.
/// The original library's UI selection and mounted-instance lifecycle have
/// separate native host tests; constructing its view does not qualify them.
@MainActor
final class NotebookHanlinNativeMiniAppsTests: XCTestCase {
    private enum FixtureError: Error { case unresolvedOriginalWrite }

    private func originalApplication() throws -> HanlinApplicationContext {
        let original = try XCTUnwrap(HanlinApplicationContextRegistry.soleContext(),
            "Run in the real Notebook Application; never create a fixture runtime or store.")
        _ = try XCTUnwrap(original.configuration.hostServices,
            "The actual Application host-services factory is required.")
        guard !original.modelContainer.mainContext.hasChanges else {
            throw FixtureError.unresolvedOriginalWrite
        }
        return original
    }

    private func scopes(for original: HanlinApplicationContext,
                        currentBundle: @escaping @MainActor () -> String? = { Bundle.main.bundleIdentifier })
        throws -> NotebookHanlinServiceScopes {
        let policy = try NotebookHanlinApplicationPolicy(bundleIdentifier: Bundle.main.bundleIdentifier)
        let scopes = NotebookHanlinServiceScopes(policy: policy, currentBundleIdentifier: currentBundle)
        try scopes.bind(original)
        return scopes
    }

    func testOriginalNativeAcquisitionAndLibraryDoNotCreateAnAIConversation() async throws {
        let original = try originalApplication()
        let before = try original.conversations()
        var selections = 0
        _ = try NotebookHanlinApplication.shared.nativeMiniAppsServices()
        _ = try await NotebookHanlinApplication.shared.launchableMiniAppsLibrary()
        _ = try NotebookHanlinApplication.shared.nativeMiniAppsLibrary { _ in
            selections += 1
        }
        XCTAssertEqual(selections, 0, "The configured library waits for an actual user selection.")
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === original)
        XCTAssertEqual(try original.conversations(), before)
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }

    func testNotebookListsOnlyDeclaredAddOnsAndResolvesUnlistedIDs() async throws {
        let original = try originalApplication()
        let all = try await original.miniAppsServices().catalog()
        let services = try NotebookHanlinApplication.shared.nativeMiniAppsServices()
        let listed = try await services.catalog()
        XCTAssertEqual(listed, all.filter { $0.hosts?.contains("notebook") == true })
        let ids = listed.map(\.id.rawValue)
        XCTAssertTrue(ids.contains("nativeapp.sefaria"))
        XCTAssertTrue(ids.contains("nativeapp.textstudio"))
        XCTAssertFalse(ids.contains("hanlin.apple.alarms"))
        #if !targetEnvironment(macCatalyst) && canImport(AlarmKit)
        let alarms = try XCTUnwrap(all.first { $0.id.rawValue == "hanlin.apple.alarms" })
        let resolved = try await services.catalogItem(appID: alarms.id)
        XCTAssertEqual(resolved, alarms)
        #endif
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }

    func testAddOnsImportListsAndResolvesAnUndeclaredPackageOnlyInNotebook() async throws {
        _ = try originalApplication()
        let root = FileManager.default.temporaryDirectory.appending(path: UUID().uuidString, directoryHint: .isDirectory)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: root) }
        let archive = try undeclaredPackage(in: root)
        let original = try Data(contentsOf: archive)
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })

        // Once with the host the grid hands on, once with only the running app's bundle ID. The grid's own handoff isn't
        // covered: without it the bundle ID gives the same result.
        // Give each a fresh store so the second import cannot inherit the first one's hosts.
        for fromGrid in [true, false] {
            let platform = HanlinScriptingPlatform(
                rootOverride: root.appending(path: fromGrid ? "Grid" : "Management", directoryHint: .isDirectory),
                initialization: .init(registerExpoDefines: {}, makeExtensionStore: { throw CocoaError(.fileNoSuchFile) },
                                      enqueuePublication: { _ in }),
                registersForegroundContinuation: false)
            let importer = ScriptingPackageImportView(platform: platform, initialImportURL: archive,
                                                       host: fromGrid ? .notebook : nil)
            let previous = scene.keyWindow
            let window = UIWindow(windowScene: scene)
            window.rootViewController = UIHostingController(rootView: NavigationStack { importer })
            window.makeKeyAndVisible()
            defer {
                window.isHidden = true
                previous?.makeKey()
                platform.discardPreview()
            }
            let deadline = ContinuousClock.now.advanced(by: .seconds(30))
            while platform.preview == nil && ContinuousClock.now < deadline {
                if case .failed(let message) = platform.activity { return XCTFail(message) }
                try await Task.sleep(for: .milliseconds(50))
            }
            let attempt = try XCTUnwrap(platform.currentImportAttemptID)
            XCTAssertNil(try XCTUnwrap(platform.preview?.manifest).hosts)
            guard platform.canInstallPreview else { return XCTFail("\(platform.importDiagnostics)") }
            guard case .installed(let id) = await platform.installPreview(expectedAttemptID: attempt) else {
                return XCTFail("Package installation failed: \(platform.activity)")
            }
            XCTAssertEqual(try Data(contentsOf: archive), original)
            let package = try XCTUnwrap(platform.installedPackages.first { $0.record.installedPackageID == id })
            let artifact = try XCTUnwrap(platform.activeArtifactURL(for: package))
            let bytes = try Data(contentsOf: artifact.appending(path: "source/script.json"))
            let manifest = try XCTUnwrap(JSONSerialization.jsonObject(with: bytes) as? [String: Any])
            XCTAssertEqual(manifest["hosts"] as? [String], ["notebook"])

            // Discover from the installed snapshot without replacing the app's shared catalog.
            let services = HanlinMiniAppsServices(
                discovery: HanlinMiniAppHost.packageDiscovery(installedPackages: platform.installedPackages),
                launch: { _ in throw CancellationError() }, packageManagement: { throw CancellationError() })
            let catalog = try await services.catalog()
            let filter = NativeAppsCatalogFilter(host: .notebook, itemFilter: nil)
            let listed = catalog.filter { filter.includes($0) }
            XCTAssertEqual(listed.map(\.id), [package.appID])
            let item = try XCTUnwrap(listed.first)
            XCTAssertEqual(item.hosts, ["notebook"])
            XCTAssertFalse(NativeAppsCatalogFilter(host: .maayanot, itemFilter: nil).includes(item))
            XCTAssertFalse(NativeAppsCatalogFilter(host: .anytype, itemFilter: nil).includes(item))
            let resolved = try await services.catalogItem(appID: package.appID)
            XCTAssertEqual(resolved, item)
        }
    }

    private func undeclaredPackage(in root: URL) throws -> URL {
        let folder = root.appending(path: "Example", directoryHint: .isDirectory)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let files = [
            "script.json": #"{"name":"Notebook Import","version":"1.0.0","entry":"bundle.js","hanlinRuntime":"hanlin-expo"}"#,
            "package.json": #"{"name":"notebook-import","main":"bundle.js","hanlinRuntime":"hanlin-expo"}"#,
            "bundle.js": "console.log('Notebook import')"
        ]
        for (name, text) in files {
            try Data(text.utf8).write(to: folder.appending(path: name))
        }
        let archive = root.appending(path: "Example.hanlinExpo")
        var error: NSError?
        NSFileCoordinator(filePresenter: nil).coordinate(readingItemAt: folder, options: .forUploading, error: &error) { zip in
            do { try FileManager.default.copyItem(at: zip, to: archive) }
            catch { XCTFail(error.localizedDescription) }
        }
        if let error { throw error }
        return archive
    }

    func testTheAppsOfferedForSelectedTextOpenWithIt() async throws {
        let original = try originalApplication()
        _ = try await NotebookHanlinApplication.shared.launchableMiniAppsLibrary(text: "שלום")
        let offered = try await NotebookHanlinApplication.shared.nativeMiniAppsServices().catalog()
            .filter { HanlinMiniAppHost.shared.acceptsTextInput($0) }
        for item in offered {
            XCTAssertTrue(item.hosts?.contains("notebook") == true, item.id.rawValue)
        }
        let ids = Set(offered.map(\.id.rawValue))
        XCTAssertTrue(ids.isSuperset(of: ["nativeapp.sefaria", "nativeapp.textstudio", "nativeapp.wikipedia"]),
                      "\(ids)")
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }

    /// It was a full screen with the close button in the middle of Hanlin's own menus.
    func testTheAddOnsAreASheetWithOnlyCloseAndSearchOnTop() async throws {
        _ = try originalApplication()
        let view = try await NotebookHanlinApplication.shared.launchableMiniAppsLibrary()
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first)
        let previous = scene.keyWindow
        let window = UIWindow(windowScene: scene)
        let host = UIHostingController(rootView: Color.clear
            .notebookMiniAppsSheet(.constant(NotebookMiniAppsLibrary(view: view))))
        window.rootViewController = host
        window.makeKeyAndVisible()
        defer {
            window.isHidden = true
            previous?.makeKey()
        }
        func bar(in view: UIView) -> UINavigationBar? {
            view as? UINavigationBar ?? view.subviews.lazy.compactMap(bar).first
        }
        var item: UINavigationItem?
        for _ in 0..<100 {
            // The title comes with the catalog; the placeholder before it has none.
            if let sheet = host.presentedViewController, let top = bar(in: sheet.view)?.topItem,
               top.title?.isEmpty == false { item = top; break }
            try await Task.sleep(for: .milliseconds(100))
        }
        let sheet = try XCTUnwrap(host.presentedViewController)
        XCTAssertFalse([.fullScreen, .overFullScreen].contains(sheet.modalPresentationStyle))
        let top = try XCTUnwrap(item, "The catalog did not load")
        XCTAssertEqual(top.leadingItemGroups.flatMap(\.barButtonItems).count, 1, "Close, at the side")
        XCTAssertEqual(top.trailingItemGroups.flatMap(\.barButtonItems).count, 0)
        XCTAssertNotNil(top.searchController)
    }

    func testNativeAdmissionClosesWithoutAConversationRegistration() throws {
        let original = try originalApplication()
        let before = try original.conversations()
        let scopes = try scopes(for: original)
        try scopes.requireNativeApplication(original)
        scopes.closeAdmission()
        XCTAssertThrowsError(try scopes.requireNativeApplication(original)) { error in
            guard case .some(.retiredApplication) = error as? NotebookHanlinProductionError else {
                return XCTFail("Expected terminal Application refusal, received \(error)")
            }
        }
        // No artificial displayed Session or registration needs to be drained.
        try scopes.finishRetirement()
        XCTAssertThrowsError(try scopes.requireNativeApplication(original)) { error in
            guard case .some(.retiredApplication) = error as? NotebookHanlinProductionError else {
                return XCTFail("Retired scopes must remain closed, received \(error)")
            }
        }
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === original)
        XCTAssertEqual(try original.conversations(), before)
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }

    func testNativeAdmissionRevalidatesTheActualApplicationIdentity() throws {
        let original = try originalApplication()
        let before = try original.conversations()
        var currentBundle = Bundle.main.bundleIdentifier
        let scopes = try scopes(for: original, currentBundle: { currentBundle })
        defer {
            scopes.closeAdmission()
            XCTAssertNoThrow(try scopes.finishRetirement())
        }
        try scopes.requireNativeApplication(original)
        currentBundle = nil
        XCTAssertThrowsError(try scopes.requireNativeApplication(original)) { error in
            guard case .some(.applicationIdentityChanged) = error as? NotebookHanlinProductionError else {
                return XCTFail("Missing original identity must not authorize native acquisition, received \(error)")
            }
        }
        currentBundle = Bundle.main.bundleIdentifier
        try scopes.requireNativeApplication(original)
        XCTAssertEqual(try original.conversations(), before)
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }

    func testCancelledNativeAcquisitionLeavesTheOriginalStoreUntouched() async throws {
        let original = try originalApplication()
        let before = try original.conversations()
        let operation = Task<Void, Error> { @MainActor in
            withUnsafeCurrentTask { $0?.cancel() }
            _ = try NotebookHanlinApplication.shared.nativeMiniAppsServices()
        }
        switch await operation.result {
        case .success:
            XCTFail("The actual cancelled caller must not acquire configured services.")
        case .failure(let error):
            XCTAssertTrue(error is CancellationError, "Expected cancellation, received \(error)")
        }
        XCTAssertTrue(HanlinApplicationContextRegistry.soleContext() === original)
        XCTAssertEqual(try original.conversations(), before)
        XCTAssertFalse(original.modelContainer.mainContext.hasChanges)
    }
}
#endif
