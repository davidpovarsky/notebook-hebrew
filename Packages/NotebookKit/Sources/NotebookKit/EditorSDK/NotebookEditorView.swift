import SwiftUI

/// Embeds Notebook's own AppKit/UIKit editor host. Place it in the host's existing navigation,
/// window or split view. A session is one native editor; use separate sessions for simultaneous panes.
@MainActor
public struct NotebookEditorView: View {
    @Bindable private var session: NotebookEditorSession
    private let showsToolbar: Bool
    public init(session: NotebookEditorSession, showsToolbar: Bool = true) {
        self.session = session
        self.showsToolbar = showsToolbar
    }

    #if os(iOS)
    /// The space left and right of the note's text in an editor this wide, for a host that lines up its own words with it.
    public static func textMargin(forWidth width: CGFloat) -> CGFloat {
        MarkdownTextView.sideMargin(forWidth: width)
    }
    #endif

    public var body: some View {
        nativeEditor
            // The native representables retain their original controller for their lifetime.
            // Replacing an authority at the same SwiftUI position must replace that host too.
            .id(ObjectIdentifier(session))
            .allowsHitTesting(!session.hasPendingRecovery && !session.isClosedForRecovery
                              && !session.isEditingAuthorityRevoked && !session.isDraftCheckpointFrozen)
            .toolbar {
                if showsToolbar {
                    ToolbarItemGroup(placement: .automatic) {
                        ForEach(session.configuration.toolbarCommands.filter(session.configuration.supportedCommands.contains)) { command in
                            Button { session.perform(command) } label: {
                                Label(command.name, systemImage: command.symbol)
                            }
                            .disabled(session.controller.isReadOnly || !session.hasEditingContext)
                            .accessibilityLabel(command.name)
                        }
                    }
                }
            }
    }

    @ViewBuilder private var nativeEditor: some View {
        #if os(macOS)
        NoteEditorView(editor: session.controller)
        #else
        NoteEditorHost(editor: session.controller)
        #endif
    }
}

/// A host-resolved reference to an original interactive renderer/runtime. It grants no capability
/// and stores no widget state. The same instanceID must be used for inline and full-screen views.
public struct NotebookEditorEmbeddedContentReference: Sendable, Equatable, Hashable {
    public let documentID: String
    public let projectionID: String
    public let instanceID: String
    public let title: String
    public let fallbackSummary: String
    public init(documentID: String, projectionID: String, instanceID: String,
                title: String, fallbackSummary: String = "") {
        self.documentID = documentID
        self.projectionID = projectionID
        self.instanceID = instanceID
        self.title = title
        self.fallbackSummary = fallbackSummary
    }

    public static func == (lhs: Self, rhs: Self) -> Bool {
        NotebookEditorSession.exactText(lhs.documentID, rhs.documentID)
            && NotebookEditorSession.exactText(lhs.projectionID, rhs.projectionID)
            && NotebookEditorSession.exactText(lhs.instanceID, rhs.instanceID)
            && NotebookEditorSession.exactText(lhs.title, rhs.title)
            && NotebookEditorSession.exactText(lhs.fallbackSummary, rhs.fallbackSummary)
    }

    public func hash(into hasher: inout Hasher) {
        // String hashing folds canonical Unicode just like String equality. Hash
        // the same exact bytes as this reference's equality/activation boundary.
        for value in [documentID, projectionID, instanceID, title, fallbackSummary] {
            hasher.combine(value.utf8.count)
            for byte in value.utf8 { hasher.combine(byte) }
        }
    }
}

/// A snapshot-first mount for a host's original Hanlin/MiniApps view. The host resolves and checks
/// the reference and supplies the existing renderer. Scrolling does not construct the runtime;
/// explicit activation does. Retirement removes the supplied original view and lets its normal
/// teardown run; the owning workspace still supplies cancellation and drain. Activation belongs
/// to one session object and cannot transfer to a replacement authority with the same logical IDs.
/// This is a mounting hook, not an inline parser or a second MiniApps engine.
@MainActor
public struct NotebookEditorEmbeddedContentHost<Content: View>: View {
    private let session: NotebookEditorSession
    private let reference: NotebookEditorEmbeddedContentReference
    private let content: (NotebookEditorEmbeddedContentReference) -> Content
    private struct Activation {
        weak var owner: NotebookEditorSession?
        let reference: NotebookEditorEmbeddedContentReference
        let loadCount: Int
    }
    @State private var activation: Activation?

    public init(session: NotebookEditorSession, reference: NotebookEditorEmbeddedContentReference,
                @ViewBuilder content: @escaping (NotebookEditorEmbeddedContentReference) -> Content) {
        self.session = session
        self.reference = reference
        self.content = content
    }
    public var body: some View {
        Group {
            if matchesDocument, activation?.owner === session,
               activation?.reference == reference,
               activation?.loadCount == session.embeddedContentLoadCount {
                content(reference)
            } else {
                Button {
                    // The original host callback may retire or reload this authority synchronously.
                    let loadCount = session.embeddedContentLoadCount
                    guard matchesDocument, session.activateEmbeddedContent(reference),
                          matchesDocument, session.embeddedContentLoadCount == loadCount else { return }
                    activation = Activation(owner: session, reference: reference, loadCount: loadCount)
                } label: {
                    VStack(alignment: .leading, spacing: 4) {
                        Label(reference.title, systemImage: "play.rectangle")
                        if !reference.fallbackSummary.isEmpty {
                            Text(reference.fallbackSummary).font(.caption).foregroundStyle(.secondary)
                        }
                    }
                }
                .disabled(!matchesDocument)
                .accessibilityHint(String(localized: "Open", bundle: .module))
            }
        }
        .onChange(of: matchesDocument) { _, matches in
            // Removing the active branch invokes the supplied original view's teardown.
            // This local activation is not permission to remount after ownership changes.
            if !matches { activation = nil }
        }
        .onChange(of: ObjectIdentifier(session)) { _, _ in activation = nil }
        .onChange(of: session.embeddedContentLoadCount) { _, _ in activation = nil }
        .onChange(of: reference) { _, _ in activation = nil }
    }
    private var matchesDocument: Bool {
        guard !session.isEditingAuthorityRevoked, !session.hasPendingRecovery, !session.isDraftCheckpointFrozen,
              !session.isClosedForRecovery, let document = session.document else { return false }
        return NotebookEditorSession.exactText(document.documentID, reference.documentID)
            && NotebookEditorSession.exactText(document.projectionID, reference.projectionID)
    }
}
