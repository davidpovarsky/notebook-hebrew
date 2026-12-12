#if os(iOS) && canImport(AI_Hanlin)
import Foundation
import HanlinHostContracts
import Security
import SwiftData
import SwiftUI
import TorahInspectorCore
import UIKit
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration
@testable import NotebookKit
@testable import TorahInspectorUI

/// Requires the original Application host and its registered context/services.
/// Conversation IDs, association writes and history messages come from the
/// original producer. This fixture installs no second runtime or model container.
@MainActor
final class NotebookHanlinNativeSourceAssociationTests: XCTestCase {
    private enum FixtureError: Error {
        case timeout, unexpectedFactoryReturn, foreignConversation, changedStore
    }

    private static let credentialValue = "native-source-association-test-noncredential"
    private var application: HanlinApplicationContext!
    private var directory: URL!
    private var baselineConversationIDs = Set<UUID>()
    private var ownedConversationIDs = Set<UUID>()
    private var notes: [NativeNote] = []
    private var mounts: [SourceMount] = []
    private var provider: APIKeys?
    private var model: AllModels?
    private var credentialReference: String?
    private var previousKeyWindow: UIWindow?
    private struct PreferenceSnapshot {
        let key: String
        let value: Any?
    }
    private var preferences: [PreferenceSnapshot] = []

    @MainActor
    private final class Signal {
        private var fired = false
        private var waiters: [CheckedContinuation<Void, Never>] = []

        func wait() async {
            if fired { return }
            await withCheckedContinuation { waiters.append($0) }
        }

        func fire() {
            fired = true
            let pending = waiters
            waiters.removeAll()
            for waiter in pending { waiter.resume() }
        }
    }

    @MainActor
    private final class NativeNote {
        let workspace: Workspace
        let window: UIWindow
        let scene: UIWindowScene
        var closed = false

        init(workspace: Workspace, window: UIWindow, scene: UIWindowScene) {
            self.workspace = workspace
            self.window = window
            self.scene = scene
        }

        func close() async {
            guard !closed else { return }
            await workspace.linksFollowed()
            window.isHidden = true
            window.rootViewController = nil
            workspace.note?.close()
            await NoteDocument.allWritten()
            closed = true
        }
    }

    @MainActor
    private final class OperationResult<Value> {
        var value: Result<Value, any Error>?
        var entries = 0
    }

    /// The real renderer supplies its fileprivate-validated source while its
    /// original factory body is pending. No fabricated SourceScope or
    /// conversation installation is needed to test this pre-install operation.
    @MainActor
    private final class SourceMount {
        let host: NotebookHanlinRendererHost
        let kitLifetime: TorahInspectorAIContextLifetime
        let window: UIWindow
        let release: Signal
        var controller: UIHostingController<AnyView>?
        private var closed = false

        init(host: NotebookHanlinRendererHost,
             kitLifetime: TorahInspectorAIContextLifetime,
             window: UIWindow, release: Signal) {
            self.host = host
            self.kitLifetime = kitLifetime
            self.window = window
            self.release = release
        }

        func close() async throws {
            guard !closed else { return }
            // Revoke/cancel the same original preparation before releasing its
            // gate, then join it before removing native state or stored rows.
            kitLifetime.retire()
            release.fire()
            try await host.retireAndDrain()
            window.isHidden = true
            window.rootViewController = nil
            controller = nil
            closed = true
        }
    }

    private struct MessageWitness: Equatable {
        let persistentID: PersistentIdentifier
        let id: UUID
        let role: String?
        let text: String?
        let modelDisplayName: String?
        let timestamp: Date
        let recordID: UUID?
        let recordPersistentID: PersistentIdentifier?
    }

    private struct HistoryWitness: Equatable {
        let persistentID: PersistentIdentifier
        let id: UUID
        let title: String?
        let draft: String?
        let lastEdited: Date
        let messages: [MessageWitness]
        let canonicalData: Data?
        let childData: Data?
        let presentationData: Data?
    }

    override func setUp() async throws {
        try await until {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        application = try XCTUnwrap(HanlinApplicationContextRegistry.soleContext(),
            "Use the original Application host; do not create another runtime/container")
        _ = try XCTUnwrap(application.configuration.hostServices,
            "The real Application host-services factory is required")
        let scene = try foregroundScene()
        previousKeyWindow = scene.windows.first { $0.isKeyWindow }
        // Unstarted real Workspace.open/rename still write these three keys.
        // Preserve their exact values and absence, without resetting a domain.
        preferences = ["recents", "lastOpened", "favorites"].map {
            PreferenceSnapshot(key: $0, value: UserDefaults.standard.object(forKey: $0))
        }

        // Use the original existing context's preload and credential policy.
        // The producer's helper-level four-model container is not an Application.
        application.dataManager.preloadDataIfNeeded()
        let context = application.modelContainer.mainContext
        guard !context.hasChanges else {
            XCTFail("Refusing to flush unrelated pending original host edits")
            throw FixtureError.changedStore
        }

        let reference = try application.configuration.credentials.store.stage(
            Self.credentialValue, kind: .model, previousStoredValue: nil)
        credentialReference = reference
        let company = "NOTEBOOK_NATIVE_SOURCE_" + UUID().uuidString
        let provider = APIKeys(company: company, key: reference,
            requestURL: "https://example.invalid/v1/chat/completions",
            isHidden: false, from: .custom, autoProbeCapabilities: false)
        let model = AllModels(name: "notebook-native-source-fixture",
            displayName: "Native source fixture", position: Int.min, company: company,
            systemProvision: false)
        self.provider = provider
        self.model = model
        context.insert(provider)
        context.insert(model)
        try context.save()
        guard provider.resolvedKey == Self.credentialValue else {
            XCTFail("The original credential store did not resolve this fixture reference")
            throw FixtureError.changedStore
        }
        baselineConversationIDs = try conversationIDs()

        directory = FileManager.default.temporaryDirectory
            .appendingPathComponent("NotebookHanlinNativeSource-" + UUID().uuidString,
                                    isDirectory: true).standardizedFileURL
        try FileManager.default.createDirectory(at: directory,
                                                withIntermediateDirectories: true)
    }

    override func tearDown() async throws {
        var drained = true
        for mount in mounts.reversed() {
            do { try await mount.close() }
            catch {
                drained = false
                XCTFail("Original source preparation did not drain: \(error)")
            }
        }
        if drained {
            for note in notes.reversed() { await note.close() }
            do {
                try removeOwnedRowsAndCredential()
                if let directory, FileManager.default.fileExists(atPath: directory.path) {
                    try FileManager.default.removeItem(at: directory)
                }
            } catch {
                // Preserve remaining rows, their credential and native files
                // if original cleanup cannot finish; never reset the store.
                XCTFail("Could not finish owned fixture cleanup: \(error)")
            }
            // All original link tasks and NoteDocument writes are now joined.
            // Restore only the exact settings that these fixture operations use.
            for preference in preferences {
                if let value = preference.value {
                    UserDefaults.standard.set(value, forKey: preference.key)
                } else {
                    UserDefaults.standard.removeObject(forKey: preference.key)
                }
            }
            preferences.removeAll()
        }
        if previousKeyWindow?.windowScene?.activationState == .foregroundActive {
            previousKeyWindow?.makeKeyAndVisible()
        }
        mounts.removeAll()
        notes.removeAll()
    }

    private func removeOwnedRowsAndCredential() throws {
        guard let application else { return }
        if !ownedConversationIDs.isEmpty || model != nil || provider != nil {
            let context = application.modelContainer.mainContext
            // Setup may have refused unrelated pending edits. In particular,
            // teardown must not turn that refusal into an implicit host save.
            guard !context.hasChanges else {
                throw FixtureError.changedStore
            }
            for id in ownedConversationIDs {
                try application.deleteConversation(id)
            }
            ownedConversationIDs.removeAll()
            if let model, model.modelContext === context { context.delete(model) }
            if let provider, provider.modelContext === context { context.delete(provider) }
            try context.save()
        }
        removeOwnedCredential()
    }

    /// Delete only the unique reference returned by the original stage call.
    /// The existing Application credential service and all other items remain.
    private func removeOwnedCredential() {
        guard let reference = credentialReference, let application else { return }
        let credentials = application.configuration.credentials
        var query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: credentials.service,
            kSecAttrAccount as String: reference,
            kSecAttrSynchronizable as String: credentials.synchronizable,
            kSecUseDataProtectionKeychain as String: true,
        ]
        if let group = credentials.accessGroup { query[kSecAttrAccessGroup as String] = group }
        let status = SecItemDelete(query as CFDictionary)
        XCTAssertTrue(status == errSecSuccess || status == errSecItemNotFound,
                      "Could not remove the one fixture credential reference: \(status)")
        if status == errSecSuccess || status == errSecItemNotFound {
            credentialReference = nil
        }
    }

    private func foregroundScene() throws -> UIWindowScene {
        try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive })
    }

    private func until(_ condition: () -> Bool,
                       file: StaticString = #filePath, line: UInt = #line) async throws {
        let end = Date().addingTimeInterval(10)
        while !condition() {
            guard Date() < end else {
                XCTFail("Original native state did not become ready", file: file, line: line)
                throw FixtureError.timeout
            }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    private func createNote(named name: String = "Original.md",
                            text: String = "Original native note\nשלום e\u{301}\n") async throws -> NativeNote {
        let url = directory.appendingPathComponent(name)
        try text.write(to: url, atomically: true, encoding: .utf8)
        return try await openNote(url)
    }

    private func openNote(_ url: URL) async throws -> NativeNote {
        let scene = try foregroundScene()
        let workspace = Workspace()
        workspace.open(url)
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        let native = UIViewController()
        native.view = workspace.editor.view
        window.rootViewController = native
        let note = NativeNote(workspace: workspace, window: window, scene: scene)
        notes.append(note)
        window.makeKeyAndVisible()
        window.layoutIfNeeded()
        try await until {
            window.isKeyWindow && !window.isHidden && window.windowScene === scene &&
                scene.activationState == .foregroundActive &&
                workspace.note?.isLoaded == true && !workspace.editor.isWaitingForText
        }
        _ = try binding(for: note)
        return note
    }

    private func binding(for note: NativeNote) throws -> NotebookWorkspaceEditBinding {
        XCTAssertFalse(note.closed)
        note.window.makeKeyAndVisible()
        note.window.layoutIfNeeded()
        XCTAssertTrue(note.workspace.editor.textView.becomeFirstResponder())
        note.workspace.editor.textView.selectedRange = NSRange(location: 0, length: 0)
        let binding = try note.workspace.captureNativeSelection()
        try binding.validate()
        return binding
    }

    private func source(for note: NativeNote) throws -> NotebookHanlinNativeSource {
        try NotebookHanlinNativeSource.capture(binding(for: note))
    }

    private func withSource<Value>(
        for note: NativeNote,
        _ operation: @escaping @MainActor (NotebookHanlinSourceScope) throws -> Value
    ) async throws -> Value {
        let binding = try binding(for: note)
        let host = NotebookHanlinRendererHost()
        let release = Signal()
        let result = OperationResult<Value>()
        let sceneID = UUID()
        try await host.install { scope in
            result.entries += 1
            guard result.entries == 1 else { throw FixtureError.unexpectedFactoryReturn }
            XCTAssertTrue(scope.binding === binding)
            XCTAssertEqual(scope.executionSceneID, sceneID)
            try scope.validate()
            result.value = Result { try operation(scope) }
            await release.wait()
            try Task.checkCancellation()
            throw FixtureError.unexpectedFactoryReturn
        }
        let capability = try XCTUnwrap(host.capability(for: binding))
        let kitLifetime = TorahInspectorAIContextLifetime(
            sourceIsCurrent: { (try? binding.validate()) != nil },
            onRetired: capability.onContextRetired)
        // The same original Kit fixture as the displayed-lifetime tests. This
        // focus is not a Notebook document identity or an execution permit.
        let inspector = TorahInspectorAIContext(focus: .init(
            selection: .init(providerID: "fixture", canonicalRef: "Genesis 1:1"),
            displayRef: "Genesis 1:1"),
            repository: TorahInspectorRepository(textFetcher: { _, _ in throw TorahError.noText }),
            lifetime: kitLifetime)
        let window = UIWindow(windowScene: note.scene)
        window.frame = note.scene.coordinateSpace.bounds
        let mount = SourceMount(host: host, kitLifetime: kitLifetime, window: window,
                                release: release)
        mounts.append(mount)
        let controller = UIHostingController(rootView: AnyView(
            capability.content(context: inspector).notebookHanlinExecutionScene(sceneID)))
        mount.controller = controller
        window.rootViewController = controller
        controller.loadViewIfNeeded()
        window.makeKeyAndVisible()
        window.layoutIfNeeded()
        do {
            try await until { result.value != nil }
            XCTAssertTrue(controller.view.window === window)
            XCTAssertTrue(window.windowScene === note.scene)
            XCTAssertEqual(result.entries, 1)
            let value = try XCTUnwrap(result.value)
            try await mount.close()
            return try value.get()
        } catch {
            try await mount.close()
            throw error
        }
    }

    private func conversationIDs() throws -> Set<UUID> {
        Set(try application.conversations().map(\.id))
    }

    private func own(_ id: UUID) throws -> UUID {
        // Negative tests must observe the original operation's error. In
        // particular, never manufacture a later decode error for a row whose
        // ownership was established before its deliberately corrupt bytes.
        if ownedConversationIDs.contains(id) { return id }
        guard !baselineConversationIDs.contains(id) else {
            XCTFail("An isolated new native source selected a pre-existing host conversation")
            throw FixtureError.foreignConversation
        }
        let record = try application.record(id)
        let stored = try NotebookHanlinNativeSource.decode(association(id))
        let ownedRoot = try XCTUnwrap(directory).standardizedFileURL.path + "/"
        guard record.modelContext === application.modelContainer.mainContext,
              record.selectedModelID == model?.id,
              stored.lastKnownFileURL.standardizedFileURL.path.hasPrefix(ownedRoot) else {
            XCTFail("Returned row is not bound to this fixture's original model and native directory")
            throw FixtureError.foreignConversation
        }
        ownedConversationIDs.insert(id)
        return id
    }

    private func resolve(_ note: NativeNote) async throws -> UUID {
        let application = try XCTUnwrap(application)
        let id = try await withSource(for: note) { scope in
            try NotebookHanlinConversationAssociation.resolve(in: application, source: scope)
        }
        return try own(id)
    }

    private func association(_ id: UUID) throws -> Data {
        let value = try application.conversationSourceAssociation(id)
        return try XCTUnwrap(value)
    }

    /// Seed nonempty history through the original public producer mutation.
    /// It creates its own information message and message ID in the same store.
    private func addHistory(_ id: UUID, label: String) throws -> HistoryWitness {
        _ = try application.renameConversation(id, title: label, announceChange: true)
        let history = try history(id)
        XCTAssertFalse(history.messages.isEmpty)
        XCTAssertTrue(history.messages.contains { $0.text?.contains(label) == true })
        return history
    }

    private func history(_ id: UUID) throws -> HistoryWitness {
        let record = try application.record(id)
        let messages = (record.messages ?? []).sorted { $0.id.uuidString < $1.id.uuidString }
        XCTAssertTrue(record.modelContext === application.modelContainer.mainContext)
        return HistoryWitness(persistentID: record.persistentModelID, id: try XCTUnwrap(record.id),
            title: record.name, draft: record.input, lastEdited: record.lastEdited,
            messages: messages.map {
                MessageWitness(persistentID: $0.persistentModelID, id: $0.id, role: $0.role,
                    text: $0.text, modelDisplayName: $0.modelDisplayName,
                    timestamp: $0.timestamp, recordID: $0.record?.id,
                    recordPersistentID: $0.record?.persistentModelID)
            },
            canonicalData: record.agentSDKRecordData, childData: record.agentChildSDKRecordsData,
            presentationData: record.presentationAssignmentData)
    }

    private func rename(_ note: NativeNote, to name: String) async throws -> URL {
        let document = try XCTUnwrap(note.workspace.note)
        let old = document.url
        let renamed = await note.workspace.rename(old, to: name).value
        await note.workspace.linksFollowed()
        let moved = try XCTUnwrap(renamed)
        try await until {
            note.workspace.currentURL?.standardizedFileURL == moved.standardizedFileURL &&
                note.workspace.note?.url.standardizedFileURL == moved.standardizedFileURL &&
                note.workspace.note?.isLoaded == true && !note.workspace.editor.isWaitingForText
        }
        _ = try binding(for: note)
        return moved
    }

    func testReopeningOriginalNoteReusesProducerConversation() async throws {
        let first = try await createNote()
        let document = try XCTUnwrap(first.workspace.note)
        let url = document.url
        let original = try source(for: first)
        let oldBinding = try binding(for: first)
        let originalBytes = try Data(contentsOf: url)
        let id = try await resolve(first)
        let expectedHistory = try addHistory(id, label: "Original reopen history")
        let expectedIDs = try conversationIDs()
        await first.close()
        XCTAssertThrowsError(try oldBinding.validate())

        let reopened = try await openNote(url)
        XCTAssertFalse(reopened.workspace.note === document)
        let reopenedBinding = try binding(for: reopened)
        XCTAssertFalse(reopenedBinding === oldBinding)
        let current = try NotebookHanlinNativeSource.capture(reopenedBinding)
        XCTAssertTrue(original.identifiesSameDocument(as: current))
        XCTAssertEqual(try Data(contentsOf: url), originalBytes)
        let reopenedID = try await resolve(reopened)
        XCTAssertEqual(reopenedID, id)
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try history(id), expectedHistory)
        let stored = try NotebookHanlinNativeSource.decode(association(id))
        XCTAssertTrue(stored.identifiesSameDocument(as: original))
        XCTAssertNotNil(try stored.match(binding(for: reopened)))
    }

    func testRenameAndOldPathReplacementDoNotTransferOriginalHistory() async throws {
        let original = try await createNote()
        let oldURL = try XCTUnwrap(original.workspace.note).url
        let oldSource = try source(for: original)
        let id = try await resolve(original)
        let expectedHistory = try addHistory(id, label: "History belongs to moved original")
        let oldData = try association(id)
        let expectedIDs = try conversationIDs()
        let movedURL = try await rename(original, to: "Moved")

        let replacement = try await createNote(named: oldURL.lastPathComponent,
                                               text: "Different file at the old path\n")
        XCTAssertFalse(oldSource.identifiesSameDocument(as: try source(for: replacement)))
        do {
            _ = try await resolve(replacement)
            XCTFail("An unrenewed old-path replacement inherited a source association")
        } catch NotebookHanlinProductionError.invalidSourceAssociation { }
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try association(id), oldData)
        XCTAssertEqual(try history(id), expectedHistory)

        let renewedID = try await resolve(original)
        XCTAssertEqual(renewedID, id)
        let renewed = try NotebookHanlinNativeSource.decode(association(id))
        XCTAssertTrue(renewed.lastKnownLocationMatches(movedURL))
        XCTAssertTrue(renewed.identifiesSameDocument(as: oldSource))
        XCTAssertEqual(try history(id), expectedHistory)

        // Once the original was genuinely renewed to B, A may be a new note.
        let replacementID = try await resolve(replacement)
        XCTAssertNotEqual(replacementID, id)
        XCTAssertEqual(try conversationIDs(), expectedIDs.union([replacementID]))
        let replacementRecord = try application.record(replacementID)
        XCTAssertTrue(replacementRecord.messages?.isEmpty != false)
        XCTAssertEqual(try history(id), expectedHistory)
    }

    func testOriginalCoordinatedSavePreservesNativeAssociation() async throws {
        let note = try await createNote()
        let document = try XCTUnwrap(note.workspace.note)
        let original = try source(for: note)
        let id = try await resolve(note)
        let expectedHistory = try addHistory(id, label: "Original save history")
        let expectedIDs = try conversationIDs()
        note.window.makeKeyAndVisible()
        note.workspace.editor.textView.selectedRange = NSRange(location: 0, length: 8)
        let writer = try note.workspace.captureNativeSelection()
        XCTAssertEqual(writer.selection.selectedText, "Original")
        try writer.replaceSelection(with: "Saved")
        let expectedText = note.workspace.editor.text
        document.saveNow()
        await document.saved()
        try await until {
            !document.hasUnsavedChanges && document.savedText == expectedText
        }
        XCTAssertEqual(try Data(contentsOf: document.url), Data(expectedText.utf8))
        XCTAssertThrowsError(try writer.validate())
        XCTAssertThrowsError(try writer.replaceSelection(with: "obsolete write"))
        XCTAssertTrue(original.identifiesSameDocument(as: try source(for: note)))
        let resolvedID = try await resolve(note)
        XCTAssertEqual(resolvedID, id)
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try history(id), expectedHistory)
    }

    func testOriginalAtomicFallbackDoesNotRebindReplacementAtStoredPath() async throws {
        let original = try await createNote()
        let oldURL = try XCTUnwrap(original.workspace.note).url
        let oldSource = try source(for: original)
        let id = try await resolve(original)
        let expectedHistory = try addHistory(id, label: "Retained original fallback history")
        let oldData = try association(id)
        let expectedIDs = try conversationIDs()
        await original.close()
        let retainedURL = directory.appendingPathComponent("Retained.md")
        try FileManager.default.moveItem(at: oldURL, to: retainedURL)
        XCTAssertFalse(FileManager.default.fileExists(atPath: oldURL.path))

        // Actual unchanged fallback: fileExists is false. This does not claim
        // that an existing-file replaceItemAt failure was forced.
        let replacementBytes = Data("Replacement through original atomic fallback\n".utf8)
        try FileOperations.replace(oldURL, with: replacementBytes)
        XCTAssertEqual(try Data(contentsOf: oldURL), replacementBytes)
        let replacement = try await openNote(oldURL)
        XCTAssertFalse(oldSource.identifiesSameDocument(as: try source(for: replacement)))
        do {
            _ = try await resolve(replacement)
            XCTFail("The fallback replacement adopted the original document history")
        } catch NotebookHanlinProductionError.invalidSourceAssociation { }
        XCTAssertEqual(try association(id), oldData)
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try history(id), expectedHistory)

        let retained = try await openNote(retainedURL)
        XCTAssertTrue(oldSource.identifiesSameDocument(as: try source(for: retained)))
        let retainedID = try await resolve(retained)
        XCTAssertEqual(retainedID, id)
        XCTAssertEqual(try history(id), expectedHistory)
    }

    func testDuplicateOriginalAssociationsRefuseWithoutChangingHistory() async throws {
        let note = try await createNote()
        let firstID = try await resolve(note)
        let bytes = try association(firstID)
        let secondID = try own(application.createConversation(title: "Duplicate association",
            modelID: try XCTUnwrap(model).id, sourceAssociation: bytes))
        XCTAssertNotEqual(firstID, secondID)
        let firstHistory = try addHistory(firstID, label: "First original duplicate history")
        let secondHistory = try addHistory(secondID, label: "Second original duplicate history")
        let expectedIDs = try conversationIDs()

        do {
            _ = try await resolve(note)
            XCTFail("Duplicate associations were silently selected or merged")
        } catch NotebookHanlinProductionError.ambiguousSourceAssociation { }
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try association(firstID), bytes)
        XCTAssertEqual(try association(secondID), bytes)
        XCTAssertEqual(try history(firstID), firstHistory)
        XCTAssertEqual(try history(secondID), secondHistory)
    }

    func testCorruptOriginalAssociationFailsClosedAndPreservesRows() async throws {
        let note = try await createNote()
        let id = try await resolve(note)
        let expectedHistory = try addHistory(id, label: "Original corrupt-association history")
        let expectedIDs = try conversationIDs()
        let previous = try association(id)
        let corrupt = Data([0xff, 0x00, 0xfe])
        try application.replaceConversationSourceAssociation(id, with: corrupt, expected: previous)

        do {
            _ = try await resolve(note)
            XCTFail("Malformed source data was silently repaired or replaced")
        } catch is DecodingError { }
        XCTAssertEqual(try association(id), corrupt)
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try history(id), expectedHistory)
    }

    func testStaleBookmarkRenewalCASPreservesNewerOriginalAssociation() async throws {
        let note = try await createNote()
        let id = try await resolve(note)
        let expectedHistory = try addHistory(id, label: "Original renewal history")
        let oldData = try association(id)
        let original = try NotebookHanlinNativeSource.decode(oldData)
        let expectedIDs = try conversationIDs()
        _ = try await rename(note, to: "Pending-B")
        let matchedB = try XCTUnwrap(original.match(binding(for: note)))
        let pendingB = try XCTUnwrap(matchedB.renewal).encoded()

        let currentURL = try await rename(note, to: "Committed-C")
        let resolvedID = try await resolve(note)
        XCTAssertEqual(resolvedID, id)
        let committedC = try association(id)
        XCTAssertNotEqual(committedC, oldData)
        XCTAssertNotEqual(committedC, pendingB)
        XCTAssertTrue(try NotebookHanlinNativeSource.decode(committedC)
            .lastKnownLocationMatches(currentURL))
        do {
            try application.replaceConversationSourceAssociation(id, with: pendingB,
                                                                 expected: oldData)
            XCTFail("A stale renewal overwrote newer original association bytes")
        } catch HanlinHostError.storeConflict { }
        XCTAssertEqual(try association(id), committedC)
        XCTAssertEqual(try conversationIDs(), expectedIDs)
        XCTAssertEqual(try history(id), expectedHistory)
        let currentID = try await resolve(note)
        XCTAssertEqual(currentID, id)
        XCTAssertEqual(try history(id), expectedHistory)
    }
}
#endif
