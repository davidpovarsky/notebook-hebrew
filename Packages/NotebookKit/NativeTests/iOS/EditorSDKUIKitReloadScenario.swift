#if DEBUG && os(iOS)
import SwiftUI
import UIKit
@testable import NotebookKit

/// App-side state for the three original reload obligations. The two native
/// fixture controls only observe state or perform the original reload/checkpoint
/// APIs. The original embedded-content Button has no command or callback proxy.
@MainActor
final class EditorSDKUIKitReloadScenario: NSObject {
    enum Kind: String {
        case sessionReload, directLoad, synchronousReload

        var source: String {
            switch self {
            case .sessionReload: "# Retained\nשלום English"
            case .directLoad: "# Same native bytes\nשלום e\u{301}"
            case .synchronousReload: "Original activation שלום"
            }
        }
    }

    private static var active: EditorSDKUIKitReloadScenario?
    private let kind: Kind
    private let runID: String
    private let store: ReloadStore
    private let lifetime = ReloadLifetime()
    private let status = UILabel()
    private var window: UIWindow?
    private var session: NotebookEditorSession?
    private var originalController: EditorController?
    private var baseline: NotebookEditorDocument?
    private var initialLoadCount = 0
    private var commandSequence = 0
    private var observationSequence = 0
    private var phase = "starting"
    private var failure: String?
    private var editedEvents = 0
    private var activationEvents = 0
    private var callbackError: String?
    private var checkpointOutcome = "notAttempted"
    private var loadCompletion: EditorSDKUIKitReloadObservation.LoadCompletion?

    private init(kind: Kind, runID: String) {
        self.kind = kind
        self.runID = runID
        store = ReloadStore(source: kind.source)
        super.init()
    }

    static func startIfRequested() async {
        guard active == nil,
              let rawKind = UserDefaults.standard.string(forKey: "NotebookSDKReloadScenario"),
              let kind = Kind(rawValue: rawKind),
              let runID = UserDefaults.standard.string(forKey: "NotebookSDKReloadRun"),
              UUID(uuidString: runID)?.uuidString == runID else { return }
        let scenario = EditorSDKUIKitReloadScenario(kind: kind, runID: runID)
        active = scenario
        do { try await scenario.mount() }
        catch {
            scenario.failure = String(describing: error)
            scenario.phase = "failed"
            scenario.publish()
        }
    }

    private func until(_ condition: () -> Bool) async throws {
        let deadline = Date().addingTimeInterval(5)
        repeat {
            window?.layoutIfNeeded()
            if condition() { return }
            try await Task.sleep(for: .milliseconds(10))
        } while Date() < deadline
        throw ReloadFailure.timeout
    }

    private func mount() async throws {
        try await until {
            UIApplication.shared.applicationState == .active &&
                UIApplication.shared.connectedScenes.contains {
                    ($0 as? UIWindowScene)?.activationState == .foregroundActive
                }
        }
        guard let scene = UIApplication.shared.connectedScenes.compactMap({ $0 as? UIWindowScene })
            .first(where: { $0.activationState == .foregroundActive }) else {
            throw ReloadFailure.noForegroundScene
        }
        let editor = NotebookEditorSession(storage: store)
        try await editor.open(documentID: store.document.documentID)
        guard let document = editor.document else { throw ReloadFailure.missingDocument }
        session = editor
        originalController = editor.controller
        baseline = document
        initialLoadCount = editor.controller.loadCount
        editor.onEvent = { [weak self, weak editor] event in
            guard let self else { return }
            if case .edited = event { self.editedEvents += 1 }
            if case .embeddedContentRequested = event {
                self.activationEvents += 1
                if self.kind == .synchronousReload {
                    do { try editor?.cancelEditing() }
                    catch { self.callbackError = String(describing: error) }
                }
            }
        }
        let reference = NotebookEditorEmbeddedContentReference(
            documentID: document.documentID, projectionID: document.projectionID,
            instanceID: "original-reload-instance", title: "Original reload content",
            fallbackSummary: "Explicit original host boundary")
        let window = UIWindow(windowScene: scene)
        window.frame = scene.coordinateSpace.bounds
        window.accessibilityIdentifier = "notebook-sdk-reload-window-\(runID)"
        self.window = window

        let root = UIViewController()
        root.view.backgroundColor = .systemBackground
        let content = UIHostingController(rootView: ReloadContentRoot(
            session: editor, reference: reference, lifetime: lifetime))
        root.addChild(content)
        let observe = UIButton(type: .system)
        observe.setTitle("Observe native fixture", for: .normal)
        observe.accessibilityIdentifier = "notebook-sdk-reload-observe-\(runID)"
        observe.addTarget(self, action: #selector(observeRequested), for: .touchUpInside)
        let advance = UIButton(type: .system)
        advance.setTitle("Perform original fixture step", for: .normal)
        advance.accessibilityIdentifier = "notebook-sdk-reload-advance-\(runID)"
        advance.addTarget(self, action: #selector(advanceRequested), for: .touchUpInside)
        status.numberOfLines = 1
        status.font = .monospacedSystemFont(ofSize: 10, weight: .regular)
        status.accessibilityIdentifier = "notebook-sdk-reload-status-\(runID)"
        let controls = UIStackView(arrangedSubviews: [observe, advance])
        controls.axis = .horizontal
        controls.distribution = .fillEqually
        let stack = UIStackView(arrangedSubviews: [status, controls, content.view])
        stack.axis = .vertical
        stack.translatesAutoresizingMaskIntoConstraints = false
        root.view.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: root.view.safeAreaLayoutGuide.leadingAnchor),
            stack.trailingAnchor.constraint(equalTo: root.view.safeAreaLayoutGuide.trailingAnchor),
            stack.topAnchor.constraint(equalTo: root.view.safeAreaLayoutGuide.topAnchor),
            stack.bottomAnchor.constraint(equalTo: root.view.safeAreaLayoutGuide.bottomAnchor),
            status.heightAnchor.constraint(equalToConstant: 20),
            controls.heightAnchor.constraint(equalToConstant: 44)
        ])
        content.didMove(toParent: root)
        window.rootViewController = root
        window.makeKeyAndVisible()
        try await until { self.ownsForegroundWindow() }
        phase = "ready"
        publish()
    }

    private func ownsForegroundWindow() -> Bool {
        guard let window, let session else { return false }
        return UIApplication.shared.applicationState == .active &&
            window.windowScene?.activationState == .foregroundActive &&
            window.isKeyWindow && !window.isHidden &&
            session.controller.textView.window === window &&
            session.controller.view.isDescendant(of: window) &&
            session.controller === originalController
    }

    @objc private func observeRequested() {
        // Only a real Observe-button event advances this request sequence.
        // Automatic state publications cannot satisfy a later fresh observation.
        observationSequence += 1
        publish()
    }

    @objc private func advanceRequested() {
        Task { await advance() }
    }

    private func advance() async {
        guard failure == nil, ownsForegroundWindow(), let session, let baseline else {
            failure = "The original native fixture lost its owned window"
            phase = "failed"
            publish()
            return
        }
        do {
            if commandSequence == 0 && phase == "ready" {
                commandSequence = 1
                phase = "advancing"
                publish()
                switch kind {
                case .sessionReload:
                    try await session.open(documentID: baseline.documentID)
                case .directLoad:
                    session.controller.load(text: baseline.source, folder: baseline.assetBaseURL,
                        title: baseline.title, meta: "", syntax: baseline.syntax)
                case .synchronousReload:
                    // This is the original second-stage reset, never an activation.
                    session.onEvent = nil
                }
                loadCompletion = .init(documentUnchanged: session.document == baseline,
                    sourceUTF8Base64: Data(session.source.utf8).base64EncodedString(),
                    loadCount: session.controller.loadCount,
                    embeddedContentLoadCount: session.embeddedContentLoadCount)
                phase = "advanced"
            } else if kind == .sessionReload && commandSequence == 1 && phase == "advanced" {
                commandSequence = 2
                do {
                    _ = try session.prepareDraftCheckpoint()
                    checkpointOutcome = "returned"
                } catch {
                    checkpointOutcome = "threw"
                }
                phase = "checkpointChecked"
            } else {
                throw ReloadFailure.unexpectedCommand
            }
        } catch {
            failure = String(describing: error)
            phase = "failed"
        }
        publish()
    }

    private func publish() {
        guard let window, let session, let baseline else {
            status.text = "fixture setup failed: \(failure ?? phase)"
            return
        }
        let frame = window.frame
        let observation = EditorSDKUIKitReloadObservation(
            schema: 1, runID: runID, scenario: kind.rawValue,
            commandSequence: commandSequence, observationSequence: observationSequence,
            phase: phase, failure: failure,
            windowIdentifier: window.accessibilityIdentifier ?? "",
            windowFrame: [Double(frame.minX), Double(frame.minY), Double(frame.width), Double(frame.height)],
            applicationActive: UIApplication.shared.applicationState == .active,
            sceneForegroundActive: window.windowScene?.activationState == .foregroundActive,
            keyWindow: window.isKeyWindow, windowHidden: window.isHidden,
            editorAttachedToOwnedWindow: session.controller.textView.window === window,
            editorDescendsFromOwnedWindow: session.controller.view.isDescendant(of: window),
            originalControllerRetained: session.controller === originalController,
            statusAttachedToOwnedWindow: status.window === window,
            documentUnchanged: session.document == baseline,
            sourceUTF8Base64: Data(session.source.utf8).base64EncodedString(),
            initialLoadCount: initialLoadCount, loadCount: session.controller.loadCount,
            embeddedContentLoadCount: session.embeddedContentLoadCount,
            created: lifetime.created, dismantled: lifetime.dismantled,
            probeCount: lifetime.probes.count,
            firstProbeAttachedToOwnedWindow: lifetime.probes.first?.view?.window === window,
            firstProbeDetached: lifetime.probes.first?.view?.window == nil,
            lastProbeAttachedToOwnedWindow: lifetime.probes.last?.view?.window === window,
            attachedProbeCount: lifetime.probes.filter { $0.view?.window === window }.count,
            editedEvents: editedEvents, activationEvents: activationEvents,
            callbackError: callbackError, writes: store.writes,
            editingAuthorityRevoked: session.isEditingAuthorityRevoked,
            checkpointOutcome: checkpointOutcome, loadCompletion: loadCompletion)
        do {
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.sortedKeys]
            status.text = String(decoding: try encoder.encode(observation), as: UTF8.self)
        } catch {
            status.text = "fixture encoding failed: \(error)"
        }
    }
}

@MainActor
private final class ReloadWeakProbe {
    weak var view: UIView?
    init(_ view: UIView) { self.view = view }
}

@MainActor
private final class ReloadLifetime {
    var created = 0
    var dismantled = 0
    var probes: [ReloadWeakProbe] = []
}

@MainActor
private struct ReloadContentRoot: View {
    let session: NotebookEditorSession
    let reference: NotebookEditorEmbeddedContentReference
    let lifetime: ReloadLifetime

    var body: some View {
        VStack {
            NotebookEditorView(session: session, showsToolbar: false)
            NotebookEditorEmbeddedContentHost(session: session, reference: reference) { _ in
                ReloadContentProbe(lifetime: lifetime)
            }
            .accessibilityIdentifier("notebook-sdk-original-reload-content")
            .frame(height: 140)
        }
    }
}

@MainActor
private struct ReloadContentProbe: UIViewRepresentable {
    let lifetime: ReloadLifetime
    func makeCoordinator() -> ReloadLifetime { lifetime }
    func makeUIView(context: Context) -> UIView {
        let view = UIView()
        lifetime.probes.append(ReloadWeakProbe(view))
        lifetime.created += 1
        return view
    }
    func updateUIView(_ view: UIView, context: Context) {}
    static func dismantleUIView(_ view: UIView, coordinator: ReloadLifetime) {
        coordinator.dismantled += 1
    }
}

@MainActor
private final class ReloadStore: NotebookEditorStorage {
    let document: NotebookEditorDocument
    var writes = 0

    init(source: String) {
        document = .init(documentID: "same-logical-document", projectionID: "same-projection",
            revision: "original", title: "Original title", source: source,
            opaqueState: Data([0, 255, 7]))
    }
    func load(documentID: String) async throws -> NotebookEditorDocument {
        guard documentID.utf8.elementsEqual(document.documentID.utf8) else {
            throw NotebookEditorStorageError.notFound
        }
        return document
    }
    func create(request: NotebookEditorCreateRequest) async throws -> NotebookEditorDocument {
        writes += 1
        throw ReloadFailure.unexpectedWrite
    }
    func save(changes: NotebookEditorChanges, basedOn: NotebookEditorDocument) async throws -> NotebookEditorDocument {
        writes += 1
        throw ReloadFailure.unexpectedWrite
    }
}

private enum ReloadFailure: Error {
    case timeout, noForegroundScene, missingDocument, unexpectedCommand, unexpectedWrite
}
#endif
