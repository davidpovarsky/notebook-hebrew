#if os(iOS)
import SwiftUI
import UIKit

/// Read-only page shown by the native context menu, not the live workspace editor.
@MainActor
struct NoteContextPreview: View {
    let workspace: Workspace
    let url: URL
    @State private var preview: NotePreview?
    @State private var unavailable = false

    static var preferredSize: CGSize {
        UIDevice.current.userInterfaceIdiom == .pad ? CGSize(width: 360, height: 460) : CGSize(width: 300, height: 390)
    }

    private var title: String { url.deletingPathExtension().lastPathComponent }

    var body: some View {
        Group {
            if let preview, workspace.mayPreviewNote(url) {
                NoteContextEditorHost(preview: preview)
                    .allowsHitTesting(false)
            } else {
                VStack(alignment: .leading, spacing: 12) {
                    Text(title).font(.title2.bold()).lineLimit(2)
                    if unavailable || !workspace.mayPreviewNote(url) {
                        Label(String(localized: "Preview unavailable", bundle: .module), systemImage: "doc.text")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    } else {
                        WaitingIndicator(inCloud: false)
                    }
                    Spacer(minLength: 0)
                }
                .padding(24)
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
        .frame(width: Self.preferredSize.width, height: Self.preferredSize.height)
        .background(Color.theme(Theme.panel))
        .clipped()
        .contentShape(Rectangle())
        .accessibilityElement(children: .contain)
        .accessibilityLabel(Text(title))
        .accessibilityIdentifier(preview != nil && workspace.mayPreviewNote(url) ? "note.context.preview.ready" : "note.context.preview")
        .task(id: url) {
            preview = nil
            unavailable = false
            guard workspace.mayPreviewNote(url) else { unavailable = true; return }
            let reader = NotePreview(thumbnail: true, followAppLook: false)
            do {
                let openText = workspace.currentURL == url && workspace.note != nil && !workspace.editor.isWaitingForText ? workspace.editor.text : nil
                try await reader.showForContextMenu(url, allowsLocalImages: workspace.location(containing: url) != nil, openText: openText)
                guard !Task.isCancelled, workspace.mayPreviewNote(url) else { return }
                preview = reader
            } catch {
                if !Task.isCancelled { unavailable = true }
            }
        }
        .onDisappear { preview = nil }
    }

    static func controller(workspace: Workspace, url: URL, colorScheme: ColorScheme) -> UIViewController {
        let host = UIHostingController(rootView: Self(workspace: workspace, url: url).environment(\.colorScheme, colorScheme))
        host.overrideUserInterfaceStyle = colorScheme == .dark ? .dark : .light
        host.preferredContentSize = preferredSize
        host.safeAreaRegions = []
        return host
    }
}

private struct NoteContextEditorHost: UIViewRepresentable {
    let preview: NotePreview

    func makeUIView(context: Context) -> NoteContextEditorContainer {
        NoteContextEditorContainer(preview: preview)
    }

    func updateUIView(_ uiView: NoteContextEditorContainer, context: Context) {}

    func sizeThatFits(_ proposal: ProposedViewSize, uiView: NoteContextEditorContainer, context: Context) -> CGSize? {
        NoteContextPreview.preferredSize
    }
}

/// A text view with scrolling disabled advertises its full content size to SwiftUI.
/// The system's preview must instead lay out the editor in the actual card bounds;
/// otherwise a wide note can be centered at its intrinsic width and clipped on both sides.
@MainActor
private final class NoteContextEditorContainer: UIView {
    private let textView: MarkdownTextView

    init(preview: NotePreview) {
        textView = preview.editor.textView
        super.init(frame: .zero)
        clipsToBounds = true
        isUserInteractionEnabled = false
        textView.clipsToBounds = true
        textView.textContainer.widthTracksTextView = false
        addSubview(textView)
    }

    required init?(coder: NSCoder) { fatalError() }

    override func layoutSubviews() {
        super.layoutSubviews()
        guard bounds.width > 0, bounds.height > 0 else { return }
        if textView.frame != bounds { textView.frame = bounds }
        textView.updateInsets()
        let width = max(1, bounds.width - textView.textContainerInset.left - textView.textContainerInset.right)
        let size = CGSize(width: width, height: CGFloat.greatestFiniteMagnitude)
        if textView.textContainer.size != size { textView.textContainer.size = size }
        if textView.contentOffset != .zero { textView.setContentOffset(.zero, animated: false) }
    }
}

extension Workspace {
    func mayPreviewNote(_ url: URL) -> Bool {
        guard url.isFileURL, NoteSyntax.isNote(pathExtension: url.pathExtension),
              !isThrownAway(url), !index.isHidden(url) else { return false }
        if let location = location(containing: url) { return !isUnreadable(location) }
        return isKept(url)
    }
}

extension View {
    /// Preserve original row actions, drag, swipe and ordinary navigation.
    @ViewBuilder
    func fileContextMenu(_ workspace: Workspace, url: URL?, isFolder: Bool = false, allowsDragAndDrop: Bool = false,
                         open: (() -> Void)? = nil, @MenuContent _ entries: @escaping () -> [MenuEntry]) -> some View {
        if let url, !isFolder, NoteSyntax.isNote(pathExtension: url.pathExtension) {
            modifier(NoteRowContextMenu(workspace: workspace, url: url,
                                        dragURL: allowsDragAndDrop && !workspace.isLinkedFolder(url) ? url : nil,
                                        open: open ?? { workspace.open(url) }, entries: entries))
        } else if let url, allowsDragAndDrop {
            fileDragAndDrop(url, isFolder: isFolder, workspace: workspace)
                .appContextMenu { entries() }
        } else {
            appContextMenu { entries() }
        }
    }
}

/// The native preview is a separate controller. UIKit commits its card after dismissing
/// the menu; a tap gesture in the preview's SwiftUI content does not receive that action.
private struct NoteRowContextMenu: ViewModifier {
    let workspace: Workspace
    let url: URL
    let dragURL: URL?
    let open: () -> Void
    let entries: () -> [MenuEntry]
    @Environment(\.colorScheme) private var colorScheme

    func body(content: Content) -> some View {
        content.background {
            ListRowContextMenu(makePreview: {
                NoteContextPreview.controller(workspace: workspace, url: url, colorScheme: colorScheme)
            }, onPreviewCommit: openIfAvailable, dragURL: dragURL) {
                MenuEntry(String(localized: "Open", bundle: .module), "arrow.up.forward.app", enabled: workspace.mayPreviewNote(url)) { openIfAvailable() }
                MenuEntry.divider
                entries()
            }
        }
    }

    private func openIfAvailable() {
        guard workspace.mayPreviewNote(url) else { return }
        open()
    }
}
#endif
