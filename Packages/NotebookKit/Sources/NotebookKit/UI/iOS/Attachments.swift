#if os(iOS)
import PhotosUI
import ObjectiveC
import SwiftUI
import UIKit
import UniformTypeIdentifiers
import VisionKit

/// Where a picture or file for a note comes from.
enum AttachmentSource: CaseIterable, Identifiable {
    case photos, camera, scanner, files

    var id: Self { self }

    var name: String {
        switch self {
        case .photos: String(localized: "Photo Library", bundle: .module)
        case .camera: String(localized: "Take Photo", bundle: .module)
        case .scanner: String(localized: "Scan Documents", bundle: .module)
        case .files: String(localized: "Attach File", bundle: .module)
        }
    }

    var symbol: String {
        switch self {
        case .photos: "photo.on.rectangle"
        case .camera: "camera"
        case .scanner: "doc.viewfinder"
        case .files: "paperclip"
        }
    }

    /// The camera and the scanner only where the device has a camera.
    var isAvailable: Bool {
        switch self {
        case .camera: UIImagePickerController.isSourceTypeAvailable(.camera)
        case .scanner: VNDocumentCameraViewController.isSupported
        default: true
        }
    }

    static var available: [AttachmentSource] { allCases.filter(\.isAvailable) }
}

/// Brings up the system's photo picker, camera, document scanner or file browser, and puts what comes back into the
/// note at the caret: pictures saved next to it in `.assets`, other files copied there, notes as links. Files come from
/// the file browser as copies, so they are never linked where they are.
@MainActor
final class AttachmentPicker: NSObject, PHPickerViewControllerDelegate, UIImagePickerControllerDelegate, UINavigationControllerDelegate,
    VNDocumentCameraViewControllerDelegate, UIDocumentPickerDelegate {
    static let shared = AttachmentPicker()
    private static var delegateKey: UInt8 = 0
    private weak var editor: EditorController?
    /// The note the picker was opened for: what comes back goes into it only.
    private var note = 0
    private var completed = false

    func present(_ source: AttachmentSource, for editor: EditorController) {
        guard let presenter = editor.textView.window?.rootViewController?.topmostPresented
            ?? UIApplication.shared.connectedScenes.compactMap({ ($0 as? UIWindowScene)?.keyWindow?.rootViewController }).first?.topmostPresented else { return }
        // UIKit delegates are weak. Each controller retains its own callback owner,
        // so another editor or picker cannot replace this destination during delivery.
        let callback = AttachmentPicker()
        callback.editor = editor
        callback.note = editor.loadCount
        let controller: UIViewController
        switch source {
        case .photos:
            var configuration = PHPickerConfiguration()
            configuration.filter = .images
            configuration.selectionLimit = 0
            let picker = PHPickerViewController(configuration: configuration)
            picker.delegate = callback
            controller = picker
        case .camera:
            let picker = UIImagePickerController()
            picker.sourceType = .camera
            picker.delegate = callback
            controller = picker
        case .scanner:
            let scanner = VNDocumentCameraViewController()
            scanner.delegate = callback
            controller = scanner
        case .files:
            let picker = UIDocumentPickerViewController(forOpeningContentTypes: [.item], asCopy: true)
            picker.allowsMultipleSelection = true
            picker.delegate = callback
            controller = picker
        }
        objc_setAssociatedObject(controller, &Self.delegateKey, callback, .OBJC_ASSOCIATION_RETAIN_NONATOMIC)
        presenter.present(controller, animated: true)
    }

    /// Selection, cancellation and failure are terminal for this picker, including
    /// callbacks delivered while UIKit still retains the controller during dismissal.
    private func takeCompletion() -> Bool {
        guard !completed else { return false }
        completed = true
        return true
    }

    private func insert(_ images: [UIImage]) {
        guard let editor, editor.loadCount == note, !images.isEmpty else { return }
        // Only now: cancelled, the picker leaves the caret where it was.
        editor.placeCaretForToolbar()
        editor.makeTextFirstResponder()
        editor.insertPictures(images)
    }

    // MARK: - Photos

    nonisolated func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        Task { @MainActor in
            guard takeCompletion() else { return }
            picker.dismiss(animated: true)
            var images: [UIImage] = []
            for result in results where result.itemProvider.canLoadObject(ofClass: UIImage.self) {
                if let image = await Self.loadImage(result.itemProvider) { images.append(image) }
            }
            insert(images)
        }
    }

    nonisolated private static func loadImage(_ provider: NSItemProvider) async -> UIImage? {
        await withCheckedContinuation { continuation in
            provider.loadObject(ofClass: UIImage.self) { object, _ in
                continuation.resume(returning: object as? UIImage)
            }
        }
    }

    // MARK: - Camera

    nonisolated func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
        let image = info[.originalImage] as? UIImage
        Task { @MainActor in
            guard takeCompletion() else { return }
            picker.dismiss(animated: true)
            insert(image.map { [$0.upright] } ?? [])
        }
    }

    nonisolated func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
        Task { @MainActor in
            guard takeCompletion() else { return }
            picker.dismiss(animated: true)
        }
    }

    // MARK: - Scanner

    nonisolated func documentCameraViewController(_ controller: VNDocumentCameraViewController, didFinishWith scan: VNDocumentCameraScan) {
        Task { @MainActor in
            guard takeCompletion() else { return }
            let pages = (0..<scan.pageCount).map { scan.imageOfPage(at: $0) }
            controller.dismiss(animated: true)
            insert(pages)
        }
    }

    nonisolated func documentCameraViewControllerDidCancel(_ controller: VNDocumentCameraViewController) {
        Task { @MainActor in
            guard takeCompletion() else { return }
            controller.dismiss(animated: true)
        }
    }

    nonisolated func documentCameraViewController(_ controller: VNDocumentCameraViewController, didFailWithError error: Error) {
        Task { @MainActor in
            guard takeCompletion() else { return }
            controller.dismiss(animated: true)
        }
    }

    // MARK: - Files

    nonisolated func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        Task { @MainActor in
            guard takeCompletion(), let editor, editor.loadCount == note else { return }
            editor.placeCaretForToolbar()
            editor.makeTextFirstResponder()
            editor.insertFiles(urls)
        }
    }

    nonisolated func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
        Task { @MainActor in _ = takeCompletion() }
    }
}

extension UIImage {
    /// The picture drawn the way the camera was held, so it is saved upright as PNG or JPEG.
    var upright: UIImage {
        guard imageOrientation != .up else { return self }
        let format = UIGraphicsImageRendererFormat()
        format.scale = scale
        return UIGraphicsImageRenderer(size: size, format: format).image { _ in draw(at: .zero) }
    }
}

/// The attachment menu of a toolbar: the photo library, the camera, the scanner and files, and after them a new board.
struct AttachmentMenu: View {
    let editor: EditorController

    var body: some View {
        AppMenuButton {
            Self.entries(editor)
        } label: {
            Label(String(localized: "Attach", bundle: .module), systemImage: "paperclip")
        }
    }

    static func entries(_ editor: EditorController) -> [MenuEntry] {
        var entries = AttachmentSource.available.map { source in
            MenuEntry(source.name, source.symbol) { AttachmentPicker.shared.present(source, for: editor) }
        }
        if editor.hasBoards {
            entries.append(MenuEntry(String(localized: "Board", bundle: .module), "rectangle.on.rectangle.angled") { editor.insertBoard() })
        }
        return entries
    }
}
#endif
