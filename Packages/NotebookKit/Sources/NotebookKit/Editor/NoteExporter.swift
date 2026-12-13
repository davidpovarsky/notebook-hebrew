#if os(macOS)
import AppKit
import UniformTypeIdentifiers

/// A note as a PDF, a picture or on paper: a copy of it laid out as you read it (nothing of the Markdown showing),
/// always light, with its title on top.
@MainActor
public enum NoteExporter {
    public enum Format {
        case pdf, png

        var type: UTType { self == .pdf ? .pdf : .png }
    }

    /// Asks where to save, then writes the note there.
    public static func export(_ editor: EditorController, title: String, as format: Format, from window: NSWindow?) {
        // The chosen title and document must still belong together when the panel returns.
        let request = SaveRequest(editor: editor, title: title, format: format)
        let panel = NSSavePanel()
        panel.allowedContentTypes = [format.type]
        panel.nameFieldStringValue = title.isEmpty ? String(localized: "Untitled", bundle: .module) : title
        panel.canCreateDirectories = true
        let save: (NSApplication.ModalResponse) -> Void = { response in
            guard response == .OK, let url = panel.url else { return }
            Task { @MainActor in
                do {
                    try await request.write(to: url)
                } catch {
                    NSAlert(error: error).runModal()
                }
            }
        }
        if let window { panel.beginSheetModal(for: window, completionHandler: save) } else { save(panel.runModal()) }
    }

    /// One save panel's original note. A later load or owner cannot use its chosen filename.
    @MainActor
    final class SaveRequest {
        private let context: ResolvingDelegate
        private let title: String
        private let format: Format

        init(editor: EditorController, title: String, format: Format) {
            context = ResolvingDelegate(source: editor)
            self.title = title
            self.format = format
        }

        @discardableResult
        func write(to url: URL) async throws -> Bool {
            guard let editor = context.currentSource else { return false }
            let data = await NoteExporter.data(for: editor, title: title, as: format)
            // Rendering may wait for assets or re-enter a host callback.
            guard context.currentSource === editor, let data else { return false }
            try data.write(to: url, options: .atomic)
            return true
        }
    }

    /// The system's print panel, with its preview and Save as PDF.
    public static func print(_ editor: EditorController, title: String, from window: NSWindow?) {
        Task { @MainActor in
            let info = printInfo()
            let copy = await layOut(editor, title: title, width: info.paperSize.width - info.leftMargin - info.rightMargin, margin: 0)
            guard copy.delegate.isValid else { return }
            let operation = NSPrintOperation(view: copy.view, printInfo: info)
            operation.jobTitle = title
            operation.showsPrintPanel = true
            operation.showsProgressPanel = true
            if let window {
                operation.runModal(for: window, delegate: nil, didRun: nil, contextInfo: nil)
            } else {
                operation.run()
            }
            keepAlive(copy, for: operation)
        }
    }

    /// The note as PDF pages or one tall PNG.
    public static func data(for editor: EditorController, title: String, as format: Format) async -> Data? {
        switch format {
        case .pdf:
            // Printed to a file, so the note is set on pages of the paper size you print on.
            let info = printInfo()
            let copy = await layOut(editor, title: title, width: info.paperSize.width - info.leftMargin - info.rightMargin, margin: 0)
            let file = FileManager.default.temporaryDirectory.appendingPathComponent("Notebook export \(UUID().uuidString).pdf")
            info.jobDisposition = .save
            info.dictionary()[NSPrintInfo.AttributeKey.jobSavingURL] = file
            let operation = NSPrintOperation(view: copy.view, printInfo: info)
            operation.jobTitle = title
            operation.showsPrintPanel = false
            operation.showsProgressPanel = false
            operation.run()
            defer { try? FileManager.default.removeItem(at: file) }
            guard copy.delegate.isValid else { return nil }
            return try? Data(contentsOf: file)
        case .png:
            let copy = await layOut(editor, title: title, width: EditorStyle.contentWidth + 96, margin: 48)
            let view = copy.view
            guard let bitmap = view.bitmapImageRepForCachingDisplay(in: view.bounds) else { return nil }
            view.cacheDisplay(in: view.bounds, to: bitmap)
            guard copy.delegate.isValid else { return nil }
            return bitmap.representation(using: .png, properties: [:])
        }
    }

    /// The top of the note on a page `size` points big, `scale` pixels to the point: as a picture of it is laid out
    /// (`data(for:title:as: .png)`), but on white and cut off where the page ends. For thumbnails (NoteThumbnail). `dark`,
    /// for the app's own cards in Dark Mode: on the note's dark background, in the colours the note has there.
    static func top(of editor: EditorController, title: String, size: CGSize, scale: CGFloat, dark: Bool = false) async -> (image: CGImage, copy: Copy)? {
        let width = EditorStyle.contentWidth + 96
        let appearance = NSAppearance(named: dark ? .darkAqua : .aqua)!
        let copy = await layOut(editor, title: title, width: width, margin: 48, appearance: appearance)
        let page = NSRect(x: 0, y: 0, width: width, height: (width * size.height / size.width).rounded())
        let view = copy.view
        view.drawsBackground = true
        view.backgroundColor = Theme.panel
        if view.frame.height < page.height { view.setFrameSize(NSSize(width: width, height: page.height)) }
        guard let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int((size.width * scale).rounded()), pixelsHigh: Int((size.height * scale).rounded()),
                                            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)
        else { return nil }
        // The page's points on the picture's pixels: the page drawn smaller.
        bitmap.size = page.size
        view.cacheDisplay(in: page, to: bitmap)
        guard copy.delegate.isValid, let image = bitmap.cgImage else { return nil }
        return (image, copy)
    }

    // MARK: - The copy

    final class Copy {
        let editor: EditorController
        let delegate: ResolvingDelegate
        var view: MarkdownTextView { editor.textView }

        init(editor: EditorController, delegate: ResolvingDelegate) {
            self.editor = editor
            self.delegate = delegate
        }
    }

    /// Links resolve as in the note; nothing else the copy does reaches the window.
    final class ResolvingDelegate: EditorControllerDelegate {
        weak var source: EditorController?
        private weak var sourceDelegate: EditorControllerDelegate?
        private let hadDelegate: Bool
        private let load: Int
        private let folder: URL?
        // Optional values preserve an originally unresolved target as a snapshot too.
        // Data keys keep canonically equivalent but byte-distinct target names apart.
        private var resolutions: [Data: URL?] = [:]
        private var invalidated = false
        var isValid: Bool { !invalidated }

        init(source: EditorController) {
            self.source = source
            sourceDelegate = source.delegate
            hadDelegate = source.delegate != nil
            load = source.loadCount
            folder = source.folder?.standardizedFileURL
        }

        /// A save request also needs the captured owner before it creates a rendering copy.
        var currentSource: EditorController? {
            guard !invalidated, let source, isCurrent(source, delegate: sourceDelegate) else {
                invalidated = true
                return nil
            }
            return source
        }

        private func isCurrent(_ source: EditorController,
                               delegate: EditorControllerDelegate?) -> Bool {
            source.loadCount == load && source.folder?.standardizedFileURL == folder &&
                source.delegate === delegate && (delegate != nil || !hadDelegate)
        }
        func editorTextDidChange(_ editor: EditorController) {}
        func editor(_ editor: EditorController, open target: LinkTarget.Kind) {}
        func editor(_ editor: EditorController, quickLook url: URL) {}
        func editor(_ editor: EditorController, commitTitle title: String) {}
        func editor(_ editor: EditorController, suggestionsFor query: String) -> [LinkSuggestion] { [] }
        func editor(_ editor: EditorController, resolve target: String) -> URL? {
            let key = Data(target.utf8)
            if let resolved = resolutions[key] { return resolved }
            let delegate = sourceDelegate
            guard !invalidated, let source, isCurrent(source, delegate: delegate) else {
                invalidated = true
                return nil
            }
            let resolved = delegate?.editor(source, resolve: target)
            // A host callback may synchronously load another document or change owner.
            guard isCurrent(source, delegate: delegate) else {
                invalidated = true
                return nil
            }
            resolutions[key] = .some(resolved)
            return resolved
        }
        func editorNoteName(_ editor: EditorController) -> String { "" }
    }

    static func layOut(_ editor: EditorController, title: String, width: CGFloat, margin: CGFloat,
                       appearance: NSAppearance = NSAppearance(named: .aqua)!) async -> Copy {
        let copy = EditorController()
        copy.layoutManager.hidesEditingControls = true
        copy.layoutManager.picturesOutOfReach = editor.layoutManager.picturesOutOfReach
        let delegate = ResolvingDelegate(source: editor)
        copy.delegate = delegate
        let view = copy.textView
        view.appearance = appearance
        view.exportMargin = margin
        view.setFrameSize(NSSize(width: width, height: 200))
        copy.load(text: editor.text, folder: editor.folder, title: title, meta: "", syntax: editor.syntax)
        // Draw once so pictures and diagrams start loading, then wait (a few seconds at most) until they are there.
        fit(copy, margin: margin)
        for _ in 0..<80 {
            render(view)
            if !ImageStore.shared.isBusy, !ThumbnailStore.shared.isBusy, !DiagramStore.isBusy, !DrawingStore.shared.isBusy { break }
            try? await Task.sleep(for: .milliseconds(50))
        }
        fit(copy, margin: margin)
        return Copy(editor: copy, delegate: delegate)
    }

    private static func fit(_ copy: EditorController, margin: CGFloat) {
        let view = copy.textView
        copy.layoutManager.ensureLayout(for: copy.container)
        let used = copy.layoutManager.usedRect(for: copy.container)
        view.setFrameSize(NSSize(width: view.frame.width, height: ceil(view.headerHeight + used.height + max(margin, 24))))
    }

    private static func render(_ view: NSView) {
        guard let bitmap = view.bitmapImageRepForCachingDisplay(in: view.bounds) else { return }
        view.cacheDisplay(in: view.bounds, to: bitmap)
    }

    private static func printInfo() -> NSPrintInfo {
        let info = (NSPrintInfo.shared.copy() as? NSPrintInfo) ?? NSPrintInfo()
        info.horizontalPagination = .fit
        info.verticalPagination = .automatic
        info.isHorizontallyCentered = false
        info.isVerticallyCentered = false
        info.topMargin = 56
        info.bottomMargin = 56
        info.leftMargin = 56
        info.rightMargin = 56
        return info
    }

    private static var printing: [ObjectIdentifier: Copy] = [:]

    /// The copy has to outlive the print panel, which runs after this returns.
    private static func keepAlive(_ copy: Copy, for operation: NSPrintOperation) {
        let key = ObjectIdentifier(operation)
        printing[key] = copy
        DispatchQueue.main.asyncAfter(deadline: .now() + 600) { printing[key] = nil }
    }
}
#endif
