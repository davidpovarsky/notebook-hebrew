import SwiftUI
import Observation

/// App composition installs this once with its real authenticated owner view.
/// A storage toggle or a user-supplied endpoint cannot create an installation.
@MainActor @Observable
public final class ManagedNotebookWorkspaceRoute {
    public static let shared = ManagedNotebookWorkspaceRoute()
    public private(set) var isInstalled = false
    public private(set) var isPresented = false
    @ObservationIgnored private var makeContent: (@MainActor () -> AnyView)?
    @ObservationIgnored private var invalidateContent: (@MainActor () -> Void)?
    @ObservationIgnored private var drainContent: (@MainActor () async -> Void)?
    @ObservationIgnored private var activePresentationID: UUID?
    @ObservationIgnored private var isDraining = false

    private init() {}

    public func install<Content: View>(
        @ViewBuilder content: @escaping @MainActor () -> Content,
        invalidate: @escaping @MainActor () -> Void,
        drain: @escaping @MainActor () async -> Void
    ) {
        guard !isInstalled else { return }
        makeContent = { AnyView(content()) }
        invalidateContent = invalidate
        drainContent = drain
        isInstalled = true
    }

    fileprivate func presentation() -> Presentation? {
        guard !isPresented, let makeContent else { return nil }
        let id = UUID()
        activePresentationID = id
        isPresented = true
        return Presentation(id: id, content: makeContent())
    }

    /// Both explicit dismissal and unexpected presenter removal reach the same
    /// synchronous revoke and awaited native drain. No new presentation can
    /// start before that owner is terminal, and an old completion cannot reset
    /// a newer presentation.
    fileprivate func presentationRemoved(_ id: UUID) {
        guard activePresentationID == id, !isDraining else { return }
        isDraining = true
        invalidateContent?()
        let drain = drainContent
        Task { @MainActor in
            await drain?()
            guard self.activePresentationID == id else { return }
            self.activePresentationID = nil
            self.isDraining = false
            self.isPresented = false
        }
    }

    fileprivate struct Presentation: Identifiable {
        let id: UUID
        let content: AnyView
    }
}

/// Used by existing app entry points. The authenticated owner controls normal
/// close decisions; swiping cannot silently discard a managed local draft.
@MainActor
struct ManagedNotebookWorkspaceOpenButton: View {
    @State private var route = ManagedNotebookWorkspaceRoute.shared
    @State private var presentation: ManagedNotebookWorkspaceRoute.Presentation?
    @State private var lastPresentationID: UUID?

    var body: some View {
        Group {
            if route.isInstalled {
                Button {
                    if let next = route.presentation() {
                        lastPresentationID = next.id
                        presentation = next
                    }
                } label: {
                    Label(String(localized: "Open managed workspace", bundle: .module), systemImage: "network")
                }
                .disabled(route.isPresented)
                .accessibilityIdentifier("managed.workspace.open")
            }
        }
        #if os(iOS)
        .fullScreenCover(item: $presentation, onDismiss: presentationDismissed) { item in
            presentedContent(item)
        }
        #else
        .sheet(item: $presentation, onDismiss: presentationDismissed) { item in
            presentedContent(item)
        }
        #endif
    }

    private func presentedContent(_ item: ManagedNotebookWorkspaceRoute.Presentation) -> some View {
        item.content
            .interactiveDismissDisabled()
            .onDisappear { route.presentationRemoved(item.id) }
    }

    private func presentationDismissed() {
        if let id = lastPresentationID { route.presentationRemoved(id) }
        lastPresentationID = nil
    }
}
