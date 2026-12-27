#if os(iOS)
import PhotosUI
import UIKit
import UniformTypeIdentifiers
import VisionKit

/// Brings up the system's photo picker, camera, document scanner or file browser for a PDF drawn on, and puts the
/// pictures that come back on the page in view.
@MainActor
final class PagePicturePicker: NSObject, PHPickerViewControllerDelegate, UIImagePickerControllerDelegate, UINavigationControllerDelegate,
    VNDocumentCameraViewControllerDelegate, UIDocumentPickerDelegate {
    static let shared = PagePicturePicker()
    // Fork: a controller keeps its own target until its delegate finishes.
    let destinations = NSMapTable<UIViewController, PagePictureDestination>.weakToStrongObjects()

    func present(_ source: AttachmentSource, for session: PDFDrawingSession) {
        guard let presenter = session.window?.rootViewController?.topmostPresented else { return }
        guard let destination = PagePictureDestination(session) else { return } // Fork: capture before presenting.
        let controller: UIViewController
        switch source {
        case .photos:
            var configuration = PHPickerConfiguration()
            configuration.filter = .images
            configuration.selectionLimit = 0
            let picker = PHPickerViewController(configuration: configuration)
            picker.delegate = self
            controller = picker
        case .camera:
            let picker = UIImagePickerController()
            picker.sourceType = .camera
            picker.delegate = self
            controller = picker
        case .scanner:
            let scanner = VNDocumentCameraViewController()
            scanner.delegate = self
            controller = scanner
        case .files:
            let picker = UIDocumentPickerViewController(forOpeningContentTypes: [.image], asCopy: true)
            picker.allowsMultipleSelection = true
            picker.delegate = self
            controller = picker
        }
        destinations.setObject(destination, forKey: controller) // Fork: keyed by the actual sender.
        presenter.present(controller, animated: true)
    }

    // MARK: - Photos

    nonisolated func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        Task { @MainActor in
            picker.dismiss(animated: true)
            // Fork: release each original before requesting the next one.
            await place(from: picker, count: results.count) { index in
                await Self.loadData(results[index].itemProvider).map(PagePictureInput.data)
            }
        }
    }

    nonisolated private static func loadData(_ provider: NSItemProvider) async -> Data? {
        await withCheckedContinuation { continuation in
            provider.loadDataRepresentation(forTypeIdentifier: UTType.image.identifier) { data, _ in
                continuation.resume(returning: data)
            }
        }
    }

    // MARK: - Camera

    nonisolated func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
        let image = info[.originalImage] as? UIImage
        Task { @MainActor in
            picker.dismiss(animated: true)
            await place(from: picker, count: 1) { _ in image.map(PagePictureInput.image) } // Fork: use its own page.
        }
    }

    nonisolated func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
        Task { @MainActor in picker.dismiss(animated: true) }
    }

    // MARK: - Scanner

    nonisolated func documentCameraViewController(_ controller: VNDocumentCameraViewController, didFinishWith scan: VNDocumentCameraScan) {
        Task { @MainActor in
            controller.dismiss(animated: true)
            await place(from: controller, count: scan.pageCount) { .scan(scan, $0) } // Fork: one page at a time.
        }
    }

    nonisolated func documentCameraViewControllerDidCancel(_ controller: VNDocumentCameraViewController) {
        Task { @MainActor in controller.dismiss(animated: true) }
    }

    nonisolated func documentCameraViewController(_ controller: VNDocumentCameraViewController, didFailWithError error: Error) {
        Task { @MainActor in controller.dismiss(animated: true) }
    }

    // MARK: - Files

    nonisolated func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        // Fork: PagePictureDestination reads and decodes off the main thread.
        Task { @MainActor in await place(from: controller, count: urls.count) { .file(urls[$0]) } }
    }
}
#endif
