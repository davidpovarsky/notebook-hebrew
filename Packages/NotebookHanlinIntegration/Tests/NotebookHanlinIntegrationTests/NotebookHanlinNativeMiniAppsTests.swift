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
