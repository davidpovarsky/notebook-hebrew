#if canImport(SwiftUI)
import SwiftUI
#if os(macOS)
import AppKit
#else
import UIKit
#endif

/// The existing Notebook renderer, with no file or network authority. Native
/// Markdown is only a preview; edits still go through the bound block client.
@MainActor
struct ManagedNotebookRichPreview {
    let snapshot: ManagedNotebookDocumentClient.Snapshot
    var syntax: NoteSyntax = .markdown

    func makeCoordinator() -> ManagedNotebookRichPreviewOwner {
        ManagedNotebookRichPreviewOwner()
    }
}

#if os(macOS)
extension ManagedNotebookRichPreview: NSViewRepresentable {
    func makeNSView(context: Context) -> NSView {
        context.coordinator.show(snapshot, syntax: syntax)
        return context.coordinator.editor.view
    }

    func updateNSView(_ view: NSView, context: Context) {
        context.coordinator.show(snapshot, syntax: syntax)
    }

    static func dismantleNSView(_ view: NSView, coordinator: ManagedNotebookRichPreviewOwner) {
        coordinator.clear()
    }
}
#else
extension ManagedNotebookRichPreview: UIViewRepresentable {
    func makeUIView(context: Context) -> UIView {
        context.coordinator.show(snapshot, syntax: syntax)
        return context.coordinator.editor.view
    }

    func updateUIView(_ view: UIView, context: Context) {
        context.coordinator.show(snapshot, syntax: syntax)
    }

    static func dismantleUIView(_ view: UIView, coordinator: ManagedNotebookRichPreviewOwner) {
        coordinator.clear()
    }
}
#endif

/// Internal so the focused native test exercises the actual renderer owner,
/// including real TextKit layout, instead of a substituted preview type.
@MainActor
final class ManagedNotebookRichPreviewOwner: EditorControllerDelegate {
    let editor: EditorController
    private var scope: ManagedNotebookDocumentClient.Scope?
    private var objectID: String?
    private var version: String?
    private var title: String?
    private var syntax: NoteSyntax?

    init() {
        NotebookSettings.shared.followAppLook()
        editor = EditorController(resourcePolicy: .none)
        editor.isReadOnly = true
        editor.layoutManager.hidesEditingControls = true
        editor.layoutManager.picturesOutOfReach = true
        editor.delegate = self
        #if os(iOS)
        editor.textView.topEdgeEffect.isHidden = true
        editor.textView.bottomEdgeEffect.isHidden = true
        #endif
    }

    func show(_ snapshot: ManagedNotebookDocumentClient.Snapshot, syntax requestedSyntax: NoteSyntax = .markdown) {
        let asciiDoc = requestedSyntax == .asciidoc ? snapshot.singleParagraphSource : nil
        let displaySyntax: NoteSyntax = asciiDoc == nil ? .markdown : .asciidoc
        guard scope != snapshot.scope || objectID != snapshot.objectID
                || version != snapshot.nativeVersion || syntax != displaySyntax
                || title?.utf8.elementsEqual(snapshot.title.utf8) != true else { return }
        scope = snapshot.scope; objectID = snapshot.objectID
        version = snapshot.nativeVersion; title = snapshot.title
        syntax = displaySyntax
        editor.load(text: asciiDoc ?? snapshot.markdown, folder: nil, title: snapshot.title,
                    meta: "", syntax: displaySyntax)
    }

    func clear() {
        scope = nil; objectID = nil; version = nil; title = nil
        editor.load(text: "", folder: nil, title: "", meta: "", syntax: .markdown)
    }

    func editorTextDidChange(_ editor: EditorController) {}
    func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
    func editor(_ editor: EditorController, quickLook url: URL) {}
    func editor(_ editor: EditorController, commitTitle title: String) {}
    func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
    func editor(_ editor: EditorController, resolve target: String) -> URL? { nil }
    func editor(_ editor: EditorController, linkTo url: URL) -> FileLink? { nil }
    func editorNoteName(_ editor: EditorController) -> String { "" }
    func editor(_ editor: EditorController, mayWriteIn folder: URL) -> Bool { false }
    #if os(iOS)
    func editor(_ editor: EditorController, askToWriteIn folder: URL) async -> Bool { false }
    #endif
}
#endif
